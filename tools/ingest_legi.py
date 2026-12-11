#!/usr/bin/env python3
"""
Stream official DILA LEGI open data (global snapshot + all subsequent incremental archives
in chronological order, applying each increment's liste_suppression_legi.dat) without
unpacking the corpus to disk.

Keeps:
  (a) Every version of every article of the Code du travail (LEGITEXT000006072050):
      id, num, etat, date_debut, date_fin, type, section_path, text, nota, liens.
  (b) An index of ALL other codes in LEGI (code_id, title, full_title, etat, bucket,
      and per-article id, num, etat, date_debut, date_fin).

Writes:
  - data/code_du_travail.json.gz
  - data/codes_index.json.gz
  - data/sources_meta.json
  - results/SOURCES.md
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

BASE_URL = "https://echanges.dila.gouv.fr/OPENDATA/LEGI/"
CDT_CODE_ID = "LEGITEXT000006072050"
GLOBAL_PREFIX = "Freemium_legi_global_"

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"

CODE_DIR_RE = re.compile(r"/(code_en_vigueur|code_non_vigueur)/")
LEGITEXT_RE = re.compile(r"(LEGITEXT\d+)")
LEGIARTI_RE = re.compile(r"(LEGIARTI\d+)")

# Fast regexes for non-CDT articles (avoids full XML tree build on ~350k other-code files)
RE_ID = re.compile(rb"<ID>(LEGIARTI\d+)</ID>")
RE_NUM = re.compile(rb"<NUM>([^<]*)</NUM>")
RE_ETAT = re.compile(rb"<ETAT>([^<]*)</ETAT>")
RE_DEB = re.compile(rb"<DATE_DEBUT>([^<]*)</DATE_DEBUT>")
RE_FIN = re.compile(rb"<DATE_FIN>([^<]*)</DATE_FIN>")

BLOCK_TAGS = {"p", "br", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote"}
CELL_TAGS = {"td", "th"}


def list_remote_tarballs(base_url: str, global_name: str | None = None) -> tuple[str, list[str]]:
    with urllib.request.urlopen(base_url, timeout=60) as resp:
        html = resp.read().decode("utf-8", errors="replace")
    files = sorted(set(re.findall(r'href="([^"]+\.tar\.gz)"', html)))
    globals_ = [f for f in files if f.startswith(GLOBAL_PREFIX)]
    if not globals_:
        raise RuntimeError(f"No {GLOBAL_PREFIX}*.tar.gz found at {base_url}")
    if global_name is None:
        global_file = globals_[-1]
    else:
        if global_name not in globals_:
            raise RuntimeError(f"Requested global file {global_name} not found at {base_url}")
        global_file = global_name

    m = re.search(r"(\d{8}-\d{6})", global_file)
    if not m:
        raise RuntimeError(f"Cannot parse timestamp from {global_file}")
    global_ts = m.group(1)

    increments: list[str] = []
    for f in files:
        if f.startswith("LEGI_"):
            im = re.search(r"LEGI_(\d{8}-\d{6})\.tar\.gz$", f)
            if im and im.group(1) > global_ts:
                increments.append(f)
    increments.sort()
    return global_file, increments


def download_and_hash(url: str, dest: Path) -> tuple[int, str]:
    """Download url to dest using curl with retries, returning (size_bytes, sha256_hex)."""
    cmd = [
        "curl",
        "-fsSL",
        "--retry",
        "5",
        "--retry-delay",
        "2",
        "--connect-timeout",
        "30",
        "-o",
        str(dest),
        url,
    ]
    subprocess.run(cmd, check=True)
    h = hashlib.sha256()
    size = 0
    with dest.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
            size += len(chunk)
    return size, h.hexdigest()


def elem_to_text(elem: ET.Element | None) -> str:
    if elem is None:
        return ""
    parts: list[str] = []

    def walk(node: ET.Element) -> None:
        tag = node.tag.lower()
        if tag in BLOCK_TAGS:
            parts.append("\n")
        if node.text:
            parts.append(node.text)
        for child in node:
            walk(child)
            if child.tail:
                parts.append(child.tail)
        if tag in BLOCK_TAGS:
            parts.append("\n")
        elif tag in CELL_TAGS:
            parts.append(" ")

    walk(elem)
    raw = "".join(parts).replace("\xa0", " ").replace("\u202f", " ").replace("\r", "")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in raw.split("\n")]
    # Collapse consecutive empty lines
    out: list[str] = []
    for ln in lines:
        if ln or (out and out[-1] != ""):
            out.append(ln)
    return "\n".join(out).strip()


def extract_section_path(root: ET.Element, date_debut: str, date_fin: str) -> list[str]:
    texte = root.find("./CONTEXTE/TEXTE")
    if texte is None:
        return []
    path: list[str] = []
    cur = texte.find("TM")
    while cur is not None:
        titres = cur.findall("TITRE_TM")
        chosen: str | None = None
        if titres:
            # Prefer TITRE_TM covering the article's period
            best_score = -1
            for t in titres:
                txt = (t.text or "").strip()
                if not txt:
                    continue
                t_deb = t.attrib.get("debut", "")
                t_fin = t.attrib.get("fin", "")
                score = 0
                if t_deb and t_fin and date_debut and date_fin:
                    # Exact/overlap match
                    if t_deb <= date_debut and t_fin >= date_fin:
                        score = 4
                    elif t_deb < date_fin and t_fin > date_debut:
                        score = 3
                    elif date_fin == "2999-01-01" and t_fin == "2999-01-01":
                        score = 2
                    else:
                        score = 1
                else:
                    score = 1
                if score >= best_score:
                    best_score = score
                    chosen = txt
            if chosen is None:
                chosen = (titres[-1].text or "").strip()
        if chosen:
            path.append(re.sub(r"\s+", " ", chosen))
        cur = cur.find("TM")
    return path


def parse_cdt_article(xml_bytes: bytes) -> dict[str, Any] | None:
    root = ET.fromstring(xml_bytes)
    art_id = (root.findtext("./META/META_COMMUN/ID") or "").strip()
    if not art_id:
        return None
    meta_art = root.find("./META/META_SPEC/META_ARTICLE")
    num = (meta_art.findtext("NUM") if meta_art is not None else "") or ""
    etat = (meta_art.findtext("ETAT") if meta_art is not None else "") or ""
    date_debut = (meta_art.findtext("DATE_DEBUT") if meta_art is not None else "") or ""
    date_fin = (meta_art.findtext("DATE_FIN") if meta_art is not None else "") or ""
    art_type = (meta_art.findtext("TYPE") if meta_art is not None else "") or ""

    num = num.strip()
    etat = etat.strip()
    date_debut = date_debut.strip()
    date_fin = date_fin.strip()
    art_type = art_type.strip()

    section_path = extract_section_path(root, date_debut, date_fin)
    text = elem_to_text(root.find("./BLOC_TEXTUEL/CONTENU"))
    nota = elem_to_text(root.find("./NOTA/CONTENU"))

    liens: list[dict[str, str]] = []
    liens_el = root.find("./LIENS")
    if liens_el is not None:
        for lk in liens_el.findall("LIEN"):
            tlien = lk.attrib.get("typelien", "").strip()
            sens = lk.attrib.get("sens", "").strip()
            if (tlien == "CITATION" and sens == "source") or tlien in ("CONCORDANCE", "TRANSFERT", "TRANSFERE"):
                liens.append(
                    {
                        "typelien": tlien,
                        "sens": sens,
                        "id": lk.attrib.get("id", "").strip(),
                        "cidtexte": lk.attrib.get("cidtexte", "").strip(),
                        "naturetexte": lk.attrib.get("naturetexte", "").strip(),
                        "num": lk.attrib.get("num", "").strip(),
                        "numtexte": lk.attrib.get("numtexte", "").strip(),
                        "datesignatexte": lk.attrib.get("datesignatexte", "").strip(),
                        "label": (lk.text or "").strip(),
                    }
                )

    return {
        "id": art_id,
        "num": num,
        "etat": etat,
        "date_debut": date_debut,
        "date_fin": date_fin,
        "type": art_type,
        "section_path": section_path,
        "text": text,
        "nota": nota,
        "liens": liens,
    }


def parse_other_article_fast(xml_bytes: bytes) -> tuple[str, str, str, str, str] | None:
    head = xml_bytes[:2000]
    m_id = RE_ID.search(head)
    if not m_id:
        return None
    art_id = m_id.group(1).decode("ascii")
    m_num = RE_NUM.search(head)
    m_etat = RE_ETAT.search(head)
    m_deb = RE_DEB.search(head)
    m_fin = RE_FIN.search(head)
    num = m_num.group(1).decode("utf-8", errors="replace").strip() if m_num else ""
    etat = m_etat.group(1).decode("utf-8", errors="replace").strip() if m_etat else ""
    deb = m_deb.group(1).decode("ascii", errors="replace").strip() if m_deb else ""
    fin = m_fin.group(1).decode("ascii", errors="replace").strip() if m_fin else ""
    return art_id, num, etat, deb, fin


def parse_texte_version(xml_bytes: bytes, bucket: str) -> dict[str, str] | None:
    root = ET.fromstring(xml_bytes)
    cid = (root.findtext("./META/META_COMMUN/ID") or "").strip()
    if not cid:
        return None
    mtv = root.find("./META/META_SPEC/META_TEXTE_VERSION")
    title = (mtv.findtext("TITRE") if mtv is not None else "") or ""
    full_title = (mtv.findtext("TITREFULL") if mtv is not None else "") or ""
    etat = (mtv.findtext("ETAT") if mtv is not None else "") or ""
    return {
        "code_id": cid,
        "title": title.strip(),
        "full_title": full_title.strip(),
        "etat": etat.strip(),
        "bucket": bucket,
    }


def process_tarball(
    tar_path: Path,
    cdt_articles: dict[str, dict[str, Any]],
    codes_meta: dict[str, dict[str, str]],
    other_codes_articles: dict[str, dict[str, list[str]]],
    verbose: bool = False,
) -> dict[str, int]:
    stats = {
        "cdt_upserts": 0,
        "other_upserts": 0,
        "code_meta_upserts": 0,
        "cdt_deletes": 0,
        "other_deletes": 0,
        "suppression_lines_total": 0,
        "suppression_lines_codes": 0,
    }

    deleted_articles: set[tuple[str, str]] = set()
    upserted_articles: set[tuple[str, str]] = set()

    # Stream via C gzip -dc and clear tf.members on every entry to keep RAM O(1)
    # (Python's tarfile otherwise caches every TarInfo in self.members -> OOM on 2M+ entries).
    proc = subprocess.Popen(
        ["gzip", "-dc", str(tar_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        bufsize=1024 * 1024,
    )
    assert proc.stdout is not None
    seen = 0
    try:
        with tarfile.open(fileobj=proc.stdout, mode="r|") as tf:
            for member in tf:
                seen += 1
                if verbose and seen % 500000 == 0:
                    print(
                        f"    ... streamed {seen:,} tar entries "
                        f"(CDT={len(cdt_articles):,}, other_codes={len(other_codes_articles):,})",
                        flush=True,
                    )
                if not member.isfile():
                    tf.members.clear()
                    continue
                name = member.name

                if name.endswith("liste_suppression_legi.dat"):
                    fobj = tf.extractfile(member)
                    if fobj is not None:
                        raw = fobj.read().decode("utf-8", errors="replace")
                        for line in raw.splitlines():
                            line = line.strip()
                            if not line:
                                continue
                            stats["suppression_lines_total"] += 1
                            if not CODE_DIR_RE.search(line):
                                continue
                            stats["suppression_lines_codes"] += 1
                            m_code = LEGITEXT_RE.search(line)
                            m_art = LEGIARTI_RE.search(line)
                            if m_code and m_art:
                                deleted_articles.add((m_code.group(1), m_art.group(1)))
                    tf.members.clear()
                    continue

                m_bucket = CODE_DIR_RE.search(name)
                if not m_bucket:
                    tf.members.clear()
                    continue
                bucket = m_bucket.group(1)

                if not name.endswith(".xml"):
                    tf.members.clear()
                    continue

                if "/texte/version/" in name:
                    fobj = tf.extractfile(member)
                    if fobj is not None:
                        meta = parse_texte_version(fobj.read(), bucket)
                        if meta:
                            codes_meta[meta["code_id"]] = meta
                            stats["code_meta_upserts"] += 1
                    tf.members.clear()
                    continue

                if "/article/" not in name:
                    tf.members.clear()
                    continue

                m_code = LEGITEXT_RE.search(name)
                if not m_code:
                    tf.members.clear()
                    continue
                code_id = m_code.group(1)

                fobj = tf.extractfile(member)
                if fobj is None:
                    tf.members.clear()
                    continue
                data = fobj.read()
                tf.members.clear()

                if code_id == CDT_CODE_ID:
                    rec = parse_cdt_article(data)
                    if rec:
                        cdt_articles[rec["id"]] = rec
                        upserted_articles.add((code_id, rec["id"]))
                        stats["cdt_upserts"] += 1
                else:
                    parsed = parse_other_article_fast(data)
                    if parsed:
                        art_id, num, etat, deb, fin = parsed
                        other_codes_articles.setdefault(code_id, {})[art_id] = [num, etat, deb, fin]
                        upserted_articles.add((code_id, art_id))
                        stats["other_upserts"] += 1
    finally:
        proc.stdout.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"gzip -dc failed on {tar_path} (rc={rc}): {stderr_out}")

    # Apply deletions for articles not re-upserted in the same tarball
    for code_id, art_id in deleted_articles - upserted_articles:
        if code_id == CDT_CODE_ID:
            if art_id in cdt_articles:
                del cdt_articles[art_id]
                stats["cdt_deletes"] += 1
        else:
            cmap = other_codes_articles.get(code_id)
            if cmap and art_id in cmap:
                del cmap[art_id]
                stats["other_deletes"] += 1

    return stats


def write_sources_md(sources: list[dict[str, Any]], out_path: Path) -> None:
    last_inc = sources[-1]["name"]
    m = re.search(r"(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})(\d{2})", last_inc)
    last_date_str = (
        f"{m.group(1)}-{m.group(2)}-{m.group(3)} {m.group(4)}:{m.group(5)}:{m.group(6)}"
        if m
        else last_inc
    )
    total_bytes = sum(s["size"] for s in sources)

    lines = [
        "# Official DILA LEGI Open Data Sources",
        "",
        f"- **Origin**: `{BASE_URL}` (Direction de l'information légale et administrative — DILA, Licence Ouverte / Open Licence 2.0)",
        f"- **Global snapshot**: `{sources[0]['name']}`",
        f"- **Incremental archives applied**: {len(sources) - 1} (in strict chronological order, applying `liste_suppression_legi.dat` per increment)",
        f"- **Date of last increment**: `{last_date_str}` (`{last_inc}`)",
        f"- **Total archive bytes streamed**: {total_bytes:,} bytes ({total_bytes / (1024**3):.2f} GiB)",
        "",
        "| # | File | Size (bytes) | SHA-256 | CDT upserts | CDT deletes | Other codes upserts | Other codes deletes |",
        "|---:|---|---:|---|---:|---:|---:|---:|",
    ]
    for idx, s in enumerate(sources, 1):
        st = s["stats"]
        lines.append(
            f"| {idx} | `{s['name']}` | {s['size']:,} | `{s['sha256']}` | "
            f"{st['cdt_upserts']:,} | {st['cdt_deletes']:,} | "
            f"{st['other_upserts']:,} | {st['other_deletes']:,} |"
        )
    lines.append("")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def hash_file(path: Path) -> tuple[int, str]:
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
            size += len(chunk)
    return size, h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Stream DILA LEGI global + incremental archives.")
    parser.add_argument("--base-url", default=BASE_URL)
    parser.add_argument("--global-file", default="Freemium_legi_global_20261108-140000.tar.gz")
    parser.add_argument("--preloaded-global", default=None, help="Optional path to already-downloaded global tar.gz")
    args = parser.parse_args()

    global_file, increments = list_remote_tarballs(args.base_url, args.global_file)
    all_files = [global_file] + increments
    print(f"Found global={global_file} + {len(increments)} increments (last={increments[-1] if increments else 'none'})", flush=True)

    cdt_articles: dict[str, dict[str, Any]] = {}
    codes_meta: dict[str, dict[str, str]] = {}
    other_codes_articles: dict[str, dict[str, list[str]]] = {}
    sources_meta: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory(prefix="legi_stream_") as tmpdir:
        tmp_tar = Path(tmpdir) / "current.tar.gz"
        for idx, fname in enumerate(all_files, 1):
            t0 = time.time()
            url = args.base_url.rstrip("/") + "/" + fname
            if idx == 1 and args.preloaded_global and Path(args.preloaded_global).exists():
                tar_to_read = Path(args.preloaded_global)
                size, sha256 = hash_file(tar_to_read)
                cleanup = True
            else:
                tar_to_read = tmp_tar
                size, sha256 = download_and_hash(url, tar_to_read)
                cleanup = True
            stats = process_tarball(
                tar_to_read,
                cdt_articles,
                codes_meta,
                other_codes_articles,
                verbose=(idx == 1),
            )
            if cleanup:
                tar_to_read.unlink(missing_ok=True)
            dt = time.time() - t0
            sources_meta.append(
                {
                    "name": fname,
                    "url": url,
                    "size": size,
                    "sha256": sha256,
                    "stats": stats,
                }
            )
            print(
                f"[{idx}/{len(all_files)}] {fname} ({size/1e6:.2f} MB) in {dt:.1f}s | "
                f"CDT +{stats['cdt_upserts']}/-{stats['cdt_deletes']} | "
                f"Other +{stats['other_upserts']}/-{stats['other_deletes']}",
                flush=True,
            )

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    cdt_list = sorted(cdt_articles.values(), key=lambda a: (a["num"], a["date_debut"], a["id"]))
    with gzip.open(DATA_DIR / "code_du_travail.json.gz", "wt", encoding="utf-8") as f:
        json.dump(
            {
                "code_id": CDT_CODE_ID,
                "meta": codes_meta.get(CDT_CODE_ID, {}),
                "last_increment": all_files[-1],
                "article_count": len(cdt_list),
                "articles": cdt_list,
            },
            f,
            ensure_ascii=False,
        )

    other_out: dict[str, Any] = {}
    total_other_articles = 0
    for cid, meta in sorted(codes_meta.items()):
        if cid == CDT_CODE_ID:
            continue
        arts = other_codes_articles.get(cid, {})
        total_other_articles += len(arts)
        other_out[cid] = {
            "meta": meta,
            "articles": arts,
        }
    # Also include any code_id seen in articles whose texte/version wasn't seen
    for cid, arts in sorted(other_codes_articles.items()):
        if cid not in other_out and cid != CDT_CODE_ID:
            total_other_articles += len(arts)
            other_out[cid] = {
                "meta": {"code_id": cid, "title": "", "full_title": "", "etat": "", "bucket": "unknown"},
                "articles": arts,
            }

    with gzip.open(DATA_DIR / "codes_index.json.gz", "wt", encoding="utf-8") as f:
        json.dump(
            {
                "last_increment": all_files[-1],
                "code_count": len(other_out),
                "total_article_versions": total_other_articles,
                "codes": other_out,
            },
            f,
            ensure_ascii=False,
        )

    (DATA_DIR / "sources_meta.json").write_text(
        json.dumps(sources_meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    write_sources_md(sources_meta, RESULTS_DIR / "SOURCES.md")

    print(
        f"\nDONE! Code du travail: {len(cdt_list):,} article versions. "
        f"Other codes: {len(other_out):,} codes, {total_other_articles:,} article versions.",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

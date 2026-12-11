#!/usr/bin/env python3
"""
Generate sharded Lean 4 verification modules from data/analysis.json.gz,
data/code_du_travail.json.gz, data/codes_index.json.gz, and data/sources_meta.json.

Emits:
  - CodeDuTravail/Provenance.lean         (snapshot date, code id, all 36 DILA LEGI dumps with SHA-256, codeTable)
  - CodeDuTravail/Index/Live00..15.lean   (256-bucket live index + codeIdx=0 counter)
  - CodeDuTravail/Index/Inact00..15.lean  (256-bucket inactive-only index)
  - CodeDuTravail/Index/Other00..15.lean  (256-bucket live stems across all 110 other codes)
  - CodeDuTravail/Index/Compact00..15.lean (256-bucket compact live keys for R1_typography)
  - CodeDuTravail/Index/Future.lean       (256-bucket index for R0_not_yet_in_force)
  - CodeDuTravail/Index/All.lean          (assembles Bucket256 indexes + propositional Valid theorems + countCode0)
  - CodeDuTravail/Structure.lean          (CDT live list with dates/states, inForceAt, liveIdx coverage, N1 = 0)
  - CodeDuTravail/Decrees.lean            (D1 chapter-prefix + cross-chapter R/D citation completeness)
  - CodeDuTravail/Shards/<Shard>.lean     (per-Partie/Livre shards with keys_match_text + exact-filter theorems)
  - CodeDuTravail.lean                    (root module + global total theorems)
"""

from __future__ import annotations

import gzip
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from analyze import (  # noqa: E402
    CDT_CODE_ID,
    SNAPSHOT_DATE,
    build_code_indexes,
    compact_num,
    is_one_digit_source_chapter_typo,
    norm_num,
    select_live_cdt_articles,
    split_prefix_stem,
)

DATA_DIR = ROOT / "data"
LEAN_DIR = ROOT / "CodeDuTravail"

PFX_TAG = {"": 0, "L": 1, "R": 2, "D": 3, "A": 4, "LO": 5}
REF_SOURCE_LEAN = {"text": "RefSource.text", "LIENS": "RefSource.liens", "both": "RefSource.both"}


def enc_utf8(s: str) -> int:
    """Strictly injective encoding of any UTF-8 string into Nat (leading sentinel 1)."""
    v = 1
    for b in s.encode("utf-8"):
        v = v * 256 + b
    return v


def make_code_key(code_idx: int, pfx: int, stem_key: int) -> int:
    return (stem_key * 256 + code_idx) * 8 + pfx


def make_stem_key(pfx: int, stem_key: int) -> int:
    return stem_key * 8 + pfx


def make_compact_key(code_idx: int, compact_key: int) -> int:
    return compact_key * 256 + code_idx


def bucket256(k: int) -> int:
    return (((k % 65521) * 37) + ((k // 65521) % 65521)) % 256


def lean_str(s: str) -> str:
    s = s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "").replace("\t", " ")
    return f'"{s}"'


def build_balanced_nattree(items: list[int]) -> str:
    if not items:
        return "NatTree.empty"

    def rec(lo: int, hi: int) -> str:
        if lo >= hi:
            return ".empty"
        mid = (lo + hi) // 2
        return f"(.node {items[mid]} {rec(lo, mid)} {rec(mid + 1, hi)})"

    return rec(0, len(items))


def write_if_changed(path: Path, content: str) -> None:
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    path.write_text(content, encoding="utf-8")


def emit_bucket256_modules(
    subdir: Path,
    mod_prefix: str,
    val_prefix: str,
    keys: set[int],
    emit_count_code0: bool = False,
) -> list[str]:
    """Emit 16 parallel Lean files (each holding 16 buckets = 256 total)."""
    subdir.mkdir(parents=True, exist_ok=True)
    buckets: list[list[int]] = [[] for _ in range(256)]
    for k in sorted(keys):
        buckets[bucket256(k)].append(k)

    max_b = max((len(b) for b in buckets), default=0)
    print(f"  {mod_prefix}: {len(keys):,} keys across 256 buckets (max bucket={max_b})", flush=True)
    if max_b > 1400:
        raise RuntimeError(f"Bucket too large ({max_b}) in {mod_prefix}; increase bucket count or hash")

    mod_names: list[str] = []
    for g in range(16):
        mname = f"{mod_prefix}{g:02d}"
        mod_names.append(mname)
        gvar = f"{val_prefix}Group{g:02d}"
        lines = [
            "import CodeDuTravail.Kernel",
            "",
            "namespace CodeDuTravail.Index",
            "",
        ]
        group_total = 0
        group_code0 = 0
        for r in range(16):
            bidx = g * 16 + r
            items = buckets[bidx]
            group_total += len(items)
            if emit_count_code0:
                group_code0 += sum(1 for v in items if ((v // 8) % 256) == 0)
            lines.append(f"private def {gvar}_b{r} : NatTree := {build_balanced_nattree(items)}")
        lines.append("")
        lines.append(f"def {gvar} : Bucket16 NatTree := {{")
        for r in range(16):
            lines.append(f"  b{r} := {gvar}_b{r}")
        lines.append("}")
        lines.append("")
        lines.append(f"theorem {gvar}_valid : {gvar}.groupValidBool {g} = true := by decide")
        lines.append(f"theorem {gvar}_size : {gvar}.groupSize = {group_total} := by decide")
        if emit_count_code0:
            lines.append(f"theorem {gvar}_countCode0 : {gvar}.groupCountCode0 = {group_code0} := by decide")
        lines.append("")
        lines.append("end CodeDuTravail.Index")
        lines.append("")
        write_if_changed(subdir / f"{mname}.lean", "\n".join(lines))

    return mod_names


def shard_key_for_ref(ref: dict[str, Any]) -> str:
    """Assign each reference to a clean Partie/Livre shard module name."""
    sp = ref.get("source_section_path") or []
    p0 = sp[0] if len(sp) > 0 else ""
    p1 = sp[1] if len(sp) > 1 else ""
    p2 = sp[2] if len(sp) > 2 else ""

    if "ancienne" in p0.lower():
        return "Ancienne"

    is_leg = "législative" in p0.lower() or "legislative" in p0.lower()
    pfx = "Leg" if is_leg else "Reg"

    part_map = [
        ("Première partie", "Part1"),
        ("Deuxième partie", "Part2"),
        ("Troisième partie", "Part3"),
        ("Quatrième partie", "Part4"),
        ("Cinquième partie", "Part5"),
        ("Sixième partie", "Part6"),
        ("Septième partie", "Part7"),
        ("Huitième partie", "Part8"),
        ("Chapitre préliminaire", "Part1"),
    ]
    part_tag = "Other"
    for needle, tag in part_map:
        if needle.lower() in p1.lower():
            part_tag = tag
            break

    if pfx == "Reg" and part_tag in ("Part4", "Part5"):
        m = re.match(r"Livre\s+(Ier|[IVX]+)", p2, re.IGNORECASE)
        if m:
            liv = m.group(1).upper().replace("IER", "1")
            roman_to_int = {"1": "1", "I": "1", "II": "2", "III": "3", "IV": "4", "V": "5", "VI": "6", "VII": "7", "VIII": "8"}
            lnum = roman_to_int.get(liv, "X")
            return f"{pfx}{part_tag}_L{lnum}"

    return f"{pfx}{part_tag}"


def ref_to_lean(r: dict[str, Any], code_to_idx: dict[str, int]) -> str:
    pfx_str, stem = split_prefix_stem(r["target_num"])
    pfx = PFX_TAG[pfx_str]
    stem_key = enc_utf8(stem)
    compact_key = enc_utf8(compact_num(r["target_num"]))
    cidx = code_to_idx[r["target_code_id"]]
    rs = REF_SOURCE_LEAN[r["ref_source"]]
    ce = "true" if r["code_explicit"] else "false"
    re_flag = "true" if r["is_range_end"] else "false"
    sp = r.get("source_section_path") or []
    is_anc = "true" if (sp and "ancienne" in sp[0].lower()) else "false"
    return (
        f"{{ sourceNum := {lean_str(r['source_article_num'])}, "
        f"sourceId := {lean_str(r['source_legiarti'])}, "
        f"targetCodeIdx := {cidx}, "
        f"targetPrefix := {pfx}, "
        f"targetStemKey := {stem_key}, "
        f"targetCompactKey := {compact_key}, "
        f"targetNum := {lean_str(r['target_num'])}, "
        f"refSource := {rs}, "
        f"codeExplicit := {ce}, "
        f"isRangeEnd := {re_flag}, "
        f"isAncienneSrc := {is_anc} }}"
    )


def main() -> int:
    with gzip.open(DATA_DIR / "analysis.json.gz", "rt", encoding="utf-8") as f:
        an = json.load(f)
    with gzip.open(DATA_DIR / "code_du_travail.json.gz", "rt", encoding="utf-8") as f:
        cdt_data = json.load(f)
    with gzip.open(DATA_DIR / "codes_index.json.gz", "rt", encoding="utf-8") as f:
        codes_data = json.load(f)
    sources_meta = json.loads((DATA_DIR / "sources_meta.json").read_text(encoding="utf-8"))

    cdt_articles = cdt_data["articles"]
    live_by_code, future_only_by_code, inactive_by_code, live_codes_for_num = build_code_indexes(cdt_articles, codes_data)

    all_refs: list[dict[str, Any]] = an["all_refs"]
    id_to_title: dict[str, str] = an["id_to_title"]

    # Deterministic code_id -> code_idx (CDT = 0, cited external codes = 1..K)
    cited_ext_ids = sorted({r["target_code_id"] for r in all_refs if r["target_code_id"] != CDT_CODE_ID})
    code_to_idx: dict[str, int] = {CDT_CODE_ID: 0}
    for idx, cid in enumerate(cited_ext_ids, 1):
        code_to_idx[cid] = idx
    assert len(code_to_idx) < 256, f"Too many cited codes: {len(code_to_idx)}"

    print(f"Generating Lean 4 indexes for {len(code_to_idx)} codes (CDT + {len(cited_ext_ids)} external codes)...", flush=True)

    # 0. Emit CodeDuTravail/Provenance.lean (Step 5.4: dump names, sizes, SHA-256, snapshot date, code id, codeTable)
    prov_lines = [
        "import CodeDuTravail.Kernel",
        "",
        "namespace CodeDuTravail.Provenance",
        "",
        f"def snapshotDate : String := {lean_str(SNAPSHOT_DATE)}",
        f"def cdtCodeId : String := {lean_str(CDT_CODE_ID)}",
        f"def lastIncrement : String := {lean_str(an['last_increment'])}",
        "",
        "def sourceFiles : List SourceFile := [",
    ]
    for idx, sf in enumerate(sources_meta):
        comma = "," if idx + 1 < len(sources_meta) else ""
        prov_lines.append(
            f"  {{ name := {lean_str(sf['name'])}, sizeBytes := {int(sf['size'])}, sha256 := {lean_str(sf['sha256'])} }}{comma}"
        )
    prov_lines += [
        "]",
        "",
        f"theorem sourceFiles_count : sourceFiles.length = {len(sources_meta)} := by decide",
        "",
        "def codeTable : List (Nat × String × String) := [",
    ]
    code_items = sorted(code_to_idx.items(), key=lambda kv: kv[1])
    for idx, (cid, cidx) in enumerate(code_items):
        comma = "," if idx + 1 < len(code_items) else ""
        title = id_to_title.get(cid, cid)
        prov_lines.append(f"  ({cidx}, {lean_str(cid)}, {lean_str(title)}){comma}")
    prov_lines += [
        "]",
        "",
        f"theorem codeTable_count : codeTable.length = {len(code_items)} := by decide",
        "",
        "end CodeDuTravail.Provenance",
        "",
    ]
    write_if_changed(LEAN_DIR / "Provenance.lean", "\n".join(prov_lines))
    print(f"  Provenance.lean: {len(sources_meta)} DILA archives, {len(code_items)} codes", flush=True)

    # Build full key sets
    live_keys: set[int] = set()
    future_keys: set[int] = set()
    inact_keys: set[int] = set()
    compact_live_keys: set[int] = set()
    for cid, cidx in code_to_idx.items():
        for n in live_by_code.get(cid, set()):
            pstr, stem = split_prefix_stem(n)
            live_keys.add(make_code_key(cidx, PFX_TAG[pstr], enc_utf8(stem)))
            ck = compact_num(n)
            if ck:
                compact_live_keys.add(make_compact_key(cidx, enc_utf8(ck)))
        for n in future_only_by_code.get(cid, {}):
            pstr, stem = split_prefix_stem(n)
            future_keys.add(make_code_key(cidx, PFX_TAG[pstr], enc_utf8(stem)))
        for n in inactive_by_code.get(cid, {}):
            pstr, stem = split_prefix_stem(n)
            inact_keys.add(make_code_key(cidx, PFX_TAG[pstr], enc_utf8(stem)))

    other_live_keys: set[int] = set()
    for n in live_codes_for_num:
        pstr, stem = split_prefix_stem(n)
        other_live_keys.add(make_stem_key(PFX_TAG[pstr], enc_utf8(stem)))

    cdt_code0_count = sum(1 for k in live_keys if ((k // 8) % 256) == 0)

    # Sanity-verify Python mirror of Lean's classifyRef matches analysis.json.gz 100%
    for r in all_refs:
        cidx = code_to_idx[r["target_code_id"]]
        pstr, stem = split_prefix_stem(r["target_num"])
        pfx = PFX_TAG[pstr]
        skey = enc_utf8(stem)
        ck = make_code_key(cidx, pfx, skey)
        comp_k = make_compact_key(cidx, enc_utf8(compact_num(r["target_num"])))
        sp = r.get("source_section_path") or []
        is_anc = bool(sp and "ancienne" in sp[0].lower())
        if ck in live_keys:
            st = "resolved"
        elif ck in future_keys:
            st = "R0_not_yet_in_force"
        elif ck in inact_keys:
            rd_twin = (pfx == 2 and make_code_key(cidx, 3, skey) in live_keys) or (
                pfx == 3 and make_code_key(cidx, 2, skey) in live_keys
            )
            if rd_twin:
                st = "R3_wrong_level"
            elif (
                cidx == 0
                and (not r["code_explicit"])
                and (not is_anc)
                and bool(re.match(r"^[LRD]\d{3}-", r["target_num"]))
                and make_stem_key(pfx, skey) in other_live_keys
            ):
                st = "R3_ambiguous_code"
            else:
                st = "R2_repealed"
        elif any(alt_p != pfx and make_code_key(cidx, alt_p, skey) in live_keys for alt_p in (1, 2, 3, 4, 0)):
            st = "R3_wrong_level"
        elif comp_k in compact_live_keys:
            st = "R1_typography"
        elif (
            cidx == 0
            and (not r["code_explicit"])
            and not is_one_digit_source_chapter_typo(r["source_article_num"], r["target_num"], live_by_code[CDT_CODE_ID])
            and make_stem_key(pfx, skey) in other_live_keys
        ):
            st = "R3_wrong_code"
        else:
            st = "R1_missing"
        if st != r["status"]:
            raise RuntimeError(
                f"Lean/Python classification mismatch on {r['source_article_num']} -> {r['target_code_id']} {r['target_num']}: "
                f"expected {r['status']}, got {st}"
            )
    print(f"Verified 100% agreement between Lean key classifier and analysis.json.gz across all {len(all_refs):,} refs.", flush=True)

    # 1. Emit 256-bucket index modules + Future.lean
    idx_dir = LEAN_DIR / "Index"
    live_mods = emit_bucket256_modules(idx_dir, "Live", "live", live_keys, emit_count_code0=True)
    inact_mods = emit_bucket256_modules(idx_dir, "Inact", "inact", inact_keys)
    other_mods = emit_bucket256_modules(idx_dir, "Other", "other", other_live_keys)
    compact_mods = emit_bucket256_modules(idx_dir, "Compact", "compact", compact_live_keys)

    # Emit Future.lean as a 256-bucket Bucket256 (~22 keys/bucket, compiles in <2s)
    fut_buckets: list[list[int]] = [[] for _ in range(256)]
    for k in sorted(future_keys):
        fut_buckets[bucket256(k)].append(k)
    fut_lines = [
        "import CodeDuTravail.Kernel",
        "",
        "namespace CodeDuTravail.Index",
        "",
    ]
    for g in range(16):
        gvar = f"futureGroup{g:02d}"
        g_tot = 0
        for r in range(16):
            items = fut_buckets[g * 16 + r]
            g_tot += len(items)
            fut_lines.append(f"private def {gvar}_b{r} : NatTree := {build_balanced_nattree(items)}")
        fut_lines.append(f"def {gvar} : Bucket16 NatTree := {{")
        for r in range(16):
            fut_lines.append(f"  b{r} := {gvar}_b{r}")
        fut_lines.append("}")
        fut_lines.append(f"theorem {gvar}_valid : {gvar}.groupValidBool {g} = true := by decide")
        fut_lines.append(f"theorem {gvar}_size : {gvar}.groupSize = {g_tot} := by decide")
        fut_lines.append("")
    fut_lines += [
        "def futureIdx : Bucket256 := {",
        *[f"  b{g} := futureGroup{g:02d}" for g in range(16)],
        "}",
        "theorem futureIdx_valid : futureIdx.Valid :=",
        "  Bucket256.valid_of_groups futureIdx " + " ".join(f"futureGroup{g:02d}_valid" for g in range(16)),
        f"theorem futureIdx_size : futureIdx.size = {len(future_keys)} := by",
        "  simp [Bucket256.size, futureIdx, " + ", ".join(f"futureGroup{g:02d}_size" for g in range(16)) + "]",
        "",
        "end CodeDuTravail.Index",
        "",
    ]
    write_if_changed(idx_dir / "Future.lean", "\n".join(fut_lines))
    print(f"  Future.lean: {len(future_keys):,} future-only keys across 256 buckets (max bucket={max(len(b) for b in fut_buckets)})", flush=True)

    # Emit CodeDuTravail/Index/All.lean
    all_idx_lines = ["import CodeDuTravail.Kernel", "import CodeDuTravail.Index.Future"]
    for m in live_mods + inact_mods + other_mods + compact_mods:
        all_idx_lines.append(f"import CodeDuTravail.Index.{m}")
    all_idx_lines += [
        "",
        "namespace CodeDuTravail.Index",
        "",
        "def liveIdx : Bucket256 := {",
        *[f"  b{g} := liveGroup{g:02d}" for g in range(16)],
        "}",
        "",
        "def inactiveIdx : Bucket256 := {",
        *[f"  b{g} := inactGroup{g:02d}" for g in range(16)],
        "}",
        "",
        "def otherLiveIdx : Bucket256 := {",
        *[f"  b{g} := otherGroup{g:02d}" for g in range(16)],
        "}",
        "",
        "def compactLiveIdx : Bucket256 := {",
        *[f"  b{g} := compactGroup{g:02d}" for g in range(16)],
        "}",
        "",
        "theorem liveIdx_valid : liveIdx.Valid :=",
        "  Bucket256.valid_of_groups liveIdx " + " ".join(f"liveGroup{g:02d}_valid" for g in range(16)),
        "",
        "theorem inactiveIdx_valid : inactiveIdx.Valid :=",
        "  Bucket256.valid_of_groups inactiveIdx " + " ".join(f"inactGroup{g:02d}_valid" for g in range(16)),
        "",
        "theorem otherLiveIdx_valid : otherLiveIdx.Valid :=",
        "  Bucket256.valid_of_groups otherLiveIdx " + " ".join(f"otherGroup{g:02d}_valid" for g in range(16)),
        "",
        "theorem compactLiveIdx_valid : compactLiveIdx.Valid :=",
        "  Bucket256.valid_of_groups compactLiveIdx " + " ".join(f"compactGroup{g:02d}_valid" for g in range(16)),
        "",
        f"theorem liveIdx_size : liveIdx.size = {len(live_keys)} := by",
        "  simp [Bucket256.size, liveIdx, " + ", ".join(f"liveGroup{g:02d}_size" for g in range(16)) + "]",
        "",
        f"theorem liveIdx_countCode0 : liveIdx.countCode0 = {cdt_code0_count} := by",
        "  simp [Bucket256.countCode0, liveIdx, " + ", ".join(f"liveGroup{g:02d}_countCode0" for g in range(16)) + "]",
        "",
        f"theorem inactiveIdx_size : inactiveIdx.size = {len(inact_keys)} := by",
        "  simp [Bucket256.size, inactiveIdx, " + ", ".join(f"inactGroup{g:02d}_size" for g in range(16)) + "]",
        "",
        f"theorem otherLiveIdx_size : otherLiveIdx.size = {len(other_live_keys)} := by",
        "  simp [Bucket256.size, otherLiveIdx, " + ", ".join(f"otherGroup{g:02d}_size" for g in range(16)) + "]",
        "",
        f"theorem compactLiveIdx_size : compactLiveIdx.size = {len(compact_live_keys)} := by",
        "  simp [Bucket256.size, compactLiveIdx, " + ", ".join(f"compactGroup{g:02d}_size" for g in range(16)) + "]",
        "",
        "end CodeDuTravail.Index",
        "",
    ]
    write_if_changed(idx_dir / "All.lean", "\n".join(all_idx_lines))

    # 2. Emit CodeDuTravail/Structure.lean (Step 5.2 & 5.3: date-based inForceAt, liveIdx coverage, length match, N1 = 0)
    live_cdt = select_live_cdt_articles(cdt_articles, SNAPSHOT_DATE)
    numbered_recs = []
    annex_recs = []
    for a in live_cdt:
        nn = norm_num(a["num"])
        rec = {
            "num_key": enc_utf8(nn),
            "num": nn,
            "id": a["id"],
            "etat": a["etat"],
            "date_debut": a["date_debut"],
            "date_fin": a["date_fin"],
            "section_str": " > ".join(a["section_path"]),
        }
        if nn.lower().startswith("annexe"):
            annex_recs.append(rec)
        else:
            numbered_recs.append(rec)

    numbered_recs.sort(key=lambda x: (x["num_key"], x["id"]))
    annex_recs.sort(key=lambda x: (x["num_key"], x["section_str"], x["id"]))
    unique_annex_nums = sorted({r["num"] for r in annex_recs}, key=enc_utf8)
    assert len(numbered_recs) + len(unique_annex_nums) == cdt_code0_count, (
        f"CDT unique count mismatch: {len(numbered_recs)} + {len(unique_annex_nums)} != {cdt_code0_count}"
    )

    # Partition numbered articles into 32 strictly increasing chunks (~362/chunk so decide stays fast)
    target_chunk = (len(numbered_recs) + 31) // 32
    chunks: list[list[dict[str, Any]]] = []
    cur: list[dict[str, Any]] = []
    for rec in numbered_recs:
        if len(cur) >= target_chunk and cur[-1]["num_key"] != rec["num_key"]:
            chunks.append(cur)
            cur = []
        cur.append(rec)
    if cur:
        chunks.append(cur)

    def live_rec_lean(rec: dict[str, Any]) -> str:
        return (
            f"{{ numKey := {rec['num_key']}, num := {lean_str(rec['num'])}, "
            f"legiarti := {lean_str(rec['id'])}, etat := {lean_str(rec['etat'])}, "
            f"dateDebut := {lean_str(rec['date_debut'])}, dateFin := {lean_str(rec['date_fin'])}, "
            f"sectionStr := {lean_str(rec['section_str'])} }}"
        )

    # Emit 32 small Structure chunk files so parallel compilation is fast!
    struct_dir = LEAN_DIR / "Structure"
    struct_dir.mkdir(parents=True, exist_ok=True)
    for old in struct_dir.glob("*.lean"):
        old.unlink()

    struct_mods: list[str] = []
    for ci, ch in enumerate(chunks):
        mname = f"Chunk{ci:02d}"
        struct_mods.append(mname)
        clines = [
            "import CodeDuTravail.Kernel",
            "import CodeDuTravail.Provenance",
            "import CodeDuTravail.Index.All",
            "",
            "set_option maxRecDepth 8192",
            "namespace CodeDuTravail.Structure",
            "open CodeDuTravail.Provenance CodeDuTravail.Index",
            "",
            f"def liveChunk{ci} : List LiveArticle := [",
        ]
        for idx, rec in enumerate(ch):
            comma = "," if idx + 1 < len(ch) else ""
            clines.append(f"  {live_rec_lean(rec)}{comma}")
        clines += [
            "]",
            "",
            f"theorem liveChunk{ci}_length : liveChunk{ci}.length = {len(ch)} := by decide",
            f"theorem liveChunk{ci}_consistent : liveChunk{ci}.all (liveArticleConsistent snapshotDate liveIdx) = true := by decide",
            f"theorem liveChunk{ci}_non_annex : liveChunk{ci}.all (fun a => !isAnnexNum a.num) = true := by decide",
            f"theorem liveChunk{ci}_sorted : isSortedByKey liveChunk{ci} = true := by decide",
            f"theorem liveChunk{ci}_n1_empty : findAdjacentDuplicates liveChunk{ci} = [] := by decide",
            f"theorem liveChunk{ci}_no_dups :",
            f"    ∀ a b, (∃ p q r, liveChunk{ci} = p ++ a :: q ++ b :: r) → a.numKey ≠ b.numKey :=",
            f"  no_dups_of_adj_empty liveChunk{ci}_sorted liveChunk{ci}_n1_empty",
            "",
            "end CodeDuTravail.Structure",
            "",
        ]
        write_if_changed(struct_dir / f"{mname}.lean", "\n".join(clines))

    struct_lines = [
        "import CodeDuTravail.Kernel",
        "import CodeDuTravail.Provenance",
        "import CodeDuTravail.Index.All",
        *[f"import CodeDuTravail.Structure.{m}" for m in struct_mods],
        "",
        "set_option maxRecDepth 8192",
        "namespace CodeDuTravail.Structure",
        "open CodeDuTravail.Provenance CodeDuTravail.Index",
        "",
        "/-! Live Code du travail articles at snapshotDate (date-based `inForceAt`),",
        "    `liveIdx` coverage + exact CDT count match (`liveIdx.countCode0`), and `N1 = 0`. -/",
        "",
        "def liveAnnexes : List LiveArticle := [",
    ]
    for idx, rec in enumerate(annex_recs):
        comma = "," if idx + 1 < len(annex_recs) else ""
        struct_lines.append(f"  {live_rec_lean(rec)}{comma}")
    struct_lines += [
        "]",
        "",
        "def uniqueAnnexNums : List String := [",
        *[f"  {lean_str(u)}{',' if idx + 1 < len(unique_annex_nums) else ''}" for idx, u in enumerate(unique_annex_nums)],
        "]",
        "",
        f"theorem liveAnnexes_length : liveAnnexes.length = {len(annex_recs)} := by decide",
        "theorem liveAnnexes_consistent : liveAnnexes.all (liveArticleConsistent snapshotDate liveIdx) = true := by decide",
        "theorem liveAnnexes_distinct_sec_num : allPairwiseDistinctSecNum liveAnnexes = true := by decide",
        f"theorem uniqueAnnexNums_length : uniqueAnnexNums.length = {len(unique_annex_nums)} := by decide",
        "theorem uniqueAnnexNums_in_liveIdx : uniqueAnnexNums.all (fun s => liveIdx.contains (cdtLiveKey s)) = true := by decide",
        "theorem uniqueAnnexNums_are_annexes : uniqueAnnexNums.all isAnnexNum = true := by decide",
        "",
    ]
    for ci in range(len(chunks) - 1):
        assert chunks[ci][-1]["num_key"] < chunks[ci + 1][0]["num_key"]
        struct_lines.append(
            f"theorem boundary_{ci}_{ci+1}_strict : "
            f"(liveChunk{ci}.getLast (by decide)).numKey < (liveChunk{ci+1}.head (by decide)).numKey := by decide"
        )
    len_sum = " + ".join(f"liveChunk{ci}.length" for ci in range(len(chunks)))
    len_thms = ", ".join(f"liveChunk{ci}_length" for ci in range(len(chunks)))
    struct_lines += [
        "",
        f"theorem total_live_numbered : {len_sum} = {len(numbered_recs)} := by",
        f"  simp [{len_thms}]",
        "",
        f"theorem total_live_articles : {len_sum} + liveAnnexes.length = {len(live_cdt)} := by",
        f"  simp [{len_thms}, liveAnnexes_length]",
        "",
        f"theorem cdt_unique_matches_liveIdx : {len_sum} + uniqueAnnexNums.length = liveIdx.countCode0 := by",
        f"  simp [{len_thms}, uniqueAnnexNums_length, liveIdx_countCode0]",
        "",
        "theorem total_n1_duplicates : " + " + ".join(f"(findAdjacentDuplicates liveChunk{ci}).length" for ci in range(len(chunks))) + " = 0 := by",
        "  simp [" + ", ".join(f"liveChunk{ci}_n1_empty" for ci in range(len(chunks))) + "]",
        "",
        "end CodeDuTravail.Structure",
        "",
    ]
    write_if_changed(LEAN_DIR / "Structure.lean", "\n".join(struct_lines))
    print(
        f"  Structure.lean + {len(chunks)} chunks: {len(live_cdt):,} live CDT ({len(numbered_recs):,} numbered + {len(annex_recs)} annexes), "
        f"{cdt_code0_count:,} unique CDT keys == liveIdx.countCode0, N1 = 0",
        flush=True,
    )

    # 3. Emit CodeDuTravail/Decrees.lean (D1 chapter-prefix + cross-chapter R/D citation completeness)
    rd_ch_keys = sorted({enc_utf8(ch) for ch in an["live_rd_chapters"]})
    cited_l_keys = sorted(
        {
            enc_utf8(r["target_num"])
            for r in all_refs
            if r["target_code_id"] == CDT_CODE_ID
            and r["source_article_num"].startswith(("R", "D"))
            and r["target_num"].startswith("L")
        }
    )
    d1_all = an["d1_all_decree_calling_l"]
    d1_miss = [d for d in d1_all if (not d["has_live_rd_in_chapter"]) and (not d["cited_by_live_rd"])]
    assert len(d1_miss) == len(an["d1_candidates"]), f"D1 mismatch: {len(d1_miss)} vs {len(an['d1_candidates'])}"

    def decree_lean(d: dict[str, Any]) -> str:
        return (
            f"{{ sourceNum := {lean_str(d['source_article_num'])}, "
            f"sourceId := {lean_str(d['source_legiarti'])}, "
            f"chapterKey := {enc_utf8(d['chapter_prefix'])}, "
            f"chapterStr := {lean_str(d['chapter_prefix'])} }}"
        )

    dec_lines = [
        "import CodeDuTravail.Kernel",
        "",
        "set_option maxRecDepth 8192",
        "namespace CodeDuTravail.Decrees",
        "",
        f"def liveRDChapters : NatTree := {build_balanced_nattree(rd_ch_keys)}",
        "theorem liveRDChapters_isBST : liveRDChapters.isBST = true := by decide",
        f"theorem liveRDChapters_size : liveRDChapters.size = {len(rd_ch_keys)} := by decide",
        "",
        f"def citedByLiveRD : NatTree := {build_balanced_nattree(cited_l_keys)}",
        "theorem citedByLiveRD_isBST : citedByLiveRD.isBST = true := by decide",
        f"theorem citedByLiveRD_size : citedByLiveRD.size = {len(cited_l_keys)} := by decide",
        "",
        "def decreeCallingL : List DecreeCall := [",
        *[f"  {decree_lean(d)}{',' if i + 1 < len(d1_all) else ''}" for i, d in enumerate(d1_all)],
        "]",
        "",
        "def expectedD1 : List DecreeCall := [",
        *[f"  {decree_lean(d)}{',' if i + 1 < len(d1_miss) else ''}" for i, d in enumerate(d1_miss)],
        "]",
        "",
        "theorem decree_keys_consistent : decreeCallingL.all decreeKeyConsistent = true := by decide",
        "",
        "theorem d1_missing_chapter_exact :",
        "    decreeCallingL.filter (fun d => !liveRDChapters.contains d.chapterKey && !citedByLiveRD.contains (encStr d.sourceNum)) = expectedD1 := by decide",
        "",
        f"theorem d1_counts : decreeCallingL.length = {len(d1_all)} ∧ expectedD1.length = {len(d1_miss)} := by decide",
        "",
        "end CodeDuTravail.Decrees",
        "",
    ]
    write_if_changed(LEAN_DIR / "Decrees.lean", "\n".join(dec_lines))
    print(f"  Decrees.lean: {len(rd_ch_keys)} live R/D chapters, {len(cited_l_keys)} R/D-cited L articles, {len(d1_all)} decree-calling L -> {len(d1_miss)} D1 candidates", flush=True)

    # 4. Emit per-Partie/Livre Shards (MAX_SHARD_REFS = 350 so keys_match_text + classifyRef stay super fast)
    shards_dir = LEAN_DIR / "Shards"
    shards_dir.mkdir(parents=True, exist_ok=True)
    for old in shards_dir.glob("*.lean"):
        old.unlink()

    by_shard: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in all_refs:
        by_shard[shard_key_for_ref(r)].append(r)

    final_shards: dict[str, list[dict[str, Any]]] = {}
    MAX_SHARD_REFS = 350
    for sk, rlist in sorted(by_shard.items()):
        if len(rlist) <= MAX_SHARD_REFS:
            final_shards[sk] = rlist
        else:
            for part_i in range(0, len(rlist), MAX_SHARD_REFS):
                sub = rlist[part_i : part_i + MAX_SHARD_REFS]
                sub_tag = chr(ord("A") + (part_i // MAX_SHARD_REFS))
                final_shards[f"{sk}_{sub_tag}"] = sub

    shard_names = sorted(final_shards.keys())
    print(f"  Emitting {len(shard_names)} reference shards (max {max(len(v) for v in final_shards.values())} refs/shard)...", flush=True)

    for sname in shard_names:
        rlist = final_shards[sname]
        unres = [r for r in rlist if r["status"] != "resolved"]
        r0 = [r for r in rlist if r["status"] == "R0_not_yet_in_force"]
        r1 = [r for r in rlist if r["status"] == "R1_missing"]
        r1t = [r for r in rlist if r["status"] == "R1_typography"]
        r2 = [r for r in rlist if r["status"] == "R2_repealed"]
        r3l = [r for r in rlist if r["status"] == "R3_wrong_level"]
        r3c = [r for r in rlist if r["status"] == "R3_wrong_code"]
        r3a = [r for r in rlist if r["status"] == "R3_ambiguous_code"]

        def emit_ref_list(vname: str, items: list[dict[str, Any]]) -> list[str]:
            if not items:
                return [f"def {vname} : List Ref := []"]
            out = [f"def {vname} : List Ref := ["]
            for i, item in enumerate(items):
                comma = "," if i + 1 < len(items) else ""
                out.append(f"  {ref_to_lean(item, code_to_idx)}{comma}")
            out.append("]")
            return out

        clf = "classifyRef liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx"
        slines = [
            "import CodeDuTravail.Kernel",
            "import CodeDuTravail.Index.All",
            "",
            "set_option maxRecDepth 8192",
            f"namespace CodeDuTravail.Shards.{sname}",
            "open CodeDuTravail.Index",
            "",
            *emit_ref_list("allRefs", rlist),
            "",
            *emit_ref_list("expectedUnresolved", unres),
            "",
            *emit_ref_list("expectedR0", r0),
            "",
            *emit_ref_list("expectedR1", r1),
            "",
            *emit_ref_list("expectedR1Typo", r1t),
            "",
            *emit_ref_list("expectedR2", r2),
            "",
            *emit_ref_list("expectedR3Level", r3l),
            "",
            *emit_ref_list("expectedR3Code", r3c),
            "",
            *emit_ref_list("expectedR3Ambig", r3a),
            "",
            "theorem keys_match_text :",
            "    allRefs.all refKeysConsistent = true := by decide",
            "",
            "theorem unresolved_exact :",
            "    allRefs.filter (fun r => !resolves liveIdx r) = expectedUnresolved := by decide",
            "",
            "theorem unresolved_not_mem_liveIdx :",
            "    ∀ r ∈ expectedUnresolved, ¬ liveIdx.Mem (makeCodeKey r.targetCodeIdx r.targetPrefix r.targetStemKey) :=",
            "  not_mem_liveIdx_of_unresolved liveIdx_valid unresolved_exact",
            "",
            "theorem r0_not_yet_in_force_exact :",
            f"    allRefs.filter (fun r => {clf} r == .r0NotYetInForce) = expectedR0 :=",
            "  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)",
            "",
            "theorem r1_missing_exact :",
            f"    allRefs.filter (fun r => {clf} r == .r1Missing) = expectedR1 :=",
            "  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)",
            "",
            "theorem r1_typography_exact :",
            f"    allRefs.filter (fun r => {clf} r == .r1Typography) = expectedR1Typo :=",
            "  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)",
            "",
            "theorem r2_repealed_exact :",
            f"    allRefs.filter (fun r => {clf} r == .r2Repealed) = expectedR2 :=",
            "  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)",
            "",
            "theorem r3_wrong_level_exact :",
            f"    allRefs.filter (fun r => {clf} r == .r3WrongLevel) = expectedR3Level :=",
            "  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)",
            "",
            "theorem r3_wrong_code_exact :",
            f"    allRefs.filter (fun r => {clf} r == .r3WrongCode) = expectedR3Code :=",
            "  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)",
            "",
            "theorem r3_ambiguous_code_exact :",
            f"    allRefs.filter (fun r => {clf} r == .r3AmbiguousCode) = expectedR3Ambig :=",
            "  filter_classify_eq_of_unresolved liveIdx futureIdx inactiveIdx otherLiveIdx compactLiveIdx (by decide) unresolved_exact (by decide)",
            "",
            f"theorem counts_ok : allRefs.length = {len(rlist)} ∧ expectedUnresolved.length = {len(unres)} ∧ "
            f"expectedR0.length = {len(r0)} ∧ expectedR1.length = {len(r1)} ∧ expectedR1Typo.length = {len(r1t)} ∧ "
            f"expectedR2.length = {len(r2)} ∧ expectedR3Level.length = {len(r3l)} ∧ "
            f"expectedR3Code.length = {len(r3c)} ∧ expectedR3Ambig.length = {len(r3a)} := by decide",
            "",
            f"end CodeDuTravail.Shards.{sname}",
            "",
        ]
        write_if_changed(shards_dir / f"{sname}.lean", "\n".join(slines))

    # 5. Emit root CodeDuTravail.lean with global aggregate count theorems
    tot_refs = len(all_refs)
    tot_unres = sum(1 for r in all_refs if r["status"] != "resolved")
    tot_r0 = sum(1 for r in all_refs if r["status"] == "R0_not_yet_in_force")
    tot_r1 = sum(1 for r in all_refs if r["status"] == "R1_missing")
    tot_r1t = sum(1 for r in all_refs if r["status"] == "R1_typography")
    tot_r2 = sum(1 for r in all_refs if r["status"] == "R2_repealed")
    tot_r3l = sum(1 for r in all_refs if r["status"] == "R3_wrong_level")
    tot_r3c = sum(1 for r in all_refs if r["status"] == "R3_wrong_code")
    tot_r3a = sum(1 for r in all_refs if r["status"] == "R3_ambiguous_code")

    root_lines = [
        "import CodeDuTravail.Kernel",
        "import CodeDuTravail.Provenance",
        "import CodeDuTravail.Index.All",
        "import CodeDuTravail.Structure",
        "import CodeDuTravail.Decrees",
        *[f"import CodeDuTravail.Shards.{s}" for s in shard_names],
        "",
        "namespace CodeDuTravail",
        "",
        "theorem total_refs_checked :",
        "    " + " + ".join(f"Shards.{s}.allRefs.length" for s in shard_names) + f" = {tot_refs} := by",
        "  simp [" + ", ".join(f"Shards.{s}.counts_ok" for s in shard_names) + "]",
        "",
        "theorem total_unresolved_faults :",
        "    " + " + ".join(f"Shards.{s}.expectedUnresolved.length" for s in shard_names) + f" = {tot_unres} := by",
        "  simp [" + ", ".join(f"Shards.{s}.counts_ok" for s in shard_names) + "]",
        "",
        "theorem total_r0_not_yet_in_force :",
        "    " + " + ".join(f"Shards.{s}.expectedR0.length" for s in shard_names) + f" = {tot_r0} := by",
        "  simp [" + ", ".join(f"Shards.{s}.counts_ok" for s in shard_names) + "]",
        "",
        "theorem total_r1_missing :",
        "    " + " + ".join(f"Shards.{s}.expectedR1.length" for s in shard_names) + f" = {tot_r1} := by",
        "  simp [" + ", ".join(f"Shards.{s}.counts_ok" for s in shard_names) + "]",
        "",
        "theorem total_r1_typography :",
        "    " + " + ".join(f"Shards.{s}.expectedR1Typo.length" for s in shard_names) + f" = {tot_r1t} := by",
        "  simp [" + ", ".join(f"Shards.{s}.counts_ok" for s in shard_names) + "]",
        "",
        "theorem total_r2_repealed :",
        "    " + " + ".join(f"Shards.{s}.expectedR2.length" for s in shard_names) + f" = {tot_r2} := by",
        "  simp [" + ", ".join(f"Shards.{s}.counts_ok" for s in shard_names) + "]",
        "",
        "theorem total_r3_wrong_level :",
        "    " + " + ".join(f"Shards.{s}.expectedR3Level.length" for s in shard_names) + f" = {tot_r3l} := by",
        "  simp [" + ", ".join(f"Shards.{s}.counts_ok" for s in shard_names) + "]",
        "",
        "theorem total_r3_wrong_code :",
        "    " + " + ".join(f"Shards.{s}.expectedR3Code.length" for s in shard_names) + f" = {tot_r3c} := by",
        "  simp [" + ", ".join(f"Shards.{s}.counts_ok" for s in shard_names) + "]",
        "",
        "theorem total_r3_ambiguous_code :",
        "    " + " + ".join(f"Shards.{s}.expectedR3Ambig.length" for s in shard_names) + f" = {tot_r3a} := by",
        "  simp [" + ", ".join(f"Shards.{s}.counts_ok" for s in shard_names) + "]",
        "",
        "end CodeDuTravail",
        "",
    ]
    write_if_changed(ROOT / "CodeDuTravail.lean", "\n".join(root_lines))

    # Save shard manifest for audit.sh / counts.json
    manifest = {
        "code_to_idx": code_to_idx,
        "live_index_keys": len(live_keys),
        "live_index_cdt_keys": cdt_code0_count,
        "future_index_keys": len(future_keys),
        "inactive_index_keys": len(inact_keys),
        "other_live_index_keys": len(other_live_keys),
        "compact_live_index_keys": len(compact_live_keys),
        "shard_names": shard_names,
        "shard_counts": {s: len(final_shards[s]) for s in shard_names},
    }
    (DATA_DIR / "lean_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(
        f"DONE generating Lean 4 project ({len(shard_names)} shards + 65 index modules + 32 Structure chunks + Structure + Provenance + Decrees).",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

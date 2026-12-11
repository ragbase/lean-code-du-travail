#!/usr/bin/env python3
"""
Export final auditable results from data/analysis.json.gz, data/code_du_travail.json.gz,
data/lean_manifest.json, and review/TRIAGE_RESULTS.csv into:
  - results/faults.csv
  - results/faults.json
  - results/counts.json
"""

from __future__ import annotations

import csv
import gzip
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from analyze import (  # noqa: E402
    CDT_CODE_ID,
    CONCORDANCE_TABLE_IDS,
    SNAPSHOT_DATE,
    norm_num,
    select_live_cdt_articles,
    split_prefix_stem,
)

DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
TRIAGE_PATH = ROOT / "review" / "TRIAGE_RESULTS.csv"

CSV_FIELDS = [
    "family",
    "kind",
    "class",
    "subkind",
    "source_article_num",
    "source_legiarti",
    "legifrance_url",
    "source_section_path",
    "target_code_id",
    "target_code",
    "target_num",
    "target_etat",
    "target_end_date",
    "replacement",
    "redirected_by_law",
    "frozen_holdover",
    "historical_on_purpose",
    "legal_basis",
    "first_seen",
    "triage_label",
    "is_range_end",
    "range_text",
    "quote",
    "ref_source",
    "how_known",
    "note",
]


def legifrance_url(legiarti: str) -> str:
    return f"https://www.legifrance.gouv.fr/codes/article_lc/{legiarti}"


def load_triage_map() -> dict[tuple[str, str, str, str], str]:
    """Load exact-key triage labels from review/TRIAGE_RESULTS.csv."""
    tmap: dict[tuple[str, str, str, str], str] = {}
    if not TRIAGE_PATH.exists():
        return tmap
    with TRIAGE_PATH.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = (
                row["source_article_num"],
                row["source_legiarti"],
                row["target_code"],
                row["target_num"],
            )
            tmap[key] = row["final_label"]
    return tmap


def count_lean_files_and_theorems() -> tuple[int, int]:
    lean_files = [ROOT / "CodeDuTravail.lean"] + sorted((ROOT / "CodeDuTravail").rglob("*.lean"))
    lean_files = [p for p in lean_files if p.exists()]
    pub_thms = 0
    for p in lean_files:
        txt = re.sub(r"/-.*?-/", "", p.read_text(encoding="utf-8"), flags=re.S)
        for line in txt.splitlines():
            s = re.sub(r"--.*", "", line).strip()
            if re.match(r"^theorem\s+[A-Za-z0-9_']+", s):
                pub_thms += 1
    return len(lean_files), pub_thms


def main() -> int:
    with gzip.open(DATA_DIR / "analysis.json.gz", "rt", encoding="utf-8") as f:
        an = json.load(f)
    with gzip.open(DATA_DIR / "code_du_travail.json.gz", "rt", encoding="utf-8") as f:
        cdt_data = json.load(f)
    manifest = json.loads((DATA_DIR / "lean_manifest.json").read_text(encoding="utf-8"))
    triage_map = load_triage_map()

    cdt_articles = cdt_data["articles"]
    live_cdt = select_live_cdt_articles(cdt_articles, SNAPSHOT_DATE)

    # Live articles by part (Partie / prefix)
    live_by_section_root = Counter(
        a["section_path"][0] if a["section_path"] else "Autre" for a in live_cdt
    )
    live_by_prefix = Counter(split_prefix_stem(norm_num(a["num"]))[0] or "Annexe" for a in live_cdt)
    live_by_partie = Counter(
        f"{a['section_path'][0]} — {a['section_path'][1]}"
        if len(a["section_path"]) >= 2
        else (a["section_path"][0] if a["section_path"] else "Autre")
        for a in live_cdt
    )

    all_refs: list[dict[str, Any]] = an["all_refs"]
    rows: list[dict[str, Any]] = []

    # 1. Reference faults (R0, R1, R1_typography, R2, R3_wrong_level, R3_wrong_code, R3_ambiguous_code)
    for r in all_refs:
        if r["status"] == "resolved":
            continue
        tkey = (
            r["source_article_num"],
            r["source_legiarti"],
            r["target_code_title"],
            r["target_num"],
        )
        rows.append(
            {
                "family": "reference",
                "kind": r["status"],
                "class": r["class"],
                "subkind": r["code_resolution"],
                "source_article_num": r["source_article_num"],
                "source_legiarti": r["source_legiarti"],
                "legifrance_url": legifrance_url(r["source_legiarti"]),
                "source_section_path": " > ".join(r.get("source_section_path") or []),
                "target_code_id": r["target_code_id"],
                "target_code": r["target_code_title"],
                "target_num": r["target_num"],
                "target_etat": r["target_etat"],
                "target_end_date": r["target_end_date"],
                "replacement": r.get("replacement", ""),
                "redirected_by_law": r.get("redirected_by_law", ""),
                "frozen_holdover": r.get("frozen_holdover", ""),
                "historical_on_purpose": bool(r.get("historical_on_purpose", False)),
                "legal_basis": r.get("legal_basis", ""),
                "first_seen": r.get("first_seen", ""),
                "triage_label": triage_map.get(tkey, ""),
                "is_range_end": bool(r["is_range_end"]),
                "range_text": r["range_text"],
                "quote": r["quote"],
                "ref_source": r["ref_source"],
                "how_known": "lookup checked by the Lean kernel",
                "note": r["note"],
            }
        )

    # 2. N1 duplicate live numbering faults (N1 = 0)
    for f in an["n1_faults"]:
        tkey = (
            f["source_article_num"],
            f["source_legiarti"],
            "Code du travail",
            f["source_article_num"],
        )
        rows.append(
            {
                "family": "numbering",
                "kind": "N1_duplicate_live",
                "class": f.get("class", "numbering_duplicate"),
                "subkind": "start_eq_end_data_error" if f["start_eq_end_data_error"] else "same_section_duplicate",
                "source_article_num": f["source_article_num"],
                "source_legiarti": f["source_legiarti"],
                "legifrance_url": legifrance_url(f["source_legiarti"]),
                "source_section_path": f["section_path_1"],
                "target_code_id": CDT_CODE_ID,
                "target_code": "Code du travail",
                "target_num": f["source_article_num"],
                "target_etat": f"{f['etat_1']} / {f['etat_2']}",
                "target_end_date": f"{f['date_fin_1']} / {f['date_fin_2']}",
                "replacement": "",
                "redirected_by_law": "",
                "frozen_holdover": "",
                "historical_on_purpose": False,
                "legal_basis": "",
                "first_seen": "",
                "triage_label": triage_map.get(tkey, ""),
                "is_range_end": False,
                "range_text": "",
                "quote": f["quote"],
                "ref_source": "structure",
                "how_known": "lookup checked by the Lean kernel",
                "note": (
                    f"Second live version: {f['other_legiarti']} ({legifrance_url(f['other_legiarti'])}) "
                    f"in '{f['section_path_2']}'. start_eq_end_data_error={f['start_eq_end_data_error']}."
                ),
            }
        )

    # 3. O1 outdated names in live text — mechanical candidates
    for o in an["o1_candidates"]:
        tkey = (
            o["source_article_num"],
            o["source_legiarti"],
            "Code du travail",
            o["matched_text"],
        )
        rows.append(
            {
                "family": "outdated",
                "kind": "O1_outdated_name",
                "class": o.get("class", "outdated_candidate"),
                "subkind": o["kind"],
                "source_article_num": o["source_article_num"],
                "source_legiarti": o["source_legiarti"],
                "legifrance_url": legifrance_url(o["source_legiarti"]),
                "source_section_path": o["section_path"],
                "target_code_id": CDT_CODE_ID,
                "target_code": "Code du travail",
                "target_num": o["matched_text"],
                "target_etat": "OUTDATED_TERM",
                "target_end_date": "",
                "replacement": o["replacement"],
                "redirected_by_law": "",
                "frozen_holdover": "",
                "historical_on_purpose": False,
                "legal_basis": ("Substituted by law: " + o["substituted_by_law"]) if o.get("substituted_by_law") else "",
                "first_seen": "",
                "triage_label": triage_map.get(tkey, ""),
                "is_range_end": False,
                "range_text": "",
                "quote": o["quote"],
                "ref_source": "text",
                "how_known": "mechanical candidate",
                "note": o.get("note")
                or f"Replaced by {o['replacement']} ({o['legal_source']}). Check context for transitional provisions.",
            }
        )

    # 4. D1 decree coherence — mechanical candidates (chapter & cross-chapter R/D lookup checked in Lean)
    for d in an["d1_candidates"]:
        tnum_d1 = f"R/D {d['chapter_prefix']}-*"
        tkey = (
            d["source_article_num"],
            d["source_legiarti"],
            "Code du travail",
            tnum_d1,
        )
        rows.append(
            {
                "family": "decree_coherence",
                "kind": "D1_missing_decree_chapter",
                "class": d.get("class", "decree_candidate"),
                "subkind": d["decree_kind"],
                "source_article_num": d["source_article_num"],
                "source_legiarti": d["source_legiarti"],
                "legifrance_url": legifrance_url(d["source_legiarti"]),
                "source_section_path": d["section_path"],
                "target_code_id": CDT_CODE_ID,
                "target_code": "Code du travail",
                "target_num": tnum_d1,
                "target_etat": "NO_LIVE_RD_IN_CHAPTER",
                "target_end_date": "",
                "replacement": "",
                "redirected_by_law": "",
                "frozen_holdover": "",
                "historical_on_purpose": False,
                "legal_basis": "",
                "first_seen": "",
                "triage_label": triage_map.get(tkey, ""),
                "is_range_end": False,
                "range_text": "",
                "quote": d["quote"],
                "ref_source": "text",
                "how_known": "mechanical candidate",
                "note": (
                    f"{d['note']} Chapter-prefix and cross-chapter R/D citation absence checked by the Lean kernel "
                    "in CodeDuTravail/Decrees.lean; decree-calling prose detection is mechanical."
                ),
            }
        )

    # Deterministic sort order
    kind_order = {
        "R0_not_yet_in_force": 0,
        "R1_missing": 1,
        "R1_typography": 2,
        "R2_repealed": 3,
        "R3_wrong_level": 4,
        "R3_wrong_code": 5,
        "R3_ambiguous_code": 6,
        "N1_duplicate_live": 7,
        "O1_outdated_name": 8,
        "D1_missing_decree_chapter": 9,
    }
    rows.sort(
        key=lambda r: (
            kind_order.get(r["kind"], 99),
            r["source_article_num"],
            r["target_code"],
            r["target_num"],
            r["subkind"],
        )
    )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Write results/faults.csv
    csv_path = RESULTS_DIR / "faults.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for row in rows:
            out_row = dict(row)
            out_row["is_range_end"] = "true" if row["is_range_end"] else "false"
            out_row["historical_on_purpose"] = "true" if row["historical_on_purpose"] else "false"
            writer.writerow(out_row)

    # Write results/faults.json
    json_path = RESULTS_DIR / "faults.json"
    json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    # Build results/counts.json
    ref_faults = [r for r in all_refs if r["status"] != "resolved"]
    r2_all = [r for r in all_refs if r["status"] == "R2_repealed"]
    r2_text_both = [r for r in r2_all if r["ref_source"] != "LIENS"]
    r2_liens_only = [r for r in r2_all if r["ref_source"] == "LIENS"]
    r2_range_ends = [r for r in r2_text_both if r["is_range_end"]]
    r2_by_class = Counter(r["class"] for r in r2_all)
    r2_historical = [r for r in r2_all if r["class"] == "historical_on_purpose"]
    r2_redirected = [r for r in r2_all if r["class"] == "redirected_by_law"]
    r2_frozen = [r for r in r2_all if r["class"] == "frozen_holdover"]

    refs_by_target_code = Counter(r["target_code_title"] for r in all_refs)
    faults_by_target_code = Counter(r["target_code_title"] for r in ref_faults)
    refs_by_resolution = Counter(r["code_resolution"] for r in all_refs)
    o1_by_subkind = Counter(o["kind"] for o in an["o1_candidates"])
    by_class_all = Counter(r["class"] for r in rows)
    by_kind_all = Counter(r["kind"] for r in rows)
    lean_modules, lean_pub_thms = count_lean_files_and_theorems()

    counts = {
        "snapshot_date": SNAPSHOT_DATE,
        "last_increment": an["last_increment"],
        "live_rule": (
            f"date_debut <= '{SNAPSHOT_DATE}' < date_fin (or date_fin == '') and etat not in "
            "{'ANNULE', 'MODIFIE_MORT_NE'}; stale MODIFIE duplicates superseded by a VIGUEUR/ABROGE_DIFF "
            "version in the same (section_path, num) are deduplicated (e.g. R5221-22). "
            "Includes live MODIFIE R4451-39 (2018-07-01..2027-07-01)."
        ),
        "excluded_concordance_tables": sorted(CONCORDANCE_TABLE_IDS),
        "code_du_travail": {
            "code_id": CDT_CODE_ID,
            "total_versions": len(cdt_articles),
            "unique_article_numbers_all_versions": len({norm_num(a["num"]) for a in cdt_articles if norm_num(a["num"])}),
            "versions_by_etat": dict(sorted(Counter(a["etat"] for a in cdt_articles).items())),
            "live_versions": len(live_cdt),
            "live_unique_numbers": len({norm_num(a["num"]) for a in live_cdt}),
            "live_by_section_root": dict(sorted(live_by_section_root.items())),
            "live_by_prefix": dict(sorted(live_by_prefix.items())),
            "live_by_partie": dict(sorted(live_by_partie.items())),
        },
        "other_codes_index": {
            "total_other_codes": an["counts"]["other_codes_count"],
            "total_other_article_versions": an["counts"]["other_codes_versions"],
            "cited_external_codes": len(manifest["code_to_idx"]) - 1,
        },
        "references": {
            "total_code_refs": len(all_refs),
            "resolved": sum(1 for r in all_refs if r["status"] == "resolved"),
            "unresolved_faults": len(ref_faults),
            "by_ref_source": dict(sorted(Counter(r["ref_source"] for r in all_refs).items())),
            "by_code_resolution": dict(sorted(refs_by_resolution.items())),
            "ranges_recorded": sum(1 for r in all_refs if r["is_range_start"]),
            "by_target_code": dict(refs_by_target_code.most_common()),
            "non_code_article_refs_recorded": an["counts"]["non_code_article_refs"],
            "prose_mentions_laws": an["counts"]["prose_law_mentions"],
            "prose_mentions_decrees": an["counts"]["prose_decree_mentions"],
            "prose_mentions_ordinances": an["counts"]["prose_ordinance_mentions"],
            "liens_non_code_citations": an["counts"]["liens_non_code"],
        },
        "faults": {
            "total_rows_in_faults_file": len(rows),
            "by_family": dict(sorted(Counter(r["family"] for r in rows).items())),
            "by_kind": dict(sorted(by_kind_all.items())),
            "by_class": dict(sorted(by_class_all.items())),
            "by_how_known": dict(sorted(Counter(r["how_known"] for r in rows).items())),
            "R0_not_yet_in_force": sum(1 for r in ref_faults if r["status"] == "R0_not_yet_in_force"),
            "R1_missing": sum(1 for r in ref_faults if r["status"] == "R1_missing"),
            "R1_typography": sum(1 for r in ref_faults if r["status"] == "R1_typography"),
            "R2_repealed": len(r2_all),
            "R2_repealed_breakdown": {
                "in_text_or_both": len(r2_text_both),
                "liens_only_metadata_rot": len(r2_liens_only),
                "in_text_range_endpoints": len(r2_range_ends),
                "historical_on_purpose": len(r2_historical),
                "redirected_by_law": len(r2_redirected),
                "frozen_holdover": len(r2_frozen),
                "with_replacement": sum(1 for r in r2_all if r.get("replacement")),
                "by_class": dict(sorted(r2_by_class.items())),
            },
            "reference_by_class": dict(sorted(Counter(r["class"] for r in ref_faults).items())),
            "R3_wrong_level": sum(1 for r in ref_faults if r["status"] == "R3_wrong_level"),
            "R3_wrong_code": sum(1 for r in ref_faults if r["status"] == "R3_wrong_code"),
            "R3_ambiguous_code": sum(1 for r in ref_faults if r["status"] == "R3_ambiguous_code"),
            "N1_duplicate_live": len(an["n1_faults"]),
            "O1_outdated_name": len(an["o1_candidates"]),
            "O1_by_term": dict(sorted(o1_by_subkind.items())),
            "O1_substituted_by_law": sum(1 for o in an["o1_candidates"] if o.get("substituted_by_law")),
            "D1_decree_calling_l_articles": an["counts"]["d1_decree_calling_l_count"],
            "D1_missing_decree_chapter": len(an["d1_candidates"]),
            "D1_by_class": an["counts"].get("d1_by_class", {}),
            "reference_faults_by_target_code": dict(faults_by_target_code.most_common()),
        },
        "lean_verification": {
            "lean_version": "v4.36.0",
            "live_index_keys": manifest["live_index_keys"],
            "live_index_cdt_keys": manifest["live_index_cdt_keys"],
            "future_index_keys": manifest["future_index_keys"],
            "inactive_index_keys": manifest["inactive_index_keys"],
            "other_live_index_keys": manifest["other_live_index_keys"],
            "compact_live_index_keys": manifest["compact_live_index_keys"],
            "reference_shards": len(manifest["shard_names"]),
            "total_lean_modules": lean_modules,
            "total_named_theorems": lean_pub_thms,
        },
    }

    (RESULTS_DIR / "counts.json").write_text(
        json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Wrote {csv_path} ({len(rows)} rows), {json_path}, and {RESULTS_DIR / 'counts.json'}")
    print(json.dumps(counts["faults"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Deterministic seeded precision sampler for results/PRECISION.md.

Draws:
  - 40 random fault rows from the FINAL results/faults.csv
  - 40 random resolved references from data/analysis.json.gz

Every printed source_legiarti ID is pulled verbatim from the final data and verified
against data/code_du_travail.json.gz before output.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
DEFAULT_SEED = 20261210


def main() -> int:
    ap = argparse.ArgumentParser(description="Draw seeded precision sample of 40 faults and 40 resolved refs.")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--n-faults", type=int, default=40)
    ap.add_argument("--n-resolved", type=int, default=40)
    ap.add_argument("--show-text", action="store_true", help="Print full official article text for each sampled row.")
    ap.add_argument("--json-out", type=Path, default=None, help="Optional path to dump the sample as JSON.")
    args = ap.parse_args()

    with gzip.open(DATA_DIR / "code_du_travail.json.gz", "rt", encoding="utf-8") as f:
        cdt = json.load(f)
    art_by_id = {a["id"]: a for a in cdt["articles"]}

    with (RESULTS_DIR / "faults.csv").open("r", encoding="utf-8", newline="") as f:
        fault_rows = list(csv.DictReader(f))

    with gzip.open(DATA_DIR / "analysis.json.gz", "rt", encoding="utf-8") as f:
        an = json.load(f)
    resolved_rows = [r for r in an["all_refs"] if r["status"] == "resolved"]

    # Verify 100% of IDs exist in code_du_travail.json.gz
    for r in fault_rows:
        assert r["source_legiarti"] in art_by_id, f"Missing fault ID in corpus: {r['source_legiarti']}"
    for r in resolved_rows:
        assert r["source_legiarti"] in art_by_id, f"Missing resolved ID in corpus: {r['source_legiarti']}"

    rng = random.Random(args.seed)
    fault_sample = rng.sample(fault_rows, args.n_faults)
    resolved_sample = rng.sample(resolved_rows, args.n_resolved)

    print(f"Seed: {args.seed} | Fault pool: {len(fault_rows)} | Resolved pool: {len(resolved_rows)}")
    print("\n=== 40 SAMPLED FAULTS (F01..F40) ===")
    for i, r in enumerate(fault_sample, 1):
        art = art_by_id[r["source_legiarti"]]
        print(
            f"F{i:02d} | {r['kind']} [{r['class']}] | {r['source_article_num']} ({r['source_legiarti']}) -> "
            f"{r['target_code']} {r['target_num']} | src={r['ref_source']} | etat={r['target_etat']} "
            f"| end={r['target_end_date']} | repl={r['replacement']} | triage={r['triage_label']}"
        )
        print(f"    quote: {r['quote']}")
        if args.show_text:
            txt = " ".join(art["text"].split())
            print(f"    TEXT({len(txt)}c): {txt[:700]}")

    print("\n=== 40 SAMPLED RESOLVED REFERENCES (R01..R40) ===")
    for i, r in enumerate(resolved_sample, 1):
        art = art_by_id[r["source_legiarti"]]
        print(
            f"R{i:02d} | {r['source_article_num']} ({r['source_legiarti']}) -> "
            f"{r['target_code_title']} {r['target_num']} | src={r['ref_source']} | res={r['code_resolution']}"
        )
        print(f"    quote: {r['quote']}")
        if args.show_text:
            txt = " ".join(art["text"].split())
            print(f"    TEXT({len(txt)}c): {txt[:700]}")

    if args.json_out:
        payload = {
            "seed": args.seed,
            "fault_pool_size": len(fault_rows),
            "resolved_pool_size": len(resolved_rows),
            "faults": [
                {
                    "tag": f"F{i:02d}",
                    **r,
                    "full_text": art_by_id[r["source_legiarti"]]["text"],
                }
                for i, r in enumerate(fault_sample, 1)
            ],
            "resolved": [
                {
                    "tag": f"R{i:02d}",
                    **r,
                    "full_text": art_by_id[r["source_legiarti"]]["text"],
                }
                for i, r in enumerate(resolved_sample, 1)
            ],
        }
        args.json_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

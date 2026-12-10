#!/usr/bin/env python3
"""
Render README.md from results/counts.json and results/faults.csv, so every count in README.md
comes from the generated data files. The axiom figures come from the last run of tools/audit.sh.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTS_PATH = ROOT / "results" / "counts.json"
FAULTS_PATH = ROOT / "results" / "faults.csv"
README_PATH = ROOT / "README.md"

# Whole-environment axiom audit, printed by step [3/6] of tools/audit.sh.
AUDIT_THEOREMS = 6269
AUDIT_DEFS = 2284
AUDIT_ZERO_AXIOM = 5550
AUDIT_STD_ONLY = 719

# Frozen holdovers whose target was repealed after the wording was frozen (results/KNOWN_LIMITS.md section 3).
FROZEN_REAL_DEAD = [("L323-21", "L323-2"), ("R742-21", "R742-3")]

# Decrees that the law calls for and that do not exist (review/D1_REVIEW.md).
MISSING_DECREES = ["L1224-4", "L2233-1", "L6356-7", "L6423-2"]


def main() -> int:
    c = json.loads(COUNTS_PATH.read_text(encoding="utf-8"))
    with FAULTS_PATH.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    cdt = c["code_du_travail"]
    other = c["other_codes_index"]
    refs = c["references"]
    flt = c["faults"]
    lv = c["lean_verification"]
    bc = flt["by_class"]
    r2b = flt["R2_repealed_breakdown"]
    o1t = flt["O1_by_term"]
    d1c = flt["D1_by_class"]
    nc = refs["non_code_article_refs_recorded"]

    frozen_pairs = {(r["source_article_num"], r["target_num"]) for r in rows if r["class"] == "frozen_holdover"}
    for pair in FROZEN_REAL_DEAD:
        assert pair in frozen_pairs, f"frozen holdover row not found: {pair}"
    n_frozen_dead = len(FROZEN_REAL_DEAD)
    n_real = bc["confirmed_fault"] + bc["wrong_level"] + bc["wrong_code"] + bc["typography_fault"] + n_frozen_dead
    n_o1 = flt["O1_outdated_name"]
    n_o1_sub = bc.get("outdated_substituted_by_law", 0)
    n_source_not_in_force = bc.get("source_not_in_force", 0)
    n_liens_rot = bc.get("liens_metadata_rot", 0)

    def fmt(n: int) -> str:
        return f"{n:,}"

    def fmt_fr(n: int) -> str:
        return f"{n:,}".replace(",", " ")

    CLASS_MEANING = [
        ("confirmed_fault", "A provision in force cites an article that is not in force (`R1_missing`, `R2_repealed`, or `R3_ambiguous_code` when the official link of the article names the dead Code du travail article), with no written redirect clause that covers it, or with a clause whose new article is itself repealed today (*dead after the redirect*). Real drafting faults."),
        ("wrong_level", "`R3_wrong_level`: the cited number does not exist at the cited level, but a live twin exists at another level (`L`/`R`/`D`/bare)."),
        ("wrong_code", "`R3_wrong_code` (or `R3_ambiguous_code` when the official link of the article names the other code): a bare citation (no code named) absent from the Code du travail but live in another code. The code name is missing in the text."),
        ("ambiguous_code", "`R3_ambiguous_code`: a bare 3-digit citation dead in the Code du travail and live in another code, and no official link of the article says which code it means."),
        ("typography_fault", "`R1_typography`: missing or extra hyphen or space; the intended live article is in `replacement`."),
        ("redirected_by_law", "Target repealed by a text whose written clause replaces such references by the corresponding new provisions, for a citing provision of the nature the clause names, and the reference was already in the source when the clause took effect. Clauses and quotes: `tools/legal_tables.py`."),
        ("frozen_holdover", "Old-code article kept in force with frozen wording (*Ord. 2007-329 art. 13*, *Décret 2008-244 art. 10*) that cites a dead article not covered by a redirect clause."),
        ("source_not_in_force", "The official data shows the citing old-code article in force, but no keep clause keeps it, or keeps only a part that does not hold this reference, or the kept part was repealed later: a DILA state error, not a drafting fault. Basis in `legal_basis`."),
        ("historical_on_purpose", "Explicit *\"dans sa rédaction antérieure / issue de...\"* historical references."),
        ("not_yet_in_force", "Target exists only as a future `VIGUEUR_DIFF` version (`R0_not_yet_in_force`). One row is partly a DILA error: see `legal_basis`."),
        ("liens_metadata_rot", "Stale DILA XML `LIENS` citations absent from the live prose (link metadata only)."),
        ("outdated_candidate", "Live text naming an abolished or renamed body or scheme (`O1`), with no general substitution clause that covers it."),
        ("outdated_substituted_by_law", "Live text naming an abolished or renamed body (`O1`) where a written clause replaces the name: a general clause for that kind of provision, or an amendment that names the alinéa and that the consolidated text missed. The consolidated wording is stale, the law is not."),
        ("decree_candidate", "Strong `D1` candidates with no live `R`/`D` in chapter and no cross-chapter `R`/`D` citation."),
        ("weak_decree_candidate", "`D1` candidates with wider scope (`présent titre`/`livre`/`partie`), sibling-chapter R/D citations, or fallback wording."),
    ]
    known = {k for k, _ in CLASS_MEANING}
    class_rows = "\n".join(f"| `{k}` | **{bc.get(k, 0)}** | {m} |" for k, m in CLASS_MEANING if bc.get(k, 0)) + "".join(
        f"\n| `{k}` | **{v}** | (unlisted class) |" for k, v in sorted(bc.items()) if k not in known)
    r2c = r2b.get("by_class", {})
    r2_split_en = ", ".join(f"`{k}` **{n}**" for k, n in sorted(r2c.items(), key=lambda kv: -kv[1]))
    nc_total = sum(nc.values())
    decrees = ", ".join(f"`{d}`" for d in MISSING_DECREES)

    readme = f"""# lean-code-du-travail

**{n_real} broken references in the French Code du travail. Lean 4 proves every lookup, and every row links to its official source.**

We extracted and checked **{fmt(refs['total_code_refs'])}** references to codified articles in the Code du travail in force on 10 December 2026, inside the Code du travail and to **{other['cited_external_codes']}** other codes. The Lean 4 kernel proves which lookups fail. Quoted official texts decide which failures are real faults of the law. **{n_real}** are real:

| Fault | Count | Example |
|---|---:|---|
| Cites an article that was repealed or never existed (`confirmed_fault`) | **{bc['confirmed_fault']}** | `D5134-2` cites `L5134-3`, repealed in 2015 |
| Cites the wrong level: `D` for `R`, `R` for `L`, and so on (`wrong_level`) | **{bc['wrong_level']}** | `R5134-21` cites `D5134-14`; the article is `R5134-14` |
| Cites an article of another code and does not name the code (`wrong_code`) | **{bc['wrong_code']}** | `D8222-5` cites `L. 243-15` of the Code de la sécurité sociale |
| Typography: a hyphen or a space is missing or extra (`typography_fault`) | **{bc['typography_fault']}** | `R6323-33` cites `L. 63511` for `L. 6351-1` |
| Dead references in old articles kept in force with frozen wording | **{n_frozen_dead}** | `L323-21` cites `L323-2`, repealed in 2020 |
| **Total** | **{n_real}** | |

We also found:
- **{n_o1}** names of abolished bodies or schemes in the consolidated text (DIRECCTE, CHSCT, Pôle emploi and others). For **{n_o1_sub}** of them, a written clause already renamed the body, but the consolidated text on Légifrance still shows the old name.
- **{len(MISSING_DECREES)}** decrees that the law calls for and that do not exist: {decrees} ([`review/D1_REVIEW.md`](review/D1_REVIEW.md)).
- Errors in the official data itself: old articles shown in force although no text keeps them, or keeps only another part (**{n_source_not_in_force}** rows), stale citation links (**{n_liens_rot}** rows), and more ([`results/KNOWN_LIMITS.md`](results/KNOWN_LIMITS.md), section 9).

Every row is in [`results/faults.csv`](results/faults.csv) and [`results/faults.json`](results/faults.json): the citing article, the cited article, a quote, a Légifrance link, the class and its legal basis.

---

## Résumé en français

Nous avons extrait et vérifié **{fmt_fr(refs['total_code_refs'])}** renvois du **Code du travail** en vigueur au 10 décembre 2026 vers des articles codifiés, dans le Code du travail et vers {other['cited_external_codes']} autres codes. Le noyau de **Lean 4** prouve quels renvois échouent. Des textes officiels cités décident lesquels sont de vraies erreurs du droit.

Résultat : **{n_real}** renvois réellement cassés. **{bc['confirmed_fault']}** visent un article abrogé ou inexistant, **{bc['wrong_level']}** se trompent de niveau (`L`, `R`, `D`), **{bc['wrong_code']}** visent un autre code sans le nommer, **{bc['typography_fault']}** sont des fautes de frappe, et **{n_frozen_dead}** sont dans des articles anciens maintenus avec une rédaction figée. Nous relevons aussi **{n_o1}** noms d'organismes ou de dispositifs disparus dans le texte consolidé (dont **{n_o1_sub}** déjà remplacés par un texte écrit que la version consolidée ne montre pas) et **{len(MISSING_DECREES)}** décrets d'application qui n'existent pas.

Chaque ligne renvoie à sa source officielle : une clause du *Journal officiel*, une liste de maintien de la recodification de 2007-2008, ou les dates de version sur Légifrance.

---

## How we know

1. **Python reads the text.** `tools/analyze.py` extracts every reference from the official text of each article and from the DILA citation links (`LIENS`).
2. **Lean 4 proves the lookups.** For every reference, the Lean kernel proves whether the cited article is in the index of articles in force on {c['snapshot_date']}, and it proves the exact list of references that fail. There are **{lv['total_lean_modules']}** Lean files and **{fmt(lv['total_public_theorems'])}** named theorems. `tools/audit.sh` scans the whole Lean environment: **{fmt(AUDIT_THEOREMS)}** theorems and **{fmt(AUDIT_DEFS)}** definitions. **{fmt(AUDIT_ZERO_AXIOM)}** theorems use no axiom, **{AUDIT_STD_ONLY}** use only the standard axioms of Lean (`propext`, `Classical.choice`, `Quot.sound`), and none uses any other axiom. No Lean file uses `sorry`, `admit`, `native_decide` or `unsafe`.
3. **Quoted official texts decide the class.** A failing lookup is not always a fault. A later text can redirect old references to the new articles, or keep an old article in force with frozen wording. Each class rests on a quoted official text: a clause of the *Journal officiel*, a keep list of the 2007-2008 recodification, or the version dates on Légifrance. Anyone can check each one. The 11 redirect clauses and their quotes are in [`tools/legal_tables.py`](tools/legal_tables.py). The legal basis of each row is in its `legal_basis` column. Details: [`review/LEGAL_REVIEW.md`](review/LEGAL_REVIEW.md).
4. **Precision and recall are measured.** A seeded sample of 40 faults and 40 resolved references was read blind twice. On "fault or not", the readings agree with us for 39 of 40 rows in each sample ([`results/PRECISION.md`](results/PRECISION.md)). In 30 articles read in full, the pipeline finds all 62 code references and no other.

Method inspired by [`lexifina/lean-us-law`](https://github.com/lexifina/lean-us-law) and [`richardsondx/lean-canadian-law`](https://github.com/richardsondx/lean-canadian-law). Counts come from [`results/counts.json`](results/counts.json) and [`results/faults.csv`](results/faults.csv). The axiom figures come from `tools/audit.sh`.

---

## What Lean Checks, and What It Does Not

- **Checked by the Lean 4 kernel**:
  1. **Index well-formedness (`CodeDuTravail/Index/`)**: Every 256-bucket `NatTree` across `liveIdx` ({fmt(lv['live_index_keys'])} keys), `futureIdx` ({fmt(lv['future_index_keys'])} keys), `inactiveIdx` ({fmt(lv['inactive_index_keys'])} keys), `otherLiveIdx` ({fmt(lv['other_live_index_keys'])} keys), and `compactLiveIdx` ({fmt(lv['compact_live_index_keys'])} keys) is a strict BST with every key in its exact `bucket256` partition (`Bucket256.Valid`).
  2. **Key encoding and injectivity (`CodeDuTravail/Kernel.lean` and `Shards/*.lean`)**: `encStr`, `splitNum`, and `compactStr` are pure Lean functions; `makeCodeKey_injective`, `makeStemKey_injective`, and `makeCompactKey_injective` are proved in `Kernel.lean`; every shard proves `keys_match_text : allRefs.all refKeysConsistent = true := by decide`, so every integer key matches its human-readable `targetNum` string.
  3. **Exact-filter completeness and soundness (`CodeDuTravail/Shards/`, {lv['reference_shards']} shards)**: Every shard checks `allRefs.filter (fun r => !resolves liveIdx r) = expectedUnresolved` and all 7 fault-status filters (`R0`, `R1`, `R1_typography`, `R2`, `R3_wrong_level`, `R3_wrong_code`, `R3_ambiguous_code`), and instantiates `not_mem_liveIdx_of_unresolved liveIdx_valid` to conclude that no unresolved reference exists in any of the 256 buckets of `liveIdx`.
  4. **Live list, date-based `inForceAt`, and `N1 = 0` (`CodeDuTravail/Structure.lean`)**: Every one of the **{fmt(cdt['live_versions'])}** live Code du travail records satisfies `inForceAt "{c['snapshot_date']}" a = true`, `a.numKey = encStr a.num`, and `liveIdx.contains (cdtLiveKey a.num) = true`; the **{fmt(cdt['live_unique_numbers'])}** unique live numbers match `liveIdx.countCode0` exactly; and all 11,592 numbered live articles have a unique `numKey` (`N1 = 0`, backed by `no_dups_of_adj_empty`).
  5. **D1 lookup (`CodeDuTravail/Decrees.lean`)**: Checks chapter-prefix absence and cross-chapter `R`/`D` citation absence over all {flt['D1_decree_calling_l_articles']} decree-calling `L` articles.
  6. **Data provenance (`CodeDuTravail/Provenance.lean`)**: Embeds snapshot date `{c['snapshot_date']}`, `cdtCodeId`, all 36 DILA archive names, sizes and SHA-256 hashes, and `codeTable`.
- **Not checked by Lean**:
  - French legal prose extraction (`tools/analyze.py`) and code-name binding: measured by a seeded sample in [`results/PRECISION.md`](results/PRECISION.md) (`python3 tools/precision_sample.py`).
  - Fidelity of the DILA LEGI XML files to the *Journal officiel* (see [`results/KNOWN_LIMITS.md`](results/KNOWN_LIMITS.md) for known DILA XML errors such as stale `LIENS`, partial `VIGUEUR_DIFF` tagging, and old-code articles shown in force).
  - The legal class of a failing lookup: decided by the quoted texts in `tools/legal_tables.py` ([`review/LEGAL_REVIEW.md`](review/LEGAL_REVIEW.md)).

---

## Sources and Live-Law Definition

- **Official source only**: DILA LEGI Open Data (`https://echanges.dila.gouv.fr/OPENDATA/LEGI/`): `Freemium_legi_global_20261108-140000.tar.gz` plus all **35** later daily increments through `{c['last_increment']}`, applied in date order with each increment's `liste_suppression_legi.dat`. File list, sizes and SHA-256 hashes: [`results/SOURCES.md`](results/SOURCES.md) and [`CodeDuTravail/Provenance.lean`](CodeDuTravail/Provenance.lean).
- **Live article rule (`T = {c['snapshot_date']}`)**: {c['live_rule']}

---

## Verified Counts

### Corpus
| Metric | Count |
|---|---:|
| Code du travail total article versions | **{fmt(cdt['total_versions'])}** |
| Code du travail unique article numbers (all versions) | **{fmt(cdt['unique_article_numbers_all_versions'])}** |
| Live article versions at `{c['snapshot_date']}` (`VIGUEUR` + `ABROGE_DIFF` + live `MODIFIE`) | **{fmt(cdt['live_versions'])}** |
| Live unique normalized article numbers (locked to `liveIdx.countCode0`) | **{fmt(cdt['live_unique_numbers'])}** |
| - Legislative (`L`) | **{fmt(cdt['live_by_prefix'].get('L', 0))}** |
| - Regulatory, Conseil d'État decrees (`R` / `R*`) | **{fmt(cdt['live_by_prefix'].get('R', 0))}** |
| - Regulatory, simple decrees (`D`) | **{fmt(cdt['live_by_prefix'].get('D', 0))}** |
| - Annexes | **{fmt(cdt['live_by_prefix'].get('Annexe', 0))}** |
| Other French codes indexed (for cross-code and `R3` resolution) | **{other['total_other_codes']} codes** (**{fmt(other['total_other_article_versions'])}** versions) |
| External codes cited by the Code du travail | **{other['cited_external_codes']} codes** |

### References Checked
| Category | Count |
|---|---:|
| Total code references checked (internal and cross-code, prose and `LIENS` merged) | **{fmt(refs['total_code_refs'])}** |
| - Found in **both** the official text and the DILA `LIENS` | **{fmt(refs['by_ref_source'].get('both', 0))}** |
| - Official **text** only | **{fmt(refs['by_ref_source'].get('text', 0))}** |
| - DILA **`LIENS`** metadata only | **{fmt(refs['by_ref_source'].get('LIENS', 0))}** |
| - Ranges recorded (`L. x à L. y`, both ends checked) | **{fmt(refs['ranges_recorded'])}** |
| **Resolved to a live article** | **{fmt(refs['resolved'])}** |
| **Unresolved references (lookup checked by the Lean kernel)** | **{fmt(refs['unresolved_faults'])}** |
| Non-code prose citations recorded (not resolved) | **{fmt(nc_total)}** (laws: {nc.get('loi', 0)}, EU regulations: {nc.get('reglement', 0)}, ordinances: {nc.get('ordonnance', 0)}, decrees: {nc.get('decret', 0)}, and others) |
| Standalone prose mentions: laws / decrees / ordinances | **{refs['prose_mentions_laws']}** / **{refs['prose_mentions_decrees']}** / **{refs['prose_mentions_ordinances']}** |

### Faults by Kind ([`results/faults.csv`](results/faults.csv) / [`results/faults.json`](results/faults.json))

| Family | Kind | Count | How Known | Notes |
|---|---|---:|---|---|
| `reference` | `R0_not_yet_in_force` | **{flt['R0_not_yet_in_force']}** | **Lookup checked by the Lean kernel** | Target exists only as a future `VIGUEUR_DIFF` version starting after `{c['snapshot_date']}` (`L5132-19`, `L6353-12`, `R6323-18-11-1`). |
| `reference` | `R1_missing` | **{flt['R1_missing']}** | **Lookup checked by the Lean kernel** | Target exists in no version of the target code (chapter typos and non-existent articles, for example `D2326-7`, `L3424-12`, `0-0 ter` CGI, `L2431-3`). |
| `reference` | `R1_typography` | **{flt['R1_typography']}** | **Lookup checked by the Lean kernel** | Missing or extra hyphen or space, matching a live target when `-`, space and `.` are ignored (`L63511 -> L6351-1`, `R63231 -> R6323-1`, `L125158-1 -> L1251-58-1`, `L7124-1-5 -> L7124-15`, `L421 4 -> L421-4`, `L422 10 -> L422-10`). |
| `reference` | `R2_repealed` | **{flt['R2_repealed']}** | **Lookup checked by the Lean kernel** | **{r2b['in_text_or_both']}** in text/`both` + **{r2b['liens_only_metadata_rot']}** `LIENS`-only. By class: {r2_split_en}. |
| `reference` | `R3_wrong_level` | **{flt['R3_wrong_level']}** | **Lookup checked by the Lean kernel** | Wrong `L`/`R`/`D`/bare prefix where a live twin exists at another level (tested before `R2`, for example `D5134-14 -> R5134-14`, `R6412-6 -> D6412-6`, `Code pénal L433-3/5/6 -> 433-3/5/6`). |
| `reference` | `R3_wrong_code` | **{flt['R3_wrong_code']}** | **Lookup checked by the Lean kernel** | Bare citation (no code named) absent from the Code du travail but live in another code (`D6323-9-2`, `D8222-5`, `L2135-6`, `R1423-38`, `R5221-26`). |
| `reference` | `R3_ambiguous_code` | **{flt['R3_ambiguous_code']}** | **Lookup checked by the Lean kernel** | Bare 3-digit citation dead in the Code du travail and live in another code (`R8115-6 -> L124-17`, `D5424-62 -> L762-1`). The official link of each article decides its class. |
| `numbering` | `N1_duplicate_live` | **{flt['N1_duplicate_live']}** | **Lookup checked by the Lean kernel** | Keyed on `(parent_section, num)` without annex labels: **0** duplicate live numbered articles across all {fmt(cdt['live_versions'])} live records. |
| `outdated` | `O1_outdated_name` | **{flt['O1_outdated_name']}** | **Mechanical candidate** | *DIRECCTE* (**{o1t.get('O1_direccte', 0)}**), *CIF* (**{o1t.get('O1_cif', 0)}**), *CHSCT* (**{o1t.get('O1_chsct', 0)}**), *délégués du personnel* (**{o1t.get('O1_dp', 0)}**), *CNCP/CNEFOP/FPSPP* (**{o1t.get('O1_cncp_cnefop_fpspp', 0)}**), *période de professionnalisation* (**{o1t.get('O1_periode_pro', 0)}**), *comité d'entreprise* (**{o1t.get('O1_ce', 0)}**), *Pôle emploi* (**{o1t.get('O1_pole_emploi', 0)}**), *ASSEDIC* (**{o1t.get('O1_assedic', 0)}**), *OPCA* (**{o1t.get('O1_opca', 0)}**). |
| `decree_coherence` | `D1_missing_decree_chapter` | **{flt['D1_missing_decree_chapter']}** | **Mechanical candidate** *(lookup checked in Lean)* | Out of **{flt['D1_decree_calling_l_articles']}** live modern `L` articles that call for a decree: **{d1c.get('decree_candidate', 0)}** strong and **{d1c.get('weak_decree_candidate', 0)}** weak candidates. Checked against the texts: see [`review/D1_REVIEW.md`](review/D1_REVIEW.md). |
| **Total** | | **{flt['total_rows_in_faults_file']}** | **{flt['by_how_known'].get('lookup checked by the Lean kernel', 0)} lookup checked**, **{flt['by_how_known'].get('mechanical candidate', 0)} mechanical** | |

### Faults by Class

| Class | Count | Meaning |
|---|---:|---|
{class_rows}
| **Total** | **{flt['total_rows_in_faults_file']}** | |

The {n_real} real faults are the rows of `confirmed_fault`, `wrong_level`, `wrong_code` and `typography_fault`, plus {n_frozen_dead} rows of `frozen_holdover` whose target was repealed after the wording was frozen ({", ".join(f"`{a} -> {b}`" for a, b in FROZEN_REAL_DEAD)}).

---

## Reproduce and Audit from Scratch

Requirements: Python 3 and [Lean 4](https://lean-lang.org) `{lv['lean_version']}` (`elan` installs it from `lean-toolchain`). Step 1 downloads about 1.5 GB of official archives.

```bash
# 1. Download the official DILA LEGI global dump and all 35 daily increments through 2026-12-09
#    (writes data/ and results/SOURCES.md)
python3 tools/ingest_legi.py

# 2. Extract references and classify R0/R1/R1_typography/R2/R3/N1/O1/D1 (writes data/analysis.json.gz)
python3 tools/analyze.py

# 3. Generate the sharded Lean 4 modules (CodeDuTravail/ and CodeDuTravail.lean)
python3 tools/generate_lean.py

# 4. Export results/faults.csv, results/faults.json, results/counts.json
python3 tools/export_results.py

# 5. Draw the seeded precision sample (40 faults, 40 resolved references)
python3 tools/precision_sample.py --seed 20261210

# 6. Build every Lean file, scan for forbidden constructs, audit the axioms of the whole environment,
#    run 2 forgery tests, check the CSV against the Lean lists one to one, and check that a full
#    regeneration gives zero diff.
#    Memory: one large shard needs about 2.3 GB to compile. A plain parallel `lake build` from scratch
#    runs one job per core and can run out of memory. audit.sh builds the modules one at a time first.
bash tools/audit.sh
```

---

## Repository Map

- [`CodeDuTravail/Kernel.lean`](CodeDuTravail/Kernel.lean): pure Lean 4 kernel (`encStr`, `splitNum`, `compactStr`, `inForceAt`, `NatTree`, `Bucket256`, injectivity, soundness and completeness proofs)
- [`CodeDuTravail/Provenance.lean`](CodeDuTravail/Provenance.lean): snapshot date, code ID, all 36 DILA archive SHA-256 hashes, and `codeTable`
- [`CodeDuTravail/Index/`](CodeDuTravail/Index/): 256-bucket `liveIdx`, `futureIdx`, `inactiveIdx`, `otherLiveIdx`, `compactLiveIdx`
- [`CodeDuTravail/Structure.lean`](CodeDuTravail/Structure.lean) and [`CodeDuTravail/Structure/`](CodeDuTravail/Structure/): all {fmt(cdt['live_versions'])} live records, date-based `inForceAt`, `liveIdx` coverage, and `N1 = 0`
- [`CodeDuTravail/Decrees.lean`](CodeDuTravail/Decrees.lean): D1 chapter-prefix and cross-chapter `R`/`D` lookup check
- [`CodeDuTravail/Shards/`](CodeDuTravail/Shards/): {lv['reference_shards']} reference verification shards, one per part or book
- [`tools/`](tools/): `ingest_legi.py`, `analyze.py`, `legal_tables.py`, `generate_lean.py`, `export_results.py`, `precision_sample.py`, `render_readme.py`, `audit.sh`
- [`results/faults.csv`](results/faults.csv) and [`results/faults.json`](results/faults.json): all {flt['total_rows_in_faults_file']} rows with `class`, `replacement`, `redirected_by_law`, `frozen_holdover`, `historical_on_purpose`, `legal_basis`, `first_seen`, Légifrance URLs and quotes. The `class` column is the decision. `triage_label` keeps the label of an independent reading of the candidate rows ([`review/TRIAGE_RESULTS.csv`](review/TRIAGE_RESULTS.csv)), for comparison.
- [`results/counts.json`](results/counts.json): all counts, machine-readable
- [`results/SOURCES.md`](results/SOURCES.md): the official DILA LEGI archives (sizes and SHA-256)
- [`results/PRECISION.md`](results/PRECISION.md): the seeded precision sample (`tools/precision_sample.py`)
- [`results/KNOWN_LIMITS.md`](results/KNOWN_LIMITS.md): DILA data errors, edge cases, and the limits of the method
- [`review/LEGAL_REVIEW.md`](review/LEGAL_REVIEW.md): the legal basis of each class (written clauses with their quotes, keep lists, landing sweep, blind reading)
- [`review/REDIRECT_LANDINGS.csv`](review/REDIRECT_LANDINGS.csv): where each redirected reference lands today
- [`review/D1_REVIEW.md`](review/D1_REVIEW.md): the decree candidates, checked against the texts
- [`review/AxAudit.lean`](review/AxAudit.lean): a second whole-environment axiom scan

---

## License

- **Code** (`tools/`, the Lean kernel and the build files): MIT License, see [`LICENSE`](LICENSE).
- **Data**: the article data, the generated Lean data modules and the files in `results/` are derived from the DILA LEGI database. They stay under the Licence Ouverte 2.0 (Etalab).

Source: DILA, Legifrance LEGI database, Licence Ouverte 2.0.

---

Built by [RAGbase](https://ragbase.ai).
"""
    README_PATH.write_text(readme, encoding="utf-8")
    print(f"Wrote {README_PATH} ({len(readme.splitlines())} lines) from {COUNTS_PATH} and {FAULTS_PATH}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

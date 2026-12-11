#!/usr/bin/env python3
"""
Render README.md from results/counts.json and results/faults.csv. Most counts come from those files.
The axiom figures (copied from tools/audit.sh), the sample figures, the example articles and a few corpus
figures are written in this script: check them before a release.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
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
FROZEN_REAL_DEAD = [("D981-4", "L212-3"), ("L323-21", "L323-2"), ("R742-21", "R742-3")]

# Broken references that are the last number of a range: in this many of them the first article of the range is
# in force (checked on data/analysis.json.gz; this figure is not in faults.csv).
RANGE_START_IN_FORCE = 15

# Wrong-level rows whose citing article carries an official note with the correct reading (NOTA on Legifrance).
OFFICIAL_NOTE_SOURCES = ("D1442-23", "L8114-2")

# Articles that call for a decree for which we found none: possible gaps (review/D1_REVIEW.md).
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

    ref_rows = [r for r in rows if r["family"] == "reference"]
    n_unresolved = refs["unresolved_faults"]
    assert n_unresolved == len(ref_rows), (n_unresolved, len(ref_rows))
    n_unresolved_liens = sum(1 for r in ref_rows if r["ref_source"] == "LIENS")
    broken_classes = ("confirmed_fault", "wrong_level", "wrong_code", "typography_fault")
    real_rows = [r for r in ref_rows if r["class"] in broken_classes
                 or (r["class"] == "frozen_holdover" and (r["source_article_num"], r["target_num"]) in FROZEN_REAL_DEAD)]
    assert len(real_rows) == n_real, (len(real_rows), n_real)
    n_real_decree = sum(1 for r in real_rows if r["source_article_num"].startswith(("R", "D")))
    n_level_other_subject = sum(1 for r in ref_rows if r["kind"] == "R3_wrong_level" and r["class"] == "confirmed_fault")
    n_range_end = sum(1 for r in real_rows if r["is_range_end"].lower() == "true")
    assert n_range_end == 25 and RANGE_START_IN_FORCE <= n_range_end, n_range_end
    n_level_noted = sum(1 for r in ref_rows if r["class"] == "wrong_level" and r["source_article_num"] in OFFICIAL_NOTE_SOURCES)
    assert n_level_noted == 5, n_level_noted

    def split_by_class(kind: str) -> str:
        cnt = Counter(r["class"] for r in ref_rows if r["kind"] == kind)
        return ", ".join(f"`{k}` **{n}**" for k, n in cnt.most_common())

    frozen_labels = {("D981-4", "L212-3"): "D981-4 -> CSS L212-3"}

    def fmt(n: int) -> str:
        return f"{n:,}"

    def fmt_fr(n: int) -> str:
        return f"{n:,}".replace(",", " ")

    CLASS_MEANING = [
        ("confirmed_fault", "A provision in force cites an article that is not in force (`R1_missing`, `R2_repealed`, or `R3_ambiguous_code` when the official link of the article names the dead Code du travail article), with no written redirect clause that covers it, or with a clause whose new article is itself repealed on the snapshot date (*dead after the redirect*). Also a reference where the article with the same number at another level, in another code, or without a hyphen is about another subject or does not give the rule that the sentence names. Counted as broken."),
        ("wrong_level", f"`R3_wrong_level`: the cited number does not exist at the cited level, and the article that the sentence means is at another level (`L`/`R`/`D`/bare). It is in `replacement`. For {n_level_noted} of these rows (in `D1442-23` and `L8114-2`), an official note on Légifrance already gives the correct reading."),
        ("wrong_code", "`R3_wrong_code` (or `R3_ambiguous_code` when the official link of the article names the other code): a bare citation (no code named) absent from the Code du travail but live in another code, where that article is the one that the sentence means. The code name is missing in the text."),
        ("ambiguous_code", "`R3_ambiguous_code`: a bare 3-digit citation dead in the Code du travail and live in another code, and no official link of the article says which code it means."),
        ("typography_fault", "`R1_typography`: missing or extra hyphen or space; the intended live article is in `replacement`."),
        ("redirected_by_law", "Target repealed by a text whose written clause replaces such references by the corresponding new provisions, for a citing provision of the nature the clause names, and the reference was already in the source when the clause took effect. Clauses and quotes: `tools/legal_tables.py`."),
        ("frozen_holdover", f"Old-code article kept in force with frozen wording (*Ord. 2007-329 art. 13*, *Décret 2008-244 art. 10*) that cites a dead article not covered by a redirect clause. {n_frozen_dead} of these rows count as broken: their target was repealed after the wording was frozen. One more row, `D744-1 -> D212-12`, has a target repealed in 2014 and is not counted: its rule moved to the new code in 2008 (`results/KNOWN_LIMITS.md` section 3)."),
        ("source_not_in_force", "The official data shows the citing old-code article in force, but no keep clause keeps it, or keeps only a part that does not hold this reference, or the kept part was repealed later: a DILA state error, not a drafting fault. Basis in `legal_basis`."),
        ("historical_on_purpose", "Explicit *\"dans sa rédaction antérieure / issue de...\"* historical references."),
        ("not_yet_in_force", "Target exists only as a future `VIGUEUR_DIFF` version (`R0_not_yet_in_force`). One row is partly a DILA error: see `legal_basis`."),
        ("liens_metadata_rot", "Found only in the official link data (`LIENS`), not in the article text. Mostly stale links (`results/KNOWN_LIMITS.md` section 1)."),
        ("outdated_candidate", "Live text naming an abolished or renamed body or scheme (`O1`), with no general substitution clause that we found to cover it. One row, `R5312-6`, is open: see its `note`."),
        ("outdated_substituted_by_law", "Live text naming an abolished or renamed body (`O1`) where a written clause replaces the name: a general clause for that kind of provision, or an amendment that names the alinéa and that the consolidated text missed. The consolidated wording is stale, the law is not."),
        ("decree_candidate", "Strong `D1` candidates with no live `R`/`D` in chapter and no cross-chapter `R`/`D` citation. This is the raw output of the rule: see `review/D1_REVIEW.md`."),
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

**For {fmt(n_unresolved)} references in the French Code du travail and its official link data, the official data shows no article in force at the cited number. Lean 4 checks each of these lookups against an index built from that data. We class {n_real} of them as broken references, each with a link to Légifrance.**

> **How this was made:** AI models wrote the code and did the legal readings. **No lawyer has reviewed the results yet.** Check a row at its source before you rely on it. Corrections are welcome (GitHub issues).

We extracted **{fmt(refs['total_code_refs'])}** references to articles of codes from the Code du travail in force on 10 December 2026: to its own articles and to articles of **{other['cited_external_codes']}** other codes. Of the **{fmt(n_unresolved)}** that fail, **{fmt(n_unresolved - n_unresolved_liens)}** are in the article text and **{n_unresolved_liens}** are only in the official link data (`LIENS`). Rules then sort the failures: some are redirected by a written clause, some are kept on purpose, and some are errors of the official data. **{n_real}** are broken references:

| Broken reference | Count | Example |
|---|---:|---|
| Cites an article that is not in force: repealed, renumbered or never in force (`confirmed_fault`) | **{bc['confirmed_fault']}** | `D5134-2` cites `L5134-3`, repealed in 2015 |
| Cites the wrong level: `D` for `R`, `R` for `D`, and so on (`wrong_level`) | **{bc['wrong_level']}** | `R5134-21` cites `D5134-14`; the article is `R5134-14` |
| Cites an article of another code and does not name the code (`wrong_code`) | **{bc['wrong_code']}** | `D8222-5` cites `L. 243-15` of the Code de la sécurité sociale |
| Typography: a hyphen or a space is missing or extra (`typography_fault`) | **{bc['typography_fault']}** | `R6323-33` cites `L. 63511` for `L. 6351-1` |
| Old-code article kept in force that cites an article repealed later | **{n_frozen_dead}** | `L323-21` cites `L323-2`, repealed in 2020 |
| **Total** | **{n_real}** | |

**{n_real_decree}** of the {n_real} are in decrees (`R` and `D` articles). **{n_range_end}** are the last number of a range ("L. x à L. y"). For **{RANGE_START_IN_FORCE}** of those, the first article of the range is in force: these are the weakest cases. We did not assess the practical effect of any row.

We also found:
- **{n_o1}** places where the consolidated text names a body or scheme that no longer exists (DIRECCTE, CHSCT, Pôle emploi and others). For **{n_o1_sub}** of them, a written clause already renamed it, but the consolidated text on Légifrance still shows the old name. The other **{n_o1 - n_o1_sub}** are candidates.
- **{len(MISSING_DECREES)}** articles that call for a decree and for which we found no dedicated decree in force: {decrees}. These are possible gaps, to be confirmed by a lawyer ([`review/D1_REVIEW.md`](review/D1_REVIEW.md)). Only `L6356-7`, in force since June 2026, clearly needs one. The `decree_candidate` rows of `results/faults.csv` are the raw output of a mechanical rule: they include `L5333-2`, which we think needs no decree, and not `L2233-1`, which we found by reading.
- Errors in the official data itself: old articles shown in force although no text keeps them, a text keeps only another part, or the kept part was repealed later (**{n_source_not_in_force}** rows), links found only in the official link data, mostly stale (**{n_liens_rot}** rows), and more ([`results/KNOWN_LIMITS.md`](results/KNOWN_LIMITS.md), section 9).

**What this does not check:** contradictions between rules, whether a cited article still says what the citing text needs, and court decisions.

Every reference result is in [`results/faults.csv`](results/faults.csv) and [`results/faults.json`](results/faults.json): the citing article, the cited article, a quote, a Légifrance link, the class and, where a rule applies, its legal basis. Some rows also propose a new article or name (`replacement`). AI models read every proposal against the texts. Where none is sure, the field is empty.

---

## Résumé en français

Nous avons extrait **{fmt_fr(refs['total_code_refs'])}** renvois à des articles de codes depuis le **Code du travail** en vigueur au 10 décembre 2026, vers ses propres articles et vers {other['cited_external_codes']} autres codes. Pour **{fmt_fr(n_unresolved)}** renvois, les données officielles ne montrent aucun article en vigueur au numéro cité (dont **{n_unresolved_liens}** renvois présents seulement dans les liens officiels) ; le noyau de **Lean 4** vérifie cette absence, pour chacun de ces renvois, dans un index construit à partir de ces données. Des règles classent ensuite ces renvois, et nous en retenons **{n_real}** comme renvois cassés.

**{bc['confirmed_fault']}** visent un article qui n'est pas en vigueur (abrogé, renuméroté ou inexistant), **{bc['wrong_level']}** se trompent de niveau (`L`, `R`, `D` ou sans préfixe), **{bc['wrong_code']}** visent un autre code sans le nommer, **{bc['typography_fault']}** sont des fautes de frappe, et **{n_frozen_dead}** figurent dans des articles de l'ancien code maintenus en vigueur et visent un article abrogé depuis. Parmi ces renvois, **{n_range_end}** sont le dernier numéro d'une plage (« L. x à L. y ») ; pour **{RANGE_START_IN_FORCE}** d'entre eux, le premier article de la plage est en vigueur : ce sont les cas les plus faibles. Nous relevons aussi **{n_o1}** mentions d'organismes ou de dispositifs disparus dans le texte consolidé (dont **{n_o1_sub}** pour lesquelles un texte a déjà remplacé le nom, sans que la version consolidée sur Légifrance le montre ; les **{n_o1 - n_o1_sub}** autres restent à confirmer) et **{len(MISSING_DECREES)}** articles qui prévoient un décret et pour lesquels nous n'avons trouvé aucun décret dédié en vigueur (lacunes possibles, à confirmer par un juriste ; seul `L6356-7`, en vigueur depuis juin 2026, en appelle clairement un).

**Des modèles d'IA ont écrit le code et fait les lectures juridiques. Aucun juriste n'a encore relu les résultats.** Le projet ne détecte pas les contradictions entre les règles. Il ne vérifie pas non plus si l'article cité dit encore ce que le texte citant en attend, et ne lit pas la jurisprudence. Nous n'avons évalué l'effet pratique d'aucun de ces résultats. Chaque entrée de `results/faults.csv` renvoie à sa source officielle sur Légifrance : vérifiez-la avant de vous y fier.

---

## How we know

1. **Python reads the text.** `tools/analyze.py` extracts every reference from the official text of each article and from the DILA citation links (`LIENS`).
2. **Lean 4 checks the lookups.** Python builds the index of articles in force on {c['snapshot_date']} and the list of references. The Lean kernel then checks, for every reference, whether the cited article is in the index, and that the list of failing references is exact. The library has **{lv['total_lean_modules']}** Lean files and **{fmt(lv['total_named_theorems'])}** named theorems. `tools/audit.sh` scans the whole Lean environment: **{fmt(AUDIT_THEOREMS)}** theorems and **{fmt(AUDIT_DEFS)}** definitions. **{fmt(AUDIT_ZERO_AXIOM)}** theorems use no axiom, **{AUDIT_STD_ONLY}** use only the standard axioms of Lean (`propext`, `Classical.choice`, `Quot.sound`), and none uses any other axiom. No Lean file uses `sorry`, `admit`, `native_decide` or `unsafe`.
3. **Rules decide the class.** A failing lookup is not always a fault. A later text can redirect old references to the new articles, or keep an old article in force with frozen wording. The redirect clauses and keep lists are quoted from official texts: clauses of the *Journal officiel*, the keep lists of the 2007-2008 recodification, and the version dates on Légifrance. AI models wrote and checked these rules; no lawyer reviewed them. Anyone can check each one. The 11 redirect clauses and their quotes are in [`tools/legal_tables.py`](tools/legal_tables.py). The clause or keep list that decides a row is in its `redirected_by_law`, `frozen_holdover` or `legal_basis` column. Details: [`review/LEGAL_REVIEW.md`](review/LEGAL_REVIEW.md).
4. **Precision and recall are measured on small samples.** A seeded sample of 40 rows of the fault list and 40 resolved references was read blind twice by AI models. Of the 40 rows of the fault list, 20 count as broken: both readings call 19 of them broken. They also call broken 2 rows that we do not count (old-code articles with frozen wording). Of the 40 resolved references, they call 1 wrong. On the exact class, they agree with us for 33 of 40 and 36 of 40 ([`results/PRECISION.md`](results/PRECISION.md)). In 30 articles drawn at random from those that contain "article" or "art." (old part not included) and read in full by AI models, the pipeline finds all 62 code references and no other ([`review/RECALL_SAMPLE.md`](review/RECALL_SAMPLE.md)).

Method inspired by [`lexifina/lean-us-law`](https://github.com/lexifina/lean-us-law) and [`richardsondx/lean-canadian-law`](https://github.com/richardsondx/lean-canadian-law). Counts come from [`results/counts.json`](results/counts.json) and [`results/faults.csv`](results/faults.csv). The axiom figures come from `tools/audit.sh`.

Earlier work: in October 2026, [Alison Tartary](https://alisontartary.com/code-du-travail/) published a list of 163 references in the Code du travail to articles that no longer exist.

---

## What Lean Checks, and What It Does Not

- **Checked by the Lean 4 kernel**:
  1. **Index well-formedness (`CodeDuTravail/Index/`)**: Every 256-bucket `NatTree` across `liveIdx` ({fmt(lv['live_index_keys'])} keys), `futureIdx` ({fmt(lv['future_index_keys'])} keys), `inactiveIdx` ({fmt(lv['inactive_index_keys'])} keys), `otherLiveIdx` ({fmt(lv['other_live_index_keys'])} keys), and `compactLiveIdx` ({fmt(lv['compact_live_index_keys'])} keys) is a strict BST with every key in its exact `bucket256` partition (`Bucket256.Valid`).
  2. **Key encoding and injectivity (`CodeDuTravail/Kernel.lean` and `Shards/*.lean`)**: `encStr`, `splitNum`, and `compactStr` are pure Lean functions; `makeCodeKey_injective`, `makeStemKey_injective`, and `makeCompactKey_injective` are proved in `Kernel.lean`; every shard proves `keys_match_text : allRefs.all refKeysConsistent = true := by decide`, so every integer key matches its human-readable `targetNum` string. Lean does not prove that the string encoding itself is injective.
  3. **Exact-filter completeness and soundness (`CodeDuTravail/Shards/`, {lv['reference_shards']} shards)**: Every shard checks `allRefs.filter (fun r => !resolves liveIdx r) = expectedUnresolved` and all 7 fault-status filters (`R0`, `R1`, `R1_typography`, `R2`, `R3_wrong_level`, `R3_wrong_code`, `R3_ambiguous_code`), and instantiates `not_mem_liveIdx_of_unresolved liveIdx_valid` to conclude that no unresolved reference exists in any of the 256 buckets of `liveIdx`.
  4. **Live list, date-based `inForceAt`, and `N1 = 0` (`CodeDuTravail/Structure.lean`)**: Every one of the **{fmt(cdt['live_versions'])}** live Code du travail records satisfies `inForceAt "{c['snapshot_date']}" a = true`, `a.numKey = encStr a.num`, and `liveIdx.contains (cdtLiveKey a.num) = true`; the **{fmt(cdt['live_unique_numbers'])}** unique live numbers match `liveIdx.countCode0` exactly; and all 11,592 numbered live articles have a unique `numKey` (`N1 = 0`, backed by `no_dups_of_adj_empty`).
  5. **D1 lookup (`CodeDuTravail/Decrees.lean`)**: Checks chapter-prefix absence and cross-chapter `R`/`D` citation absence over all {flt['D1_decree_calling_l_articles']} decree-calling `L` articles.
  6. **Data provenance (`CodeDuTravail/Provenance.lean`)**: Embeds snapshot date `{c['snapshot_date']}`, `cdtCodeId`, all 36 DILA archive names, sizes and SHA-256 hashes, and `codeTable`.
- **Not checked by Lean**:
  - How Python builds the indexes and the reference lists from the official XML files. Lean checks dates only for the live Code du travail list, not for the indexes of other codes, future versions and repealed versions.
  - Contradictions between rules, and whether a cited article still says what the citing text needs.
  - French legal prose extraction (`tools/analyze.py`) and code-name binding: measured by a seeded sample in [`results/PRECISION.md`](results/PRECISION.md) (`python3 tools/precision_sample.py`).
  - Fidelity of the DILA LEGI XML files to the *Journal officiel* (see [`results/KNOWN_LIMITS.md`](results/KNOWN_LIMITS.md) for known DILA XML errors such as stale `LIENS`, partial `VIGUEUR_DIFF` tagging, and old-code articles shown in force).
  - The legal class of a failing lookup: decided by the quoted texts in `tools/legal_tables.py` ([`review/LEGAL_REVIEW.md`](review/LEGAL_REVIEW.md)).

---

## Sources and Live-Law Definition

- **Official source only**: DILA LEGI Open Data (`https://echanges.dila.gouv.fr/OPENDATA/LEGI/`): `Freemium_legi_global_20261108-140000.tar.gz` plus all **35** later incremental archives through `{c['last_increment']}`, applied in date order with each increment's `liste_suppression_legi.dat`. File list, sizes and SHA-256 hashes: [`results/SOURCES.md`](results/SOURCES.md) and [`CodeDuTravail/Provenance.lean`](CodeDuTravail/Provenance.lean).
- **Live article rule (`T = {c['snapshot_date']}`)**: {c['live_rule']}

---

## Verified Counts

### Corpus
| Metric | Count |
|---|---:|
| Code du travail total article versions | **{fmt(cdt['total_versions'])}** |
| Code du travail unique article numbers (all versions) | **{fmt(cdt['unique_article_numbers_all_versions'])}** |
| Live article versions at `{c['snapshot_date']}` (`VIGUEUR` + `ABROGE_DIFF` + live `MODIFIE`) | **{fmt(cdt['live_versions'])}** |
| - Legislative (`L`) | **{fmt(cdt['live_by_prefix'].get('L', 0))}** |
| - Regulatory, Conseil d'État decrees (`R` / `R*`) | **{fmt(cdt['live_by_prefix'].get('R', 0))}** |
| - Regulatory, simple decrees (`D`) | **{fmt(cdt['live_by_prefix'].get('D', 0))}** |
| - Annexes | **{fmt(cdt['live_by_prefix'].get('Annexe', 0))}** |
| Live unique normalized article numbers (locked to `liveIdx.countCode0`) | **{fmt(cdt['live_unique_numbers'])}** |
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
| `reference` | `R0_not_yet_in_force` | **{flt['R0_not_yet_in_force']}** | **Lookup checked by the Lean kernel** | Target exists only as a future `VIGUEUR_DIFF` version starting after `{c['snapshot_date']}` (`L5132-19`, `L6353-12`, `R6323-18-11-1`). By class: {split_by_class('R0_not_yet_in_force')}. |
| `reference` | `R1_missing` | **{flt['R1_missing']}** | **Lookup checked by the Lean kernel** | Target exists in no version of the target code (chapter typos and non-existent articles, for example `D2326-7`, `L3424-12`, `0-0 ter` CGI, `L2431-3`). |
| `reference` | `R1_typography` | **{flt['R1_typography']}** | **Lookup checked by the Lean kernel** | Missing or extra hyphen or space, matching a live target when `-`, space and `.` are ignored (`L63511 -> L6351-1`, `R63231 -> R6323-1`, `L125158-1 -> L1251-58-1`, `L421 4 -> L421-4`, `L422 10 -> L422-10`). One match, `L7124-1-5 -> L7124-15`, is not a typing error: see its row. |
| `reference` | `R2_repealed` | **{flt['R2_repealed']}** | **Lookup checked by the Lean kernel** | **{r2b['in_text_or_both']}** in text/`both` + **{r2b['liens_only_metadata_rot']}** `LIENS`-only. By class: {r2_split_en}. |
| `reference` | `R3_wrong_level` | **{flt['R3_wrong_level']}** | **Lookup checked by the Lean kernel** | Wrong `L`/`R`/`D`/bare prefix where a live article has the same number at another level (tested before `R2`, for example `D5134-14 -> R5134-14`, `Code pénal L433-3/5/6 -> 433-3/5/6`). By class: {split_by_class('R3_wrong_level')}. In **{n_level_other_subject}** rows that article is about another subject, or does not give the rule that the sentence names: they are classed `confirmed_fault`. |
| `reference` | `R3_wrong_code` | **{flt['R3_wrong_code']}** | **Lookup checked by the Lean kernel** | Bare citation (no code named) absent from the Code du travail but live in another code (`D6323-9-2`, `D8222-5`, `L2135-6`, `R1423-38`, `R5221-26`). In `R5221-26` that article is about another subject: it is classed `confirmed_fault`. |
| `reference` | `R3_ambiguous_code` | **{flt['R3_ambiguous_code']}** | **Lookup checked by the Lean kernel** | Bare 3-digit citation dead in the Code du travail and live in another code (`R8115-6 -> L124-17`, `D5424-62 -> L762-1`). The official link of each article decides its class. |
| `numbering` | `N1_duplicate_live` | **{flt['N1_duplicate_live']}** | **Lookup checked by the Lean kernel** | Keyed on `(parent_section, num)` without annex labels: **0** duplicate live numbered articles across all {fmt(cdt['live_versions'])} live records. Lean checks a stronger property: no two numbered live articles have the same number. |
| `outdated` | `O1_outdated_name` | **{flt['O1_outdated_name']}** | **Mechanical candidate** | *DIRECCTE* (**{o1t.get('O1_direccte', 0)}**), *CIF* (**{o1t.get('O1_cif', 0)}**), *CHSCT* (**{o1t.get('O1_chsct', 0)}**), *délégués du personnel* (**{o1t.get('O1_dp', 0)}**), *CNCP/CNEFOP/FPSPP* (**{o1t.get('O1_cncp_cnefop_fpspp', 0)}**), *période de professionnalisation* (**{o1t.get('O1_periode_pro', 0)}**), *comité d'entreprise* (**{o1t.get('O1_ce', 0)}**), *Pôle emploi* (**{o1t.get('O1_pole_emploi', 0)}**), *ASSEDIC* (**{o1t.get('O1_assedic', 0)}**), *OPCA* (**{o1t.get('O1_opca', 0)}**). |
| `decree_coherence` | `D1_missing_decree_chapter` | **{flt['D1_missing_decree_chapter']}** | **Mechanical candidate** *(lookup checked in Lean)* | Out of **{flt['D1_decree_calling_l_articles']}** live modern `L` articles that call for a decree: **{d1c.get('decree_candidate', 0)}** strong and **{d1c.get('weak_decree_candidate', 0)}** weak candidates. 11 of the 14 were then checked against the texts: see [`review/D1_REVIEW.md`](review/D1_REVIEW.md). |
| **Total** | | **{flt['total_rows_in_faults_file']}** | **{flt['by_how_known'].get('lookup checked by the Lean kernel', 0)} lookup checked**, **{flt['by_how_known'].get('mechanical candidate', 0)} mechanical** | |

### Faults by Class

| Class | Count | Meaning |
|---|---:|---|
{class_rows}
| **Total** | **{flt['total_rows_in_faults_file']}** | |

The {n_real} broken references are the rows of `confirmed_fault`, `wrong_level`, `wrong_code` and `typography_fault`, plus {n_frozen_dead} rows of `frozen_holdover` whose target was repealed after the wording was frozen ({", ".join(f"`{frozen_labels.get((a, b), f'{a} -> {b}')}`" for a, b in FROZEN_REAL_DEAD)}).

---

## Reproduce and Audit from Scratch

Requirements: Python 3 and [Lean 4](https://lean-lang.org) `{lv['lean_version']}` (`elan` installs it from `lean-toolchain`). Step 1 downloads about 1.5 GB of official archives.

```bash
# 1. Download the official DILA LEGI global dump and all 35 incremental archives through 2026-12-09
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
#    runs one job per core and can run out of memory. audit.sh first builds one at a time the modules that
#    have no earlier build. After a change of CodeDuTravail/Kernel.lean, delete .lake first.
bash tools/audit.sh
```

---

## Repository Map

- [`CodeDuTravail/Kernel.lean`](CodeDuTravail/Kernel.lean): pure Lean 4 kernel (`encStr`, `splitNum`, `compactStr`, `inForceAt`, `NatTree`, `Bucket256`, key packer injectivity, soundness and completeness proofs)
- [`CodeDuTravail/Provenance.lean`](CodeDuTravail/Provenance.lean): snapshot date, code ID, all 36 DILA archive SHA-256 hashes, and `codeTable`
- [`CodeDuTravail/Index/`](CodeDuTravail/Index/): 256-bucket `liveIdx`, `futureIdx`, `inactiveIdx`, `otherLiveIdx`, `compactLiveIdx`
- [`CodeDuTravail/Structure.lean`](CodeDuTravail/Structure.lean) and [`CodeDuTravail/Structure/`](CodeDuTravail/Structure/): all {fmt(cdt['live_versions'])} live records, date-based `inForceAt`, `liveIdx` coverage, and `N1 = 0`
- [`CodeDuTravail/Decrees.lean`](CodeDuTravail/Decrees.lean): D1 chapter-prefix and cross-chapter `R`/`D` lookup check
- [`CodeDuTravail/Shards/`](CodeDuTravail/Shards/): {lv['reference_shards']} reference verification shards, by part or book, cut at 350 references each
- [`tools/`](tools/): `ingest_legi.py`, `analyze.py`, `legal_tables.py`, `generate_lean.py`, `export_results.py`, `precision_sample.py`, `render_readme.py`, `audit.sh`
- [`results/faults.csv`](results/faults.csv) and [`results/faults.json`](results/faults.json): all {flt['total_rows_in_faults_file']} rows with `class`, `replacement`, `redirected_by_law`, `frozen_holdover`, `historical_on_purpose`, `legal_basis`, `first_seen`, Légifrance URLs and quotes. The `class` column is the decision. `triage_label` keeps the label of an earlier AI reading of an earlier candidate list ([`review/TRIAGE_RESULTS.csv`](review/TRIAGE_RESULTS.csv)). That list does not match the current rows one to one, and some of its proposed articles were later rejected: use the `class` and `replacement` columns.
- [`results/counts.json`](results/counts.json): all counts, machine-readable
- [`results/SOURCES.md`](results/SOURCES.md): the official DILA LEGI archives (sizes and SHA-256)
- [`results/PRECISION.md`](results/PRECISION.md): the seeded precision sample (`tools/precision_sample.py`)
- [`results/KNOWN_LIMITS.md`](results/KNOWN_LIMITS.md): DILA data errors, edge cases, and the limits of the method
- [`review/LEGAL_REVIEW.md`](review/LEGAL_REVIEW.md): the legal basis of each class (written clauses with their quotes, keep lists, landing sweep, blind reading by AI models)
- [`review/REDIRECT_LANDINGS.csv`](review/REDIRECT_LANDINGS.csv): where each redirected reference landed on the snapshot date
- [`review/D1_REVIEW.md`](review/D1_REVIEW.md): the decree candidates and what we found
- [`review/RECALL_SAMPLE.md`](review/RECALL_SAMPLE.md): the 30 articles of the recall check and their references
- [`review/AxAudit.lean`](review/AxAudit.lean): a second axiom scan of the named theorems (private ones not included; it reports and does not fail)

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

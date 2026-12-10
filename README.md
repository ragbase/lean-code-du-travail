# lean-code-du-travail

**281 broken references in the French Code du travail. Lean 4 proves every lookup, and every row links to its official source.**

We extracted and checked **16,449** references to codified articles in the Code du travail in force on 10 December 2026, inside the Code du travail and to **51** other codes. The Lean 4 kernel proves which lookups fail. Quoted official texts decide which failures are real faults of the law. **281** are real:

| Fault | Count | Example |
|---|---:|---|
| Cites an article that was repealed or never existed (`confirmed_fault`) | **234** | `D5134-2` cites `L5134-3`, repealed in 2015 |
| Cites the wrong level: `D` for `R`, `R` for `L`, and so on (`wrong_level`) | **33** | `R5134-21` cites `D5134-14`; the article is `R5134-14` |
| Cites an article of another code and does not name the code (`wrong_code`) | **6** | `D8222-5` cites `L. 243-15` of the Code de la sécurité sociale |
| Typography: a hyphen or a space is missing or extra (`typography_fault`) | **6** | `R6323-33` cites `L. 63511` for `L. 6351-1` |
| Dead references in old articles kept in force with frozen wording | **2** | `L323-21` cites `L323-2`, repealed in 2020 |
| **Total** | **281** | |

We also found:
- **65** names of abolished bodies or schemes in the consolidated text (DIRECCTE, CHSCT, Pôle emploi and others). For **41** of them, a written clause already renamed the body, but the consolidated text on Légifrance still shows the old name.
- **4** decrees that the law calls for and that do not exist: `L1224-4`, `L2233-1`, `L6356-7`, `L6423-2` ([`review/D1_REVIEW.md`](review/D1_REVIEW.md)).
- Errors in the official data itself: old articles shown in force although no text keeps them, or keeps only another part (**54** rows), stale citation links (**50** rows), and more ([`results/KNOWN_LIMITS.md`](results/KNOWN_LIMITS.md), section 9).

Every row is in [`results/faults.csv`](results/faults.csv) and [`results/faults.json`](results/faults.json): the citing article, the cited article, a quote, a Légifrance link, the class and its legal basis.

---

## Résumé en français

Nous avons extrait et vérifié **16 449** renvois du **Code du travail** en vigueur au 10 décembre 2026 vers des articles codifiés, dans le Code du travail et vers 51 autres codes. Le noyau de **Lean 4** prouve quels renvois échouent. Des textes officiels cités décident lesquels sont de vraies erreurs du droit.

Résultat : **281** renvois réellement cassés. **234** visent un article abrogé ou inexistant, **33** se trompent de niveau (`L`, `R`, `D`), **6** visent un autre code sans le nommer, **6** sont des fautes de frappe, et **2** sont dans des articles anciens maintenus avec une rédaction figée. Nous relevons aussi **65** noms d'organismes ou de dispositifs disparus dans le texte consolidé (dont **41** déjà remplacés par un texte écrit que la version consolidée ne montre pas) et **4** décrets d'application qui n'existent pas.

Chaque ligne renvoie à sa source officielle : une clause du *Journal officiel*, une liste de maintien de la recodification de 2007-2008, ou les dates de version sur Légifrance.

---

## How we know

1. **Python reads the text.** `tools/analyze.py` extracts every reference from the official text of each article and from the DILA citation links (`LIENS`).
2. **Lean 4 proves the lookups.** For every reference, the Lean kernel proves whether the cited article is in the index of articles in force on 2026-12-10, and it proves the exact list of references that fail. There are **165** Lean files and **1,137** named theorems. `tools/audit.sh` scans the whole Lean environment: **6,269** theorems and **2,284** definitions. **5,550** theorems use no axiom, **719** use only the standard axioms of Lean (`propext`, `Classical.choice`, `Quot.sound`), and none uses any other axiom. No Lean file uses `sorry`, `admit`, `native_decide` or `unsafe`.
3. **Quoted official texts decide the class.** A failing lookup is not always a fault. A later text can redirect old references to the new articles, or keep an old article in force with frozen wording. Each class rests on a quoted official text: a clause of the *Journal officiel*, a keep list of the 2007-2008 recodification, or the version dates on Légifrance. Anyone can check each one. The 11 redirect clauses and their quotes are in [`tools/legal_tables.py`](tools/legal_tables.py). The legal basis of each row is in its `legal_basis` column. Details: [`review/LEGAL_REVIEW.md`](review/LEGAL_REVIEW.md).
4. **Precision and recall are measured.** A seeded sample of 40 faults and 40 resolved references was read blind twice. On "fault or not", the readings agree with us for 39 of 40 rows in each sample ([`results/PRECISION.md`](results/PRECISION.md)). In 30 articles read in full, the pipeline finds all 62 code references and no other.

Method inspired by [`lexifina/lean-us-law`](https://github.com/lexifina/lean-us-law) and [`richardsondx/lean-canadian-law`](https://github.com/richardsondx/lean-canadian-law). Counts come from [`results/counts.json`](results/counts.json) and [`results/faults.csv`](results/faults.csv). The axiom figures come from `tools/audit.sh`.

---

## What Lean Checks, and What It Does Not

- **Checked by the Lean 4 kernel**:
  1. **Index well-formedness (`CodeDuTravail/Index/`)**: Every 256-bucket `NatTree` across `liveIdx` (151,030 keys), `futureIdx` (5,595 keys), `inactiveIdx` (67,534 keys), `otherLiveIdx` (99,857 keys), and `compactLiveIdx` (149,319 keys) is a strict BST with every key in its exact `bucket256` partition (`Bucket256.Valid`).
  2. **Key encoding and injectivity (`CodeDuTravail/Kernel.lean` and `Shards/*.lean`)**: `encStr`, `splitNum`, and `compactStr` are pure Lean functions; `makeCodeKey_injective`, `makeStemKey_injective`, and `makeCompactKey_injective` are proved in `Kernel.lean`; every shard proves `keys_match_text : allRefs.all refKeysConsistent = true := by decide`, so every integer key matches its human-readable `targetNum` string.
  3. **Exact-filter completeness and soundness (`CodeDuTravail/Shards/`, 62 shards)**: Every shard checks `allRefs.filter (fun r => !resolves liveIdx r) = expectedUnresolved` and all 7 fault-status filters (`R0`, `R1`, `R1_typography`, `R2`, `R3_wrong_level`, `R3_wrong_code`, `R3_ambiguous_code`), and instantiates `not_mem_liveIdx_of_unresolved liveIdx_valid` to conclude that no unresolved reference exists in any of the 256 buckets of `liveIdx`.
  4. **Live list, date-based `inForceAt`, and `N1 = 0` (`CodeDuTravail/Structure.lean`)**: Every one of the **11,602** live Code du travail records satisfies `inForceAt "2026-12-10" a = true`, `a.numKey = encStr a.num`, and `liveIdx.contains (cdtLiveKey a.num) = true`; the **11,599** unique live numbers match `liveIdx.countCode0` exactly; and all 11,592 numbered live articles have a unique `numKey` (`N1 = 0`, backed by `no_dups_of_adj_empty`).
  5. **D1 lookup (`CodeDuTravail/Decrees.lean`)**: Checks chapter-prefix absence and cross-chapter `R`/`D` citation absence over all 830 decree-calling `L` articles.
  6. **Data provenance (`CodeDuTravail/Provenance.lean`)**: Embeds snapshot date `2026-12-10`, `cdtCodeId`, all 36 DILA archive names, sizes and SHA-256 hashes, and `codeTable`.
- **Not checked by Lean**:
  - French legal prose extraction (`tools/analyze.py`) and code-name binding: measured by a seeded sample in [`results/PRECISION.md`](results/PRECISION.md) (`python3 tools/precision_sample.py`).
  - Fidelity of the DILA LEGI XML files to the *Journal officiel* (see [`results/KNOWN_LIMITS.md`](results/KNOWN_LIMITS.md) for known DILA XML errors such as stale `LIENS`, partial `VIGUEUR_DIFF` tagging, and old-code articles shown in force).
  - The legal class of a failing lookup: decided by the quoted texts in `tools/legal_tables.py` ([`review/LEGAL_REVIEW.md`](review/LEGAL_REVIEW.md)).

---

## Sources and Live-Law Definition

- **Official source only**: DILA LEGI Open Data (`https://echanges.dila.gouv.fr/OPENDATA/LEGI/`): `Freemium_legi_global_20261108-140000.tar.gz` plus all **35** later daily increments through `LEGI_20261209-215857.tar.gz`, applied in date order with each increment's `liste_suppression_legi.dat`. File list, sizes and SHA-256 hashes: [`results/SOURCES.md`](results/SOURCES.md) and [`CodeDuTravail/Provenance.lean`](CodeDuTravail/Provenance.lean).
- **Live article rule (`T = 2026-12-10`)**: date_debut <= '2026-12-10' < date_fin (or date_fin == '') and etat not in {'ANNULE', 'MODIFIE_MORT_NE'}; stale MODIFIE duplicates superseded by a VIGUEUR/ABROGE_DIFF version in the same (section_path, num) are deduplicated (e.g. R5221-22). Includes live MODIFIE R4451-39 (2018-07-01..2027-07-01).

---

## Verified Counts

### Corpus
| Metric | Count |
|---|---:|
| Code du travail total article versions | **42,327** |
| Code du travail unique article numbers (all versions) | **21,876** |
| Live article versions at `2026-12-10` (`VIGUEUR` + `ABROGE_DIFF` + live `MODIFIE`) | **11,602** |
| Live unique normalized article numbers (locked to `liveIdx.countCode0`) | **11,599** |
| - Legislative (`L`) | **4,426** |
| - Regulatory, Conseil d'État decrees (`R` / `R*`) | **5,614** |
| - Regulatory, simple decrees (`D`) | **1,552** |
| - Annexes | **10** |
| Other French codes indexed (for cross-code and `R3` resolution) | **110 codes** (**484,863** versions) |
| External codes cited by the Code du travail | **51 codes** |

### References Checked
| Category | Count |
|---|---:|
| Total code references checked (internal and cross-code, prose and `LIENS` merged) | **16,449** |
| - Found in **both** the official text and the DILA `LIENS` | **14,516** |
| - Official **text** only | **1,654** |
| - DILA **`LIENS`** metadata only | **279** |
| - Ranges recorded (`L. x à L. y`, both ends checked) | **775** |
| **Resolved to a live article** | **16,002** |
| **Unresolved references (lookup checked by the Lean kernel)** | **447** |
| Non-code prose citations recorded (not resolved) | **484** (laws: 194, EU regulations: 103, ordinances: 49, decrees: 38, and others) |
| Standalone prose mentions: laws / decrees / ordinances | **202** / **84** / **61** |

### Faults by Kind ([`results/faults.csv`](results/faults.csv) / [`results/faults.json`](results/faults.json))

| Family | Kind | Count | How Known | Notes |
|---|---|---:|---|---|
| `reference` | `R0_not_yet_in_force` | **4** | **Lookup checked by the Lean kernel** | Target exists only as a future `VIGUEUR_DIFF` version starting after `2026-12-10` (`L5132-19`, `L6353-12`, `R6323-18-11-1`). |
| `reference` | `R1_missing` | **17** | **Lookup checked by the Lean kernel** | Target exists in no version of the target code (chapter typos and non-existent articles, for example `D2326-7`, `L3424-12`, `0-0 ter` CGI, `L2431-3`). |
| `reference` | `R1_typography` | **6** | **Lookup checked by the Lean kernel** | Missing or extra hyphen or space, matching a live target when `-`, space and `.` are ignored (`L63511 -> L6351-1`, `R63231 -> R6323-1`, `L125158-1 -> L1251-58-1`, `L7124-1-5 -> L7124-15`, `L421 4 -> L421-4`, `L422 10 -> L422-10`). |
| `reference` | `R2_repealed` | **372** | **Lookup checked by the Lean kernel** | **330** in text/`both` + **42** `LIENS`-only. By class: `confirmed_fault` **217**, `source_not_in_force` **54**, `redirected_by_law` **46**, `liens_metadata_rot` **42**, `frozen_holdover` **11**, `historical_on_purpose` **2**. |
| `reference` | `R3_wrong_level` | **41** | **Lookup checked by the Lean kernel** | Wrong `L`/`R`/`D`/bare prefix where a live twin exists at another level (tested before `R2`, for example `D5134-14 -> R5134-14`, `R6412-6 -> D6412-6`, `Code pénal L433-3/5/6 -> 433-3/5/6`). |
| `reference` | `R3_wrong_code` | **5** | **Lookup checked by the Lean kernel** | Bare citation (no code named) absent from the Code du travail but live in another code (`D6323-9-2`, `D8222-5`, `L2135-6`, `R1423-38`, `R5221-26`). |
| `reference` | `R3_ambiguous_code` | **2** | **Lookup checked by the Lean kernel** | Bare 3-digit citation dead in the Code du travail and live in another code (`R8115-6 -> L124-17`, `D5424-62 -> L762-1`). The official link of each article decides its class. |
| `numbering` | `N1_duplicate_live` | **0** | **Lookup checked by the Lean kernel** | Keyed on `(parent_section, num)` without annex labels: **0** duplicate live numbered articles across all 11,602 live records. |
| `outdated` | `O1_outdated_name` | **65** | **Mechanical candidate** | *DIRECCTE* (**43**), *CIF* (**4**), *CHSCT* (**3**), *délégués du personnel* (**3**), *CNCP/CNEFOP/FPSPP* (**3**), *période de professionnalisation* (**3**), *comité d'entreprise* (**2**), *Pôle emploi* (**2**), *ASSEDIC* (**1**), *OPCA* (**1**). |
| `decree_coherence` | `D1_missing_decree_chapter` | **14** | **Mechanical candidate** *(lookup checked in Lean)* | Out of **830** live modern `L` articles that call for a decree: **4** strong and **10** weak candidates. Checked against the texts: see [`review/D1_REVIEW.md`](review/D1_REVIEW.md). |
| **Total** | | **526** | **447 lookup checked**, **79 mechanical** | |

### Faults by Class

| Class | Count | Meaning |
|---|---:|---|
| `confirmed_fault` | **234** | A provision in force cites an article that is not in force (`R1_missing`, `R2_repealed`, or `R3_ambiguous_code` when the official link of the article names the dead Code du travail article), with no written redirect clause that covers it, or with a clause whose new article is itself repealed today (*dead after the redirect*). Real drafting faults. |
| `wrong_level` | **33** | `R3_wrong_level`: the cited number does not exist at the cited level, but a live twin exists at another level (`L`/`R`/`D`/bare). |
| `wrong_code` | **6** | `R3_wrong_code` (or `R3_ambiguous_code` when the official link of the article names the other code): a bare citation (no code named) absent from the Code du travail but live in another code. The code name is missing in the text. |
| `typography_fault` | **6** | `R1_typography`: missing or extra hyphen or space; the intended live article is in `replacement`. |
| `redirected_by_law` | **47** | Target repealed by a text whose written clause replaces such references by the corresponding new provisions, for a citing provision of the nature the clause names, and the reference was already in the source when the clause took effect. Clauses and quotes: `tools/legal_tables.py`. |
| `frozen_holdover` | **13** | Old-code article kept in force with frozen wording (*Ord. 2007-329 art. 13*, *Décret 2008-244 art. 10*) that cites a dead article not covered by a redirect clause. |
| `source_not_in_force` | **54** | The official data shows the citing old-code article in force, but no keep clause keeps it, or keeps only a part that does not hold this reference, or the kept part was repealed later: a DILA state error, not a drafting fault. Basis in `legal_basis`. |
| `historical_on_purpose` | **2** | Explicit *"dans sa rédaction antérieure / issue de..."* historical references. |
| `not_yet_in_force` | **2** | Target exists only as a future `VIGUEUR_DIFF` version (`R0_not_yet_in_force`). One row is partly a DILA error: see `legal_basis`. |
| `liens_metadata_rot` | **50** | Stale DILA XML `LIENS` citations absent from the live prose (link metadata only). |
| `outdated_candidate` | **24** | Live text naming an abolished or renamed body or scheme (`O1`), with no general substitution clause that covers it. |
| `outdated_substituted_by_law` | **41** | Live text naming an abolished or renamed body (`O1`) where a written clause replaces the name: a general clause for that kind of provision, or an amendment that names the alinéa and that the consolidated text missed. The consolidated wording is stale, the law is not. |
| `decree_candidate` | **4** | Strong `D1` candidates with no live `R`/`D` in chapter and no cross-chapter `R`/`D` citation. |
| `weak_decree_candidate` | **10** | `D1` candidates with wider scope (`présent titre`/`livre`/`partie`), sibling-chapter R/D citations, or fallback wording. |
| **Total** | **526** | |

The 281 real faults are the rows of `confirmed_fault`, `wrong_level`, `wrong_code` and `typography_fault`, plus 2 rows of `frozen_holdover` whose target was repealed after the wording was frozen (`L323-21 -> L323-2`, `R742-21 -> R742-3`).

---

## Reproduce and Audit from Scratch

Requirements: Python 3 and [Lean 4](https://lean-lang.org) `v4.36.0` (`elan` installs it from `lean-toolchain`). Step 1 downloads about 1.5 GB of official archives.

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
- [`CodeDuTravail/Structure.lean`](CodeDuTravail/Structure.lean) and [`CodeDuTravail/Structure/`](CodeDuTravail/Structure/): all 11,602 live records, date-based `inForceAt`, `liveIdx` coverage, and `N1 = 0`
- [`CodeDuTravail/Decrees.lean`](CodeDuTravail/Decrees.lean): D1 chapter-prefix and cross-chapter `R`/`D` lookup check
- [`CodeDuTravail/Shards/`](CodeDuTravail/Shards/): 62 reference verification shards, one per part or book
- [`tools/`](tools/): `ingest_legi.py`, `analyze.py`, `legal_tables.py`, `generate_lean.py`, `export_results.py`, `precision_sample.py`, `render_readme.py`, `audit.sh`
- [`results/faults.csv`](results/faults.csv) and [`results/faults.json`](results/faults.json): all 526 rows with `class`, `replacement`, `redirected_by_law`, `frozen_holdover`, `historical_on_purpose`, `legal_basis`, `first_seen`, Légifrance URLs and quotes. The `class` column is the decision. `triage_label` keeps the label of an independent reading of the candidate rows ([`review/TRIAGE_RESULTS.csv`](review/TRIAGE_RESULTS.csv)), for comparison.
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

# Known Limits and Corpus Quirks (`lean-code-du-travail`)

This document gives the limits of the pipeline (snapshot date `2026-12-10`, last increment `LEGI_20261209-215857.tar.gz`) and explains every edge case it handles. The legal basis of each class is in [`review/LEGAL_REVIEW.md`](../review/LEGAL_REVIEW.md).

## 1. DILA LEGI `LIENS` XML Metadata Rot (`class = liens_metadata_rot`)

In the official DILA LEGI XML dump, each article carries a `<LIENS>` block listing outgoing `CITATION` links (`sens="source"`). Several systematic XML data bugs exist in DILA LEGI itself:

- **Fixed by general rules in `tools/analyze.py`:**
  - When a `LIEN` element's label (`Code du travail - art. X`) disagrees with its `num` attribute (6 cases, e.g., `R4312-7`, `R6324-2`, `R6332-22`, `D6332-20`, `R3261-12`, `R3261-13`), the label number is used.
  - When prose explicitly binds a cited article number to another code (`R5142-3 -> CSS R242-1`) or to an organic article (`R3243-1 -> CSS LO111-4`), a contradictory `LIENS`-only link is dropped.
  - Before labelling any reference `LIENS`-only, the analyzer searches the article prose for the target number (`find_target_in_text`), promoting real prose references whose syntax was missed by the primary parser to `both` (e.g., `L1233-58 -> L2325-35 / L4614-12-1`, `R5423-3 -> CSS L524-5`), while skipping hits that appear only inside decree titles or deleted-word quotes.
- **Residual genuine `LIENS`-only rows (50 fault rows, all in `liens_metadata_rot`: a reference that is absent from the prose is link metadata, whatever the state of its target):**
  - In **39 modern rows** (`33 R2_repealed` + `6 R3_wrong_level`), the target article number genuinely does **not** appear anywhere in the live prose of the citing article (for example, `R6232-3` retains 11 stale XML citations to repealed articles `R6232-7`..`R6233-61`; `R6211-6`, `R6225-7`, and `R6225-11` retain stale XML citations to `L6223-1`). These represent DILA XML metadata rot rather than prose drafting errors, and are isolated in `class = liens_metadata_rot`.
  - In `L148-2 -> L148-1` (old-code source), the prose says *"l'article précédent"* without writing the number `L148-1`; DILA's `LIENS` resolved the relative phrase.
  - In `L5311-10 -> L5132-19` and `L5311-7 -> L5132-19` (future target), `L5132-19` does not appear in the current live prose of `L5311-10`/`L5311-7` but is linked in DILA's XML `LIENS` to the future `VIGUEUR_DIFF` version starting `2027-01-01`.

## 2. Partial Entry Into Force vs. Single `VIGUEUR_DIFF` Version in LEGI (`R6323-18-11-4 -> R6323-18-11-1`)

Décret n° 2026-1027 deferred only paragraphs 2° and 5° of article `R6323-18-11-1` to `2027-01-01`, leaving the remaining provisions in force. However, in the official DILA LEGI dump through `2026-12-09`, `R6323-18-11-1` exists **only** as a single version tagged `VIGUEUR_DIFF` with `date_debut = 2027-01-01` and no version covering `2026-12-10`. Under the mechanical date rule (`date_debut <= 2026-12-10 < date_fin`), `R6323-18-11-4 -> R6323-18-11-1` is therefore classified as `R0_not_yet_in_force` (`class = not_yet_in_force`) rather than `R2_repealed`. Correctly modelling partial paragraph-level entry into force would require parsing non-codified decree commencement articles outside LEGI's article metadata. A row override (`ROW_OVERRIDES` in `tools/legal_tables.py`) keeps the class `not_yet_in_force`; its `legal_basis` says that the 1° and 3° cited here are in force since 2026-11-06, so the official data is partly wrong.

## 3. Written Redirect Clauses (`redirected_by_law`), Frozen Holdovers, and Old-Code Sources Shown in Force

The class rests on a table of **11 written clauses** in `tools/legal_tables.py`. Each entry carries its quote
from the *Journal officiel*. Quotes, results and open rows: [`review/LEGAL_REVIEW.md`](../review/LEGAL_REVIEW.md).

A clause covers a reference only when all of these hold:
- **(a) Target:** the cited article was repealed by the provisions the clause names, on the date it names.
- **(b) Nature:** the citing provision has the nature the clause names (legislative, regulatory, or any).
- **(c) Date:** the reference was already in the citing text when the clause took effect. A deferred amendment counts
  from the day it was enacted (`ENACTED_BEFORE_START`, one row: `L143-11-7 -> L351-21`, Loi 2008-126).
- **(d) Landing:** the article the clause sends the reference to is still in force today. Every redirected row was
  followed through the official `CONCORDE` links (`review/REDIRECT_LANDINGS.csv`). When the new article
  was repealed later with no clause of its own, the row stays a fault (*dead after the redirect*, 4 rows:
  `R742-39 -> CTM 15-1`, `R5213-9 -> CPMIVG D526`, `L800-5 -> L435-1`, `L800-5 -> L435-4`).

Old-code articles still in force were kept by name, **with their wording frozen** (*"demeurent en vigueur, dans leur
rédaction en vigueur à la date de la publication"*, Ord. 2007-329 art. 13; Décret 2008-244 art. 10). Their dead
references that no clause covers are `frozen_holdover`. They are not counted as modern drafting faults. Most are historical on purpose (`triage_label`), but two are real
dead references created by a later repeal of the target: `L323-21 -> L323-2` (target repealed 2020-01-01) and
`R742-21 -> R742-3` (target repealed 2015-10-01). These two count among the 281 real faults of the README.

**Old-code sources shown in force by mistake (`source_not_in_force`).** The official data shows some old-code
articles in force, but no keep clause keeps them, or the clause keeps only a part that does not hold the reference, or
the kept part was repealed later. These rows are DILA state errors, not drafting faults in live law. The reason for
each source is in the `legal_basis` column (`SOURCE_NOT_IN_FORCE` in `tools/legal_tables.py`).

## 4. Intentional Historical References (`class = historical_on_purpose`)

Two live references explicitly target a repealed wording on purpose:
- `L5312-1 -> L5423-18` (*"dans sa rédaction antérieure au 1er janvier 2009"*)
- `R4312-4 -> L233-5` (*"dans sa rédaction issue de la loi..."*)

Both are mechanically detected by `HISTORICAL_ON_PURPOSE_RE`, flagged `historical_on_purpose = true`, and grouped into `class = historical_on_purpose`.

## 5. `R3_ambiguous_code` Scope and `TRANSFERE` Replacement Inference

- **`R3_ambiguous_code` (2 lookups, 0 rows left in the class):** Lean proves this status when a post-2008 article
  cites an unqualified 3-digit number (`^[LRD]\d{3}-`) that is inactive in the Code du travail and live in another
  code. The official link of the same article decides the class: `D5424-62 -> L762-1` (the link names the
  dead Code du travail article: `confirmed_fault`) and `R8115-6 -> L124-17` (the link names the Code de l'éducation,
  where L. 124-17 is live: `wrong_code`, the code name is missing). Four-digit inactive Code du travail numbers
  (`L2323-2`, `R2324-18`, etc.) stay in `R2_repealed`, because accidental 4-digit collisions with unrelated codes
  (Code de la défense, CGCT) do not show a missing code name.
- **`replacement` column on `TRANSFERE` targets:** Automated replacement detection matches CDT `TRANSFERE` articles
  against live CDT articles starting within ±2 days with text similarity `>= 0.70`, and external-code `TRANSFERE`
  articles against live same-stem level twins or unique same-day replacements. When a `TRANSFERE` article was split,
  heavily rewritten, or lacks a `CONCORDANCE` link in LEGI, `replacement` is left blank rather than guessed.

## 6. Non-Code Citations and Scope of the Lean 4 Proof

- Citations to uncodified laws, decrees, ordinances, EU directives/regulations, and bare article numbers without code context are counted (`non_code_article_refs` and `liens_non_code`) but not resolved against LEGI.
- **Boundary of formal verification:** The Lean 4 kernel verifies index BST well-formedness, key encoding from article number strings (`encStr` / `splitNum`), `makeCodeKey` injectivity, date-based `inForceAt` on the live CDT article list, and exact-filter completeness (`allRefs.filter ... = expectedFaults`) over the lists extracted by Python. Lean does **not** parse French prose, verify DILA XML fidelity against the *Journal officiel*, or interpret legal redirect/commencement clauses.

## 7. What Existence Checks Cannot See: the Content of the Cited Article

The pipeline proves that a cited article exists and is in force. It does not check that the article still says what
the citing text needs. The blind reading of the 40 sampled resolved references (`results/PRECISION.md`) found two such rows:
- `L7122-3 -> L7122-17` (`R18`): L7122-3 names *"le décret en Conseil d'Etat mentionné à l'article L. 7122-17"*.
  L7122-17 is in force but lists the agents who record the offence; the decree is in L7122-18. The *Journal officiel*
  text of Ord. 2019-700 art. 2 already wrote L. 7122-17: a numbering slip at enactment. Both readings flagged it.
- `L6331-65 -> L6331-1` (`R08`, one reading): since Loi 2018-771, L6331-1 only sets the contribution rate and no
  longer lists the training actions that L6331-65 refers to (content drift).

These rows stay `resolved`. Finding them needs a reading of both texts, not a lookup.

## 8. Resolved Links That Rest on the Official Link Only

A reference found only in the DILA `LIENS` metadata, and not in the prose, is still counted `resolved` when its
target is live. Two of the 40 sampled resolved rows are such links, and both are DILA errors: `R5141-28 -> R5141-3`
(`R23`, the prose cites L. 5141-3) and `R7123-33 -> L7123-32` (`R30`, the prose cites R. 7123-32). In the whole data,
**229** of the **16,002** resolved rows are `LIENS`-only. They are not faults of the law, and they are
not counted in any fault class.

## 9. DILA Data Errors Found

These are errors in the official consolidated data, not in the law. The pipeline keeps the official data as it is and
records the correction in the class or in `legal_basis`.
- **Old-code articles shown in force** with no keep clause, or kept only in part (`source_not_in_force`, 54 rows
  from 13 sources; section 3).
- **`R6323-18-11-1` shown wholly deferred.** Décret 2026-1027 art. 2 I defers only its 2° and 5° to 2027-01-01; the
  1° and 3° cited by `R6323-18-11-4` are in force since 2026-11-06 (row override, section 2).
- **Amendments the consolidated text missed:** `R1235-2` still shows *"Pôle emploi"* in the alinéa that Décret
  2024-606 art. 8 1° amended by name; `R6341-22` still shows the second *"congé individuel de formation"* that Décret
  2018-1332 art. 3 II 2° replaced (*"les deux occurrences"*). Class `outdated_substituted_by_law`.
- **`D212-17` NOTA.** The official note says only the third alinéa is kept; Décret 2008-244 art. 10 1° keeps the
  whole article. No class change (the article is in force either way).
- **Link metadata:** the `CONCORDE` link of old `L200-5` points to `R4642-2` (the agency status is now in `R4642-1`);
  the citation link of `R4524-1` to *Code minier* art. 104 points to its 1956 version, not the 2003 version in force
  until 2011.

## 10. Disputed Rows

Each of these rows has a reasoned decision; a court or a later reviewer could decide otherwise.
- **`R5221-3 -> CESEDA L313-17`** (`redirected_by_law`; the two readings split). Décret 2021-360 wrote the
  reference on 2021-04-01 and updated other references from 2021-05-01 but kept this one. We apply the clause because
  the reference was in the text when Ord. 2020-1733 art. 3 took effect (2021-05-01). The other reading sees the
  decree's own choice of an old number.
- **`L5424-14 -> Code civil 2101`** (`confirmed_fault`; both blind readings said redirected). Ord. 2006-346 art. 54
  covers *"dispositions législatives et réglementaires en vigueur"* in 2006. L5424-14 was written by the 2007
  recodification and copied the old number; rule (c) refuses it.
- **`L800-5` (kept for New Caledonia and French Polynesia, frozen wording).** We read Ord. 2007-329 art. 3 as moving
  its references to the new articles, as for every other kept article; two of them are then dead after the redirect.
  A static reading of the frozen text would treat its references as historical, not as faults.
- **`L800-5 -> L200-5`** (`redirected_by_law`). The content of old L200-5 (the agency's status) went to the
  regulatory part (`R4642-1` today); the agency's missions are in `L4642-1`. A strict reading of *"dispositions
  correspondantes du code du travail"* (the annexed legislative part) could leave this reference without a landing.
- **Subtype only:** `D5213-93 -> D5313-88` (`confirmed_fault`) and `L8114-2 -> Code pénal L433-6` (`wrong_level`):
  both blind readings call them typography. All agree the reference is wrong; only the subtype differs.

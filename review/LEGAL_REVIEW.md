# Legal basis of the fault classes

Lean checks which references fail. This file explains how each failing reference gets its class: a broken reference,
or a reference that a written text already fixes. The classes rest on rules in the code and, for redirect clauses and
keep lists, on quoted official texts: clauses of the *Journal officiel*, the keep lists of the 2007-2008
recodification, and the version dates on Légifrance. Anyone can check each one.

**AI models wrote these rules and did every reading and check described in this file. No lawyer has reviewed them
yet.**

## What Lean proves, and what the legal tables decide

Lean checks the lookup **status** of every extracted reference: in force, not yet in force, repealed, missing, wrong
level, wrong code, typography.

The **class** of a fault row is a legal judgement: is it a real drafting fault, or does a written text already fix
it? That layer is Python and data: `tools/legal_tables.py` (clauses with their quotes, keep lists, row overrides) and
the class rules in `tools/analyze.py`.

## How the classes were checked

1. **Clauses.** Every candidate redirect clause was read in the *Journal officiel* and in the consolidated text. 11
   clauses are in the table (section 2). Each one was checked against the four rules of section 1.
2. **Keep lists.** Every old-code article that the official data shows in force was checked against the keep lists
   (Ord. 2007-329 art. 13, Décret 2008-244 art. 10). See section 3.
3. **Renamed bodies.** The name-substitution clauses for abolished bodies (`O1`) were read at the source (section 5).
4. **Landing sweep.** Every `redirected_by_law` row was followed through the official `CONCORDE` links to the article
   in force on 10 December 2026; 2 rows without a link were followed in the texts (section 7).
5. **Blind reading and recall.** 80 sampled rows were read blind twice, and 30 articles were read in full to measure
   recall (section 8).
6. **Searches for missing clauses.** The texts that repealed the cited articles of the broken references were searched
   for a redirect clause (section 9).

## 1. The legal frame (rules in code)

A written redirect clause covers a reference only when all of these hold:

- **(a) Target.** The cited article was repealed by the provisions the clause names (code, numbers, repeal date).
- **(b) Nature.** The citing provision has the nature the clause names (legislative, regulatory, or any).
- **(c) Date.** The reference was already in the citing text when the clause took effect. A reference written later
  is the later text's own choice. We treat it so; we did not check case law.
- **(d) Landing.** The article the clause sends the reference to must still be in force. If it was
  repealed later with no clause of its own, the row stays a fault: *dead after the redirect*. A row that still lands
  in part on articles in force stays redirected (`L800-5 -> L442-1`, section 7).

Old-code articles still in force are kept by name, with their wording frozen (Ord. 2007-329 art. 13, Décret 2008-244
art. 10). A source that is not on the list, a reference that sits in a part that is not kept, or a kept part that was
repealed later, is `source_not_in_force`: the official data shows it in force by mistake. It is not a drafting fault.

A bare citation (no code named) of an old 3-digit number that is dead in the Code du travail and live in another code
is `ambiguous_code`, unless the official link of the same article says which code it means: a link to the dead Code du
travail article makes it `confirmed_fault`; a link to the other code makes it `wrong_code` (the code name is missing).

## 2. The 11 written redirect clauses

| Clause | In force from | Citing provisions in scope | Targets (code; numbers; repealed on) |
|---|---|---|---|
| Ordonnance n° 2007-329, art. 3 (`JORFTEXT000000465978`) | 2008-05-01 | legislative | Code du travail; `^L\d{3}(?:-\|$)`; 2008-05-01<br>Code du travail; R250-1, R250-2; 2008-05-01 |
| Décret n° 2008-244, art. 3 (`JORFTEXT000018254394`) | 2008-05-01 | regulatory | Code du travail; `^[RD]\d{3}(?:-\|$)`; 2008-05-01<br>Code du travail; `^R351-(?:15-[1-4]\|36-1)$`; 2008-12-31 |
| Ordonnance n° 2010-1307, art. 3 (`JORFTEXT000022990793`) | 2010-12-01 | any | Code du travail; `^L\d{3}(?:-\|$)`; 2010-12-01<br>Code du travail maritime; all articles; 2010-12-01<br>Code du domaine public fluvial et de la navigation intérieure; all articles; 2010-12-01<br>Code des pensions de retraite des marins; `^L`; 2010-12-01 |
| Ordonnance n° 2011-91, art. 3 (`JORFTEXT000023478661`) | 2011-03-01 | any | Code minier; `^\d`; 2011-03-01 |
| Décret n° 2016-1903, art. 3 (`JORFTEXT000033719487`) | 2017-01-01 | regulatory | Code des pensions militaires d'invalidité; `^[RDA]`; 2017-01-01 |
| Ordonnance n° 2020-1733, art. 3 (`JORFTEXT000042754770`) | 2021-05-01 | any | CESEDA; `^L`; 2021-05-01 |
| Décret n° 2021-872, art. 3 (`JORFTEXT000043808633`) | 2021-07-01 | regulatory | Code de la construction et de l'habitation; `^[RD]1\d\d`; 2021-07-01 |
| Ordonnance n° 2023-208, art. 2 (`JORFTEXT000047358025`) | 2023-07-01 | any | Code de l'artisanat; `^\d`; 2023-07-01 |
| Décret n° 2023-1008, art. 3 (`JORFTEXT000048313483`) | 2023-11-01 | regulatory | Code de l'aviation civile; `^(?!R611-[3-6]$)[RD]`; 2023-11-01 |
| Ordonnance n° 2006-346, art. 54 (`JORFTEXT000000639090`) | 2006-03-24 | any | Code civil; `^2\d{3}`; 2006-03-24 |
| Décret n° 2008-522, art. 2 (`JORFTEXT000018897680`) | 2008-06-05 | any | Code de l'organisation judiciaire; `^[RD]`; 2008-06-05 |

Quotes (read in the Journal officiel and in the consolidated text):

- **Ordonnance n° 2007-329, art. 3**: *"Les références contenues dans les dispositions de nature législative à des dispositions abrogées par la présente ordonnance sont remplacées par les références aux dispositions correspondantes du code du travail."*
- **Décret n° 2008-244, art. 3**: *"Les références contenues dans des dispositions de nature réglementaire à des dispositions abrogées par l'article 9 du présent décret sont remplacées par des références aux dispositions correspondantes du code du travail."*
- **Ordonnance n° 2010-1307, art. 3**: *"Les références à des dispositions abrogées par les articles 7 et 8 de la présente ordonnance sont remplacées par les références aux dispositions correspondantes du code des transports."*
- **Ordonnance n° 2011-91, art. 3**: *"Les références à des dispositions abrogées par l'article 17 de la présente ordonnance sont remplacées par les références aux dispositions correspondantes du code minier."*
- **Décret n° 2016-1903, art. 3**: *"Les références contenues dans des dispositions de nature réglementaire à des dispositions abrogées par les articles 5 et 6 de l'ordonnance du 28 décembre 2015 susvisée ou par les articles 4 et 6 du présent décret sont remplacées par les références aux dispositions correspondantes du code des pensions militaires d'invalidité et des victimes de guerre ..."*
- **Ordonnance n° 2020-1733, art. 3**: *"Les références à des dispositions abrogées par la présente ordonnance sont remplacées par les références aux dispositions correspondantes du code de l'entrée et du séjour des étrangers et du droit d'asile dans sa rédaction annexée à la présente ordonnance."*
- **Décret n° 2021-872, art. 3**: *"Sous réserve des dispositions des articles 7 et 8, les références à des dispositions abrogées par le présent décret et par l'ordonnance du 29 janvier 2020 susvisée contenues dans des dispositions de nature réglementaire sont remplacées par les références aux dispositions correspondantes du code de la construction et de l'habitation."*
- **Ordonnance n° 2023-208, art. 2**: *"Les références à des dispositions abrogées par l'article 5 de la présente ordonnance sont remplacées par des références aux dispositions correspondantes du code de l'artisanat, dans sa rédaction annexée à la présente ordonnance."*
- **Décret n° 2023-1008, art. 3**: *"Les références à des dispositions abrogées par le présent décret contenues dans des dispositions de nature réglementaire sont remplacées par les références aux dispositions correspondantes de la sixième partie réglementaire du code des transports dans sa rédaction annexée au présent décret."*
- **Ordonnance n° 2006-346, art. 54**: *"Dans toutes les dispositions législatives et réglementaires en vigueur [...], la référence aux articles du code civil qui font l'objet d'une nouvelle numérotation par la présente ordonnance s'entend des références aux nouveaux numéros résultant de celle-ci."*
- **Décret n° 2008-522, art. 2**: *"Dans tous les textes législatifs ou réglementaires, les références à des dispositions abrogées par l'article 1er sont remplacées par les références correspondantes du code de commerce, du code de l'organisation judiciaire, du code de procédure pénale, du code de la propriété intellectuelle, du code rural et du code de procédure civile issues du présent décret."*

### Rows covered by each clause

| Clause | Rows redirected |
|---|---:|
| Ordonnance n° 2007-329, art. 3 | 21 |
| Décret n° 2008-244, art. 3 | 9 |
| Ordonnance n° 2010-1307, art. 3 | 5 |
| Décret n° 2021-872, art. 3 | 3 |
| Ordonnance n° 2011-91, art. 3 | 3 |
| Décret n° 2023-1008, art. 3 | 2 |
| Ordonnance n° 2023-208, art. 2 | 2 |
| Ordonnance n° 2020-1733, art. 3 | 1 |
| Décret n° 2008-522, art. 2 | 1 |
| **Total** | **47** |

The Décret 2016-1903 clause covers one row, but its new article was repealed later: that row is dead after the
redirect (section 4). The Code civil clause covers no row (rule (c), section 10).

## 3. Old-code sources shown in force by mistake (`source_not_in_force`)

54 rows from 13 sources. `L143-11-6`, `L351-6` and `L742-1-1` are in the table but have no unresolved reference.
`L154-3` has one row and is decided in section 4.

| Old-code source | Why it is not in force (or not for this reference) |
|---|---|
| `L143-11-4` | Not listed in Ord. 2007-329 art. 13 (any version); repealed on 2008-05-01 by art. 12 I. Loi 2008-126 art. 5 changed the old article with effect after that date; art. 17 of the same law put the change in the new code. |
| `L143-11-6` | Not listed in Ord. 2007-329 art. 13 (any version; only L. 143-11-7 and L. 143-11-9 are kept, for seafarers); repealed on 2008-05-01 by art. 12 I. |
| `L212-4-4` | Ord. 2007-329 art. 13 4° kept only 'la deuxième phrase du troisième alinéa'; Ord. 2010-1307 art. 7 9° repealed that sentence on 2010-12-01. |
| `L221-1` | Ord. 2007-329 art. 13 8° kept only 'le second alinéa'; Ord. 2010-1307 art. 7 9° repealed it on 2010-12-01. |
| `L320-4` | Not listed in Ord. 2007-329 art. 13 (any version); created by Loi 2007-1786 art. 16 IV after the ordinance was published and repealed with the old code on 2008-05-01 (art. 12 I covers 'les textes qui l'ont complétée ou modifiée'). |
| `L321-13` | Loi 2006-1770 art. 50 II: 'Les articles L. 321-13 et L. 353-2 du code du travail sont abrogés à compter du 1er janvier 2008.' Ord. 2007-329 art. 13 9° only shields it from the codification repeal and cannot revive it on 2008-05-01. |
| `L321-4-2` | Not listed in Ord. 2007-329 art. 13 (any version, only 9° L. 321-13); repealed on 2008-05-01 by art. 12 I. |
| `L351-14` | Not listed in Ord. 2007-329 art. 13 (only 13° L. 351-13); repealed on 2008-05-01 by art. 12 I. |
| `L351-5-1` | Not listed in Ord. 2007-329 art. 13 (only 13° L. 351-13); created by Loi 2008-126 art. 5 with deferred effect; art. 17 put the rule in the new code (L5422-16). |
| `L351-6` | Not listed in Ord. 2007-329 art. 13 (any version); repealed on 2008-05-01 by art. 12 I. The 2011 version is Loi 2008-126 art. 5, which took effect after the repeal. |
| `L351-8` | Not listed in Ord. 2007-329 art. 13 (only 13° L. 351-13); repealed on 2008-05-01 by art. 12 I. |
| `L742-1-1` | Ord. 2007-329 art. 13 18° kept only its II to IV; Ord. 2010-1307 art. 7 9° repealed them and art. 8 1° confirmed the repeal of the I, on 2010-12-01. |
| `L812-1` | Ord. 2007-329 art. 13 20° kept only 'le douzième alinéa' ('Les modalités de gestion et de répartition de ce versement unique ...'), which cites no Code du travail article; every reference here sits in an alinéa repealed on 2008-05-01 by art. 12 I. |
| `L981-4` | Ord. 2007-329 art. 13 22° kept only 'le deuxième alinéa'; Ord. 2010-1307 art. 7 9° repealed it on 2010-12-01. The text the official data shows in force is the first alinéa, repealed on 2008-05-01. |
| `R364-2` | Décret 2008-244 art. 10 5° kept it only 'en tant qu'il s'applique aux infractions aux dispositions de l'article R. 342-12'; Décret 2010-389 art. 15 repealed that part and deleted 5° on 2010-04-22. |

## 4. Row overrides and the deferred amendment

- `R742-39` (`LEGIARTI000018519010`) -> Code du travail maritime `15-1`: **`confirmed_fault`**. Ord. 2010-1307 art. 3 redirects it to Code des transports L. 5542-6, but Loi 2019-1428 art. 135 repealed L. 5542-6 on 2019-12-27 with no redirect clause: dead after the redirect.
- `R5213-9` (`LEGIARTI000041541598`) -> Code des pensions militaires d'invalidité `D526`: **`confirmed_fault`**. Décret 2016-1903 art. 3 redirects it to CPMIVG D. 614-2, but Décret 2018-894 art. 4 repealed D. 614-2 with no redirect clause: dead after the redirect.
- `L800-5` (`LEGIARTI000006651052`) -> Code du travail `L435-1`: **`confirmed_fault`**. Ord. 2007-329 art. 3 redirects it to L. 2327-1, L. 2327-12 and L. 2327-18 (comité central d'entreprise), but Ord. 2017-1386 art. 1 repealed them on 2018-01-01 with no redirect clause: dead after the redirect.
- `L800-5` (`LEGIARTI000006651052`) -> Code du travail `L435-4`: **`confirmed_fault`**. Ord. 2007-329 art. 3 redirects it to L. 2327-3 to L. 2327-14 (comité central d'entreprise), but Ord. 2017-1386 art. 1 repealed them on 2018-01-01 with no redirect clause: dead after the redirect.
- `L154-3` (`LEGIARTI000006646600`) -> Code du travail `L148-1`: **`source_not_in_force`**. Ord. 2007-329 art. 13 3° keeps 'l'article L. 154-3, en tant qu'il s'applique aux infractions aux dispositions' of L. 148-2 and L. 148-3 only; the penalty for L. 148-1 was repealed on 2008-05-01 by art. 12 I.
- `R6323-18-11-4` (`LEGIARTI000055060582`) -> Code du travail `R6323-18-11-1`: **`not_yet_in_force`**. Partly: Décret 2026-1027 art. 2 I defers only the 2° and 5° of R. 6323-18-11-1 to 2027-01-01. The 1° and 3° cited here are in force since 2026-11-06; the official data shows the whole article deferred.
- `L143-11-7`, version from 2012-01-01: counts from **2008-02-13** for rule (c). Loi n° 2008-126 du 13 février 2008, art. 14 II 3° c), wrote this wording with deferred effect ('au plus tard le 1er janvier 2012'), before Ord. 2007-329 art. 3 took effect on 2008-05-01.
- **12 rows where the mechanical proposal was wrong** (`ROW_OVERRIDES`, class `confirmed_fault`):
  `R7124-19-6 -> L7124-1-5`, `D6113-31 -> D6113-3`, `R3122-15 -> D4624-42`, `R4216-28 -> CCH D141-1` and
  `CCH D141-6`, `R5212-2-3 -> R5212-1`, `R5212-2-4 -> R5212-1`, `R5522-91 -> R5132-34`, `R6332-93 -> R6323-5`,
  `R6332-94 -> R6323-5`, `R6422-6 -> R6412-6` and `R5221-26 -> L313-7`. The article with the same number at another
  level, in another code, or without a hyphen is about another subject, or does not give the rule that the sentence
  names. The reason for each row is in `legal_basis`.
- **Proposals (`replacement`).** AI models read every proposed new article and name against the texts: 38 were
  wrong and 2 unsure. They are corrected or left blank, with the reason in `note`. Two more rows keep their proposal
  and get a warning (`R5312-6`, `R1271-25`).
- **Earlier reading.** [`TRIAGE_RESULTS.csv`](TRIAGE_RESULTS.csv) is an earlier AI reading of an earlier candidate
  list. Some of its proposed articles were rejected in the later reading. The `replacement` column of
  `results/faults.csv` replaces it.

## 5. Name-substitution clauses for renamed bodies (`O1`)

- **Décret n° 2020-1545, art. 28 IX and X 2° (departmental units)** (names: O1_direccte; in force from 2021-04-01;
  only D6275-1, D6275-4, D6275-5, R6275-3, R8122-10): *"les références à "l'unité départementale de la direction
  régionale des entreprises, de la concurrence, de la consommation, du travail et de l'emploi" [...] sont remplacées
  par une référence à la "direction départementale de l'emploi, du travail et des solidarités" ou à la "direction
  départementale de l'emploi, du travail, des solidarités et de la protection des populations"."*
- **Décret n° 2020-1545, art. 28 X** (names: O1_direccte; citing provisions: regulatory; in force from 2021-04-01): *"Dans l'ensemble des dispositions réglementaires en vigueur, à l'exception de l'article 14-1 du décret du 20 août 2003 susvisé, les références : 1° Aux directions régionales des entreprises, de la concurrence, de la consommation, du travail et de l'emploi [...] et à leurs directeurs, sont remplacées par des références, respectivement, aux directions régionales de l'économie, de l'emploi, du travail et des solidarités et à leurs directeurs ;"*
- **Décret n° 2024-606, art. 8 1° (amends this alinéa by name; the consolidated text missed it)** (names: O1_pole_emploi; citing provisions: any; in force from 2024-07-01; only R1235-2): *"au I et aux premier alinéa et 1° du II de l'article R. 1235-2 [...] les mots : « Pôle emploi » sont remplacés par les mots : « l'opérateur France Travail »"*
- **Décret n° 2018-1332, art. 3 II 2° ('les deux occurrences'; the consolidated text missed the second)** (names: O1_cif; citing provisions: any; in force from 2019-01-01; only R6341-22): *"A l'article R. 6341-22, les deux occurrences des mots : « congé individuel de formation » sont remplacées par les mots : « congé de transition professionnelle » et la référence : « R. 6322-10 » est remplacée par la référence : « R. 6323-10-3 »."*

## 6. Results by class

| Class | Rows |
|---|---:|
| `confirmed_fault` | 246 |
| `wrong_level` | 23 |
| `wrong_code` | 5 |
| `typography_fault` | 5 |
| `frozen_holdover` | 13 |
| `redirected_by_law` | 47 |
| `source_not_in_force` | 54 |
| `liens_metadata_rot` | 50 |
| `historical_on_purpose` | 2 |
| `not_yet_in_force` | 2 |
| `outdated_candidate` (`O1`) | 24 |
| `outdated_substituted_by_law` (`O1`) | 41 |
| `decree_candidate` (`D1`) | 4 |
| `weak_decree_candidate` (`D1`) | 10 |
| **Total** | **526** |

**Broken references: 282.** That is 279 rows in the fault classes (246 dead, 23 wrong level, 5 wrong code, 5
typography) plus 3 dead references inside frozen holdovers (`L323-21 -> L323-2`, `R742-21 -> R742-3`,
`D981-4 -> CSS L212-3`: each target was repealed after the wording was frozen). 3 of the 279 sit in old-code articles
still in force (`L800-5` twice, `R742-39`): dead after the redirect. The 10 other frozen holdovers are historical
references and are not counted (`results/KNOWN_LIMITS.md` section 3).

## 7. Landing sweep: where each redirected reference landed on 10 December 2026

Each of the 47 `redirected_by_law` rows was followed through the official `CONCORDE` links, from the repealed article
to the article in force on 10 Dec 2026, through later moves (`TRANSFERE`, renumbering). File:
[`REDIRECT_LANDINGS.csv`](REDIRECT_LANDINGS.csv) (51 rows: the 47 redirected rows and the 4 rows found dead). In
that file, `MOVED -> X` means that the article was renumbered to X, which is in force.

- **44 rows** land only on articles in force on 10 December 2026.
- **1 row** lands in part: `L800-5 -> L442-1` goes to `L3322-1` and `L3322-2` (in force) and to `L3322-3` and
  `L3322-4` (repealed).
- **2 rows** have no `CONCORDE` link and were followed directly in the texts: `L3253-23 -> CDPFNI art. 89` lands on Code des
  transports L. 4122-12 and L. 4122-16; `L800-5 -> L200-5` lands on `R4642-1` / `L4642-1` (disputed, section 10).
- **4 rows are dead after the redirect** and are `confirmed_fault` by a row override with its reason:
  `R742-39 -> Code du travail maritime 15-1` (Code des transports L. 5542-6, repealed 2019-12-27),
  `R5213-9 -> CPMIVG D526` (D. 614-2, repealed by Décret 2018-894), `L800-5 -> L435-1` and `L800-5 -> L435-4`
  (comité central d'entreprise, repealed 2018-01-01 by Ord. 2017-1386).

## 8. Quality checks

### 8.1 Blind reading (80 sampled rows, two AI readings each)

The sample is the seeded sample of `results/PRECISION.md`. Each reading saw the article text and the cited reference,
not our class. It chose one label from: correct reference, dead reference, redirected by a written clause, not a
reference, outdated name, outdated name substituted by a clause, wrong level, typography, source not in force, unclear.

| Sample | Class agrees | Split | Differs |
|---|---:|---:|---:|
| 40 faults (`F01`-`F40`) | 33 | 1 (`F38`) | 6 |
| 40 resolved (`R01`-`R40`) | 36 | 1 (`R08`) | 3 |

Broken or not, with the rule of the count in section 6: 20 of the 40 fault rows count as broken, and both readings
call 19 of them broken. Both readings also call 2 rows dead that we do not count: `F24` and `F34`, old-code articles
with frozen wording. The label list had no label for such a row, so "dead reference" counts as the same class in
the table above. Of the 40 resolved references, both readings call 1 wrong (`R18`).

The rows that differ:
- `F02`, `F03` (DIRECCTE): the readings said "outdated name". Décret 2020-1545 art. 28 X renames the DIRECCTE in all
  regulatory texts in force on 1 April 2021 (section 5), so our class stays.
- `F15` (`L2141-12`): a decree candidate (`D1`), not a reference. The label list had no label for it.
- `F23` (`D5213-93 -> D5313-88`) and `F31` (`L8114-2 -> Code pénal L433-6`): the readings said "typography". We say
  dead and wrong level. All agree that the reference is wrong; only the subtype differs.
- `F36` (`L5424-14 -> Code civil 2101`): both readings said "redirected by a written clause". We keep it a fault
  (rule (c), section 10).
- `R18` (`L7122-3 -> L7122-17`): both readings said "typography". The article exists and is in force, but the decree
  that the text means is in L7122-18. Existence checks cannot see this (`results/KNOWN_LIMITS.md` section 7).
- `R23`, `R30`: links found only in the DILA metadata, and both are DILA errors (`results/KNOWN_LIMITS.md` section 8).

### 8.2 Recall check

30 articles drawn at random from those that contain "article" or "art." (old part not included) were each read in
full twice by AI models (60 readings). The readings list 62 code
references. The pipeline finds all 62 and no other ([`RECALL_SAMPLE.md`](RECALL_SAMPLE.md)).

### 8.3 Lean

The Python mirror of the Lean status rules agrees with the analysis on every row (`tools/generate_lean.py` prints
"Verified 100% agreement"). `tools/audit.sh` builds every Lean file, scans every theorem of the whole environment for
axioms, runs two forgery tests that Lean must reject, and checks `results/faults.csv` against the Lean lists one to
one. A second axiom scan is in `review/AxAudit.lean`.

## 9. Searches for missing clauses

Two large groups of dead references have no redirect clause. For each group, the candidate texts were searched, and
every article of them was read in the *Journal officiel* and in the consolidated version:
- **2017 works-council reform** (73 broken references whose target was repealed on 1 January 2018). 7 texts read (Ord. 2017-1386 to 2017-1389, Ord. 2017-1718, Loi 2018-217,
  Décret 2017-1819). No clause redirects references to the repealed articles. The closest text, Ord. 2017-1386 art.
  9 V, is a reading clause that ran the other way and ended on 31 December 2019. No row of the group is covered.
- **2018 training reform** (42 broken references whose target was repealed on 1 January 2019). 15 texts read (Loi
  2018-771, Loi 2018-1203, Ord. 2019-861 and 12 decrees). No clause. No row of the group is covered.

A last search covered all the broken references whose cited article was repealed. The 75 repealing texts were scanned
for redirect wording, and AI models read each passage found. For cited articles with no repeal link, they read the
version history. This includes 10 rows whose target also left force on 1 January 2018 or 1 January 2019 (repealed, or renumbered
for L. 161-1-1) and is not part of these reforms (CGI 885 O bis, `L6331-54`, and Code de la sécurité sociale L. 144-3, L. 144-5 and L. 161-1-1). No clause covers a listed
row under the rules of section 1.

## 10. Disputed rows

Each row below has a reasoned decision. A court could decide otherwise. Details: `results/KNOWN_LIMITS.md` section 10.
- `R5221-3 -> CESEDA L313-17` (`redirected_by_law`; the two readings split).
- `L5424-14 -> Code civil 2101` (`confirmed_fault`; both blind readings said redirected).
- `L800-5` (old-code article kept for New Caledonia and French Polynesia): we apply Ord. 2007-329 art. 3 to its
  references; two of them are then dead after the redirect.
- `L800-5 -> L200-5` (`redirected_by_law`; the content went to the regulatory part).
- `R5221-26 -> L313-7` (`confirmed_fault`; one reading says that the CESEDA clause already moves it to L. 422-4).
- `D5213-93 -> D5313-88` and `L8114-2 -> Code pénal L433-6`: subtype only.

## 11. What this does not cover

- **A lawyer's review.** None yet.
- **Contradictions between rules.** The pipeline does not look for them.
- **Court decisions.** No case law was read. A court could read a clause more widely or more narrowly.
- **The content of cited articles.** The pipeline checks that a cited article exists and is in force, not that it
  still says what the citing text needs (`results/KNOWN_LIMITS.md` section 7).
- **DILA data outside the checked rows.** The pipeline uses the official data as it is. The checks found DILA errors in
  the rows they read (`results/KNOWN_LIMITS.md` section 9); other rows can hold errors of the same kind.
- **The 24 `outdated_candidate` rows.** The search for name-substitution clauses (section 5) found none that covers
  23 of them, and an AI model read each row once. One row, `R5312-6`, is open: Décret n° 2024-606 art. 8 names its
  *"dernier alinéa"*, and the decree added one more alinéa (see its `note`). No lawyer reviewed them.

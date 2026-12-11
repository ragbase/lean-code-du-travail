# Extraction and Class Precision

Reproducible seeded sample drawn by `python3 tools/precision_sample.py --seed 20261210` from the dataset (`results/faults.csv`: **526** rows; `data/analysis.json.gz` resolved pool: **16,002** rows). Every `source_legiarti` ID below is printed directly from `data/code_du_travail.json.gz` and verified by `tools/precision_sample.py`.

## Summary

AI models read each sampled row blind twice, from the article text, without our class (160 readings in all). No lawyer reviewed these readings. Each reading chose one label: correct reference, dead reference, redirected by a written clause, not a reference, outdated name, outdated name substituted by a clause, wrong level, typography, source not in force, unclear.

| Sample | Size | Faithful to the official data | Same class as ours |
|---|---:|---:|---:|
| Random faults (`F01`-`F40`) | 40 | **40 / 40** | **33 / 40** (1 split) |
| Random resolved (`R01`-`R40`) | 40 | **40 / 40** (38 in the prose, 2 in the DILA links only) | **36 / 40** (1 split) |

Broken or not, with the rule of the README count:
- 20 of the 40 fault rows count as broken. Both readings call 19 of them broken (dead reference, wrong level or typography). The exception is `F36`.
- The 20 other fault rows do not count. Both readings call 2 of them dead: `F24` and `F34`, old-code articles with frozen wording (`frozen_holdover`). The label list had no label for such a row, so "dead reference" counts as the same class in the table above.
- Of the 40 resolved references, both readings call 1 wrong: `R18`.

Classes in the fault sample: `confirmed_fault` 17 (3 of them range endpoints), `redirected_by_law` 6, `outdated_substituted_by_law` 5, `liens_metadata_rot` 4 (DILA XML only, not in the prose), `wrong_level` 3, `frozen_holdover` 2, `source_not_in_force` 1, `outdated_candidate` 1, `weak_decree_candidate` 1.

The rows that differ:
- `F02`, `F03` (DIRECCTE): the readings said "outdated name". Décret 2020-1545 art. 28 X renames the DIRECCTE in all regulatory texts in force on 1 April 2021, so our class `outdated_substituted_by_law` stays.
- `F15` (`L2141-12`): a decree candidate (`D1`), not a reference. The label list had no label for it.
- `F23` (`D5213-93 -> D5313-88`) and `F31` (`L8114-2 -> Code pénal L433-6`): the readings said "typography". We say dead and wrong level. All agree that the reference is wrong; only the subtype differs.
- `F36` (`L5424-14 -> Code civil 2101`): both readings said "redirected by a written clause". We keep it a fault (rule (c), `results/KNOWN_LIMITS.md` section 10).
- `F38`: split (one reading agrees with our class).
- `R18` (`L7122-3 -> L7122-17`): the reference is extracted right, but the law cites the wrong article: the decree it means is in L7122-18 (`results/KNOWN_LIMITS.md` section 7). It is a fault that the existence check cannot see.
- `R23`, `R30`: links found only in the DILA metadata. Both are DILA errors (`results/KNOWN_LIMITS.md` section 8).
- `R08`: split (content drift, `results/KNOWN_LIMITS.md` section 7).

In the tables below, TP means that the row matches the official data and that its lookup status is right. For a row marked LIENS, the reference is in the official link data and not in the article text.

## 40 Random Faults (`F01`-`F40`)

| # | Kind | Class | Source | Target | Ref source | Audit verdict |
|---|---|---|---|---|---|---|
| F01 | `R2_repealed` | `redirected_by_law` | [R4524-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018529642) (`LEGIARTI000018529642`) | Code minier `104-8` | `text` | TP (range endpoint; old Code minier article, redirected by Ordonnance n° 2011-91, art. 3) |
| F02 | `O1_outdated_name` | `outdated_substituted_by_law` | [R4641-17](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033696544) (`LEGIARTI000033696544`) | Code du travail `direction régionale des entreprises, de la co` | `text` | TP (outdated term -> DREETS since 1 Apr 2021; substituted by law: Décret n° 2020-1545, art. 28 X) |
| F03 | `O1_outdated_name` | `outdated_substituted_by_law` | [R2122-47](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000042174953) (`LEGIARTI000042174953`) | Code du travail `direction régionale des entreprises, de la co` | `text` | TP (outdated term -> DREETS since 1 Apr 2021; substituted by law: Décret n° 2020-1545, art. 28 X) |
| F04 | `R2_repealed` | `confirmed_fault` | [R1263-11-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000042168312) (`LEGIARTI000042168312`) | Code du travail `L8112-5` | `both` | TP (confirmed fault) |
| F05 | `R2_repealed` | `liens_metadata_rot` | [L3123-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033020061) (`LEGIARTI000033020061`) | Code du travail `L3123-14-1` | `LIENS` | TP as LIENS rot (absent from prose; DILA XML only) |
| F06 | `R3_wrong_level` | `wrong_level` | [R5134-21](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049816200) (`LEGIARTI000049816200`) | Code du travail `D5134-14` | `text` | TP (wrong level -> R5134-14) |
| F07 | `R2_repealed` | `confirmed_fault` | [R4741-1-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000031818112) (`LEGIARTI000031818112`) | Code du travail `D4161-1-1` | `both` | TP (confirmed fault) |
| F08 | `R2_repealed` | `confirmed_fault` | [R4121-1-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000031818152) (`LEGIARTI000031818152`) | Code du travail `L4161-2` | `text` | TP (confirmed fault) |
| F09 | `R2_repealed` | `confirmed_fault` | [L1271-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006901403) (`LEGIARTI000006901403`) | Code du travail `L1271-9` | `both` | TP (confirmed fault) |
| F10 | `R2_repealed` | `confirmed_fault` | [R6332-93](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037387850) (`LEGIARTI000037387850`) | Code du travail `R6332-22-5` | `text` | TP (confirmed fault, range endpoint) |
| F11 | `R2_repealed` | `confirmed_fault` | [L2232-12](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000035652760) (`LEGIARTI000035652760`) | Code du travail `L2314-18-1` | `text` | TP (confirmed fault, range endpoint) |
| F12 | `R2_repealed` | `source_not_in_force` | [L321-4-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018124959) (`LEGIARTI000018124959`) | Code du travail `L933-4` | `both` | TP (source not in force: Ord. 2007-329 art. 13 does not keep L321-4-2, its 9° keeps L. 321-13; repealed on 2008-05-01 by art. 12 I) |
| F13 | `O1_outdated_name` | `outdated_candidate` | [L1521-2-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000036261425) (`LEGIARTI000036261425`) | Code du travail `direction régionale des entreprises, de la co` | `text` | TP (outdated term -> DREETS (since 1 Apr 2021)) |
| F14 | `R2_repealed` | `confirmed_fault` | [D5134-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018526705) (`LEGIARTI000018526705`) | Code du travail `L5134-3` | `both` | TP (confirmed fault) |
| F15 | `D1_missing_decree_chapter` | `weak_decree_candidate` | [L2141-12](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006901613) (`LEGIARTI000006901613`) | Code du travail `R/D 2141-*` | `text` | TP as weak D1 candidate (wider 'présent titre' scope) |
| F16 | `R2_repealed` | `confirmed_fault` | [D5213-91](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033730551) (`LEGIARTI000033730551`) | Code du travail `L323-8-6-1` | `both` | TP (confirmed fault: target repealed 2020-01-01, so no redirect clause covers it) |
| F17 | `R2_repealed` | `confirmed_fault` | [R1221-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000024214311) (`LEGIARTI000024214311`) | Code rural et de la pêche maritime `R741-2` | `both` | TP (confirmed fault) |
| F18 | `O1_outdated_name` | `outdated_substituted_by_law` | [R2122-17](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049762099) (`LEGIARTI000049762099`) | Code du travail `direction régionale des entreprises, de la co` | `text` | TP (outdated term -> DREETS since 1 Apr 2021; substituted by law: Décret n° 2020-1545, art. 28 X) |
| F19 | `R2_repealed` | `confirmed_fault` | [L1254-31](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000030436649) (`LEGIARTI000030436649`) | Code du travail `L6322-63` | `both` | TP (confirmed fault) |
| F20 | `R2_repealed` | `liens_metadata_rot` | [R5426-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038033006) (`LEGIARTI000038033006`) | Code du travail `R5426-5` | `LIENS` | TP as LIENS rot (absent from prose; DILA XML only) |
| F21 | `R2_repealed` | `redirected_by_law` | [R742-39](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018519010) (`LEGIARTI000018519010`) | Code du travail `R320-5` | `text` | TP (pre-2008 / old part, Décret n° 2008-244, art. 3) |
| F22 | `O1_outdated_name` | `outdated_substituted_by_law` | [R23-112-15](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039624985) (`LEGIARTI000039624985`) | Code du travail `direction régionale des entreprises, de la co` | `text` | TP (outdated term -> DREETS since 1 Apr 2021; substituted by law: Décret n° 2020-1545, art. 28 X) |
| F23 | `R1_missing` | `confirmed_fault` | [D5213-93](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033730547) (`LEGIARTI000033730547`) | Code du travail `D5313-88` | `text` | TP (confirmed fault) |
| F24 | `R2_repealed` | `frozen_holdover` | [R742-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018519023) (`LEGIARTI000018519023`) | Code du travail `L523-1` | `both` | TP as frozen holdover (Décret 2008-244 art. 10; a regulatory text citing an old `L` article is covered by no redirect clause) |
| F25 | `R2_repealed` | `redirected_by_law` | [R742-39](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018519010) (`LEGIARTI000018519010`) | Code du travail maritime `11` | `text` | TP (target in the Code du travail maritime, repealed 2010-12-01; redirected by Ordonnance n° 2010-1307, art. 3; landing in `review/REDIRECT_LANDINGS.csv`) |
| F26 | `R2_repealed` | `confirmed_fault` | [R5141-12](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034728034) (`LEGIARTI000034728034`) | Code de la sécurité sociale `L161-1-1` | `both` | TP (confirmed fault) |
| F27 | `R3_wrong_level` | `wrong_level` | [R7122-16](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049816490) (`LEGIARTI000049816490`) | Code du travail `R4622-1` | `text` | TP (wrong level -> D4622-1) |
| F28 | `R2_repealed` | `confirmed_fault` | [R3262-46](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018533419) (`LEGIARTI000018533419`) | Code du travail `R3262-20` | `both` | TP (confirmed fault) |
| F29 | `R3_wrong_level` | `redirected_by_law` | [R3326-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039344704) (`LEGIARTI000039344704`) | Code de l'organisation judiciaire `R311-1` | `both` | TP (old Code de l'organisation judiciaire article; redirected by Décret n° 2008-522, art. 2; landing in `review/REDIRECT_LANDINGS.csv`) |
| F30 | `R2_repealed` | `confirmed_fault` | [R5141-12](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034728034) (`LEGIARTI000034728034`) | Code du travail `R5141-11` | `both` | TP (confirmed fault) |
| F31 | `R3_wrong_level` | `wrong_level` | [L8114-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033025122) (`LEGIARTI000033025122`) | Code pénal `L433-6` | `text` | TP (wrong level -> 433-6) |
| F32 | `R2_repealed` | `confirmed_fault` | [D1442-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034545777) (`LEGIARTI000034545777`) | Code du travail `L6322-9` | `text` | TP (confirmed fault, range endpoint) |
| F33 | `R2_repealed` | `liens_metadata_rot` | [R6232-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039355479) (`LEGIARTI000039355479`) | Code du travail `R6233-27` | `LIENS` | TP as LIENS rot (absent from prose; DILA XML only) |
| F34 | `R2_repealed` | `frozen_holdover` | [R713-14](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018519056) (`LEGIARTI000018519056`) | Code du travail `L435-4` | `text` | TP as frozen holdover (Décret 2008-244 art. 10; a regulatory text citing an old `L` article is covered by no redirect clause) |
| F35 | `R2_repealed` | `redirected_by_law` | [L800-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006651052) (`LEGIARTI000006651052`) | Code du travail `L443-1` | `both` | TP (pre-2008 / old part, Ordonnance n° 2007-329, art. 3) |
| F36 | `R2_repealed` | `confirmed_fault` | [L5424-14](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006903893) (`LEGIARTI000006903893`) | Code civil `2101` | `both` | TP (confirmed fault) |
| F37 | `R2_repealed` | `redirected_by_law` | [L143-11-7](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018124885) (`LEGIARTI000018124885`) | Code du travail `L742-6` | `both` | TP (old-code article kept by Ord. 2007-329 art. 13; target repealed 2010-12-01; redirected by Ordonnance n° 2010-1307, art. 3; landing in `review/REDIRECT_LANDINGS.csv`) |
| F38 | `O1_outdated_name` | `outdated_substituted_by_law` | [R2122-48](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041996125) (`LEGIARTI000041996125`) | Code du travail `direction régionale des entreprises, de la co` | `text` | TP (outdated term -> DREETS since 1 Apr 2021; substituted by law: Décret n° 2020-1545, art. 28 X) |
| F39 | `R2_repealed` | `confirmed_fault` | [R2362-18](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039347804) (`LEGIARTI000039347804`) | Code du travail `R2324-24` | `both` | TP (confirmed fault) |
| F40 | `R2_repealed` | `liens_metadata_rot` | [R6232-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000039355479) (`LEGIARTI000039355479`) | Code du travail `R6232-7` | `LIENS` | TP as LIENS rot (absent from prose; DILA XML only) |

## 40 Random Resolved References (`R01`-`R40`)

| # | Source | Target | Ref source | Resolution | Audit verdict |
|---|---|---|---|---|---|
| R01 | [D6222-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041770341) (`LEGIARTI000041770341`) | Code du travail `L6222-18` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R02 | [L2321-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000036262567) (`LEGIARTI000036262567`) | Code du travail `L2321-2` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R03 | [L1153-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037389712) (`LEGIARTI000037389712`) | Code du travail `L1153-2` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R04 | [R6226-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041771529) (`LEGIARTI000041771529`) | Code du travail `L6225-4` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R05 | [L6131-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048711113) (`LEGIARTI000048711113`) | Code du travail `L6331-3` | `text` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R06 | [D1251-32](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018537314) (`LEGIARTI000018537314`) | Code du travail `L1251-59` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R07 | [L5151-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054703452) (`LEGIARTI000054703452`) | Code de la santé publique `L3132-1` | `both` | `explicit` | TP (verified in prose & bound to right code) |
| R08 | [L6331-65](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000028697948) (`LEGIARTI000028697948`) | Code du travail `L6331-1` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R09 | [L6113-6-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054318232) (`LEGIARTI000054318232`) | Code pénal `226-13` | `both` | `explicit` | TP (verified in prose & bound to right code) |
| R10 | [L5411-5-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048583229) (`LEGIARTI000048583229`) | Code du travail `L5411-1` | `text` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R11 | [L6323-8](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000048590252) (`LEGIARTI000048590252`) | Code du travail `L6351-1` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R12 | [L1255-14](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000054140190) (`LEGIARTI000054140190`) | Code du travail `L1254-11` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R13 | [L1238-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000035652862) (`LEGIARTI000035652862`) | Code du travail `L1233-29` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R14 | [D1272-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038251781) (`LEGIARTI000038251781`) | Code du travail `R1234-9` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R15 | [D6341-24-6](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043461410) (`LEGIARTI000043461410`) | Code du travail `R6341-32-1` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R16 | [R4532-95](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034670050) (`LEGIARTI000034670050`) | Code du travail `L4532-16` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R17 | [L1142-9](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044605442) (`LEGIARTI000044605442`) | Code du travail `L1142-8` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R18 | [L7122-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038723890) (`LEGIARTI000038723890`) | Code du travail `L7122-17` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R19 | [L2331-3](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000035652844) (`LEGIARTI000035652844`) | Code du travail `L2331-1` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R20 | [D6123-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053790106) (`LEGIARTI000053790106`) | Code du travail `R6123-3` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R21 | [L7211-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006904674) (`LEGIARTI000006904674`) | Code du travail `L7211-2` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R22 | [D6323-19-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041541581) (`LEGIARTI000041541581`) | Code du travail `D6323-21-2` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R23 | [R5141-28](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018526227) (`LEGIARTI000018526227`) | Code du travail `R5141-3` | `LIENS` | `legi_lien` | TP as LIENS-only XML artifact (prose cites L. 5141-3; R5141-3 live) |
| R24 | [L3314-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000038589716) (`LEGIARTI000038589716`) | Code du travail `L3315-3` | `text` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R25 | [D3324-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018533264) (`LEGIARTI000018533264`) | Code du travail `D3324-10` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R26 | [R7343-89](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000046322163) (`LEGIARTI000046322163`) | Code du travail `L7343-34` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R27 | [L6331-53](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045178361) (`LEGIARTI000045178361`) | Code du travail `L6313-1` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R28 | [D3345-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000046816584) (`LEGIARTI000046816584`) | Code du travail `D2231-5` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R29 | [L7343-13](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000043405447) (`LEGIARTI000043405447`) | Code du travail `L7345-1` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R30 | [R7123-33](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018521558) (`LEGIARTI000018521558`) | Code du travail `L7123-32` | `LIENS` | `legi_lien` | TP as LIENS-only XML artifact (prose cites R. 7123-32; L7123-32 live) |
| R31 | [D5316-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049776770) (`LEGIARTI000049776770`) | Code du travail `D5316-2` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R32 | [R2623-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018534706) (`LEGIARTI000018534706`) | Code du travail `L2623-1` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R33 | [R3332-13-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000031588636) (`LEGIARTI000031588636`) | Code monétaire et financier `L214-163` | `both` | `anaphora_meme` | TP (verified in prose & bound to right code) |
| R34 | [L1322-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000035653113) (`LEGIARTI000035653113`) | Code du travail `L1321-1` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R35 | [L3343-1](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006903115) (`LEGIARTI000006903115`) | Code du travail `L3332-13` | `text` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R36 | [R1262-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034651898) (`LEGIARTI000034651898`) | Code rural et de la pêche maritime `D751-93` | `both` | `explicit` | TP (verified in prose & bound to right code) |
| R37 | [D7343-75](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049781944) (`LEGIARTI000049781944`) | Code du travail `L7343-12` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R38 | [R4532-93](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018529374) (`LEGIARTI000018529374`) | Code du travail `R4532-81` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R39 | [L6235-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000046781514) (`LEGIARTI000046781514`) | Code du travail `L6227-5` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |
| R40 | [R6332-40](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000047522635) (`LEGIARTI000047522635`) | Code du travail `L4823-1` | `both` | `implicit_cdt` | TP (verified in prose & bound to right code) |

## Reproducibility

To verify every ID and re-read the exact sample:
```bash
python3 tools/precision_sample.py --seed 20261210 --show-text
```

# Recall check: 30 articles read in full

Thirty articles were drawn at random from the 6,957 articles in force whose text contains the word "article" or
"art." (old part not included). The rule below also leaves out 5 modern articles under the heading
"Conditions d'ancienneté" and keeps one stale duplicate version of `R5221-22`. AI models read each one in full, two readings each, without the pipeline output. Each reading listed every reference to an article of a code. No lawyer reviewed the readings.
The table compares the union of the two readings with what `tools/analyze.py` finds in the article text.

The draw, on the `articles` list of `data/code_du_travail.json.gz` (same seed as the precision sample):

```python
live = [a for a in articles if (a["date_debut"] or "") <= "2026-12-10" < (a["date_fin"] or "2999-01-01")
        and a["etat"] not in ("ANNULE", "MODIFIE_MORT_NE")]
cand = [a for a in live if re.search(r"\barticles?\b|\bart\.", a["text"] or "", re.I)
        and "ancienne" not in str(a["section_path"])]
random.seed(20261210)
sample = random.sample(cand, 30)
```

| # | Article | References listed by the readings | Pipeline |
|---:|---|---|---|
| 1 | [`R7345-7`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000047321611) | `L7343-1`, `R7345-1` | all found, no other |
| 2 | [`R3262-15`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000021926385) | `L3262-2` | all found, no other |
| 3 | [`L3332-4`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000035652715) | `L3322-6` | all found, no other |
| 4 | [`R1441-5`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033231501) | `R1441-3`, `R1441-4` | all found, no other |
| 5 | [`R1263-11-1`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000042168312) | `L1262-2-1`, `L1263-3`, `L8112-1`, `L8112-5` | all found, no other |
| 6 | [`L2411-16`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006902310) | Code de commerce `L662-4` | all found, no other |
| 7 | [`R5132-10-11`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000028650423) | `R5132-10-10` | all found, no other |
| 8 | [`L1233-27`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000035643913) | `L1233-26`, `L1233-28` | all found, no other |
| 9 | [`L7123-27`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000031927706) | `L7123-2-1` | all found, no other |
| 10 | [`L4143-1`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000035653083) | Code de l'environnement `L515-36`, `L4142-2`, `L4142-3`, Code minier `L211-2` | all found, no other |
| 11 | [`L3244-2`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006902868) | `L3244-1` | all found, no other |
| 12 | [`D6323-5`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000051926783) | `L6323-20`, `L6323-6`, `L6333-5`, `L6351-1`, `R6412-1` | all found, no other |
| 13 | [`R6523-18`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000041611706) | `R6123-3` | all found, no other |
| 14 | [`L5422-6`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006903828) | `L5422-20` | all found, no other |
| 15 | [`R3142-31`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033509579) | `L3142-45` | all found, no other |
| 16 | [`R5311-3-6`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000053718958) | `L5311-7`, `R5311-45` | all found, no other |
| 17 | [`L1132-3-3`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045391816) | `L1121-2` | all found, no other |
| 18 | [`R4523-10`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000036484080) | `R4523-11` | all found, no other |
| 19 | [`R4641-20`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033696735) | `R4641-19` | all found, no other |
| 20 | [`R5311-33`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049752246) | `R5311-32` | all found, no other |
| 21 | [`R5134-51`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000026566016) | `L5134-69` | all found, no other |
| 22 | [`L1244-2-1`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000034504613) | `L1244-2` | all found, no other |
| 23 | [`R*2122-1`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000019759985) | `L2122-11` | all found, no other |
| 24 | [`R3165-6`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018533998) | `L3164-8` | all found, no other |
| 25 | [`R6321-4`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037890246) | `L6321-6` | all found, no other |
| 26 | [`R4222-14`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018532310) | `R4222-10`, `R4412-149`, `R4412-150` | all found, no other |
| 27 | [`D4133-1`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000028718004) | `L4133-1` | all found, no other |
| 28 | [`R2152-10`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000030730098) | `L2152-2` | all found, no other |
| 29 | [`R3262-46`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000018533419) | `L3262-2`, `L3262-3`, `L3262-5`, `R3262-1`, `R3262-11`, `R3262-16`, `R3262-17`, `R3262-2`, `R3262-20`, `R3262-25`, `R3262-33`, `R3262-35`, `R3262-36`, `R3262-37`, `R3262-39`, `R3262-4` | all found, no other |
| 30 | [`R8254-11`](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049999085) | `L8254-2`, `R8252-8` | all found, no other |

Result: 30 articles, 62 references listed, 62 found by the pipeline, 0 found by the pipeline and not listed.

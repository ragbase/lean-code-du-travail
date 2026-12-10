# Decree candidates (D1)

The D1 rule is mechanical: an `L` article asks for a decree, the chapter has no live `R` or `D` article, and no live
`R` or `D` article cites it. Each candidate was then checked against the texts on Légifrance.

| L article | Rule output | Verdict | Evidence (short) |
|---|---|---|---|
| L1224-4 | decree_candidate | **decree missing** | Two-reader check (`TRIAGE_RESULTS.csv`). No implementing text found. |
| L6356-7 | decree_candidate | **decree missing** | Two-reader check (`TRIAGE_RESULTS.csv`). |
| L6423-2 | decree_candidate | **decree missing** | Two-reader check (`TRIAGE_RESULTS.csv`). |
| L5333-2 | decree_candidate | no decree needed | L5333-1 works alone: it applies the control procedure of art. L. 511-5 of the Code de la consommation. The clause is a copy of old L. 311-12 ("en tant que de besoin"). |
| L2233-1 | *not output (filtered)* | **decree missing** | "établissements publics déterminés par décret" (third group): the only designation (chambres de commerce et d'industrie: décret n° 2005-684, art. 1, then Code de commerce art. D711-5) was repealed on 11 Dec 2019. No decree in force names these bodies. |
| 10 weak candidates | weak_decree_candidate | 7 have the decree elsewhere; 3 not checked | Weak candidates are not findings. |

Result: **4 decrees really missing** (L1224-4, L2233-1, L6356-7, L6423-2).

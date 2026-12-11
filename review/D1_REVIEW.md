# Decree candidates (D1)

The D1 rule is mechanical: an `L` article asks for a decree, the chapter has no live `R` or `D` article, and no live
`R` or `D` article cites it. The rule gives 4 strong and 10 weak candidates. AI models then read 11 of these 14
against the texts on Légifrance, and also `L2233-1`, which the rule does not output. Three weak candidates
(`L2141-12`, `L5331-6`, `L7411-2`) were not checked. **No lawyer has reviewed these readings.**

| L article | Rule output | What we found | Evidence (short) |
|---|---|---|---|
| `L6356-7` | decree_candidate | **No decree; one is needed** | The chapter is in force since 27 June 2026 (Loi 2026-534). No `R` or `D` article 6356 exists. No text names the authority that gives the fine. The decree may not be published yet. |
| `L1224-4` | decree_candidate | No decree found; it may not be needed | No implementing text found. `L1224-1` and `L1224-2` are complete rules. |
| `L6423-2` | decree_candidate | No dedicated decree in force; unsure | The decree existed (`R6423-5`) and was repealed on 29 December 2023. `R6411-3` and `R6411-5` cover a part of the task. |
| `L2233-1` | *not output (filtered)* | No decree in force; small effect | "établissements publics déterminés par décret" (third group): the only designation (chambres de commerce et d'industrie: décret n° 2005-684, art. 1, then Code de commerce art. D711-5) was repealed on 11 December 2019. `L2211-1` already applies this book to public bodies with staff under private law. |
| `L5333-2` | decree_candidate | No decree needed | `L5333-1` works alone: it applies the control procedure of art. L. 511-5 of the Code de la consommation. The clause is a copy of old `L. 311-12` ("en tant que de besoin"). |
| 10 weak candidates | weak_decree_candidate | 7 have the decree elsewhere; 3 not checked | The 7 checked are not findings. The 3 others are not checked. |

Result: for **4 articles** we found no dedicated decree in force (`L1224-4`, `L2233-1`, `L6356-7`, `L6423-2`). Treat them as
possible gaps. Only `L6356-7` clearly needs a decree.

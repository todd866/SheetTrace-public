# Where wrong numbers end up, and how to catch them

A wrong number in one table can be copied into a review and then into a guideline. The first table shows where some of the numbers in this repository went. The second lists quick checks that catch most errors of this kind.

## Where they went

| Wrong number | Who repeated it |
|---|---|
| [ST-093](../findings/ST-093.md): an odds ratio of 0.04 for masks, from a table where the interval and p-value contradict each other in five of 19 rows | WHO's [infection control guideline](https://iris.who.int/handle/10665/375200), December 2023, page 153. The low end of its range, 0.04 to 0.86, matches this number. WHO relies mainly on two trials, so its advice may well stand |
| [ST-020](../findings/ST-020.md): a 1.8% clot-risk threshold in the 2020 CHEST guideline. It counts bleeding from the first hospital dose as bleeding after discharge | The American Society of Hematology guidelines quote it in [2021](https://doi.org/10.1182/bloodadvances.2021005945) and [2025](https://doi.org/10.1182/bloodadvances.2024014219) when they describe other groups' advice. We saw no sign that their own advice rests on it |
| [ST-010](../findings/ST-010.md): the abstract says two COVID-19 treatments beat one (hazard ratio 0.06). That number compares two treatments with none | A [2025 cohort study](https://doi.org/10.1007/s40121-025-01231-1) cites the paper for a benefit of two over one. It quotes a different comparison, 11% against 38% getting worse, which was not significant (p = 0.119) |
| [ST-042](../findings/ST-042.md): vitamin D and COVID-19 deaths, risk ratio 0.56, with one trial counted twice. Counted once, at day 28, it is 0.61 (0.34 to 1.10). At day 14 it is 0.40 (0.18 to 0.88) | A [2025 review of reviews](https://doi.org/10.3389/fnut.2025.1559471) |
| [ST-041](../findings/ST-041.md): vitamin D and intensive care, risk ratio 0.35, with one hospital group counted twice. Counted once, it is 0.37, and the trials alone show no clear benefit | A [2023 review of reviews](https://doi.org/10.3390/antiox12020247) |
| [ST-123](../findings/ST-123.md): Long COVID in 18% of survivors. The review's own numbers give about 35%, but do not use that either: at least seven of its 14 study values do not match the studies | A [2026 review](https://doi.org/10.3389/fphys.2026.1734890) gives 18.0% as the global figure |
| [ST-045](../findings/ST-045.md): three pooled results that include a retracted study | A [2023 review](https://doi.org/10.1016/j.repc.2022.02.014) lists all three and does not mention the retraction |
| [ST-001](../findings/ST-001.md): 62 students, of whom 15 are copies | Two pooled analyses, in [2022](https://doi.org/10.2196/36423) and [2023](https://doi.org/10.1016/j.resplu.2023.100439), count all 62 |

## Quick checks

Many errors here follow one of these patterns. Each check needs only the paper, its sources or its posted data.

| What goes wrong | Check | Seen in |
|---|---|---|
| **In a review:** the same patients count twice | List the included studies by hospital and dates. Look for a preprint beside its journal version, and for early and late reports of one trial | [ST-041](../findings/ST-041.md), [ST-042](../findings/ST-042.md), [ST-089](../findings/ST-089.md) |
| A number is copied wrongly from its source | Open the source of each study with a large weight. Compare events, group size and outcome | [ST-013](../findings/ST-013.md): the result comes back exactly if the whole control arm is used for a subgroup. [ST-028](../findings/ST-028.md): percentages entered as patients. [ST-038](../findings/ST-038.md): deaths entered as intensive care admissions |
| One study carries the claim | Read that study | [ST-092](../findings/ST-092.md): a COVID-19 vaccine claim rests on a flu vaccine trial that ended in March 2019. [ST-034](../findings/ST-034.md): two hospital cabins count as 408 separate patients |
| A retracted study is still included | Look up every DOI for a retraction before you submit | [ST-045](../findings/ST-045.md) |
| **In the results:** the abstract differs from the tables | Find each number in a table, with its comparison group | [ST-010](../findings/ST-010.md), [ST-027](../findings/ST-027.md), [ST-084](../findings/ST-084.md) |
| The false-positive rate is printed as specificity | Rebuild the two-by-two table. Specificity is the share of people without the disease who test negative | [ST-154](../findings/ST-154.md): 68% should be 32%. [ST-054](../findings/ST-054.md), [ST-153](../findings/ST-153.md) |
| Predictive values belong to the wrong side of the cut-off | If a test is useful, the outcome is more common among positives than overall | [ST-151](../findings/ST-151.md): 2.2% printed, 29.6% correct, 13.5% overall. [ST-152](../findings/ST-152.md) |
| An estimate and its interval disagree | The estimate lies inside its interval. P is below 0.05 only when the 95% interval of a ratio leaves out 1 | [ST-004](../findings/ST-004.md), [ST-087](../findings/ST-087.md), [ST-094](../findings/ST-094.md) |
| A row is swapped with, or copied from, its neighbour | Recalculate the odds ratio or p-value from the counts, and check that groups add to the total. Compare each row with the ones next to it | [ST-137](../findings/ST-137.md): deaths repeat the row above. [ST-132](../findings/ST-132.md), [ST-146](../findings/ST-146.md) |
| A pooled result does not fit its own parts | It should lie inside, or very close to, the range the paper gives when each study is left out in turn | [ST-123](../findings/ST-123.md): 18.0% against 34.6 to 36.9% |
| Counting starts on the wrong day | Check when the source started its clock | [ST-020](../findings/ST-020.md): bleeds in hospital counted as bleeds after discharge |
| Groups do not add up | Add them | [ST-097](../findings/ST-097.md): 341 deaths needed, 318 reported. [ST-121](../findings/ST-121.md), [ST-118](../findings/ST-118.md) |
| **In data and pictures:** rows are entered twice | Count [copied rows, and look for copied runs of decimals](../METHODS.md) | [ST-063](../findings/ST-063.md), [ST-065](../findings/ST-065.md), [ST-026](../findings/ST-026.md) |
| Repeat measurements count as people | Compare the number tested with the number of participants | [ST-021](../findings/ST-021.md): 294 cough scores from 21 people |
| One picture has two captions | Put all the figures side by side | [ST-142](../findings/ST-142.md), [ST-068](../findings/ST-068.md), [ST-145](../findings/ST-145.md) |
| Numbers fit another study, not this one | Search the web, in quotation marks, for one odds ratio with its interval or an unusual count with its percentage | [ST-050](../findings/ST-050.md), [ST-052](../findings/ST-052.md), [ST-096](../findings/ST-096.md) |

A mismatch is a reason to ask, not proof of a cause. Some of ours had an ordinary explanation. They are at the end of [all findings](../findings/README.md).

The Python files in this folder are shared by the finding checks.

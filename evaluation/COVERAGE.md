# Which posted results include a statistical comparison?

Earlier work found a large difference in [which schedules were listed as primary](SELECTION.md). Does that difference carry over to the statistical analyses a reader can retrieve?

On 21 December 2026 we applied a plan written before calculating this contrast. From 10,289 literature-linked registry records, 701 were randomized parallel interventional studies with posted results. We required two groups with numeric measurements in the same category and a primary or secondary outcome. The [schedule classifier](schedules.py) recognized 835 fixed and 172 multiple-time entries from titles and time frames. It left 3,991 unclassified.

For each trial with both types we measured the proportion of entries with a nonempty analysis record in each type and averaged those proportions equally across trials. The strict check requires both group IDs and a p-value field or two numeric confidence limits. For the matched analysis, we first averaged across comparable strata within each trial.

| Comparison | Trials | Fixed | Multiple | Higher for fixed / tied / lower |
|---|---:|---:|---:|---:|
| Any structured analysis | 39 | 23.1% | 16.7% | 6 / 31 / 2 |
| Strict | 39 | 20.5% | 16.7% | 5 / 32 / 2 |
| Same priority and parameter type, either rule | 22 | 19.7% | 22.7% | 0 / 21 / 1 |
| Identical outcome title, either rule | 2 | 0% | 0% | 0 / 2 / 0 |

Only one of 22 trials in the matched analysis contributed a nonzero difference. The identical-title comparison fell below our 20-trial feasibility threshold. This sample provides little support for preferential recording of single-time analyses. The registry history endpoint was unavailable. These are contemporary entries, so they cannot establish whether investigators omitted planned tests.

## Checking the schedule labels against actual rows

All [40 previously selected outcomes](TRAJECTORIES.md) have means at multiple visits. The wording rule recognised just ten as profiles. It called two fixed and left 28 unclassified. The two fixed labels came from [NCT04868890](https://clinicaltrials.gov/study/NCT04868890?tab=results) and [NCT05489770](https://clinicaltrials.gov/study/NCT05489770?tab=results). The earlier priority comparison should be interpreted as a result about wording. This selected series cannot establish classifier accuracy across the full registry.

Five of 40 had structured analyses. Three specify visits in their comparison descriptions ([days 4 and 10](https://clinicaltrials.gov/study/NCT04486313?tab=results), [days 3, 5 and 7](https://clinicaltrials.gov/study/NCT04709835?tab=results), [weeks 5, 10 and 15](https://clinicaltrials.gov/study/NCT05576662?tab=results)). One [lists a two-way ANOVA](https://clinicaltrials.gov/study/NCT04824365?tab=results). The fifth gives [one t-test for four visits](../findings/ST-023.md). One model can legitimately cover many visits. An empty field alone says nothing about analyses elsewhere.

[Classifier and aggregation](coverage.py) · [Exact within-trial proportions](coverage_counts.json). The denominators in the ledger are reduced fractions. They preserve the comparisons but cannot reconstruct the original number of outcomes.

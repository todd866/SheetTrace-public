# What can a reader recover from a series of group means?

## Exploratory analysis plan

21 December 2026 UTC. Scope and rules recorded after inspecting the AER002 example and the frequency of registry result types, before computing the cohort contrasts. This is a secondary analysis of a literature-linked registry sample. It includes trials referenced by papers in the COVID search, including studies outside COVID care.

Use posted ClinicalTrials.gov results for interventional trials with randomised parallel allocation. Restrict to two-group arithmetic mean outcomes for which **every** reported class is a single visit with a named day, week, month or hour and a pair of finite estimates. Require unique times on a common scale, at least two strictly positive elapsed visits, one unlabelled category per visit, stable group identifiers and complete pairs. Discard zero-time visits. Reject ranges, mixed units, baseline labels without a number, pooled outcomes across different instruments or populations when recognised and incomplete panels. This restrictive screen misses many legitimate repeated measurements. The registry labels alone cannot establish metric equivalence, follow-up completeness or comparable exposure.

Choose the first qualifying outcome per trial in registry order, preferring primary to secondary to other. Count opposing signs of the first and last group differences, endpoint ties and same signs. Also count opposing signs anywhere in each series. These are descriptive checks of order, invariant to swapping the two groups. Opposing signs might result entirely from noise, attrition or rounding. They do not establish a changing treatment effect. Report the subset with primary outcomes separately. Repeat using a margin of 0.1 pooled root mean square standard deviations at each extreme, restricted to outcomes reporting positive group standard deviations at both visits.

For the separate subset with marginal standard errors in both groups at both endpoints, illustrate the effect of missing covariance. Under independent arms and a normal approximation, compare 95% intervals for the change in the between-group difference under correlations 0 and 0.8 between each arm's estimated means across visits. These are hypothetical sensitivity checks, not estimates of the true correlation or tests of the registered hypothesis. Avoid pooling outcomes across scales. Retain only aggregate results for publication. Audit eligibility errors before interpreting the findings.

## Results

The Hetzner scan on 21 December 2026 UTC used 10,289 cached registrations. Of 1,104 with posted results, 701 met the randomised parallel interventional screen. Only 41 had a mean series meeting our format rules. We inspected their arm and outcome labels. One compared different cohorts receiving different vaccines and immunosuppression regimens ([NCT05000216](https://clinicaltrials.gov/study/NCT05000216?tab=results)). We excluded that comparison. Before exclusion 11 of 41 had opposite signs at the two ends and 18 changed order at least once.

| Selected outcome | Trials | Opposite signs at first and last visits | At least one endpoint tied | Same nonzero sign at both ends | Both signs somewhere in the series |
|---|---:|---:|---:|---:|---:|
| Primary | 5 | 0 | 0 | 5 | 2 |
| Secondary | 32 | 10 | 3 | 19 | 15 |
| Other prespecified | 3 | 0 | 1 | 2 | 0 |
| All | 40 | 10 | 4 | 26 | 17 |

A sign refers to the order of the printed group means. It says nothing by itself about clinical importance. Only **one of 27** series with positive endpoint standard deviations changed order with both gaps exceeding our 0.1 standard deviation margin. In [that trial](https://clinicaltrials.gov/study/NCT04932941?tab=results), mean changes on an ordinal scale differed by just 0.1 points in each direction at the two ends, the same size as the display increment. No primary outcome in this small set reversed its endpoint order. The narrow screen selects a particular reporting format, and day one can include baseline.

Four series had usable marginal standard errors. Only one changed whether the illustrative interval included zero between our two correlation assumptions. This was the viral RNA outcome in [NCT04824365](https://clinicaltrials.gov/study/NCT04824365?tab=results). We then inspected the other outcomes in that record and found a separate problem with the [cough diary](../findings/ST-021.md). That investigation was exploratory.

[Screen and aggregation](visits.py) · [Trial identifiers, result positions and classifications](visit_counts.json). Counts are descriptive. We did not independently verify randomisation at the outcome level for every arm or reconstruct within-person correlations.

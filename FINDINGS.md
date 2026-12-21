# First audit · 21 December 2026

## A new screen of eight ageing research workbooks

We sampled through publication links in the ageing and senescence literature. The starting set contained 46 DOI records from two targeted Europe PMC searches. We selected 13 additional articles from two journal series and looked for the first source-data XLSX linked in each article. Four pages yielded no qualifying link. One download exceeded the final 8 MB collection limit. Eight workbooks were processed. This convenience sample cannot estimate the prevalence of any irregularity.

| Six-cell window measure | Count |
|---|---:|
| Eligible windows | 454,358 |
| Distinct sequences | 330,791 |
| Subsequent occurrences on the first worksheet of occurrence | 618 |
| Subsequent occurrences on another worksheet of the same file | 122,949 |
| Subsequent occurrences in a different file | 0 |

One repeated block came from sheets with different plotting coordinates for the same measurement type. Sharing measurements across views can be entirely appropriate. There were **no exact cross-file matches** under this rule. Overlapping windows greatly inflate counts for long repeated columns. We are withholding the exploratory graph and cell-level leads. The aggregate describes the run and does not permit exact reconstruction of the private sample.

## Rechecking two existing public reports

- [Published mouse-data audit](https://scienceaudit.ai/paper/audit-l1-3tc-4c). In the source workbook, 27 of 38 aligned IL-6 measurements and 29 of 38 MMP3 measurements shared a marker-specific ratio between two sheets. The largest count among the remaining 22 comparisons was four. For IL-6, estimating the ratio from just eight baseline observations still matched 22 of the other 30. This is a retrospective check of a known example. Raw scales and the origin of the overlap remain unresolved.
- [Metascience Observatory figure report](https://metascienceobservatory.org/scaling-forensic-metascience/findings/papers/10.1038--s41746-025-02233-6). We read marker centres in the published 1002 by 594 pixel image and calibrated the vertical axis from four grid lines. All twelve specified positions agreed with the reported sequence to within 0.50 pixel vertically. This checks plotted positions only. The seed, interval and subset were specified by the prior report. We did not recover the underlying data or estimate a discovery probability.

These are reproductions of reported numerical patterns. The evidence does not identify their cause. Journal actions belong in a separate record. Corrections to these notes are welcome through the repository's issue tracker.

## Examples of distinct evidence types

| Evidence | Source and interpretation |
|---|---|
| Image reuse | [A screen of 20,621 biomedical articles](https://pubmed.ncbi.nlm.nih.gov/27273827/) reported problematic duplications in 3.8% of that sample. The denominator matters. |
| Editorial action | [A 2024 retraction notice](https://www.nature.com/articles/s41586-024-07691-8) describes specific concerns about image alteration in a mouse memory study. |
| Trial distributions | [Review of 33 randomized trials](https://pubmed.ncbi.nlm.nih.gov/27920281/) investigated whether reported data were compatible with the stated study designs. |
| Access to underlying records | [Registry-study retraction](https://pubmed.ncbi.nlm.nih.gov/32511943/) illustrates the importance of independent verification of source data. |
| Generator fingerprints | [Nature's account of two screening initiatives](https://www.nature.com/articles/d41586-026-04116-6) distinguishes algorithmic leads from checked cases. Simulations and example data can be legitimate. |

These examples are a starting bibliography, not a systematic review. No contributor should infer wrongdoing from a coauthor, citation, research topic or shared institution.

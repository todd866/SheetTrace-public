# Does a reporting discrepancy predict another one?

An estimated ratio outside its printed confidence interval is a reason to check the table. Such a flag can arise from the interval method, rounding, a transcription error, or our own column reconstruction. We counted papers with at least one flag, allowing for rounding. We asked two different questions of the evolving COVID-19 corpus on 21 December 2026 UTC.

## Starting from four papers

At 05:43, following at least two shared extended byline names per step reached 4,714 papers within three steps. We limited common names and large teams. Name collisions and missed links remain possible. Of 18,236 eligible papers with extracted ratios, 683 were reached. Three starting paths contributed matched sets.

We matched each reached paper to at most four unreached papers without replacement, using the same journal and broad study class, years within one and numbers of extracted ratios within a factor of two. We excluded controls sharing a recorded author name or abstract trial ID with their index paper.

| Steps | Reached with flag | Controls with flag |
|---|---:|---:|
| 1 | 0/7 | 0/19 |
| 2 | 8/72 | 10/220 |
| 3 | 16/474 | 79/1,531 |
| All | 24/553 | 89/1,770 |

Giving each matched set equal weight, the difference was −0.54 percentage points. Restricting to identical ratio counts gave 6/147 versus 12/210. Excluding papers already used in three earlier comparisons and dropping empty sets left 4/66 versus 11/197.

The second step looked unusual. Under exchangeability within each set, the chance that its index is flagged equals the fraction flagged. Convolving those Bernoulli distributions across sets gave an upper tail of 0.0198 for eight or more. One grouped heading caused our parser to treat a p-value as an odds ratio. Reclassifying that paper alone, without rematching, gave 7/72 versus 10/220 and a tail of 0.0506. Removing earlier papers left 1/8 versus 1/20 (tail 0.40). These exploratory comparisons reuse papers across snapshots and inspect several distances. Teams can recur across sets. The tails assume independent sets and carry no multiplicity correction.

The [zero-stroke example](../findings/ST-022.md) came from a control.

## Starting from an earlier publication

At 05:46 we used a separate, deduplicated frame of 18,596 eligible papers. We excluded notices and required a DOI and journal. Of 9,709 with usable ORCIDs, 2,417 shared a checksum-valid identifier with an eligible paper from a strictly earlier year. We excluded identifiers appearing on over 100 eligible papers. Publication year does not establish what authors knew at submission.

Among papers with a flagged predecessor, 29/250 (11.6%) were flagged, compared with 124/2,167 (5.7%) among papers with only unflagged predecessors. Longer histories and larger tables create more chances to find a discrepancy.

[The matching algorithm](recurrence.py) adds constraints on earlier paper counts and total earlier ratios, each within a factor of two. Histories on opposite sides of a pair cannot overlap in papers or included ORCIDs. We ranked eligible controls by year and log-count distances including identifier coverage, assigning the most constrained matches first.

| Comparison | Pairs | Earlier flag side positive | Other side positive |
|---|---:|---:|---:|
| Assigned | 102 | 13 | 9 |
| No paper or included identifier reused across pairs | 48 | 3 | 2 |
| Same number of current ratios | 5 | 0 | 1 |
| Neither focal journal used in its own history | 34 | 5 | 4 |

Four pairs were positive on both sides, nine only on the earlier-flag side and five only on the other side. The paired difference was +3.92 percentage points (two-sided exact sign test p = 0.424). Only 102 of 250 could be matched. The earlier-flag side still averaged 1.41 more current ratios, 13.79 more earlier ratios, 0.51 more earlier papers and 0.70 more current identifiers. The disjoint comparison has only five discordant pairs.

## Source audit

The 33 earlier–later positive links involved 53 papers. No pair shared an exact flagged numerical triple. We combined these papers with second-step positives and additional controls, removing overlaps. For all 77 selected papers a PDF text search found at least one flagged sequence of three numbers in order without intervening digits. That checks transcription only.

Gemini reviewed shuffled table excerpts without graph labels. It accepted 75 and raised two possible extraction errors. Inspection confirmed the p-value error above. The other PDF and XML both print 10.33 against 0.20–0.55. A reference value of 1 joined to 0.33 could explain it. We retained the printed value and left its origin open. Reviewing selected positives cannot estimate missed cases.

At 05:55 we revisited all 1,108 screen-positive papers then available, looking for an explicit p-value subheading in the putative ratio column. Three papers lost all their flags (16 entries in total). Only the one already identified appeared in the 553 sets. This narrow check holds the matches fixed. A fresh extraction could also change eligibility, matching distances and earlier exposures.

These results leave the recurrence question open. They do not measure misconduct, funding competition or transmission of behaviour. A stronger test would fix the parser in advance, match on opportunities more tightly and evaluate new, disjoint histories against independent table reviews.

## Repeat with stricter headings and fewer shared histories

On 21 December at 08:29 UTC, we reread 26,054 papers with extracted ratios, including screen negatives. Excluding explicit p-value columns in the first three header rows removed 438 entries and left eight papers without a ratio. After the same bibliographic filters, 25,936 papers remained. Of these, 3,687 had an eligible earlier history and 446 had a flagged predecessor.

Before computing the new contrast we fixed the primary sensitivity analysis. Exclude the earlier 102 pairs, their earlier papers and all eligible ORCIDs in those histories, as reconstructed in this larger snapshot. Exclude any new bundle touching those identifiers or papers. Then repeat the previous matching procedure and keep disjoint bundles. This left 2,407 histories, including 185 with a flagged predecessor. Of those 185, 59 received a match and 48 remained disjoint.

| Selection | Pairs | Flagged after earlier flag | Flagged after clean screen | Difference at equal depth |
|---|---:|---:|---:|---:|
| All matched | 214 | 28 | 14 | +5.38 pp |
| Disjoint within this run | 95 | 11 | 6 | +4.99 pp |
| Earlier bundles excluded, all matches | 59 | 8 | 2 | +9.93 pp |
| Earlier bundles excluded, disjoint | 48 | 8 | 2 | +12.20 pp |
| Same comparison with identical current counts | 5 | 1 | 0 | +20.00 pp |

[Equal depth](opportunity.py) takes the smaller number of ratios in each pair and calculates the exact chance of retaining at least one flag in a uniform sample of that size without replacement. Across the 48 pairs this gives 984 opportunities on each side and expected positive fractions of 15.71% and 3.50%. The earlier-flag side still averaged 2.67 more historical ratios. This adjustment addresses current table size only.

All ten raw positives in the 48 pairs were discordant. A two-sided exact sign test gives p = 0.109, assuming independent exchangeable pairs. The larger comparison reuses histories and would give p = 0.024 under that assumption. The stricter analysis is too small to settle recurrence. Identifiers are incomplete and shared reporting conventions can persist even across distinct research teams.

We checked the ten positive focal papers and 49 flagged predecessors in the 48 bundles. A PDF text search found 107 of 108 triples consecutively and one nearby. These checks verify numerals, leaving the scale and column interpretation open. In a post hoc sensitivity check we ignored papers where every flagged interval contained the natural logarithm of its displayed point estimate. Dropping pairs that consequently lost all flagged predecessors, without rematching, left 5 versus 1 positives in 41 pairs. Containment alone cannot establish that the authors used that scale. [Two mortality tables](../findings/ST-046.md) illustrate a discrepancy that survives the check.

This is an exploratory reuse check within an existing corpus. None of these counts estimates misconduct or the effect of publication pressure.

## What happened when we expanded the award graph?

In the earlier screen, four flagged pairs fell into just two connected groups. We fixed the exclusions and analysis before rerunning the comparison on 25,936 eligible papers from the stricter table screen. We connected papers sharing an award string, ignoring case and spaces, retaining codes of 7–40 characters with at least five digits and groups of 2–100 papers. We then removed both entire connected groups behind the original four pairs. The expanding sample overlaps the original one.

Of 466 remaining connected groups, **three** contained a directly linked pair of flagged papers. The mean under 9,999 conditional shuffles was **2.66**. We saw no compelling excess under this test.

| Graph and matching rule | Papers | Edges | Groups | Groups with a flagged pair | Shuffle mean | Upper tail |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 1,449 | 2,079 | 466 | 3 | 2.66 | .5095 |
| Restore both previous groups | 1,463 | 2,130 | 468 | 5 | 4.03 | .3557 |
| Omit degree matching | 1,449 | 2,079 | 466 | 3 | 3.70 | .7547 |
| Also require matching funder text | 786 | 833 | 283 | 1 | 1.35 | .8302 |

The [permutation code](award_components.py) keeps the graph fixed and shuffles binary flags within year, study class, number of extracted ratios and number of neighbours. Both counts use bands 1, 2–3, 4–7 and so on. Only 708 primary labels belonged to strata containing both outcomes. The tail includes ties and adds one to numerator and denominator. The funder check strips Crossref funder identifiers, punctuation and spaces. Spelling differences can remove real links.

Reviewing the three pairs explains why a flag needs context. In one pair, intervals beside odds ratios fit the regression coefficients on the log scale. Another pair contained outlying numbers in separate UK survey tables. The third pair led to independent checks of [age bands](../findings/ST-093.md) and [supplement counts](../findings/ST-094.md). We retained the original screen labels for all comparisons. Shared awards may pay for infrastructure. These data cannot establish who competed for funding, whether reporting errors spread or whether anyone acted deliberately.

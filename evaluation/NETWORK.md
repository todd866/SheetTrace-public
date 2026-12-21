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

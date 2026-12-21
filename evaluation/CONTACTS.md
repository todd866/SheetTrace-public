# Which publication links carry a reporting pattern?

## Design fixed before tabulating this comparison

Use papers with ratios from the existing COVID screen after the stricter p-column check. Separate 2019–2022 histories from 2023–2026 focal publications. Count each focal paper once per contrast. A positive means at least one point estimate outside the printed interval after rounding. It is an automated screen.

The primary comparison uses structured institutional identifiers (GRID or ROR) in affiliations. Keep earlier papers sharing a site but no detected ORCID, extended byline name or specific award with the focal paper. As a precaution against overlapping cohorts also exclude any shared recorded trial ID. This measures a residual affiliation link. It cannot ensure distinct teams. Secondary comparisons use any site, a validated ORCID, and a specific award with funder. Exclude trial overlaps in each. Retain identifiers present in 2–100 eligible papers. Record contacts only when identifiers match exactly after normalisation.

Reuse the temporal matching procedure in [recurrence.py](recurrence.py). Match a focal paper with at least one flagged predecessor to another with only unflagged predecessors in that same type of history. Require the same journal and study class, years within one, and counts of current ratios, historical ratios and historical papers within factors of two. Exclude overlapping history papers and link identifiers. Use controls once. The primary readout uses the disjoint subset across matches. Report all pairs and the difference after equalising current opportunities within pairs. Also report results when both linked histories exclude earlier publications in the focal journal. Only the site comparison excluding detectable team and award overlaps is primary.

A separate check changes the later outcome to a table consistency flag (totals, means or repeated counts) wherever both papers have eligible tables. This tests whether the pattern extends across screens. Do not pool contrasts. Interpret small or heavily filtered samples as feasibility evidence. The literature sample has been examined before. This is an exploratory design, not a prospective replication.

## Results

The frozen screen included 25,936 publications, 13,629 in the earlier period and 12,307 later. We recovered GRID or ROR identifiers in 5,056, a validated ORCID in 13,321 and an eligible funder and award string in 4,319 before frequency filtering. Publication year comes from the index. Early online availability can precede that year. An affiliation on a paper does not identify which site produced a table.

| Link | Later papers with history | With prior flag | All pairs, positives left / right | Disjoint pairs, positives left / right | Equal-depth difference, disjoint |
|---|---:|---:|---:|---:|---:|
| Site excluding detected team or award overlap | 2,473 | 1,190 | 153, 6 / 9 | 10, 1 / 1 | +2.63 pp |
| Any retained site | 2,498 | 1,206 | 157, 9 / 7 | 11, 1 / 1 | +2.39 pp |
| ORCID | 1,895 | 239 | 102, 13 / 10 | 51, 8 / 6 | +3.57 pp |
| Funder and award | 118 | 14 | 4, 0 / 0 | 4, 0 / 0 | 0 pp |

Left means an earlier flag, right means none detected. Disjoint means no shared paper or retained link identifier anywhere across the selected bundles for that contrast. It does not guarantee statistical independence. [Equal depth](opportunity.py) compares expected screen hits after uniformly subsampling the larger current table in each pair to the smaller count. In the primary analysis both sides had one positive, but the flag on the right was less likely to survive subsampling. The two [printed examples](../findings/ST-080.md) concern different questions. Across all 153 matches the adjusted difference was −0.76 percentage points.

Removing same-journal predecessors left 8, 9, 46 and 3 disjoint pairs respectively. The raw counts in the same order were 0/1, 0/1, 8/5 and 0/0. In the main analysis the separate table-consistency endpoint had only 0, 1, 1 and 0 eligible disjoint pairs. It cannot test persistence across screens here.

## How much does the selection rule matter?

The following checks were added after seeing the results. We shuffled the order for retaining non-overlapping pairs 2,000 times with seed 80, keeping initial matches fixed. The site comparison retained 3–12 pairs, median 7. Its adjusted difference ranged from −33.33 to +33.33 percentage points, median zero. The ORCID comparison retained 48–56 pairs with a median difference of +3.74 points and a range of −7.46 to +13.75. These are sensitivity ranges over orderings, not confidence intervals.

Also blocking shared short author names changed the 153 matches to 154 and the all-pair estimate to +2.73 points. Requiring at least one validated ORCID on both earlier and later articles as well left 11 pairs, four disjoint, with no positives. Short names can conflate different people. The sign and size of the site estimate are too unstable to support institutional transmission. Shared grants are too sparse to measure competition. These tests say nothing about whether publication pressure rewards a particular strategy.

[Matching and sensitivity code](contacts.py) · [Aggregate outputs](contacts.json)

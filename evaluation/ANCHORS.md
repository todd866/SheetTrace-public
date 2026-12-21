# Are table discrepancies more common in papers linked to the public findings?

The primary comparison gave **six of 64 linked papers and three of 64 controls**. Five pairs had only the linked paper flagged, two only the control and one both. The two-sided exact sign test on seven discordances gives 0.453 under independent, exchangeable pairs. Shared teams make independence uncertain. We cannot establish a network effect from this contrast.

## Frame and links

On 21 December 2026 at 10:20 UTC, 113 full-text papers matched the 124 distinct DOI targets of ST-001 through ST-069. The targets include related and comparison papers. The source is the [frozen index](https://github.com/todd866/SheetTrace-public/blob/135eb39172adb80fa125cebde8a3c5cacde38abd/findings/index.json). We excluded the anchors from outcomes. The graph retained 321,981 papers, requiring DOI and journal for non-anchors, dropping apparent notices and deduplicating non-anchor DOIs.

A step requires a shared checksum-valid ORCID present on at most 100 papers. Shortest distances one through three reached 357, 1,828 and 8,566 papers. Separate direct checks found 609 papers sharing two extended names and 128 sharing an award code. Name strings had at least nine characters, appeared on at most 50 papers and came from teams of at most 100. Award strings used 7–40 characters with at least five digits and occurred on at most 100 papers. Award code collisions and missing identifiers are possible. Award acknowledgement does not identify unsuccessful applicants or establish competition.

## Fixed comparison

We fixed the primary comparison and matching rules before tabulating flags. We used the earlier heading-checked ratio screen described in [NETWORK](NETWORK.md). The [matching code](anchor_links.py) requires the same journal and broad study class, publication years within one and ratio counts within a factor of two. It prioritises constrained papers, then closest year, log count and byline size. Controls lie outside all three steps and both direct alternative links, share no retained award or ORCID with their partner and are used once per contrast. Equal depth uses the [expected chance of retaining a flag](opportunity.py) at the smaller count in each pair.

| Link | Eligible | Matched | Linked flags | Control flags | Equal-depth difference |
|---|---:|---:|---:|---:|---:|
| One step | 75 | 64 | 6 | 3 | +4.62 pp |
| Two steps | 247 | 220 | 19 | 15 | +1.65 pp |
| Three steps | 1,008 | 861 | 36 | 49 | −1.46 pp |
| Two names | 114 | 99 | 3 | 4 | −0.84 pp |
| Award | 14 | 13 | 0 | 1 | −7.69 pp |

The direct comparison retained 25 pairs after greedily preventing repeated retained awards or ORCIDs between pairs. There were three positives versus two. Controls can lack identifiers, and the disjoint check does not remove dependence through shared anchor papers. The award sample is particularly small.

## Where the screening rules failed

For direct ORCID links, a secondary check of totals, means and repeated counts gave 7/17 versus 1/17, shrinking to 3/10 versus 0/10 after excluding reused identifiers. A check of printed p-value columns gave 2/108 versus 0/108. We read the relevant PDF text for all 18 distinct positive papers across the three direct comparisons. [ST-072](../findings/ST-072.md) documents the printed discrepancies.

Six of the seven linked consistency flags concern totals. The seventh compared p-values for the same cell counts under different variable headings, which can involve different tests. One ratio control's columns appear mislabelled. One probability flag came from a grouped header that put an interval limit under a p-value heading in our extraction. The other really prints 1.55 in the p-value column, next to reversed confidence limits. We kept all automated labels for comparability. These source checks motivated [an endpoint audit](../findings/ST-070.md) and [a score reconstruction](../findings/ST-071.md).

## Substitute starting papers

As an exploratory check, we restricted both sides to articles with eligible ORCIDs. For this check only we used ORCID exclusions alone, keeping the original anchors out of outcomes. We replaced starting papers with samples drawn without replacement within year, journal, broad study class, and power-of-two bins of author and ORCID counts. The substitutions can include papers with discrepancies. The reference sets overlap and are neither independent replications nor a random sample of science.

Of 63 anchors with usable identifiers, 46 had replacements in sufficiently large strata. Across 30 matched outcome pairs the equal-depth ratio contrast was +13.19 points. One of 200 replacement sets reached that contrast. Also matching on binned direct network size left 36 anchors and 28 pairs, with five flagged papers versus zero and a contrast of +17.71 points. Thirteen of 500 replacement sets reached it. In the same stricter check, 311 of 500 reached the consistency contrast. The change in eligible papers, small counts and choice of anchors after seeing related results preclude a confirmatory interpretation. No time order was required. Neither influence nor intent follows from a shared author.

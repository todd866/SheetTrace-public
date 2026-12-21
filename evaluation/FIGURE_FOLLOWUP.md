# Did the image matches recur in other papers?

We found no further qualifying image overlap in 61 additional pairs of papers connected to [ST-141](../findings/ST-141.md) and [ST-142](../findings/ST-142.md). The most informative subset contains 36 pairs in which neither article was one of the four that prompted the search. Their 947 figure comparisons produced no matches.

## What the screen actually covered

Each starting pair led to a group of nine papers in the available COVID literature. A paper needed at least two extended names in common with the combined starting bylines. We required at least two shared names within each pair and excluded the two original pairings. Name agreement is a bibliographic link. Different people can share a name.

For every remaining paper pair we selected two comparator pairs from other teams. Both comparator papers had to share authors with each other. This allows for ordinary reuse within a collaboration. All 122 comparator pairs matched the publication years and the number of shared extended names of their corresponding pair. We also favoured similar numbers of figures, microscopy captions and authors.

| Papers compared | Paper pairs | Figure comparisons | Matches before inspection |
|---|---:|---:|---:|
| Neither paper in the original findings | 36 | 947 | 0 |
| One paper in the original findings | 25 | 700 | 0 |
| Other collaborating teams | 122 | 2,851 | 1 |

The single comparator match covered a shared heading. It occupied a strip only 24 pixels high. There was no tissue or data plot in the matched region.

## How much opportunity was there to find a match?

We selected one eligible graphic per captioned figure from archived article XML. We compared all selected graphics in one paper with all selected graphics in its partner. In total, 1,281 distinct files contributed to 4,498 comparisons. Supplementary material outside those records and alternative renderings were outside this search.

The original groups had more microscopy captions. Before reviewing the comparison results we made a second selection. For each set of three paper pairs, we kept equal counts of comparisons for each combination of microscopy and other captions, in paper order. A deterministic draw selected the files within each combination. Eight sets had no common combination. The remaining 53 gave 768 comparisons in the original groups and 1,536 among comparators. None crossed the threshold. This subset includes 30 pairs containing neither starting paper, with 464 comparisons in that arm.

## What the detector can miss

The [alignment code](figure_alignment.py) compares local image features in both orientations, then checks fine detail after alignment. We flagged identical file hashes or at least six adjoining 24-pixel squares meeting the texture criterion. We counted at most one flag per figure pair. Running the original pairs separately recovered both known cases. Those are development checks. Two successes cannot estimate sensitivity to small crops, untextured panels, or heavy editing.

There are only two starting groups, selected because a discrepancy was already visible. Papers recur across their pairs. Comparator papers were used once each and needed an existing successful figure check. Some authors outside the starting bylines can occur in both groups. Caption terms are an imperfect measure of image type, and ordering can exclude otherwise comparable mixed pairs. We did not match on journal or specialty. These differences and the small number of groups limit any inference about comparative rates. The results give no basis for extending either attribution concern to a research team.

## How the original two cases were found

The initial search and the 61-pair follow-up asked different questions. The initial search compared **10,243 linked figure pairs** against matched controls. It found 15 linked pairs and zero controls above the alignment threshold. After reviewing all 15, we retained two conflicts between figure labels, ST-141 and ST-142.

| Reason for disposition | Figure pairs |
|---|---:|
| Shared heading, axis or legend | 6 |
| Credited reuse in reviews | 3 |
| Other explanations including cited material and related publications | 4 |
| Conflicting descriptions retained for clarification | 2 |

Before examining matches we fixed the comparison list. For articles with a shared ORCID or at least two shared extended names, we paired each eligible figure in the first article with the closest figure in the second by area and aspect ratio within a broad caption category. We then compared the first figure with a figure from another paper matching the second figure's year and caption category. Both size measures had to agree within a factor of 1.5. We excluded papers linked to either article by our rule and preferred the same journal, achieved in 8,116 sets. We required at least ten geometrically consistent features and six connected 24-pixel squares with local texture correlation of at least .80.

Neither retained case came from the 3,259 ORCID-linked sets. Both came from the 6,984 sets linked by names alone. The 10,243 sets used 10,089 distinct control comparisons. Articles and figures recur, name matches can be wrong, and control articles can still share a name. AI review was aware of linkage. The counts describe this selected collection and cannot establish that coauthorship increases the risk of mislabelling.

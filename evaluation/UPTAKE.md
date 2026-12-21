# Do papers with a flagged estimate enter more review tables?

In 677 matched pairs, **133 flagged papers and 134 controls** appeared in a later review table. This sample gives little evidence that a paper with a flagged estimate was either favoured or filtered out. A table may list excluded studies, and a citation tells us nothing about which value a reviewer used.

The screen identified a ratio estimate outside its reported interval after allowing for rounding. Some flags reflect extraction problems or the interval method. Controls passed this particular check and may have other errors.

## Matched results

| Link in the following two calendar years | Both | Flagged only | Control only | Neither | Difference in percentage points |
|---|---:|---:|---:|---:|---:|
| Review table | 47 | 86 | 87 | 457 | −0.15 |
| Any reference | 101 | 111 | 117 | 348 | −0.89 |
| Table, excluding shared author identifiers between source and review | 47 | 85 | 87 | 458 | −0.30 |
| Table, ignoring reviews citing both papers in their tables | 42 | 88 | 89 | 458 | −0.15 |
| Table, exact ratio count only (88 pairs) | 4 | 16 | 15 | 53 | +1.14 |

The primary paired contrast is (86 − 87) / 677. Its descriptive two-sided exact sign test gives p = 1.00. A simple paired normal interval runs from about −4.0 to +3.7 percentage points, assuming independent pairs. Papers can share review and author networks, so precision is uncertain. The results cannot establish equivalence.

## Who entered the comparison?

We fixed the rules before counting this contrast, after earlier case searches. The 21 December 2026 07:04 UTC snapshot contains 16,810 eligible papers published in 2020–23 in the selected COVID-19 corpus, including 1,038 flagged papers. We required a unique DOI, journal and at least one extracted ratio. We excluded extraction failures and apparent notices and removed title matches for systematic reviews and meta-analyses.

The [matching code](uptake.py) pairs within journal, year and trial indicator. We required both the extracted ratio count and author count to be within a factor of two and excluded pairs sharing a recorded ORCID. We assigned the papers with fewest options first, minimizing the sum of absolute log ratios of the two counts. ORCID count difference and paper identifier broke ties. We used each paper once. The 361 unmatched flagged papers do not enter the estimate.

| Baseline mean or proportion | Flagged | Controls |
|---|---:|---:|
| Extracted ratios | 39.58 | 37.60 |
| Author records | 9.14 | 9.04 |
| Distinct reported ORCIDs | 1.71 | 1.71 |
| Nonempty award identifier | 17.7% | 18.2% |

We searched 6,517 open review records dated 2021–25 for references by PMID or DOI, using only the next two publication years for each source. A table link required a structured bibliographic reference inside a table wrapper. We counted 490 distinct source-to-review table links across 337 reviews. Text-only references, references inside images and reviews outside this selected corpus can be missed. Topic, clinical importance, access and selective publication may affect uptake. Neither award identifiers nor review links measure competition for grants.

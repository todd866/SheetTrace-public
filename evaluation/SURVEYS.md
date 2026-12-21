# When survey records repeat

A single repeated answer says little about a survey. A long sequence repeated in the same order can help identify where to check collection, coding, weighting and release procedures. The key question is whether the published analysis depends on those multiplicities.

## Coverage

Among 327,043 available full texts in a selected COVID corpus, the supplement index identified 386 direct SPSS links from 352 publications. The reader processed 382 files. Two failed format parsing, one download failed and one reader process failed. The screen looks at the first 50,000 rows and skips files larger than 16 MB or outside the parser limits. It does not cover files embedded in archives or all links outside the public archive.

The [numeric screen](ordered_profiles.py) excludes likely identifiers, constant fields, sequential counters and columns present in fewer than half the rows. It requires six retained fields and 70% row completeness. It found a repeated four-row sequence with four distinct profiles in 25 of 360 files with usable rows. The counts refer to files and include multiple supplements and copies. Repeated measurements, sorted data and tables generated from a shared source can all qualify.

## Matched comparisons

After discovery we compared three files with ten neighbours each, selecting from 351 distinct file hashes with at least 50 usable rows. We required publication years within two years of each other and both row and retained-column counts within a factor of two. Distance was the sum of absolute log ratios of those counts, plus 0.25 per year and 0.25 for a different journal. We excluded all three focal papers and allowed reuse across comparison sets.

| File | Excess rows after first copy in numeric screen | Median in neighbours | Highest in neighbours |
|---|---:|---:|---:|
| [Dental staff](../findings/ST-058.md) | 52.81% | 0.45% | 59.77% |
| [Medical teaching](../findings/ST-059.md) | 87.57% | 0% | 64.53% |
| [Health survey](../findings/ST-060.md) | 47.41% | 0% | 5.29% |

These comparisons are exploratory. Similar dimensions do not imply similar response distributions or sampling designs. One dental comparator has a higher excess fraction. The exact order of the dental halves is the stronger observation.

The final checks use all stored fields for the dental and teaching surveys, and omit only the serial field for the health survey. This matters because the generic screen treats a column called index as a possible identifier. In the health survey it is a visual analogue score. Restoring that field changes 599 profiles to 600. The within-file shuffles keep whole responses together and condition on exact age for the age-sorted file. The gaps were selected after inspection. None of these figures estimates the prevalence of fabrication.

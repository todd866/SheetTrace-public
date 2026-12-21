# How often did other files repeat?

Among 386 SPSS attachments in the COVID screen, 382 could be read. Each comparison uses a different set of 50 PLOS ONE articles. All supplied columns enter the equality check, with missing values equal in matching positions.

| Check | Index file | Largest among nearest 25 | Largest among nearest 50 |
|---|---:|---:|---:|
| [ICU](ST-063.md), fraction beyond first occurrence | 54.41% | 4.12% | 87.57% |
| [Hesitancy](ST-064.md), identical neighbours | 47.54% | 29.55% | 29.55% |
| [Anxiety](ST-065.md), same position across halves | 98.88% | 2.99% | 2.99% |
| [Program](ST-066.md), identical neighbours | 29.95% | 29.55% | 29.55% |

Two of the 50 ICU comparators exceed the ICU repetition fraction. The program's neighbour rate barely exceeds the largest comparator. The anxiety file stands out even with the wider comparison. A neighbour rate counts matching pairs divided by the number of adjacent positions. The halves measure requires an even row count.

We restricted comparisons to files with 100–49,999 rows, excluding the four index articles and exact full-name byline matches to the relevant article. We ranked candidates by the sum of absolute log₂ ratios for row count and field count, plus a quarter per year of publication difference. We kept the closest file per article and removed byte-identical copies in distance order. The [ordered file sets](checks/comparators.json) fix the comparators for the [aggregate check](checks/compare_profiles.py).

We chose these cases and measures after inspecting the screen. These descriptive comparisons cannot estimate a false positive rate or the prevalence of misconduct. Some comparators have their own data questions. Study design, identifiers, sorting, repeated measures and variable granularity were not matched. One unique identifier can drive an entire file's exact-match rate to zero.

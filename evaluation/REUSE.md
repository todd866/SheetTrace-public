# What counts as repeated evidence?

A control image can appear in two comparisons. A spreadsheet can contain both an instrument reading and the same reading with baseline subtracted. In each case the repetition is real. The scientific question is whether the paper treats the two appearances as independent evidence.

## Parts of a figure

The [region detector](region_match.py) compares local SIFT features within a grayscale figure, including a horizontally reflected copy. It skips matches closer than 48 pixels and checks a candidate similarity transform by RANSAC. Support must span at least eight distinct coarse locations. Verification measures correlation inside the source convex hull after resampling, excluding very dark and very bright pixels in either image. The returned rectangles locate regions for review. They do not delineate the exact shared area.

The [benchmark](region_benchmark.py) forms two fields from seeded, blurred random textures, then JPEG compresses the combined image. A detection must connect the two fields. On OpenCV 5.1.0 and NumPy 2.5.5 the results were

| Pair | Detected / tested |
|---|---:|
| Independent textures | 0/24 |
| Same texture | 24/24 |
| Reflected | 24/24 |
| Quarter turn | 24/24 |
| Central crop enlarged | 24/24 |
| Contrast adjusted | 24/24 |
| Original mixed with 20% independent texture | 24/24 |

That last row matters. A channel and its composite can generate a strong match. For example, [Figure 8 in this microscopy paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC9604721/) explicitly labels its merges. [Figure 3 in this histology paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC7790436/) shows the same negative control at different magnifications. Both illustrate legitimate reasons to review a match and set it aside.

The synthetic fields are easier to match than many real panels. Repeated axes, scale bars, tissue sections, inset crops and labels can dominate. The limit on features can also hide small matches. These controls establish behaviour under known transformations. They cannot estimate specificity for misconduct.

## Offsets in a workbook

The [window detector](translated_windows.py) compares seven consecutive first differences across eight values in a single worksheet. It rounds to millionths, requires varied, nonmonotone sequences, skips some identifier-like columns and excludes zero shifts. It retains the first matching window for each signature and up to 30 runs per tab. A later copy may therefore be missed. Values, personal identifiers and the offset itself are absent from the output.

A useful control is the [public workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC7531777.1/pone.0240266.s001.xlsx) from a study of hydroxychloroquine. The detector matched 19 values in columns D and G in the G6PD Activity sheet. All 19 matching cells in G contain formulas. The heading indicates a baseline difference. Treat this as a derived series. Review formula dependencies before counting any repeated series as independent.

The method addresses a pattern described in a [December 2026 report on research integrity](https://retractionwatch.com/2026/12/11/hundreds-of-duplicated-values-found-in-nature-paper-on-dna-repair/). It does not test that report's allegations. Different row orders, isolated edits, lower precision and transformed scales can defeat this screen.

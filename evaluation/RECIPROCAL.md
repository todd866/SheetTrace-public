# When two percentages fit the opposite counts

A column can sum to 100% and still identify the wrong majority. Look for two nearby entries whose percentages both disagree with their own fractions and both agree with the other fraction after rounding.

The [parser](fraction_cells.py) accepted explicit fractions paired with percentages in parentheses, or the reverse. A percent sign in the cell or a percentage cue in the first two rows was required. The search covered 237,008 selected documents with tables. It retained 185,449 distinct entries after collapsing identical numeric triples within a document. Of these, 13,639 missed the rounding interval and 5,669 missed by at least one percentage point beyond rounding. There were 640 documents with at least two distinct large misses and 363 with at least three.

These are screening counts. Slashes can separate two groups, denote a decimal or encode something other than a fraction. Some papers give weighted percentages. Documents without recognised entries had no chance of being flagged. The totals give no estimate of error rates in medical research.

## Local review

The exploratory [second pass](reciprocal_rates.py) revisited all occurrences in the 640 documents. It required the same denominator, table and XML column index, at most four rows apart, allowing half a last place of rounding on either side. The search found eleven candidate pairs in seven documents. Two crossed category boundaries in the same table and were discarded. Nine within-category pairs remained. Each was checked against its PDF.

| Published table | What else can be checked |
|---|---|
| [Ventilation](../findings/ST-101.md) | Two pairs. Subgroup sums corroborate the total counts. |
| [Cancer controls](../findings/ST-103.md) | The two percentages sum to 100%. |
| [Vaccination group](../findings/ST-104.md) | The apparent majority reverses. |
| [Matched groups](../findings/ST-105.md) | The crude difference changes sign. |
| [Worsening group](../findings/ST-106.md) | Two pairs. Subtraction corroborates both. |
| [Respiratory symptoms](../findings/ST-107.md) | The apparent majority reverses. |
| [Patient composition](../findings/ST-108.md) | Outcome denominators corroborate the counts. |

A complementary pair is especially easy to produce by reversing labels, counts or percentages. The same arithmetic can arise independently in different teams. A shared pattern does not establish shared provenance.

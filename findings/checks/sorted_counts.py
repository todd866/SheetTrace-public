"""ST-127. Supplementary Table 1: the raw reads column is sorted on its own, the other columns are not.

python findings/checks/sorted_counts.py

Needs openpyxl. Fetches the workbook from PubMed Central, checks that it is the file we read, and prints only counts and
summary numbers.
"""

from hashlib import sha256
from io import BytesIO
from statistics import correlation
from urllib.request import urlopen

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC8476912.1/Data_Sheet_1.xlsx"
DIGEST = "b2286b9a409d6ccb8c6fbebe87faca98fe19b02cd848e486b327e64b987e8b86"


def fetch():
    """Raw, clean and mapped reads and depth of the 210 lines from sheet S1, with their non-redundant reads from sheet S5,
    and the totals printed under the first three."""
    import openpyxl

    with urlopen(URL, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The shared file has changed")
    book = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True)
    (*lines, _, total), unique = (list(book[s].iter_rows(min_row=3, max_row=214, values_only=True)) for s in ("S1", "S5"))
    unique = {str(r[0]): r[1] for r in unique}
    return [(*r[5:8], r[9], unique.get(str(r[0]))) for r in lines], total[5:8]


def rank_correlation(x, y):
    def ranks(values):
        order = sorted(values)
        return [order.index(v) + order.count(v) / 2 for v in values]

    return correlation(ranks(x), ranks(y))


def results(rows, totals):
    raw, clean, mapped, depth, _ = zip(*rows)
    columns = {"raw": raw, "clean": clean, "mapped": mapped}
    yield "lines", len(rows)
    rising = [name for name, x in columns.items() if all(a < b for a, b in zip(x, x[1:]))]
    yield "of raw, clean and mapped reads, those that rise in every row", ", ".join(rising)
    right = [name for (name, x), total in zip(columns.items(), totals) if sum(x) == total]
    yield "those whose printed total is the sum of the 210 lines", ", ".join(right)
    more = max(c / r for c, r in zip(clean, raw)) - 1
    yield "rows with more clean than raw reads", f"{sum(c > r for c, r in zip(clean, raw))}, by up to {100 * more:.0f}%"
    yield "rows with more mapped than raw reads", sum(m > r for m, r in zip(mapped, raw))
    ratios = [100 * c / r for c, r in zip(sorted(clean), sorted(raw))]
    yield "clean as a share of raw reads if both columns are sorted", f"{min(ratios):.1f}% to {max(ratios):.1f}%"
    both = [r for r in rows if r[4] is not None]  # two of the 210 are spelled differently in S5
    for i, (name, x) in enumerate(columns.items()):
        a, b = rank_correlation([r[i] for r in both], [r[4] for r in both]), rank_correlation(x, depth)
        result = f"{a:.2f} with the reads in S5 ({len(both)} lines with the same name there), {b:.2f} with average depth"
        yield f"{name} reads, rank correlation", result


if __name__ == "__main__":
    for what, result in results(*fetch()):
        print(f"{what}: {result}")

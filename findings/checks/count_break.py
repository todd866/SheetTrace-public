"""ST-125. Supplementary Table 1: read counts of the last 54 samples against those of the first 33.

python findings/checks/count_break.py

Needs openpyxl. Fetches the table from PubMed Central, checks that it is the file we read, and prints only counts. Rows are
rows of data, so row 1 is row 3 of the spreadsheet.
"""

from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
from urllib.request import urlopen

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.count_capacity import capacity

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC8714803.1/Table_1.xlsx"
DIGEST = "c1daaa83a6cfbc3b437551da617c104ab49df9b9f5070034f3a0aeeb73d739a6"


def fetch():
    """Raw, clean and uniquely mapped reads of the 87 samples."""
    import openpyxl

    with urlopen(URL, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The shared file has changed")
    sheet = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True).active
    rows = sheet.iter_rows(min_row=3, max_row=89, min_col=3, max_col=5, values_only=True)
    return [[Decimal(str(x)) for x in r] for r in rows]


def copies(first, last):
    """Runs of rows of the first list, start and end, that the second list repeats in order."""
    found, before = [], None
    for x in last:
        row = first.index(x) + 1 if x in first else None
        if row and before and row == before + 1:
            found[-1][1] = row
        elif row:
            found.append([row, row])
        before = row
    return found


def results(rows):
    (raw, clean, mapped), (raw2, clean2, mapped2) = (list(zip(*part)) for part in (rows[:33], rows[33:]))
    yield "rows", f"{len(raw)} first and {len(raw2)} last"
    yield "different clean counts in the first 33 rows", len(set(clean))
    for name, first, last in (("clean", clean, clean2), ("raw", raw, raw2)):
        found = copies(first, last)
        n, where = sum(b - a + 1 for a, b in found), ", ".join(f"{a} to {b}" for a, b in found)
        yield f"{name} counts of the last 54 rows copied from the first 33", f"{n}, from rows {where}, in this order"
    odd = [x for x in raw2 if x % 1]
    steps = {f"{a - b:,.2f}" for a, b in zip(odd, odd[1:]) if a > b}
    result = f"{len(odd)}, {len(set(odd))} different ones, each step down is {' or '.join(steps)}"
    yield "raw counts of the last 54 rows with decimals", result
    for name, a, b, a2, b2 in (("clean than raw", clean, raw, clean2, raw2), ("mapped than clean", mapped, clean, mapped2, clean2)):
        first, last = (sum(x > y for x, y in zip(*pair)) for pair in ((a, b), (a2, b2)))
        yield f"rows with more {name} reads", f"{last} of the last 54, {first} of the first 33"
    yield "clean over raw reads, highest", f"{max(c / r for c, r in zip(clean2, raw2)):.2f}"
    least = capacity(raw + raw2, clean + clean2, 0)["minimum_excess"]
    yield "rows with more clean than raw reads, however the two columns of all 87 rows are paired", f"at least {least}"


if __name__ == "__main__":
    for what, result in results(fetch()):
        print(f"{what}: {result}")

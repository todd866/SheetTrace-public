"""ST-124. Supplementary Table 2: how many different samples its COVID-19 and healthy columns hold (table rows 1 and 3).

python findings/checks/shifted_profiles.py

Needs openpyxl and NumPy. Fetches the table from PubMed Central, checks that it is the file we read, and prints only counts.
"""

from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
from urllib.request import urlopen

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.column_shifts import compare

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC8714803.1/Table_2.xlsx"
DIGEST = "218be3ffd0d4f883eae362a35cfb4ca33eb3762f8b74c2d4e5f74a41dfc0c897"


def fetch():
    """The numbers of both sheets, one row per gene and one column per sample, without the gene names."""
    import numpy as np
    import openpyxl

    with urlopen(URL, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The shared file has changed")
    book = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True)
    return {s.title.strip(): np.array(list(s.iter_rows(min_row=3, min_col=3, values_only=True)), dtype=float) for s in book}


def results(sheets):
    for name, x in sheets.items():
        first = {}  # for each copy, the earliest column that it repeats
        for a, b in compare(x)["pairs"]:  # columns that differ by one number, the same in all rows
            first.setdefault(b, a)
        different = x.shape[1] - len(first)
        yield f"{name} sheet, columns", f"{x.shape[1]}, {different} different ones if a constant step is left out"
        if first:
            yield f"{name} sheet, columns that repeat an earlier one", f"{len(first)}, columns {min(first) + 1} to {max(first) + 1}"
            times = ", ".join(f"column {a + 1} {n + 1} times" for a, n in Counter(first.values()).items())
            yield "how often the repeated columns are there in all", times
    x = sheets["COVID-19"]
    same = abs(x[:, 16:] - x[:, 13:-3] - 0.00009) < 1e-9
    result = f"{same.all(axis=1).sum():,} of {len(x):,} rows, in all {same.shape[1]} columns"
    yield "columns 17 to 70 equal to the one three columns earlier plus 0.00009", result


if __name__ == "__main__":
    for what, result in results(fetch()):
        print(f"{what}: {result}")

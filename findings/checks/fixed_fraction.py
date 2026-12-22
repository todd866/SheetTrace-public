"""ST-126. Supplementary Table 1: clean and mapped read counts that are fixed percentages of the counts before them.

python findings/checks/fixed_fraction.py

Needs openpyxl. Fetches the table from PubMed Central, checks that it is the file we read, and prints only counts and totals.
"""

from hashlib import sha256
from io import BytesIO
from urllib.request import urlopen

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC8559434.1/Table1.xlsx"
DIGEST = "230e5e71ae7df4b7306393effa98067c316871c016a71a9c1f1708ea3db72f83"


def fetch():
    """Raw, clean and uniquely mapped reads of the 43 samples, and the mapping rate in percent."""
    import openpyxl

    with urlopen(URL, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The shared file has changed")
    sheet = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True).active
    rows = sheet.iter_rows(min_row=3, max_row=45, min_col=3, max_col=6, values_only=True)
    return [(r, c, m, 100 * float(rate)) for r, c, m, rate in rows]  # two rates are stored as text


def share(part, whole, percent):
    """True if `part` is that percentage of `whole`, rounded to a whole read."""
    return abs(100 * part - percent * whole) <= 50


def results(rows):
    n, rates = len(rows), [round(r[3]) for r in rows]
    yield "samples", n
    fits = sum(share(clean, raw, 99) for raw, clean, _, _ in rows)
    yield "clean count equal to 99% of the raw count, to the last read", f"{fits} of {n}"
    whole = sum(abs(r[3] - x) < 1e-9 for r, x in zip(rows, rates))
    yield "mapping rates that are whole percentages", f"{whole} of {n}, from {min(rates)}% to {max(rates)}%"
    fits = sum(share(mapped, clean, x) for (_, clean, mapped, _), x in zip(rows, rates))
    yield "mapped count equal to that percentage of the clean count, to the last read", f"{fits} of {n}"
    raw, clean = (sum(r[i] for r in rows) / 1e9 for i in (0, 1))
    yield "all raw reads", f"{raw:.4f} billion, and 99% of them {0.99 * raw:.4f} billion"
    yield "all clean reads", f"{clean:.4f} billion"


if __name__ == "__main__":
    for what, result in results(fetch()):
        print(f"{what}: {result}")

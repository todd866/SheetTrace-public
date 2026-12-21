"""ST-125. Compare public copies and output aggregate counts only."""
import io
import json
import subprocess
import sys
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.count_capacity import capacity

DIGEST = "c1daaa83a6cfbc3b437551da617c104ab49df9b9f5070034f3a0aeeb73d739a6"


def fetch(url):
    b = subprocess.check_output(
        ["curl", "-fsSL", "--max-time", "60", "--max-filesize", "16000", url]
    )
    if sha256(b).hexdigest() != DIGEST:
        raise ValueError("Recheck source version")
    return b


def summary(rows):
    return dict(
        n=len(rows),
        clean_above_raw=sum(c > r for r, c, m, p in rows),
        mapped_above_clean=sum(m > c for r, c, m, p in rows),
        either=sum(c > r or m > c for r, c, m, p in rows),
        fractional_raw=sum(r % 1 != 0 for r, c, m, p in rows),
        clean_98=sum(abs(c - D(".98") * r) <= D(".5") for r, c, m, p in rows),
        mapped_product=sum(abs(m - p * c) <= D(".5") for r, c, m, p in rows),
        rate_compatible=sum(abs(m / c - p) <= D(".005") for r, c, m, p in rows),
        **capacity([x[0] for x in rows], [x[1] for x in rows], 26500000),
    )


def audit():
    import openpyxl

    b = fetch("https://pmc-oa-opendata.s3.amazonaws.com/PMC8714803.1/Table_1.xlsx")
    if b != fetch("https://ndownloader.figshare.com/files/31794077"):
        raise ValueError("Different copies")
    book = openpyxl.load_workbook(io.BytesIO(b), read_only=True, keep_links=False)
    try:
        lines = list(book.active.values)
    finally:
        book.close()
    if lines[1][2:6] != ("Raw Reads", "Clean Reads", "Uniquely Mapped Reads",
                          "Uniquely Mapped Reads (%)"):
        raise ValueError("Unexpected columns")
    rows = [tuple(D(str(v)) for v in row[2:6]) for row in lines[2:] if any(row)]
    if len(rows) != 87:
        raise ValueError("Recheck table")
    early = {x[1] for x in rows[:33]}
    return dict(digest=DIGEST, first=summary(rows[:33]), last=summary(rows[33:]),
                all_rows=summary(rows), first_distinct_clean=len(early),
                later_clean_seen=sum(x[1] in early for x in rows[33:]))


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

"""ST-012. Two papers print the same table on how well blood tests predict death. Which group of patients does it fit?"""

import hashlib
import re
import subprocess
from urllib.request import urlopen

SOURCES = [
    (
        "PMC11068365",
        12,
        "0247401239d9fd79b9aa7f8163b2feb40996df45e612a6da0112bfe3e3cf90e9",
    ),
    (
        "PMC11742090",
        7,
        "16714372f1b3ed40b8359762ef8ba0f438aa2b4981205b4e4f457e45da92e0c7",
    ),
]
NAMES = "ferritin on admission", "D-dimer on admission", "LDH on admission", "peak ferritin", "peak D-dimer"
# Numeric tokens in table order. Inequality symbols on p-values checked visually.
ROWS = [
    "0.624 0.001 0.552 0.695 1297.5 50.7 65.7 68.47 47.89 56.92",
    "0.588 0.018 0.515 0.661 1.61 59.9 57.6 67.16 49.58 58.89",
    "0.592 0.015 0.518 0.666 456.5 54.9 60.6 66.67 47.69 56.92",
    "0.691 0.001 0.626 0.757 2598.5 52.1 79 78.00 52.94 62.85",
    "0.635 0.001 0.564 0.707 7.935 64.8 62 71.32 54.70 63.64",
    "0.556 0.131 0.483 0.629",
]


def verify(pmc, page, digest):
    with urlopen(
        f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.pdf", timeout=60
    ) as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("PDF revision changed")
    body = (
        subprocess.check_output(["pdftotext", "-layout", "-", "-"], input=raw)
        .decode()
        .split("\f")[page - 1]
    )
    values = " ".join(re.findall(r"\d+(?:\.\d+)?", body))
    # In the earlier PDF the two wrapped p-values may follow the row.
    for row in ROWS[3:5]:
        wrapped = row.replace(" 0.001 ", " ") + " 0.001"
        values = values.replace(wrapped, row)
    if " ".join(ROWS) not in values:
        raise ValueError("Check PDF layout")


def fits(s, x, n):
    scale = 10 ** len(s.partition(".")[2])
    return n > 0 and abs(200 * scale * x - 2 * int(s.replace(".", "")) * n) <= n


def candidates(s, limit):
    # For the printed rates, only integers close to the centre need checking.
    scale = 10 ** len(s.partition(".")[2])
    v = int(s.replace(".", ""))
    for n in range(1, limit + 1):
        lo = max(0, ((2 * v - 1) * n + 200 * scale - 1) // (200 * scale))
        hi = min(n, ((2 * v + 1) * n) // (200 * scale))
        for x in range(lo, hi + 1):
            yield n, x


def reconstruct(ppv, npv, accuracy, limit):
    # Enumerate predicted-positive and predicted-negative totals separately.
    neg = list(candidates(npv, limit))
    for pos, tp in candidates(ppv, limit):
        for other, tn in neg:
            if pos + other <= limit and fits(accuracy, tp + tn, pos + other):
                yield tp, other - tn, pos - tp, tn


def analyse():
    print(f"Table 8 of the 2024 paper and Table 5 of the 2025 paper: the same {len(' '.join(ROWS).split())} numbers")
    print("Deaths and survivors that give the printed predictive values and accuracy, among all groups of up to 257 patients:")
    for name, row in zip(NAMES, ROWS):
        fit = {(a + b, c + d) for a, b, c, d in reconstruct(*row.split()[-3:], 257)}
        print(f"  {name}: only", " or ".join(f"{dead} deaths and {alive} survivors" for dead, alive in fit))


if __name__ == "__main__":
    for source in SOURCES:
        verify(*source)
    analyse()

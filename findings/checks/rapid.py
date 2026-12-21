"""RAPID. Verify archived cells and enumerate margins consistent with two label scenarios."""

import hashlib
import subprocess
from fractions import Fraction
from itertools import product
from pathlib import Path
import argparse

MAIN = "PMC8515466.1.pdf"
SUPP = "shom067944.ww.pdf"
META = "PMC9435420.1.pdf"
DIGEST = {
    META: "62ab0cd94dd562a7b5ead6aa1f96aec5115b578077e6eb33652205623693aed1",
    MAIN: "e4cf9cbbdf46ae85d70de10cc685f3402785a44cf0c4560dd4e7a21d02aebc5a",
    SUPP: "f091f7900250b9cd9ee3e0c071b72ac57d6a99198ff87bc65ea715eabbdc8534",
}
BASELINE = [(115, 112), (61, 55), (25, 27), (27, 43)]
# Therapeutic events, total, prophylactic events, total in printed order.
FIGURE = [(14, 113, 26, 125), (23, 115, 26, 112)]


def pages(name, folder):
    if folder is None:
        key = "PMC9435420.1" if name == META else "PMC8515466.1"
        url = f"https://pmc-oa-opendata.s3.amazonaws.com/{key}/{name}"
        pdf = subprocess.check_output(
            ["curl", "-fsSL", "--max-time", "40", "--retry", "2", url]
        )
    else:
        pdf = (folder / name).read_bytes()
    if hashlib.sha256(pdf).hexdigest() != DIGEST[name]:
        raise ValueError("PDF changed")
    body = subprocess.check_output(
        ["pdftotext", "-layout", "-", "-"], input=pdf
    ).decode()
    return [" ".join(p.split()) for p in body.split("\f")]


def verify(folder=None):
    paper, supplement, meta = [pages(n, folder) for n in (MAIN, SUPP, META)]
    for s, terms in [
        (meta[1], ["low average D-dimer values"]),
        (
            meta[2],
            [
                "N = 630",
                "N = 1075",
                "2/32",
                "1/33",
                "3/103",
                "2/106",
                "4/228",
                "18/237",
            ],
        ),
        (
            meta[3],
            [
                "high average D-dimer",
                "25/129",
                "31/124",
                "N = 1348",
                "N = 1349",
                "1.28–3.27",
            ],
        ),
        (
            paper[4],
            [
                "<2×ULN 115 (50.4) 112 (47.3)",
                "61 (26.8) 55 (23.2)",
                "25 (11.0) 27 (11.4)",
                "27 (11.8) 43 (18.1)",
                "Six patients in the therapeutic heparin group and five in the prophylactic heparin group",
            ],
        ),
        (
            paper[7],
            [
                "<2x ULN 14/113 (12.4) 26/125",
                "≥2x ULN 23/115 (20) 26/112",
                "9/54 (16.7) 15/51",
            ],
        ),
        (
            supplement[14],
            ["11 patients in Brazil with normal D-Dimer levels at baseline"],
        ),
        (supplement[29], ["2/113 (1.8) 9/125", "2/115 (1.7) 9/112", "0/54 (0) 4/51"]),
    ]:
        for term in terms:
            if term not in s:
                raise ValueError("Check printed row: " + term)


def contrasts(row):
    a, n, b, m = row
    # Among excluded normal results, x and y experienced the composite.
    # z of y died. No therapeutic-arm deaths in Brazil and at most four
    # prophylactic deaths there. Death is part of the primary composite.
    for x, y, z in product(range(7), range(6), range(5)):
        if z > y or 2 > a - x or 9 - z > b - y:
            continue
        yield (
            x,
            y,
            z,
            Fraction(a - x, n - 6) - Fraction(b - y, m - 5),
            Fraction(2, n - 6) - Fraction(9 - z, m - 5),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--archive",
        type=Path,
        help="Directory containing the three original PDF filenames",
    )
    verify(parser.parse_args().archive)
    high = 630 + 228 + 237 + 129 + 124
    low = 1075 + 32 + 33 + 103 + 106
    print("Review groups", high, low)
    print(
        "Below-cutoff share of high from RAPID alone, %",
        [round(100 * (r[1] + r[3]) / high, 2) for r in FIGURE],
    )
    print("Table 1", BASELINE[0], tuple(map(sum, zip(*BASELINE[1:]))))
    print("Figure 2 denominators", [(r[1], r[3]) for r in FIGURE])
    for row in FIGURE:
        a, n, b, m = row
        print(row, "observed pp", float(100 * (Fraction(a, n) - Fraction(b, m))))
        vals = list(contrasts(row))
        for idx, label in [(3, "composite"), (4, "death")]:
            diffs = [r[idx] for r in vals]
            print(
                label,
                "conditional bounds, pp",
                *(round(float(100 * f), 3) for f in (min(diffs), max(diffs))),
            )

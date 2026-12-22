"""ST-013. Patients in the review's two D-dimer groups, and the RAPID trial's group sizes in Table 1 against Figure 2."""

import hashlib
import subprocess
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
# Deaths in the same order, supplement, Figure S6.
DEATHS = [(2, 113, 9, 125), (2, 115, 9, 112)]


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
        ["pdftotext", "-q", "-layout", "-", "-"], input=pdf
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
        (supplement[29], ["2/113 (1.8) 9/125", "2/115 (1.7) 9/112", "0/54 (0) 4/51"]),
    ]:
        for term in terms:
            if term not in s:
                raise ValueError("Check printed row: " + term)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--archive",
        type=Path,
        help="Directory containing the three original PDF filenames",
    )
    verify(parser.parse_args().archive)
    # The review prints N = 630 and N = 1075 for the largest trial; its appendix, Table S6, splits them.
    high, low = (339, 291, 228, 237, 129, 124), (570, 505, 32, 33, 103, 106)
    for name, groups in (("high", high), ("low", low)):
        print(f"Review, {name} D-dimer: {' + '.join(map(str, groups))} = {sum(groups):,} patients")
    print("RAPID, Table 1, patients on full and on usual dose")
    print("  below twice the upper limit of normal: {} and {}".format(*BASELINE[0]))
    print("  three higher bands added: {} and {}".format(*map(sum, zip(*BASELINE[1:]))))
    print("RAPID, Figure 2, events on full and on usual dose")
    names = "below twice the upper limit", "at twice or above"
    for name, (a, n, b, m) in zip(names, FIGURE):
        print(f"  {name}: {a} of {n} and {b} of {m}, odds ratio {a * (m - b) / (b * (n - a)):.2f}")
    print("RAPID, supplement Figure S6, deaths on full and on usual dose")
    for name, row in zip(names, DEATHS):
        print("  {}: {} of {} and {} of {}".format(name, *row))

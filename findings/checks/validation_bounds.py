"""Exact bounds for the specified ten-run interpretation of ST-033."""

from fractions import Fraction as Q
from hashlib import sha256
from io import BytesIO
from math import ceil, floor
from urllib.request import urlopen
from zipfile import ZipFile
import json
from defusedxml.ElementTree import fromstring

BASE = "https://pmc-oa-opendata.s3.amazonaws.com/PMC13243428.1/"
EPS = Q(1, 20000)


def fetch(name, digest):
    with urlopen(BASE + name, timeout=45) as response:
        data = response.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError("Source changed: " + name)
    return data


def possible_count(n, mean):
    return ceil(n * (mean - EPS)) <= floor(n * (mean + EPS))


def bounds(a, p, r, f):
    gap = 10 * (p + r - 2 * f + 4 * EPS)
    min_r = 1 - 10 * (1 - r + EPS)
    if not (0 <= 2 * gap < Q(".12") ** 2 and min_r - Q(".12") > Q(".27")):
        raise ValueError("Per-run precision bound unavailable")
    return {
        "death_max": Q(".16") * (1 - r + EPS + (1 - p + EPS) / Q(".27")),
        "reported_min": 1 - a - EPS,
        "reported_max": 1 - a + EPS,
        "survival_min": Q(".84") * (1 - r - EPS + min_r * (1 - p - EPS)),
    }


def main():
    root = fromstring(
        fetch(
            "PMC13243428.1.xml",
            "0cfa9b5e2a0fdaddee9888359cb7de7c60e9c45879fabdc8e2adf5196aa5b6c6",
        )
    )
    with ZipFile(
        BytesIO(
            fetch(
                "Table1.docx",
                "c2ea22098e15cd7018f3bec33de5beaa191b668073d58fdac2ef3753c21ecb88",
            )
        )
    ) as z:
        doc = fromstring(z.read("word/document.xml"))
    rows = [
        ["".join(c.itertext()) for c in row]
        for row in root.findall(".//table-wrap")[1].findall(".//tr")
    ]
    (row,) = [v for v in rows if v[:2] == ["RandomOverSampler", "LGBM"]]
    sex = [
        ["".join(c.itertext()) for c in row.findall("{*}tc")]
        for row in doc.findall(".//{*}tr")
    ][5:7]
    counts = [sum(int(v[i].split("(")[0]) for v in sex) for i in (3, 4)]
    if counts != [372, 2021] or row[2:] != [
        "0.9241",
        "0.9112",
        "0.9397",
        "0.9252",
        "0.9761",
    ]:
        raise ValueError("Unexpected table")
    a, p, r, f = map(Q, row[2:6])
    print(
        json.dumps(
            dict(
                counts=counts,
                errors={k: float(v) for k, v in bounds(a, p, r, f).items()},
                harmonic_of_means=float(2 * p * r / (p + r)),
                fixed_size_479_possible=possible_count(4790, a),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

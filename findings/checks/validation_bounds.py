"""ST-033. Can averaging ten test sets with about 15.5% deaths give the RandomOverSampler row of Table 2? No, by exact bounds."""

from fractions import Fraction as Q
from hashlib import sha256
from io import BytesIO
from urllib.request import urlopen
from zipfile import ZipFile
from defusedxml.ElementTree import fromstring

BASE = "https://pmc-oa-opendata.s3.amazonaws.com/PMC13243428.1/"
EPS = Q(1, 20000)


def fetch(name, digest):
    with urlopen(BASE + name, timeout=45) as response:
        data = response.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError("Source changed: " + name)
    return data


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
    b = {k: f"{float(v):.2%}" for k, v in bounds(a, p, r, f).items()}
    print(f"{counts[0]} deaths in {sum(counts):,} patients ({counts[0] / sum(counts):.1%})")
    print(f"Table 2, RandomOverSampler: accuracy {row[2]}, so {float(1 - a):.2%} of the predictions were wrong")
    print("ten test sets with at most 16% deaths and the printed precision, recall and F1: at most", b["death_max"], "wrong")
    print("the same if those three are for survivors, at least 84% of each test set: at least", b["survival_min"], "wrong")


if __name__ == "__main__":
    main()

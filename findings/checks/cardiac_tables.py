"""ST-050. Read only the specified published aggregate tables."""

import hashlib, json, re
from decimal import Decimal
from fractions import Fraction
from urllib.request import urlopen
from defusedxml import ElementTree as ET

HASHES = {
    "PMC8556588": "8f5553dcda62684337f3d4db212ed04f856a2d523e3975c509586d8b5e086803",
    "PMC9610190": "62fddcfa875a81b40f85d806632b84920326e59f297ab21bba06ef54c7da8706",
}


def read(k, data=None):
    if data is None:
        with urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.xml", timeout=35
        ) as response:
            data = response.read(4_000_000)
    if hashlib.sha256(data).hexdigest() != HASHES[k]:
        raise ValueError("source version changed")
    root = ET.fromstring(data)

    def cells(row):
        return [
            " ".join("".join(cell.itertext()).split()).replace("−", "-") for cell in row
        ]

    return [
        [[s for s in cells(row)] for row in w.iter("tr")]
        for w in root.iter("table-wrap")
    ]


def effects(rows, column):
    res = {}
    for row in rows:
        if len(row) <= column:
            continue
        hit = re.fullmatch(r"([\d.]+)\s*\(([\d.]+)\s*[-–]\s*([\d.]+)\)", row[column])
        if hit:
            triple = tuple(map(Decimal, hit.groups()))
            if triple in res:
                raise ValueError("non-unique effect")
            res[triple] = row[0]
    return res


def stats(rows):
    return {
        tuple(row[-2:]): row[0]
        for row in rows
        if len(row) == 7 and re.fullmatch(r"-?\d+\.\d+", row[-2]) and row[-1]
    }


def chi(a, b, c, d):
    return Fraction(
        (a + b + c + d) * (a * d - b * c) ** 2, (a + b) * (c + d) * (a + c) * (b + d)
    )


def feasible(n, m, deaths, reported):
    # All positive 2x2 tables with the specified margins, in either orientation.
    out = []
    for x in range(max(1, deaths - m + 1), min(n, deaths)):
        y = deaths - x
        odds = Fraction(x * (m - y), y * (n - x))
        if any(
            abs(v - Fraction(reported)) <= Fraction(1, 2000) for v in (odds, 1 / odds)
        ):
            out.append(x)
    return out


def report(w, p):
    a, b = effects(w[2], 1), effects(p[2], 2)
    x, y = stats(w[0]), stats(p[1])

    def counts(rows, name):
        (row,) = [r for r in rows if r[0] == name]
        return [int(s.split()[0]) for s in row[3:5]]

    severe = [
        counts(w[0], "Severe") + counts(w[0], "Nonsevere"),
        counts(p[1], "Severe") + counts(p[1], "Non-severe"),
    ]
    return dict(
        row_counts=[len(a), len(b)],
        matched=[[a[z], b[z]] for z in b if z in a],
        statistics=[[x[z], y[z]] for z in y if z in x],
        severe=severe,
        chi=[float(chi(*v)) for v in severe],
        normal_n=sum(counts(p[1], s)[1] for s in ["Male", "Female"]),
        sex_fits=feasible(351, 149, 457, "0.618"),
        severity_fits=feasible(467, 33, 457, "2.621"),
    )


if __name__ == "__main__":
    print(json.dumps(report(*(read(k) for k in HASHES)), indent=2))

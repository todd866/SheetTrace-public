"""Aggregate audit of Medicine 102:e35553. Never write or print person-level rows."""

from hashlib import sha256
from io import BytesIO
import json
from math import sqrt, erfc, comb
from statistics import mean, stdev
import subprocess

BASE = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10615494.1/"
DIGEST = "6b1265b169f0dccbe193b3a315d1d6f6f6f6eab4f6ae3373d5cc2bf9261bdcb5"
XML = "0bc28a95f7b329d9125ee078c1d8f344596e6617d5cc86a4bb96f420ad4adf90"


def fetch(url, expected):
    b = subprocess.check_output(
        ["curl", "-fsSL", "--max-time", "40", "--max-filesize", "5000000", url]
    )
    if sha256(b).hexdigest() != expected:
        raise ValueError("Source version changed")
    return b


def read():
    from openpyxl import load_workbook
    from defusedxml import ElementTree as ET
    import zipfile

    fetch("https://links.lww.com/MD/K443", DIGEST)
    data = fetch(BASE + "medi-102-e35553-s001.xlsx", DIGEST)
    article = ET.fromstring(fetch(BASE + "PMC10615494.1.xml", XML))
    tables = [
        [["".join(c.itertext()).strip() for c in row] for row in w.iter("tr")]
        for w in article.iter("table-wrap")
    ]
    with zipfile.ZipFile(BytesIO(data)) as z:
        for f in z.namelist():
            if f.startswith("xl/worksheets/sheet") and f.endswith(".xml"):
                assert not ET.fromstring(z.read(f)).findall(".//{*}f")
    wb = load_workbook(BytesIO(data), read_only=True, data_only=True)
    try:
        sheet, *other = wb.worksheets
        assert not any(v is not None for s in other for r in s.values for v in r)
        h, *rows = list(sheet.values)
    finally:
        wb.close()
    assert not any(x is not None for r in [h, *rows] for x in r[52:])
    assert not any(x is not None for r in rows[826:] for x in r)
    assert [h[j] for j in (0, 1, 19, 43, 44, 48, 50, 51)] == [
        "AGE",
        "GENDER",
        "TROPONIN",
        "fQRS PRESENCE",
        "QTC",
        "Cardiac injury",
        "RESPIRATORY FAILURE",
        "EXiTUS",
    ]
    rows = [r[:52] for r in rows[:826]]
    assert len(rows) == 826 and all(any(v is not None for v in row) for row in rows)
    return rows, tables


def repeated(rows, lag, width):
    matches = [
        all(type(u) == type(v) and u == v for u, v in zip(a[:width], b[:width]))
        for a, b in zip(rows, rows[lag:])
    ]
    return sum(matches), next((i for i, v in enumerate(matches) if not v), len(matches))


def chi(groups):
    (a, n), (b, m) = groups
    p = (a + b) / (n + m)
    se = sqrt(p * (1 - p) * (1 / n + 1 / m))
    return [
        erfc(max(0, abs(a / n - b / m) - cc * (1 / n + 1 / m)) / se / sqrt(2))
        for cc in (0, 0.5)
    ]


def auc(group, outcome, cut):
    died = [r[19] for r in group if r[outcome]]
    alive = [r[19] for r in group if not r[outcome]]
    return dict(
        positive=len(died),
        negative=len(alive),
        tp=sum(x >= cut for x in died),
        tn=sum(x < cut for x in alive),
        equal=sum(x == cut for x in died + alive),
        auc=sum((x > y) + 0.5 * (x == y) for x in died for y in alive)
        / (len(died) * len(alive)),
    )


def fisher(counts):
    # Two-sided conditional probability, summing masses no higher than observed.
    (x, n), (y, m) = counts
    total = x + y

    def weight(i):
        return comb(n, i) * comb(m, total - i)

    limit = weight(x)
    return sum(
        w
        for w in map(weight, range(max(0, total - m), min(total, n) + 1))
        if w <= limit
    ) / comb(n + m, total)


def choices(rows, lag, j):
    fixed = [0, 0]
    varying = [0, 0]
    size = [0, 0]
    for a, b in zip(rows[:lag], rows[lag : 2 * lag]):
        assert a[1] == b[1]
        g = int(a[1])
        size[g] += 1
        fixed[g] += int(min(a[j], b[j]))
        varying[g] += int(a[j] != b[j])
    for r in rows[2 * lag :]:
        size[int(r[1])] += 1
        fixed[int(r[1])] += int(r[j])
    ps = [
        fisher([(fixed[0] + i, size[0]), (fixed[1] + l, size[1])])
        for i in range(varying[0] + 1)
        for l in range(varying[1] + 1)
    ]
    return [min(ps), max(ps)]


def compare(rows, tables):
    groups = [[r for r in rows if r[1] == g] for g in [0, 1]]
    result = dict(n=list(map(len, groups)))
    result["summaries"] = {
        i: [[mean(x[i] for x in g), stdev(x[i] for x in g)] for g in groups]
        for i in (0, 19, 44, 45, 46)
    }
    result["roc"] = {
        i: [auc(g, i, cut) for cut, g in zip(cuts, groups)]
        for i, cuts in [
            (51, (371, 325)),
            (48, (93, 28)),
            (49, (195, 32)),
            (50, (98, 52)),
            (47, (177, 37)),
        ]
    }
    binary = [
        row
        for row in tables[0]
        if len(row) == 5
        and "(" in row[1]
        and row[1][0].isdigit()
        and not row[0].startswith(("Hospitalization", "Cumulative", "Need for ICU"))
    ]
    indexes = [
        13,
        16,
        12,
        15,
        17,
        10,
        14,
        11,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        47,
        48,
        49,
        50,
        51,
    ]
    assert len(binary) == len(indexes), [r[0] for r in binary]
    result["tests"] = {}
    for j, row in zip(indexes, binary):
        assert all(x[j] in (0, 1) for x in rows)
        counts = [(int(sum(r[j] for r in g)), len(g)) for g in groups]
        result["tests"][j] = dict(
            name=row[0],
            printed=[int(x.split("(")[0]) for x in row[2:4]],
            observed=[v for v, n in counts],
            p=chi(counts),
            fisher=fisher(counts),
            printed_p=row[-1],
        )
    return result


def audit():
    rows, tables = read()
    assert all(v is not None for r in rows for v in r[:43])
    assert repeated(rows, 412, 43) == (412, 412)
    changes = [
        sum(a[j] != b[j] for a, b in zip(rows[:412], rows[412:824])) for j in range(52)
    ]

    def number(s):
        return float(str(s).replace(",", "."))

    numeric = [
        tuple(
            number(x)
            if i in (*range(18), 19, 43, 44, 45, 46, 47, 48, 49, 50, 51)
            else None
            for i, x in enumerate(r)
        )
        for r in rows
    ]
    assert [sum(r[1] == g for r in numeric) for g in (0, 1)] == [438, 388]
    full = compare(numeric, tables)
    assert all(sum(v["observed"]) == sum(v["printed"]) for v in full["tests"].values())
    assert {j for j, v in full["tests"].items() if v["observed"] != v["printed"]} == {
        2,
        50,
    }

    def matches(v, p):
        return (
            p < 0.001
            if v["printed_p"] == "<.001"
            else round(p, 3) == float(v["printed_p"])
        )

    checks = list(full["tests"].values())
    return dict(
        matching_p=[
            sum(matches(v, x) for v, x in zip(checks, values))
            for values in (
                [v["fisher"] for v in checks],
                [v["p"][0] for v in checks],
                [v["p"][1] for v in checks],
            )
        ],
        changes=changes,
        identical=sum(a == b for a, b in zip(rows[:412], rows[412:824])),
        full=full,
        ranges={i: choices(numeric, 412, i) for i in full["tests"]},
        first=compare(numeric[:412] + numeric[824:], tables),
        second=compare(numeric[412:], tables),
    )


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

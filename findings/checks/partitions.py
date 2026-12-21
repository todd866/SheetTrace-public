"""ST-093/094. Audit group counts and the smallest variance allowed by age bands."""

from fractions import Fraction as F
from hashlib import sha256
from math import sqrt
import re
from urllib.request import urlopen
from xml.etree import ElementTree as ET

DIGESTS = {
    "PMC8608304": (
        "b2c62cb13a4bab4c8e103c524905e39c96e3419b15ecbf7824722abeaee8aee1",
        "33531e7d29d1cd9ef9738160df64656f85730aee10d099bf5ec25b9b2fed9eee",
    ),
    "PMC9737649": (
        "76eff47ef2459814dd984df46e8c5c26f9773bfccb8053f3e6dc43de79a85c65",
        "03ebb5c937bd31ec119735d7b89bec12e29e559e7e54ae1fc51667e9d8a30072",
    ),
}


def source(k):
    for ext, digest in zip(("xml", "pdf"), DIGESTS[k]):
        with urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=40
        ) as r:
            data = r.read(20000001)
        if sha256(data).hexdigest() != digest:
            raise ValueError(k)
        if ext == "xml":
            root = ET.fromstring(data)
    return root


def variance_floor(bands):
    """(frequency, lower, upper), None permits an open-ended tail.
    At the optimum the projections of the centre have that same mean.
    Solve the linear equation between consecutive finite endpoints.
    """
    bands = list(bands)
    if not bands or any(
        n <= 0 or (l is not None and h is not None and l > h) for n, l, h in bands
    ):
        raise ValueError("invalid bands")
    cuts = sorted({F(z) for _, l, h in bands for z in (l, h) if z is not None})
    if not cuts:
        return F(0), F(0)

    def project(x, l, h):
        if l is not None and x < l:
            return F(l)
        if h is not None and x > h:
            return F(h)
        return x

    total = sum(n for n, _, _ in bands)

    def delta(x):
        return sum(n * (x - project(x, l, h)) for n, l, h in bands)

    a = cuts[0]
    for b in cuts:
        if delta(b) >= 0:
            x = b if delta(b) == 0 else a - delta(a) * (b - a) / (delta(b) - delta(a))
            if delta(x) != 0:
                raise ArithmeticError
            return x, sum(n * (x - project(x, l, h)) ** 2 for n, l, h in bands) / total
        a = b
    raise ArithmeticError


def rows(root, index):
    return [
        ["".join(c.itertext()).strip() for c in tr]
        for tr in root.findall(".//table-wrap")[index - 1].iter("tr")
    ]


def gender_or(males, infected):
    """Positive cells only, unweighted counts, 1.91 to nearest 0.01."""
    result = []
    for a in range(1, min(males, infected)):
        b = males - a
        c = infected - a
        d = 1690 - males - c
        if d > 0 and 381 * b * c <= 200 * a * d <= 383 * b * c:
            result.append(a)
    return result


def prevention(root):
    t = rows(root, 1)

    def margin(i, j):
        return [
            sum(int(re.search(r"(\d+) of ", r[c])[1]) for r in t[i:j])
            for c in (1, 2, 3)
        ]

    parts = {
        k: margin(i, j)
        for k, i, j in [
            ("overall", 1, 2),
            ("age", 3, 10),
            ("income", 11, 17),
            ("occupation", 18, 26),
        ]
    }
    counts = [int(re.search(r"(\d+) of ", r[3])[1]) for r in t[3:10]]
    endpoints = [0, 10, 20, 30, 40, 50, 60, None]
    centre, v = variance_floor(zip(counts, endpoints, endpoints[1:]))
    p = rows(root, 3)
    unequal = sum(
        F(a) != F(b) for i in (13, 15, 17, 19) for a, b in zip(p[i][-4:], p[i + 1][-4:])
    )
    return dict(
        margins=parts,
        counts=counts,
        centre=str(centre),
        variance=str(v),
        sd=sqrt(v),
        different=unequal,
        compatible={str(n): gender_or(parts["overall"][0], n) for n in (195, 202)},
    )


def vitamins(root):
    t = rows(root, 2)

    def pair(x):
        m = re.search(r"(\d+)/(\d+)", x)
        return int(m[1]), int(m[2])

    margins = {}
    for label, i, j in [
        ("sex", 3, 5),
        ("age", 6, 14),
        ("recovery time", 22, 26),
        ("symptom duration", 41, 45),
        ("severity", 46, 49),
        ("outcome", 50, 52),
    ]:
        cols = [[pair(r[c]) for r in t[i:j]] for c in range(1, 7)]
        if any(sum(d for _, d in col) != 503 for col in cols):
            raise ValueError(label)
        margins[label] = [sum(n for n, _ in col) for col in cols]
    data = [r for r in t if len(r) == 13 and "/" in r[1]]
    return dict(
        margins=margins,
        yes_equal=sum(pair(r[1]) == pair(r[3]) for r in data),
        rows=len(data),
        death=[pair(c)[0] for c in t[50][1:7]],
        recovery=[pair(c)[0] for c in t[51][1:7]],
    )


if __name__ == "__main__":
    import json

    print(
        json.dumps([prevention(source("PMC8608304")), vitamins(source("PMC9737649"))])
    )

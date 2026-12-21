"""ST-051. Figure 2A weight sensitivity and separate Table 1 approximation."""

from math import exp, log, sqrt
from statistics import NormalDist
import re
from itertools import product


def remove(pooled, row, weight):
    return exp((log(pooled) - weight * log(row)) / (1 - weight))


def bounds():
    rr = [remove(*x) for x in product((1.405, 1.415), (1.195, 1.205), (0.0085, 0.0095))]
    return min(rr), max(rr)


def reconstruct(rows, omit=None, zero=None):
    z = NormalDist().inv_cdf(0.975)
    data = []
    for r in rows[1:]:
        if not r[8].startswith("OR") or (omit and r[0].startswith(omit)):
            continue
        x, l, h = map(float, re.findall(r"[0-9]+(?:\.[0-9]+)?", r[8]))
        if l == 0:
            if zero == "omit":
                continue
            l = zero or x * x / h
        data.append((log(x), (log(h / l) / (2 * z)) ** 2))

    def fit(t):
        w = [1 / (s + t) for _, s in data]
        m = sum(i * y for i, (y, s) in zip(w, data)) / sum(w)
        q = sum(i * (y - m) ** 2 for i, (y, s) in zip(w, data))
        return (
            [exp(m + a / sqrt(sum(w))) for a in (0, -z, z)],
            (q - len(w) + 1) / (sum(w) - sum(i * i for i in w) / sum(w)),
            max(0, 1 - (len(w) - 1) / q) if q else 0,
        )

    _, tau, I = fit(0)
    return len(data), max(0, tau), I, fit(max(0, tau))[0], fit(0.0694)[0]


def read(data=None):
    import hashlib
    from defusedxml import ElementTree as ET
    from urllib.request import urlopen

    if data is None:
        with urlopen(
            "https://pmc-oa-opendata.s3.amazonaws.com/PMC8355578.1/PMC8355578.1.xml",
            timeout=40,
        ) as response:
            data = response.read(5_000_000)
    if (
        hashlib.sha256(data).hexdigest()
        != "4ec2543a4e4f1b5e75d205789178bf8743eb36e8956834d27a5b41a577f317cf"
    ):
        raise ValueError("source version changed")
    t = ET.fromstring(data).find(".//table-wrap")
    return [["".join(c.itertext()).strip() for c in row] for row in t.iter("tr")]


if __name__ == "__main__":
    print(remove(1.41, 1.2, 0.009), bounds())
    rows = read()
    for label in (None, "Garcia", "Talavera"):
        print(label, reconstruct(rows, label), reconstruct(rows, label, "omit"))

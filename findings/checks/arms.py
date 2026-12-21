"""Recompute selected published totals and compare equal margins in Table 1."""

import hashlib
import re
from urllib.request import urlopen

from defusedxml import ElementTree as ET
from scipy.stats import chi2_contingency

HASHES = {
    "PMC10704623": "c69c71823d057db55e023c3907dac61e51eec6491df27fc8146d502c1108dda0",
    "PMC12959602": "84b2b290a6875e9e27e3e6a0de9a54bcfe5b8e67babde7001abe0b26a52931b8",
    "PMC9116967": "6eed749d639ac11f8a5b3ac47527a9b1afc8f131fcb246ff4962b6d1c323b366",
}


def tables(pmc):
    raw = urlopen(
        f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml", timeout=45
    ).read()
    if hashlib.sha256(raw).hexdigest() != HASHES[pmc]:
        raise ValueError("Source changed")
    return [
        [[" ".join("".join(x.itertext()).split()) for x in row] for row in t.iter("tr")]
        for t in ET.fromstring(raw).findall("./body//table-wrap")
    ]


def check(row):
    total, a, b = [int(v.split()[0]) for v in row[1:4]]
    if total == a + b:
        raise ValueError("Recheck reported counts")
    print(row[0], total, "reported vs", a + b, "summed")
    return total, a, b


def run():
    t = tables("PMC12959602")[0]
    check(t[35])
    check(t[44])
    for i, j in [(39, 40), (42, 45), (52, 70), (53, 69)]:
        x, y = t[i], t[j]
        if x[1:4] != y[1:4] or x[4] == y[4]:
            raise ValueError("Check alignment")
        a, b = [int(s.split()[0]) for s in x[2:4]]
        p = chi2_contingency([[a, 137 - a], [b, 138 - b]], correction=False).pvalue
        print(x[0], y[0], x[4], y[4], "Pearson with full denominators", round(p, 4))
    first, second = tables("PMC9116967")[:2]
    check(first[22])
    idx = next(
        i
        for i, r in enumerate(second)
        if "history of congestive heart failure" in r[0].lower()
    )
    print(
        "Heart failure subgroup denominators",
        [int(re.search(r"\((\d+)\)", s)[1]) for s in second[idx + 1][1:3]],
    )
    t = tables("PMC10704623")[0]
    check(t[18])
    print(
        "Discharge days 2–6, column sums",
        [
            sum(int(r[j + int(i == 0)].split()[0]) for i, r in enumerate(t[17:22]))
            for j in (1, 2, 3)
        ],
    )


if __name__ == "__main__":
    run()

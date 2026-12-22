"""ST-006 to ST-008. Adds up the two groups in rows of three published baseline tables."""

import hashlib
import re
from urllib.request import urlopen

from defusedxml import ElementTree as ET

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


def groups(row):
    total, a, b = [int(v.split()[0]) for v in row[1:4]]
    return f"{total} in all, {a} + {b} = {a + b} in the two groups"


def run():
    t = tables("PMC12959602")[0]
    for row in (t[35], t[44]):
        print("ST-006. Table 1,", row[0] + ":", groups(row))
    first, second = tables("PMC9116967")[:2]
    print("ST-007. Table 1,", first[22][0] + ":", groups(first[22]))
    i = next(i for i, r in enumerate(second) if "history of congestive heart failure" in r[0].lower())
    yes, no = [[int(re.search(r"\((\d+)\)", s)[1]) for s in r[1:3]] for r in second[i + 1 : i + 3]]
    a, b = (f"{y} of {y + n} ({y / (y + n):.1%})" for y, n in zip(yes, no))
    print(f"ST-007. Table 2, history of heart failure: {a} and {b}")
    t = tables("PMC10704623")[0]
    print("ST-008. Table 1, discharged on day 3:", groups(t[18]))
    everyone, treated, placebo = [
        sum(int(r[j + int(i == 0)].split()[0]) for i, r in enumerate(t[17:22])) for j in (1, 2, 3)
    ]
    print(f"ST-008. Table 1, days 2 to 6 added: {everyone} in all, {treated} treated, {placebo} placebo")


if __name__ == "__main__":
    run()

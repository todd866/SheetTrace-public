"""ST-030. Follow three printed triples and their explicit citation links in JATS."""

from decimal import Decimal
from hashlib import sha256
import json, re
from urllib.request import urlopen
from defusedxml import ElementTree as ET

HASHES = {
    "PMC10476721": "2570f980accf05c38fd4c61329d385b4153cdfa02fc18ff821b26d4a22ee42a0",
    "PMC10914278": "bde5042b165029dea664d51ee8003bfbd4a4b6e2ff773f05032dabf4d40d5955",
    "PMC7504386": "2551ce5654184330a370247e10d223af392050c0387df486701bc1cd70ea23a1",
    "PMC8559994": "704971b8e64b938abf0d9fb29030ec5bbcda37ccba7dcbab3c308f469651eb11",
    "PMC9035511": "769633683a2e969cd26e604543d3beda2f13cf56e0acc693239560671a5b9b2e",
    "PMC9509009": "4ebe6ada571ec53b8c7ddfe480173d3645023116c1aa6a95bc4c7cca8d2ff361",
}
CASES = [
    ("PMC7504386", "PMC8559994", 1, "2.24", "2.41", "4.64"),
    ("PMC9509009", "PMC10914278", 1, "0.65", "0.74", "3.87"),
    ("PMC9035511", "PMC10476721", 4, "0.134", "0.270", "0.660"),
]


def numbers(s):
    s = re.sub(r"(?i)\b95\s*%\s*[,;:]?\s*(?=CI\b|confidence interval)", " ", s)
    return [
        Decimal(x)
        for x in re.findall(r"(?<![0-9])(?:[0-9]+[.][0-9]+|[0-9]+|[.][0-9]+)", s)
    ]


def fetch(k):
    with urlopen(
        f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.xml", timeout=30
    ) as response:
        data = response.read(12000000)
    if sha256(data).hexdigest() != HASHES[k]:
        raise ValueError("source has changed: " + k)
    return ET.fromstring(data)


def contains(row, triple):
    vals = numbers(" ".join(row.itertext()))
    return any(vals[i : i + 3] == triple for i in range(len(vals) - 2))


def find(root, n, triple, refs=None):
    for t in root.iter("table-wrap"):
        if " ".join(t.findtext("label", "").split()).rstrip(".") != f"Table {n}":
            continue
        for i, row in enumerate(t.iter("tr"), 1):
            links = {
                rid
                for x in row.iter("xref")
                if x.get("ref-type") == "bibr"
                for rid in x.get("rid", "").split()
            }
            if contains(row, triple) and (refs is None or refs & links):
                return i
    raise ValueError("required table row or citation missing")


def verify(case, load=fetch):
    a, b, n, *strings = case
    t = load(a)
    r = load(b)
    source = t.findtext(".//article-id[@pub-id-type='pmid']")
    if not source:
        raise ValueError("missing source identifier")
    refs = {
        x.get("id")
        for x in r.iter("ref")
        if any(
            v.get("pub-id-type") == "pmid" and v.text == source
            for v in x.iter("pub-id")
        )
    }
    triple = list(map(Decimal, strings))
    if triple[0] >= triple[1] or triple[1] >= triple[2]:
        raise ValueError("expected estimate below interval")
    return dict(
        source=a,
        review=b,
        source_row=find(t, 3, triple),
        review_row=find(r, n, triple, refs),
        estimate_and_limits=strings,
    )


if __name__ == "__main__":
    print(json.dumps([verify(c) for c in CASES], indent=2))

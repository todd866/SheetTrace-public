"""ST-092. Direct Mantel-Haenszel fixed-effect comparisons in Figure 5."""

from hashlib import sha256
from urllib.request import urlopen
from xml.etree import ElementTree
from math import log, sqrt

if __package__:
    from .trial_windows import rr
else:
    from trial_windows import rr

# Ordered as in the figure. Each tuple is vaccinated, total in each arm.
FLU = [
    (788, 940, 916, 1066),
    (18, 175, 6, 175),
    (279138, 345493, 277407, 346327),
    (755, 1336, 903, 1930),
    (57, 134, 31, 68),
    (376, 1832, 281, 1781),
    (6401, 10442, 6240, 10281),
    (6265, 10321, 6240, 10281),
    (239, 780, 148, 695),
    (1343, 1402, 1224, 1291),
]
PNEUMO = [(308, 940, 291, 1066), (583, 1336, 799, 1930), (38, 780, 24, 695)]
ZOSTER = [(33, 250, 21, 424), (13, 250, 30, 1665)]
LABELLED_COVID = [(4055, 7636, 4108, 7721)]


def verify():
    base = "https://pmc-oa-opendata.s3.amazonaws.com/PMC12858736.1/"
    for name, digest in [
        (
            "10.1177_20552076261416313-fig5.jpg",
            "4fa7ecb6b8e12db9266287f9c4abfbbb19b1e1416075a4a2d77901ac1844ea72",
        ),
        (
            "PMC12858736.1.xml",
            "1731028e3780a5fd5899d41035daf36b35242cd03b742f761b470b6b9e1aec59",
        ),
    ]:
        with urlopen(base + name, timeout=45) as r:
            data = r.read(12000001)
        if sha256(data).hexdigest() != digest:
            raise ValueError(name)
    root = ElementTree.fromstring(data)
    rid = "bibr22-20552076261416313"
    ref = "".join(root.find(f".//ref[@id='{rid}']").itertext())
    if (
        "10.1001/jamainternmed.2020.1602" not in ref
        or "influenza vaccination" not in ref
    ):
        raise ValueError("reference 22")
    if not any(
        "COVID-19 vaccine.22" in "".join("".join(p.itertext()).splitlines())
        and p.find(f".//xref[@rid='{rid}']") is not None
        for p in root.iter("p")
    ):
        raise ValueError("citation link")


def combine(rows):
    a, n, c, m = rows[6]
    b, t, x, y = rows[7]
    if (c, m) != (x, y):
        raise ValueError("control mismatch")
    return rows[:6] + [(a + b, n + t, c, m)] + rows[8:]


def results():
    a, n, c, m = LABELLED_COVID[0]
    other = PNEUMO + ZOSTER
    return dict(
        printed=rr(FLU + other + LABELLED_COVID),
        labelled=rr(LABELLED_COVID),
        z=abs(log((a / n) / (c / m))) / sqrt(1 / a - 1 / n + 1 / c - 1 / m),
        without_labelled=rr(FLU + other),
        flu=rr(FLU),
        flu_combined=rr(combine(FLU)),
        both_changes=rr(combine(FLU) + other),
    )


if __name__ == "__main__":
    import json

    verify()
    print(json.dumps(results(), indent=2))

"""ST-150. Infer counts from the exact binomial limits before checking predictions."""

import re, sys
from pathlib import Path
from functools import lru_cache
from defusedxml import ElementTree as ET
from scipy.stats import beta

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.base_rate import values, interval, bounds
from findings.checks.henan import fetch


def text(e):
    return " ".join("".join(e.itertext()).split())


@lru_cache(None)
def index(n):
    z = {}
    for k in range(n + 1):
        l = beta.ppf(0.025, k, n - k + 1) if k else 0
        h = beta.ppf(0.975, k + 1, n - k) if k < n else 1
        z.setdefault((round(100 * l, 1), round(100 * h, 1)), []).append(k)
    return z


def nums(s):
    return list(map(float, re.findall(r"\d+(?:\.\d+)?", s)))


def recover(s, n):
    v, l, h = nums(s)
    (k,) = index(n)[l, h]
    assert abs(100 * k / n - v) < 0.0551
    return k


def check(rows):
    lo, hi = 0, 1
    nvals = nci = 0
    for name, (sen, spe, pos, neg) in rows.items():
        a, b = recover(sen, 18), recover(spe, 231)
        se, sp = a / 18, b / 231
        raw = values(se, sp, 18 / 249)
        pv = values(se, sp, 0.1)
        bands = []
        for s, v, args in [
            (pos, pv[0], (a, 18, 231 - b, 231, 0.1)),
            (neg, pv[1], (b, 231, 18 - a, 18, 0.9)),
        ]:
            if v is None:
                assert s == "NA"
                bands.append(None)
                continue
            point, *ci = nums(s)
            assert round(100 * v, 1) == point
            nvals += 1
            if ci:
                assert [round(100 * y, 1) for y in interval(*args)] == ci
                nci += 1
            radius = 0.0005 if "." in s.split()[0] else 0.005
            bands.append((max(0, point / 100 - radius), min(1, point / 100 + radius)))
        l, h = bounds((se, se), (sp, sp), *bands)
        lo, hi = max(lo, l), min(hi, h)
        print(name, a, b, raw, pv)
    print(nvals, nci, lo, hi)
    assert (nvals, nci) == (13, 12) and 0.099 < lo < 0.1 < hi < 0.101


def main():
    p = "PMC10227991"
    r = ET.fromstring(
        fetch(
            p,
            p + ".1.xml",
            "dc8e127e42f672a58d34ae642a8492fa4f22b285cd634c99647b87ff1bb61726",
        )
    )
    assert r.findtext('.//article-id[@pub-id-type="doi"]') == "10.1002/ams2.851"
    t = {text(e.find("label")): e for e in r.findall("./body//table-wrap")}
    assert [text(e) for e in t["TABLE 1"].find(".//tr")][1:4] == [
        "All (n = 249)",
        "Severe disease (n = 18)",
        "Nonsevere disease (n = 231)",
    ]
    rows = {}
    for tr in t["TABLE 4"].findall(".//tbody/tr"):
        name, *cells = map(text, tr)
        if len(cells) == 4:
            assert rows.setdefault(name, cells) == cells
    assert len(rows) == 7
    check(rows)
    p = "PMC11937321"
    r = ET.fromstring(
        fetch(
            p,
            p + ".1.xml",
            "43457f5b1e66eeb6e1b201dea173c659bab848b476cd6e4bb7bec4b6c79e46f6",
        )
    )
    t = r.findall("./body//table-wrap")[4]
    assert "10% patient severity rate" in text(t.find("caption"))
    rows = t.findall(".//tbody/tr")
    assert len(rows) == 3
    for row in rows:
        l, h = bounds(
            *[
                (float(text(c)) - 0.0005, float(text(c)) + 0.0005)
                for c in list(row)[-4:]
            ]
        )
        assert l <= 0.1 <= h


if __name__ == "__main__":
    main()

"""Compare the trial's archived XML tables. No person-level information required."""

import hashlib
import json
import re
from urllib.request import urlopen

from defusedxml import ElementTree as ET
from scipy.stats import chi2_contingency, fisher_exact

HASHES = {
    "PMC8130786.xml": "4913d3173c81391a78c37430605225bde5bb55778bb08a9e4beb3118b479cf69",
    "PMC9075709.xml": "ff9773ef34def3546c25c0fcbd6a9c7e60e1c8eede2164a8b49f16aed6d2c54f",
}


def read(name, url):
    data = urlopen(url, timeout=45).read()
    if name.endswith(".xml") and hashlib.sha256(data).hexdigest() != HASHES[name]:
        raise ValueError("Article XML changed. Recheck source.")
    return data, hashlib.sha256(data).hexdigest()


def table(t):
    return [
        [" ".join("".join(x.itertext()).split()) for x in row] for row in t.iter("tr")
    ]


def counts(row):
    return [int(re.match(r"\d+", v)[0]) for v in row]


def test(a, b):
    m = [[a, 27 - a], [b, 27 - b]]
    return {
        "pearson": float(chi2_contingency(m, correction=False).pvalue),
        "yates": float(chi2_contingency(m).pvalue),
        "fisher": float(fisher_exact(m).pvalue),
    }


def audit():
    out = {}
    for name in ["PMC8130786", "PMC9075709"]:
        raw, h = read(
            name + ".xml",
            f"https://pmc-oa-opendata.s3.amazonaws.com/{name}.1/{name}.1.xml",
        )
        root = ET.fromstring(raw)
        if "NCT04549376" not in "".join(root.itertext()):
            raise ValueError("wrong study")
        t1, t2 = map(table, root.findall("./body//table-wrap")[:2])
        first = name == "PMC8130786"
        t = t1 if first else t2
        result = {"sha256": h}
        for field in ["COVID Negative", "COVID Positive", "Present", "Absent"]:
            rows = [r for r in t if r[0] == field]
            if first:
                a, b = rows
                arms = a[1:5] + b[1:4]
                total = b[-1]
                p = a[7]
            else:
                (r,) = rows
                arms = r[2:6] + r[9:12]
                total = r[1]
                p = r[8]
            result[field] = dict(
                cells=arms, arm_sum=sum(counts(arms)), printed_total=total
            )
            if field == "COVID Negative":
                result["NI06_vs_control"] = p
        if first:
            result["pairwise_header"] = t2[0][1:5]
            result["pairwise_outcome"] = next(r for r in t2 if r[0] == "Outcome")[1:5]
        for a, b in [("COVID Negative", "COVID Positive"), ("Present", "Absent")]:
            result[a + "_denominators"] = [
                i + j
                for i, j in zip(counts(result[a]["cells"]), counts(result[b]["cells"]))
            ]
        out[name] = result
    x, y = [counts(t["COVID Negative"]["cells"]) for t in out.values()]
    if x != y or any(
        t["COVID Negative_denominators"] != [27] * 7 for t in out.values()
    ):
        raise ValueError("review changed tables")
    out["NI06_vs_control"] = test(x[2], x[3])
    out["NI04_vs_NI05"] = test(x[0], x[1])
    raw, h = read(
        "NCT04549376.json", "https://clinicaltrials.gov/api/v2/studies/NCT04549376"
    )
    p = json.loads(raw)["protocolSection"]
    out["registry"] = dict(
        sha256=h,
        enrollment=p["designModule"]["enrollmentInfo"],
        minimum=p["eligibilityModule"]["minimumAge"],
        dates=p["statusModule"],
        outcomes=p["outcomesModule"],
    )
    return out


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

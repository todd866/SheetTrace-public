"""Compare the filed analysis plan, current registry and published design for ST-011."""

import hashlib
import json
import subprocess
from math import sqrt
from statistics import NormalDist
from urllib.request import urlopen

NCT = "NCT04542213"
PLAN = f"https://cdn.clinicaltrials.gov/large-docs/13/{NCT}/Prot_SAP_000.pdf"
PAPER = "https://pmc-oa-opendata.s3.amazonaws.com/PMC8752656.1/PMC8752656.1.pdf"


def pages(url, digest):
    with urlopen(url, timeout=60) as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Source changed at {url}")
    text = subprocess.check_output(["pdftotext", "-layout", "-", "-"], input=raw)
    return [" ".join(s.split()) for s in text.decode().split("\f")]


def check(page, *terms):
    for term in terms:
        if term not in page:
            raise ValueError(f"Review extraction of {term!r}")
    print("Verified:", *terms, sep=" | ")


def approximate_n(a, b, alpha, power):
    z = NormalDist().inv_cdf
    pooled = (a + b) / 2
    null = z(1 - alpha / 2) * sqrt(2 * pooled * (1 - pooled))
    alt = z(power) * sqrt(a * (1 - a) + b * (1 - b))
    return ((null + alt) / (a - b)) ** 2


if __name__ == "__main__":
    plan = pages(
        PLAN, "4c65083fb46c286ced6964ccc2e64736be629ac6de7a7804f5bd0eeda379eb7e"
    )
    paper = pages(
        PAPER, "4e0c5af33044a1d4255f0e037eb743593cfb594579cda7c5a59e379ddc8d2e1f"
    )
    check(plan[10], "compare means", "final glucose level", "20 patients per group")
    check(
        plan[15],
        "requires assisted mechanical ventilation and / or when the patient dies",
    )
    check(plan[16], "complications and patient survival")
    check(
        paper[2],
        NCT,
        "There were two primary outcomes",
        "mechanical ventilation and, (2) mortality",
        "Secondary outcomes were glucose levels",
        "41 vs 13%",
        "35 patients per group",
    )
    n = approximate_n(0.41, 0.13, 0.05, 0.80)
    print(
        "Illustrative two-sided n per group before and after loss allowance",
        n,
        n / 0.80,
    )
    with urlopen(f"https://clinicaltrials.gov/api/v2/studies/{NCT}", timeout=60) as f:
        record = json.load(f)
    protocol = record["protocolSection"]
    print(
        "Registry last posted",
        protocol["statusModule"]["lastUpdatePostDateStruct"]["date"],
    )
    for role in ("primaryOutcomes", "secondaryOutcomes"):
        print(
            role,
            [(r["measure"], r["timeFrame"]) for r in protocol["outcomesModule"][role]],
        )
    for doc in record["documentSection"]["largeDocumentModule"]["largeDocs"]:
        print(doc["filename"], doc.get("date"), doc.get("uploadDate"))

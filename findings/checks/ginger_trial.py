"""ST-143. Compare dated outcome lists and audit all numerical symptom p-values."""

from pathlib import Path
from hashlib import sha256
from fractions import Fraction
from io import BytesIO
from zipfile import ZipFile
from defusedxml import ElementTree as ET
from scipy.stats import chi2_contingency, fisher_exact
import sys, subprocess, html, re

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.fisher_tails import tails, size


def fetch(url):
    return subprocess.check_output(
        ["curl", "-fsSL", "--max-time", "45", "--max-filesize", "12000000", url]
    )


def document(pmc, name, digest):
    data = fetch(f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{name}")
    if sha256(data).hexdigest() != digest:
        raise ValueError("Source changed")
    return data


def text(t):
    return " ".join("".join(t.itertext()).split())


def registry():
    expected = {
        "135711": ["Body temperature", "Respiratory rate", "Oxygen saturation"],
        "203344": ["SARS-CoV-2 clearance", "fever", "White blood cell count"],
    }
    for version, labels in expected.items():
        page = fetch("https://www.irct.ir/trial/48114?revision=" + version).decode()
        assert "IRCT20200506047323N1" in page
        part = page.split('id="trial-primary_outcome"', 1)[1].split("<h3", 1)[0]
        actual = [
            html.unescape(" ".join(re.sub("<[^>]*>", " ", s).split()))
            for s in re.findall(
                r"Description\s*</dt>\s*<dd[^>]*>(.*?)</dd>", part, re.S
            )
        ]
        assert actual == labels
        print(version, actual)
    assert (
        'revision=203344">2021-10-06' in page and 'revision=135711">2020-05-23' in page
    )
    assert "outpatients (mild)" in page


def sources():
    protocol = ET.fromstring(
        document(
            "PMC7545374",
            "PMC7545374.1.xml",
            "5f1f72713cdd7ac42e76c45d97ef0081eb35cfa4fb1b849ca1b3eb646caed262",
        )
    )
    plan = document(
        "PMC7545374",
        "13063_2020_4765_MOESM1_ESM.docx",
        "56d5bf508b91f2fb2a4b68e64d8c6e7a6ccdc0404c26d0ba1487028a2a5dd388",
    )
    with ZipFile(BytesIO(plan)) as z:
        assert z.getinfo("word/document.xml").file_size < 5000000
        body = text(ET.fromstring(z.read("word/document.xml")))
        assert (
            "primary outcomes are defined as recovery rate of clinical symptoms" in body
        )
    paper = ET.fromstring(
        document(
            "PMC11142819",
            "PMC11142819.1.xml",
            "2dd1eb4fe4ec12c56826bc167a42fd843e2bd8667788d136acbadc56e450e667",
        )
    )
    for t in (protocol, paper):
        assert "IRCT20200506047323N1" in text(t.find(".//abstract"))
    assert "primary endpoint of this trial was the viral clearance" in text(
        paper.find("./body")
    )
    document(
        "PMC11142819",
        "PMC11142819.1.pdf",
        "2d68e463ebf249f9de24a974c33cba7eb7904832bf579298780db84263f8abb0",
    )
    return paper


def audit(paper):
    t = paper.find(".//table-wrap[@id='T5']")
    assert "Fisher exact test" in text(t)
    headers = [text(x) for x in t.findall(".//thead//th")]
    assert any("36" in x for x in headers) and any("42" in x for x in headers)
    total = 0
    counts = [0, 0, 0]
    misses = []
    for row in t.findall(".//tbody/tr"):
        name, visit, x, y, p = map(text, row)
        if name:
            symptom = name
        a, b = int(x.split()[0]), int(y.split()[0])
        if p == "-":
            assert a + b in (0, 78)
            continue
        total += 1
        probs = tails(36, 42, a, b)
        for j, side in enumerate(("less", "greater", "two-sided")):
            ref = fisher_exact([[a, 36 - a], [b, 42 - b]], alternative=side)[1]
            assert abs(ref - float(probs[j])) < 1e-10
            counts[j] += round(probs[j], 3) == Fraction(p)
        if round(min(probs[:2]), 3) != Fraction(p):
            misses.append((symptom, visit, a, b, p))
            print(misses[-1], list(map(float, probs)))
    print(total, counts)
    assert (total, counts) == (30, [15, 13, 0])
    assert misses == [
        ("Sore throat", "D 7", 0, 9, ".020"),
        ("Muscle spasm", "Baseline", 18, 29, ".690"),
    ]
    assert size(36, 42, 9)[0] > Fraction(1, 20) > size(36, 42, 9)[1]
    print("Null rejection rates", list(map(float, size(36, 42, 9))))
    row = next(
        r
        for r in paper.findall(".//table-wrap[@id='T3']//tr")
        if "clearance" in text(r)
    )
    assert [text(x) for x in row][-3:] == ["15 (41.6)", "18 (42.8)", ".916"]
    assert tails(36, 42, 15, 18)[2] == 1
    assert (
        round(chi2_contingency([[15, 21], [18, 24]], correction=False)[1], 3) == 0.916
    )


if __name__ == "__main__":
    audit(sources())
    registry()

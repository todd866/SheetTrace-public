"""ST-152. Check threshold orientation for the three lower-boundary rows."""

import re, subprocess, sys
from pathlib import Path
from defusedxml import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.henan import fetch


def text(e):
    return " ".join("".join(e.itertext()).split())


def counts(n, rate):
    (k,) = [x for x in range(n + 1) if abs(100 * x / n - rate) < 0.05]
    return k


def main():
    p = "PMC12512254"
    r = ET.fromstring(
        fetch(
            p,
            p + ".1.xml",
            "d1fe9ebb1ed2da410c470d3c696ff8f59cc4d9ba6c5a338ad20c592f93c9084c",
        )
    )
    assert (
        r.findtext('.//article-id[@pub-id-type="doi"]') == "10.1186/s12879-025-11726-4"
    )
    pdf = fetch(
        p,
        p + ".1.pdf",
        "fdae9e2dc3337fcc2d2adf538da482a383b9ad375864f8b9471e334e72d6ef4a",
    )
    raw = subprocess.check_output(
        ["pdftotext", "-layout", "-", "-"], input=pdf
    ).decode()
    assert any(
        "Lymphocyte" in line
        and line.split()[-6:] == ["55.6%", "77.1%", "<", "0.001", "14.8%", "57.7%"]
        for line in raw.splitlines()
    )
    a, b = r.findall("./body//table-wrap")[:2]
    assert [text(c) for c in a.findall(".//tr")[1]][:2] == [
        "Survivors (n = 411)",
        "Non-survivors (n = 124)",
    ]
    selected = []
    for tr in b.findall(".//tbody/tr"):
        k = [text(c) for c in tr]
        if not k[1].startswith("≤"):
            continue
        se, sp, ppv, npv = [float(re.match(r"[\d.]+", k[i])[0]) for i in (3, 4, 6, 7)]
        tp, tn = counts(124, se), counts(411, sp)
        fp, fn = 411 - tn, 124 - tp
        direct = round(100 * tp / (tp + fp), 1), round(100 * tn / (tn + fn), 1)
        reverse = round(100 * fn / (fn + tn), 1), round(100 * fp / (fp + tp), 1)
        selected.append((tp, tn, direct == (ppv, npv), reverse == (ppv, npv)))
        print(k[:2], tp, tn, direct, reverse)
    assert selected == [
        (69, 317, False, True),
        (104, 265, True, False),
        (97, 318, True, False),
    ]


if __name__ == "__main__":
    main()

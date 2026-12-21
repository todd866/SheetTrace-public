"""ST-154. Recover integer counts without using the reported specificity."""

from pathlib import Path
from defusedxml import ElementTree as ET
import sys, subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.henan import fetch


def text(e):
    return " ".join("".join(e.itertext()).split())


def recover(n, other, se, ppv, npv):
    return [
        (a, b)
        for a in range(n + 1)
        for b in range(other + 1)
        if a + b
        and n + other - a - b
        and all(
            abs(100 * x / y - v) < 0.05
            for x, y, v in [
                (a, n, se),
                (a, a + b, ppv),
                (other - b, n + other - a - b, npv),
            ]
        )
    ]


def main():
    p = "PMC12870420"
    r = ET.fromstring(
        fetch(
            p,
            p + ".1.xml",
            "fcfe61fac5de7244dbadd13931e65dee6b1a390bf67fb28f07490ea4366d0e04",
        )
    )
    assert (
        r.findtext('.//article-id[@pub-id-type="doi"]') == "10.1186/s12879-025-12483-0"
    )
    b = fetch(
        p,
        p + ".1.pdf",
        "cd86aeb35e108e47a9b5ec6a7c7b22391bcc28f0c2d76232fa3e31685065baa0",
    )
    pdf = subprocess.check_output(["pdftotext", "-layout", "-", "-"], input=b).decode()
    body = text(r.find("body"))
    for s in [
        "only 37 individuals",
        "Twelve (n = 12)",
        "10 true positives, 15 false positives, 2 false negatives, and 13 true negatives",
        "only when both",
        "at least one of the two tests",
    ]:
        assert s in body, s
    rows = []
    for table in r.findall("./body//table-wrap")[2:4]:
        assert [text(c) for c in table.find(".//tr")][1:] == [
            "Sensitivity",
            "Specificity",
            "PPV",
            "NPV",
        ]
        for tr in table.findall(".//tbody/tr"):
            name, *cells = map(text, tr)
            if not name.startswith("IgM") or "PGL" in name:
                continue
            assert " ".join(cells) in " ".join(pdf.split())
            se, sp, pv, nv = [float(c.rstrip("%")) for c in cells]
            counts = recover(12, 25, se, pv, nv)
            assert len(counts) == 1
            a, b = counts[0]
            assert sp == 100 * b / 25
            print(
                name,
                a,
                b,
                "specificity",
                100 * (25 - b) / 25,
                "also fits 28 noncases",
                recover(12, 28, se, pv, nv),
            )
            rows.append((a, b))
    assert rows == [(8, 10), (6, 6), (12, 17)]
    for i, total in enumerate([12, 25]):
        first, both, either = [x[i] for x in rows]
        cells = both, first - both, either - first, total - either
        assert min(cells) >= 0 and sum(cells) == total
        print("both, marker only, questionnaire only, neither", cells)


if __name__ == "__main__":
    main()

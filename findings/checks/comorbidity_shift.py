"""ST-146. Reconstruct the Table 1 categorical comparisons in both formats."""

from pathlib import Path
import sys, subprocess
from scipy.stats import chi2, chi2_contingency, fisher_exact
from defusedxml import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.cell_grid import archive, words
from evaluation.binary_rows import shifted, pearson


def check():
    assert 2.70 < chi2.ppf(0.90, 1) < 2.71
    pmc = "PMC9370242"
    root = ET.fromstring(
        archive(
            pmc,
            "xml",
            "8a2af1eb01a14b91f8f83acbb5faaabdaf13c1a271f5740dc75358f5246a77bd",
        )
    )
    pdf = archive(
        pmc, "pdf", "21c7a095310ba1e2e86e13f40ce00555789d9d19a39a84d54d972eba393a45cb"
    )
    page = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "3", "-l", "3", "-", "-"], input=pdf
    ).decode()
    page = " ".join(page.replace("\x07", "").split())
    assert (
        root.findtext('.//article-id[@pub-id-type="doi"]')
        == "10.1097/MD.0000000000029902"
    )
    body = " ".join("".join(root.find("body").itertext()).split())
    assert (
        "P ≤ .1 in the univariate analysis" in body
        and "except for hypertension" in body
    )
    assert "virus-positive group (P = .034)" in body
    model = words(root.find(".//table-wrap[@id='T3']"))
    assert (
        "hypertension" in model
        and "2.69" in model
        and "0.025" in model
        and "Diabetes" not in model
    )
    grid = [[words(c) for c in r] for r in root.findall(".//table-wrap[@id='T1']//tr")]
    assert "159" in grid[0][1] and "64" in grid[0][2]
    start = next(i for i, row in enumerate(grid) if row[0] == "Comorbidity")
    rows = grid[start + 1 : start + 7]
    assert [r[0] for r in rows] == [
        "Smoker",
        "Diabetes mellitus",
        "Arterial hypertension",
        "Chronic renal insufficiency",
        "COPD",
        "Chronic hepatic disease",
    ]
    data = []
    tests = []
    for name, x, y, p in rows:
        assert " ".join([name, x, y, p]) in page
        a, b = int(x.split()[0]), int(y.split()[0])
        data.append((a, b, p))
        t = [[a, 159 - a], [b, 64 - b]]
        uncorrected = pearson(a, 159, b, 64)
        assert abs(uncorrected - chi2_contingency(t, correction=False)[1]) < 1e-12
        values = (
            uncorrected,
            fisher_exact(t, alternative="two-sided")[1],
            chi2_contingency(t, correction=True)[1],
        )
        tests.append(values)
        print(name, p, tuple(round(v, 6) for v in values))
    assert list(shifted(data, 159, 64)) == [(-1, (1, 2, 3, 4))]
    assert max(tests[1]) < 0.10 < min(tests[2])
    assert tests[1][0] < 0.05 and tests[1][1] < 0.05 < tests[1][2]
    assert float(data[1][2]) > 0.10 > float(data[2][2])


if __name__ == "__main__":
    check()

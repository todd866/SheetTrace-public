"""ST-144. Read both source tables and enumerate the missing outcomes."""

import re
import subprocess
from defusedxml import ElementTree as ET
from scipy.stats import chi2, chi2_contingency, fisher_exact
from ginger_trial import document, text
from evaluation.binary_rows import shifted, completions, pearson


def audit():
    pmc = "PMC10403319"
    root = ET.fromstring(
        document(
            pmc,
            pmc + ".1.xml",
            "3ec0edc7811f53dd7dbec2e77384bf11769e72ec38d562207b3c305a2c69da9e",
        )
    )
    pdf = document(
        pmc,
        pmc + ".1.pdf",
        "b8cac1c348dcdefbb131c123e06949fa904e594e9d96ba567f26befcdfe9ccfd",
    )
    flow = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "3", "-l", "3", "-", "-"], input=pdf
    ).decode()
    for item in (
        "Randomized (n=76)",
        "Allocated to nanocurcumin group (n=37)",
        "Allocated to control group (n=39)",
        "Analysed (n=29)",
        "Analysed (n=39)",
        "Unwilling to continue (n=2)",
        "Transferred to another hospital (n=3)",
    ):
        assert item in flow
    assert (
        "three people in the curcumin group dropped out due to unwillingness to continue, two due to being transferred"
        in text(root.find("body"))
    )
    first, second = root.findall(".//table-wrap")

    def rows(table):
        assert "Pearson" in text(table.find("table-wrap-foot"))
        return [[text(c) for c in row] for row in table.findall(".//tr")]

    def count(x):
        return int(x.split()[0])

    def number(x):
        return x.rstrip("∗")

    baseline = [
        (label, count(a), count(b), number(p))
        for label, a, b, p in filter(lambda r: len(r) == 4, rows(first))
        if "%" in a and "%" in b
    ]
    assert [x[0] for x in baseline] == [
        "Male",
        "Female",
        "Diabetes mellitus",
        "Hypertension",
        "Dyslipidemia",
        "Cardiovascular diseases",
        "Rheumatoid arthritis",
    ]
    assert list(shifted([x[1:] for x in baseline], 39, 29)) == [(1, (1, 2, 3, 4))]
    for name, a, b, p in baseline:
        print(name, p, round(pearson(a, 39, b, 29), 6))
    assert 3.84 < chi2.ppf(0.95, 1) < 3.85
    misses = []
    checked = 0
    observed = {}
    for row in rows(second):
        if len(row) != 9 or not re.fullmatch(r"0\.\d+∗∗", row[-1]):
            continue
        for i, j, l in [(1, 4, -2), (2, 5, -1)]:
            a, b = count(row[i]), count(row[j])
            p = number(row[l])
            v = pearson(a, 39, b, 29)
            checked += 1
            if round(v, len(p.split(".")[1])) != float(p):
                misses.append((row[0], l))
            if l == -1:
                observed[row[0]] = (a, b, p)
    assert checked == 24 and misses == [("Fatigue", -1), ("Diarrhea", -1)]
    for name, expected, cut in [
        ("Cough", (16, 5, "0.036"), 3),
        ("Oxygen demand", (16, 5, "0.036"), 3),
        ("Myalgia", (6, 0, "0.027"), 1),
        ("Fatigue", (26, 7, "0.0001"), 9),
    ]:
        a, b, p = observed[name]
        assert (a, b, p) == expected
        values = completions(a, 39, b, 29, 8)
        assert [i for i, v in enumerate(values) if v < 0.05] == list(range(cut))
        for i, v in enumerate(values):
            ref = chi2_contingency(
                [[a, 39 - a], [b + i, 37 - b - i]], correction=False
            )[1]
            assert abs(v - ref) < 1e-12
        print(
            name,
            pearson(a, 39, b, 29),
            fisher_exact([[a, 39 - a], [b, 29 - b]])[1],
            values,
        )
    print("Diarrhea", pearson(1, 39, 0, 29))


if __name__ == "__main__":
    audit()

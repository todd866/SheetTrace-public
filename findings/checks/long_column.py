"""ST-122. Verify the published column and enumerate compatible alternatives."""

import json, sys, subprocess
from pathlib import Path
from hashlib import sha256
from xml.etree import ElementTree as ET

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.inverse_pearson import invert


def fetch(ext, digest):
    u = "https://pmc-oa-opendata.s3.amazonaws.com/PMC11680455.1/PMC11680455.1." + ext
    data = subprocess.check_output(["curl", "-fsSL", "--max-time", "40", u])
    if sha256(data).hexdigest() != digest:
        raise ValueError("Recheck source version")
    return data


def audit():
    from scipy.stats import chi2_contingency

    fetch("pdf", "8e961421b2a974369376ea9cd6a28cc1eeed00c183c6d1825915cd5981de9889")
    root = ET.fromstring(
        fetch("xml", "a0bdb60d7ad9297c7e6bb4dadc797dc71f62f3db8ad6646279e856d5f096749e")
    )
    rows = [
        [" ".join("".join(z.itertext()).split()) for z in r]
        for r in next(root.iter("table")).iter("tr")
    ]

    def vals(a, b, col):
        return [int(r[col].split()[0]) for r in rows[a:b]]

    def binary(i, col):
        x = vals(i, i + 1, col)[0]
        return [x, int(rows[2][col].split("/")[0]) - x]

    size = sum(binary(4, 4))
    bmi = invert(
        vals(7, 11, 2), vals(7, 11, 3), size, rows[6][-1], missing=vals(11, 12, 3)[0]
    )
    smoking = invert(binary(12, 2), binary(12, 3), size, rows[12][-1])
    vaccines = vals(14, 17, 4)
    vaccines[-1] = size - sum(vaccines[:-1])
    checks = {}
    for i, x, y in [
        (4, binary(4, 2), binary(4, 4)),
        (5, binary(5, 2), binary(5, 4)),
        (12, binary(12, 2), binary(12, 4)),
        (13, vals(14, 17, 2), vaccines),
        (17, vals(18, 21, 2), vals(18, 21, 4)),
    ]:
        checks[rows[i][0]] = [
            rows[i][-1],
            float(chi2_contingency([x, y], correction=False).pvalue),
        ]
    return dict(
        printed=[r[4] for r in rows[7:13]],
        bmi=bmi,
        smoking=smoking,
        vaccines=[vals(14, 17, 4), vaccines],
        comparisons=checks,
    )


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

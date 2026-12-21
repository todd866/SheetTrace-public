"""ST-151. Test the direction of four published rates and enumerate count witnesses."""

from pathlib import Path
import subprocess, sys, re
from defusedxml import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.henan import fetch


def text(e):
    return " ".join("".join(e.itertext()).split())


def main():
    p = "PMC12425506"
    r = ET.fromstring(
        fetch(
            p,
            p + ".1.xml",
            "500016f2891d954a8911b30893e00e50f133a77002f025805b99eae0a0960442",
        )
    )
    pdf = fetch(
        p,
        p + ".1.pdf",
        "47ced515e967f25f061353296b0f257dc9aa848b3946b8c8d917a62b379b3742",
    )
    lines = (
        subprocess.check_output(["pdftotext", "-layout", "-", "-"], input=pdf)
        .decode()
        .splitlines()
    )
    assert r.findtext('.//article-id[@pub-id-type="doi"]') == "10.52225/narra.v5i2.1936"
    assert "time-dependent ROC" in text(r.find("body"))
    t = r.findall("./body//table-wrap")
    assert [text(c) for c in t[0].find(".//tr")][2:4] == [
        "Survivors (n=1,382), n (%)",
        "Non-survivors (n=216), n (%)",
    ]
    assert [text(c) for c in t[2].find(".//tr")][-4:] == [
        "Sensitivity (%)",
        "Specificity (%)",
        "PPV (%)",
        "NPV (%)",
    ]
    findings = []
    for row in t[2].findall(".//tbody/tr"):
        cells = list(map(text, row))
        assert any(line.split()[-4:] == cells[-4:] for line in lines)
        se, sp, pv, nv = map(float, cells[-4:])
        assert se + sp - 0.1 > 100
        flip = pv + nv + 0.01 < 100
        fits = []
        for tp in range(217):
            if round(100 * tp / 216, 1) != se:
                continue
            for tn in range(1383):
                if round(100 * tn / 1382, 1) != sp:
                    continue
                fp, fn = 1382 - tn, 216 - tp
                direct = (
                    round(100 * tp / (tp + fp), 2),
                    round(100 * tn / (tn + fn), 2),
                )
                reversed_pair = (
                    round(100 * fn / (fn + tn), 2),
                    round(100 * fp / (fp + tp), 2),
                )
                if (pv, nv) == direct:
                    fits.append("direct")
                if (pv, nv) == reversed_pair:
                    fits.append("reversed")
                print(cells[0], tp, tn, direct, reversed_pair)
        findings.append((flip, fits))
    assert findings == [
        (False, ["direct"]),
        (True, ["reversed"]),
        (False, ["direct"]),
        (True, ["reversed"]),
        (True, []),
        (True, []),
    ]


if __name__ == "__main__":
    main()

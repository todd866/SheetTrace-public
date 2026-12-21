"""ST-153. Compare all sixteen performance percentages with the cited source."""

from hashlib import sha256
from pathlib import Path
import re, subprocess, sys
from defusedxml import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.henan import fetch


def text(e):
    return " ".join("".join(e.itertext()).split())


def original():
    url = "https://rcastoragev2.blob.core.windows.net/c3a2559760db866977e47b6827785a78/PMC7753731.pdf"
    b = subprocess.check_output(
        ["curl", "-fsSL", "--max-time", "45", "--max-filesize", "12000000", url]
    )
    assert (
        sha256(b).hexdigest()
        == "0d558e58860a91820e1ea54b6d8fec23cceeaad3cf237040b32ef01f436396ab"
    )
    raw = subprocess.check_output(
        ["pdftotext", "-raw", "-f", "4", "-l", "4", "-", "-"], input=b
    ).decode()
    rows = " ".join(raw.split()).split("PPV NPV NEWS ", 1)[1].split(" Note:", 1)[0]
    cells = re.sub(r"\([^)]*\)", "", "NEWS " + rows).split()
    assert len(cells) == 36
    return [cells[i : i + 9] for i in range(0, 36, 9)]


def main():
    p = "PMC9999052"
    r = ET.fromstring(
        fetch(
            p,
            p + ".1.xml",
            "5550e6b798b6f8ccf3d6b078c903f376de26ef586a6d12e41e19cc3877e2ba00",
        )
    )
    assert (
        r.findtext('.//article-id[@pub-id-type="doi"]') == "10.1186/s12877-023-03864-8"
    )
    assert "10.1111/jgs.16956" in text(r.findall("./back//ref")[13])
    b = fetch(
        p,
        p + ".1.pdf",
        "fd35535f3896ec04f43f9926a8f81cfe4d77ec889bce885ae913df333d4f44bb",
    )
    pdf = subprocess.check_output(["pdftotext", "-layout", "-", "-"], input=b).decode()
    rows = r.findall("./body//table-wrap")[3].findall(".//tr")
    assert [text(e) for e in rows[0]][-4:] == [
        "Sensitivity (%)",
        "Specificity (%)",
        "PPV",
        "NPV",
    ]
    diff = []
    for src, tr in zip(original(), rows[1:5], strict=True):
        row = list(map(text, tr))
        name = row[0].replace("‐", "-")
        assert (
            name == src[0]
            and src[1] == row[1].split()[0]
            and row[2] == "210"
            and row[3].replace(" ", "") == src[2]
        )
        assert any(
            name in line.replace("‐", "-") and line.split()[-4:] == row[-4:]
            for line in pdf.splitlines()
        )
        for j, k in enumerate([3, 4, 7, 8]):
            if float(src[k]) != float(row[4 + j]):
                diff.append((name, j, src[k], row[4 + j]))
    assert diff == [("NEWS", 3, "89.2", "49.2"), ("ISARIC-4C", 1, "55.9", "5.9")]
    print(diff)


if __name__ == "__main__":
    main()

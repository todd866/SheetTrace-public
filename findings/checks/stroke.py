"""Check the archived Table 3 and its comparator. No inference from patient rows."""

from hashlib import sha256
from urllib.request import urlopen
from defusedxml import ElementTree as ET

BASE = "https://pmc-oa-opendata.s3.amazonaws.com/PMC9424612.1/PMC9424612.1."
DIGEST = {
    "xml": "24315a32c012a0048444e19bd675938ff0dd352dce0cbc01ca68b40cc8a0e6ea",
    "pdf": "71e0bbd977da87550206eb7f8a92e539f668bf2a43d0609c962256277ae4db42",
}


def get(ext):
    with urlopen(BASE + ext, timeout=40) as response:
        data = response.read(16000000)
    if sha256(data).hexdigest() != DIGEST[ext]:
        raise ValueError("Archive version changed for " + ext)
    return data


def check(xml):
    table = ET.fromstring(xml).findall(".//table-wrap")[2]

    def text(x):
        return " ".join("".join(x.itertext()).split())

    assert text(table.find("label")).lower() == "table 3"
    assert "All comparisons were against standard as reference" in text(table)
    rows = [[text(x) for x in row] for row in table.iter("tr")]
    assert rows[0][1:5] == ["Standard", "Intermediate", "HR", "High"]
    assert rows[2] == ["(A) Unadjusted outcomes"]
    assert rows[15] == ["(B) Matching weights procedure"]
    stroke, weighted = [r for r in rows if r[0] == "Stroke"]
    assert stroke[1:] == [
        "0 (0.0)",
        "5 (2.8)",
        "0.91(0.30–2.77)",
        "4 (2.2)",
        "0.92 (0.30–2.78)",
    ]
    assert weighted[1:] == [
        "0 (0.0)",
        "3 (2.9)",
        "1.2 (0.33–4.05)",
        "3 (2.9)",
        "0.8 (0.23–2.98)",
    ]
    major, other = [r for r in rows if r[0] == "Major"]
    assert major[3] == "0.23 (0.41–3.93)" and other[5] == "2.1 (0.79–5.80)"
    mi = [r for r in rows if r[0] == "Myocardial infarction"][1]
    assert mi[3] == "3.2 (0.68–0.53)"
    return stroke, major[3], mi[3]


if __name__ == "__main__":
    get("pdf")
    print(check(get("xml")))

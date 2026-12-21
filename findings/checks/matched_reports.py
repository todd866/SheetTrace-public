"""ST-129 and ST-130. Verify PDFs and XML. Enumerate aggregate paired tables."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from defusedxml import ElementTree as ET

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.paired_margins import envelope

SOURCES = {
    "PMC10084735": (
        "ad6b3f7161e1a3efe6a8f4afb2d65366484f0762c22c18d0a80f0883952ce3cd",
        "d03c910f92c8c2ac9adc45a9131340229777da2b912286e50799d1b2f7fb2107",
        "t0015", [1,2,3,4]),
    "PMC7405830": (
        "3e192bc93900eafdf11f1d1407fe4d438b127c834605def2f708b1b9e5fdf125",
        "97f67d069714e8bd62a21bf1648bf14d0e438dd30b2a207db8c1660a423e4d79",
        "tbl0010", [1,6,7,11,12]),
}


def read(pmc, ext, digest):
    url = f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.{ext}"
    data = subprocess.check_output(["curl","-fsSL","--max-time","90",
                                    "--max-filesize","12000000",url])
    if sha256(data).hexdigest()!=digest:
        raise ValueError("Source changed, recheck version")
    return data


def uptake():
    article = ET.fromstring(read("PMC13521041", "xml",
        "28ca792e312570774148fec380d2450a85dfb9cec9f0128e6afb95986159ca35"))
    review = ET.fromstring(read("PMC7993408", "xml",
        "69211609ffa2206a92456908a997b3a2f8cc24b001f09e203bf70c058087ea2b"))
    def text(node):
        return " ".join("".join(node.itertext()).split())
    if "10.1016/j.jcrc.2023.154291" not in text(article.find(".//ref[@id='R22']")):
        raise ValueError("Check reference 22")
    paragraph, = [p for p in article.findall("./body//p")
                  if p.find(".//xref[@rid='R22']") is not None and
                  "lower rates of secondary viral and fungal infections" in text(p)]
    if paragraph.find(".//xref[@rid='R23']") is None:
        raise ValueError("Check co-citation")
    if "10.1016/j.jcv.2020.104577" not in text(review.find(".//ref[@id='ref146']")):
        raise ValueError("Check review reference")
    results = {}
    for key in ("T1","T2"):
        table = review.find(f".//table-wrap[@id='{key}']")
        row, = [r for r in table.iter("tr") if r.find(".//xref[@rid='ref146']") is not None]
        cells = [text(c) for c in row]
        a,n = map(int,cells[2:4])
        if round(100*a/n,2) != float(cells[4]):
            raise ValueError("Check printed prevalence")
        results[key] = dict(count=a,denominator=n,printed=float(cells[4]),
                            alternative_percent=round(100*a/189,2))
    return dict(co_cited=True,review=results)


def audit():
    out = {}
    for pmc,(xml,pdf,table,indices) in SOURCES.items():
        read(pmc,"pdf",pdf)
        doc = ET.fromstring(read(pmc,"xml",xml))
        node = doc.find(f".//table-wrap[@id='{table}']")
        if "McNemar" not in "".join(node.itertext()):
            raise ValueError("Check test label")
        grid = [[" ".join("".join(c.itertext()).split()) for c in row]
                for row in node.iter("tr")]
        rows = []
        for i in indices:
            label,first,second,p = grid[i][:4]
            a,b = int(first.split()[0]),int(second.split()[0])
            record = dict(label=label, margins=[a,b], printed=p)
            if pmc=="PMC10084735":
                record["complete"] = envelope(a,b,56)
            else:
                record["complete"] = {n:envelope(a,b,n) for n in (189,251)}
                record["eleven_missing"] = {n:envelope(a,b,n,11) for n in (189,251)}
            rows.append(record)
        out[pmc]=rows
    out["later_sources"] = uptake()
    return out


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))

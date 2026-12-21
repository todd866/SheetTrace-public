"""ST-119. Review both ways of reading the 2024 table at fixed denominators."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from xml.etree import ElementTree as ET
import sys
import json

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.fraction_cells import parse_cell, grade
from findings.checks.partitions import rows
from findings.checks.il8_threshold import tests

FILES = {
    "PMC10461055": (
        "a719fd8fcf26c4786c4e93d8c5555aab4a82caeb271d42f670694527b850d11a",
        "0e3f37a4081f9dc5cfcf237b0a26a0cfd1e0df6fbf7f0aba7188a4c1502df2e2",
    ),
    "PMC11596914": (
        "2d0804faf62f70cbdfb5d64094b05453ec6a3e988072c8b1ddd4dcc451e08e37",
        "cfc4f491ba29e21e6e8948cfd8bc2973dcb352800877a9a74a3d64098c593613",
    ),
}


def fetch(k, ext):
    with urlopen(f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=45) as r:
        return r.read(30000001)


def compatible(z):
    _,n,q,s=z
    return [i for i in range(n+1) if not grade((i,n,q,s))]


def audit(get=fetch):
    result={}
    for k,(pdf,xml) in FILES.items():
        for ext,digest in [("pdf",pdf),("xml",xml)]:
            data=get(k,ext)
            if sha256(data).hexdigest()!=digest:
                raise ValueError(k)
        g=rows(ET.fromstring(data),1)
        row=next(r for r in g if r[0]=="Diabetes")
        i=next(j for j in (1,2) if "PLWH" in g[0][j])
        a,b=[parse_cell(row[j]) for j in (i,3-i)]
        x,m=a[:2]
        y,n=b[:2]
        result[k]=dict(printed=row,from_counts=tests(x,y,m,n),
                       from_rates=[[u,v,tests(u,v,m,n)]
                                   for u in compatible(a) for v in compatible(b)])
    return result


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))

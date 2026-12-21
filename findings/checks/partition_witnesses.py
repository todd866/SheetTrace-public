"""ST-115–118. Cross-check totals with other published margins and tests."""
from hashlib import sha256
from math import erfc, sqrt, comb
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET
import json
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.partitions import rows
from evaluation.fraction_cells import parse_cell

FILES = {
    "PMC11532281": (
        "6b5df50a2d47334cd9e24f97de83db9463a3efc628f1c5f3e26c02c8ce7bf4a2",
        "3b77e38c9446218b805e82c072147995c495ca102f80c52d7c5a1c6bd369e87d",
    ),
    "PMC8709066": (
        "2c388707ec64107ec786e21177b89f00417658c7560afa8437aa8737d764303b",
        "1b2564abef99f9d4e0d5a9de8131afcc21c6b1fcf88c10b96e33d4f092dde352",
    ),
    "PMC9411742": (
        "5d30441f58d9a43ad7c2278b8397f1a4f8fe4e1b48ac60fb757b9ecf11a33ac4",
        "cdd68163c59141cd0712aa3ade66941486fedce75fbad4187339b71632cf882c",
    ),
    "PMC12295728": (
        "11ab12c8bedc29951bfe4abc7582e708e03f558a591e22f8d4f0dc4e1dc92955",
        "123c56a2647409adc01c644fb2092efbb026277c1ecc5596b0df6a4ce38c98da",
    ),
}


def fetch(k, ext):
    with urlopen(f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=45) as r:
        return r.read(30000001)


def compare(row):
    (a,n),(b,m),(c,l) = [parse_cell(v,True)[:2] for v in row[1:4]]
    if n!=m+l or not (0<=a<=n and 0<=b<=m and 0<=c<=l):
        raise ValueError(row)
    x = b+c
    chi = n*(b*l-c*m)**2/(m*l*x*(n-x))
    w = {i:comb(m,i)*comb(l,x-i) for i in range(max(0,x-l),min(m,x)+1)}
    return dict(total=a, pooled=x, denominator=n, complement=n-x,
                pearson=erfc(sqrt(chi/2)),
                fisher=sum(z for z in w.values() if z<=w[b])/comb(n,x))


def audit(get=fetch):
    roots = {}
    for k,(pdf,xml) in FILES.items():
        for ext,digest in [("pdf",pdf),("xml",xml)]:
            data = get(k,ext)
            if sha256(data).hexdigest()!=digest:
                raise ValueError(k)
        roots[k] = ET.fromstring(data)
    r=roots["PMC11532281"]
    g=rows(r,6)
    counts=[int(v.split()[0]) for i,v in enumerate(rows(r,5)[2]) if i in (1,2,4,5)]
    h=rows(roots["PMC8709066"],1)
    c=rows(roots["PMC9411742"],3)
    p=roots["PMC12295728"]
    return dict(ventilation=compare(g[1]), survival_counts=counts,
                ventilation_control=compare(g[2]),
                markers=[compare(h[i]) for i in (39,41)],
                median=float(c[43][1].split()[0]), crp=[compare(c[i]) for i in (44,45)],
                pneumonia=compare(rows(p,2)[23]),
                severity=[parse_cell(v,True)[:2] for v in rows(p,5)[21][1:3]])


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))

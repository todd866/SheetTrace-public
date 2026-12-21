"""ST-110. Invert percentages and test containment of mild-pain visits."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET
import sys
import json

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.partitions import rows
from evaluation.fraction_cells import parse_cell, grade


def check(root):
    table = rows(root, 2)
    out = []
    for row in [9,20,31]:
        for col in [1,2]:
            mild,total,_,_ = parse_cell(table[row][col])
            x,n,q,s = parse_cell(table[row+1][col])
            ceiling = total - mild + x
            top = 200*s*x//(2*q-1)
            possible = [d for d in range(x,top+1) if not grade((x,d,q,s))]
            out.append(dict(group={9:"all",20:"cancer",31:"noncancer"}[row], column=col,
                            all_visits=total, mild=mild, subgroup=n, subgroup_mild=x,
                            percentage=100*x/n, implied=possible, ceiling=ceiling,
                            feasible=[d for d in possible if d<=ceiling and x<=mild]))
    return out


if __name__ == "__main__":
    for ext, digest in [
        ("pdf","b57601c2cb758abb840a3e6595e5ab29c3e11e441f98127544de9358c2440e08"),
        ("xml","7af8080bce057dfd4a319d15ed075041e67f5fdb0492c9892987ce742e697a1e"),
    ]:
        with urlopen(f"https://pmc-oa-opendata.s3.amazonaws.com/PMC12443155.1/PMC12443155.1.{ext}", timeout=45) as r:
            data = r.read(20000001)
        if sha256(data).hexdigest()!=digest:
            raise ValueError(ext)
    print(json.dumps(check(ET.fromstring(data)),indent=2))

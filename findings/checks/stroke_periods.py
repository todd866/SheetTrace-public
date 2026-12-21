"""ST-109. Compare all eight choices of denominator convention per row."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from xml.etree import ElementTree as ET
from itertools import product
import sys
import json

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.partitions import rows
from evaluation.fraction_cells import parse_cell
from evaluation.ratio_convention import modes, pearson3


def check(root):
    out = []
    for row in rows(root,1)[9:14]:
        cells = [parse_cell(x) for x in row[-4:-1]]
        fits = list(product(*(modes(z) for z in cells)))
        def p(choice):
            return pearson3([(a,b+i*a) for (a,b,_,_),i in zip(cells,choice)])
        out.append([row[-5],fits,p((0,0,0)),[p(c) for c in fits],row[-1]])
    return out


if __name__ == "__main__":
    for ext, digest in [
        ("pdf","33f28b1295a0d32e6bd47f9a9daaad8e3a172f010014d5179fd69f8020abb8fb"),
        ("xml","d5185201c0466f65300cd2534d4b36588458d095ca3f3a6b46c76899c5d4f1b5"),
    ]:
        with urlopen(f"https://pmc-oa-opendata.s3.amazonaws.com/PMC7494258.1/PMC7494258.1.{ext}", timeout=45) as r:
            data = r.read(20000001)
        if sha256(data).hexdigest()!=digest:
            raise ValueError(ext)
    print(json.dumps(check(ET.fromstring(data))))

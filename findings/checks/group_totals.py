"""ST-111–113. Distinguish valid individual rates from valid partitions."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from xml.etree import ElementTree as ET
import json
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.partitions import rows
from evaluation.fraction_cells import parse_cell, grade

FILES = {
    "PMC9805821": (1, 8,
        "d29c39b6b3432dcfd7e843fba323451369a253ddde3a152c850f49ee98429d4f",
        "6b3782e40ed3ef6116bcfaa15f4c3e1132dec91ffc7b2d202e010db7a5e48f3e",
    ),
    "PMC7292610": (2, 24,
        "88e342fba3496fa600822faf7b821aa5e60649ee359e34ad6a62398e21839650",
        "cd8d701e173e9f4be66e376ff3536d70f24938517d824dcdb13472a75da54ccf",
    ),
    "PMC12604094": (1, 9,
        "4fd69843cc2f5b16cceac3b3ee5f5aa7615d596f245f7efdf5291091077960fb",
        "c31c045631491e7b8b64eb87ac2e3c0d96b0c9f52a1716789797a75eea41824f",
    ),
}


def fetch(k, ext):
    with urlopen(f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=45) as r:
        return r.read(30000001)


def partition(cells):
    z = [parse_cell(x) for x in cells]
    (a,n,q,s),(b,m,_,_),(c,l,_,_) = z
    if n != m+l:
        raise ValueError("denominators do not partition")
    return dict(total=a, components=b+c, difference=a-b-c,
                individual_fits=[grade(t)==0 for t in z],
                pooled_percent=100*(b+c)/n,
                pooled_fits_printed=grade((b+c,n,q,s))==0)


def audit(get=fetch):
    result = {}
    for k,(table,j,pdf,xml) in FILES.items():
        for ext,digest in [("pdf",pdf),("xml",xml)]:
            data = get(k,ext)
            if sha256(data).hexdigest()!=digest:
                raise ValueError(k)
        g = rows(ET.fromstring(data),table)
        result[k] = {g[j][0]:partition(g[j][1:4])}
        if k in ("PMC9805821","PMC7292610"):
            for i in [j-1,j+1]:
                result[k][g[i][0]]=partition(g[i][1:4])
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

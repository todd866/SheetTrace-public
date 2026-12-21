"""ST-114. Follow the denominators from the review to the source ICU row."""
from fractions import Fraction as F
from hashlib import sha256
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
    "PMC7295548": (
        "33c65556a7e05d76cd8cc5982c8edad8d0d7853aa543b33370c92c2d03b908d0",
        "dd972d09d87cd524a2deb378f49a5f68182d6b6549883ae5ffad805a7b132a50",
    ),
    "PMC7098485": (
        "c78aaef3551a1bf3176751e605be2bd87e4c663aabcf2a01634aea3e368d78f1",
        "6f46a50d1f41d461c1f0611590df0f06d92ecf53962feba76540b1aedd239d1d",
    ),
}


def fetch(k, ext):
    with urlopen(f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=45) as r:
        return r.read(30000001)


def stats(a,b,c,d):
    n = a+b+c+d
    expected = F((a+b)*(a+c),n)
    variance = F((a+b)*(c+d)*(a+c)*(b+d),n*n*(n-1))
    return F(a*d,b*c), a-expected, variance


def audit(get=fetch):
    roots = []
    for k,(pdf,xml) in FILES.items():
        for ext,digest in [("pdf",pdf),("xml",xml)]:
            data = get(k,ext)
            if sha256(data).hexdigest()!=digest:
                raise ValueError(k)
        roots.append(ET.fromstring(data))
    review, source = roots
    if source.findtext(".//article-meta/article-id[@pub-id-type='doi']") != "10.1183/13993003.00547-2020":
        raise ValueError("source DOI")
    g = rows(source,3)
    icu = next(r for r in g if r[0]=="Admission to ICU")
    result = {}
    for i in [1,2,3]:
        table = rows(review,i)
        if table[0][2:4]!=["Severe patients","Non-severe patients"]:
            raise ValueError("headers")
        r = next(r for r in table if "[7]" in r[0])
        j = 2*i+1
        if g[1][j-1:j+1]!=["No","Yes"]:
            raise ValueError("order")
        pos,neg = [parse_cell(icu[k],True) for k in (j+1,j)]
        if [pos,neg]!=[parse_cell(x) for x in r[2:4]]:
            raise ValueError("different cells")
        a,m=pos[:2]
        c,l=neg[:2]
        b,d=m-a,l-c
        if stats(a,b,c,d)!=stats(a,c,b,d):
            raise ValueError("transpose")
        result[g[0][i+1]]=dict(review=r[2:4],icu=[a,a+c],outside=[b,b+d],
                              odds_score_variance=list(map(str,stats(a,b,c,d))))
    return result


if __name__ == "__main__":
    print(json.dumps(audit(),indent=2))

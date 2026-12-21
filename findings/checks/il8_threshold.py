"""ST-101. Enumerate possible threshold tables at the published sample sizes."""
from math import comb, erfc, sqrt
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


def tests(x, y, a=23, b=10):
    """Two-sided Fisher by probability ordering and two Pearson variants."""
    n = x + y
    m = a + b
    if not (0 <= x <= a and 0 <= y <= b and 0 < n < m):
        raise ValueError("invalid or constant")
    weights = {j: comb(a, n-j)*comb(b, j)
               for j in range(max(0, n-a), min(b, n)+1)}
    fisher = sum(w for w in weights.values() if w <= weights[y])/comb(m, n)
    scale = sqrt(m/(2*a*b*n*(m-n)))
    delta = abs(b*x-a*y)
    return fisher, erfc(delta*scale), erfc(max(0, delta-m/2)*scale)


def audit(root):
    table = rows(root, 3)
    swaps = []
    for i, j in [(40, 42), (53, 54)]:
        a, b = (parse_cell(table[z][1]) for z in (i, j))
        if not (grade(a) and grade(b) and a[1] == b[1] and
                grade(a[:2]+b[2:]) == grade(b[:2]+a[2:]) == 0):
            raise ValueError("not a swap")
        swaps.append([table[z][1] for z in (i,j)])
    label, total, first, second, p = table[65]
    threshold = float(label.split()[1])
    median = float(table[64][2].split()[0])
    cells = [parse_cell(v) for v in (total, first, second)]
    possible = [[i for i in range(n+1) if grade((i,n,q,s)) == 0]
                for _,n,q,s in cells]
    (_,m,_,_), (x,a,_,_), (y,b,_,_) = cells
    if (a,b,m) != (23,10,33) or median >= threshold:
        raise ValueError("unexpected inputs")
    candidates = {(u,v): tests(u,v,a,b) for u in range(a+1)
                  for v in range(b+1) if 0 < u+v < m}
    gaps = [min(abs(z[i]-float(p)) for z in candidates.values()) for i in range(3)]
    return dict(swaps=swaps, implied_counts=possible, max_above=a//2,
                reported=x, p_values=candidates[x,y], tables=len(candidates),
                min_absolute_gaps=gaps)


if __name__ == "__main__":
    for ext, digest in [
        ("pdf", "f507df199eba8baccae95e5e8bef7c693c343c1587fa82164ccf38e95b980e7f"),
        ("xml", "e60abe1459a79d89b68ba9a606572e99694eb88e4661c407ef0a92dab3ddcd97"),
    ]:
        with urlopen("https://pmc-oa-opendata.s3.amazonaws.com/PMC7847616.1/"
                     f"PMC7847616.1.{ext}", timeout=45) as response:
            data = response.read(20000001)
        if sha256(data).hexdigest() != digest:
            raise ValueError(ext)
    print(json.dumps(audit(ET.fromstring(data)), indent=2))

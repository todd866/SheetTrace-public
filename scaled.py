"""Paired positive values, one pair per CSV line without headers."""
import csv
import math
import sys

TOL=1e-12

def score(pairs, tol=TOL):
    """Choose the observed ratio with most close neighbours. First breaks ties."""
    if not pairs or not all(math.isfinite(x) and x > 0 for p in pairs for x in p):
        raise ValueError('Expected positive finite measurements')
    ratios = [b/a for a,b in pairs]
    if not all(math.isfinite(r) and r > 0 for r in ratios):
        raise ValueError('Invalid ratio')
    def mask(scale):
        return [math.isclose(r, scale, rel_tol=tol) for r in ratios]
    scale = max(ratios, key=lambda r: sum(mask(r)))
    return scale, mask(scale)


if __name__=="__main__":
    rows = [tuple(map(float,row)) for row in csv.reader(sys.stdin)]
    ratio, mask = score(rows)
    print(f"scale={ratio:.12g} matches={sum(mask)}/{len(mask)}")

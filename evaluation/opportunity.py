"""Fixed-depth sampling within matched papers. No independence of cells required."""

from math import comb
from statistics import mean


def hit(n, flagged, depth):
    if not (0 <= flagged <= n and 0 < depth <= n):
        raise ValueError("invalid counts or sample depth")
    return 1 - comb(n - flagged, depth) / comb(n, depth)


def balanced(pairs, counts):
    if not pairs:
        return {"pairs": 0}

    def pair(a, b):
        k = min(counts[a][0], counts[b][0])
        return hit(*counts[a], k), hit(*counts[b], k), k

    x, y, depths = zip(*(pair(*p) for p in pairs))
    return dict(
        pairs=len(pairs),
        exposed=mean(x),
        control=mean(y),
        difference=mean(a - b for a, b in zip(x, y)),
        opportunities=sum(depths),
    )

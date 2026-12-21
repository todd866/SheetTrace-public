"""Construct a cube of integer tables preserving additive fits and score summaries."""
from itertools import combinations
from collections import defaultdict


def cube(cells,seed=0):
    # Pair replacements preserve score histograms and component totals.
    buckets = defaultdict(list)
    for i,j in combinations(range(32),2):
        key = (tuple(sorted((i.bit_count(),j.bit_count()))),i&j,i|j)
        buckets[key].append((i,j))
    moves = []
    for pairs in buckets.values():
        for p,q in combinations(pairs,2):
            for plus,minus in ((p,q),(q,p)):
                moves.append(tuple(int(i in plus)-int(i in minus) for i in range(32)))
    from random import Random
    Random(seed).shuffle(moves)
    room = [list(c) for c in cells]
    basis = {}
    result = []
    for v in moves:
        if any(room[i][int(x>0)]==0 for i,x in enumerate(v) if x):
            continue
        # Independence modulo two is sufficient for real independence.
        mask = sum(1<<i for i,x in enumerate(v) if x)
        while mask and mask.bit_length() in basis:
            mask ^= basis[mask.bit_length()]
        if not mask:
            continue
        basis[mask.bit_length()] = mask
        result.append(v)
        for i,x in enumerate(v):
            if x:
                room[i][int(x>0)] -= 1
    return result

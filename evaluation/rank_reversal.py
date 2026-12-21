"""Sharp AUC difference bounds when selected negatives may be positive."""
from itertools import accumulate
from math import isfinite


def doubled_ranks(values):
    if not all(isfinite(v) for v in values):
        raise ValueError("finite scores required")
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0] * len(order)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[i]] == values[order[j]]:
            j += 1
        for pos in order[i:j]:
            ranks[pos] = i + 1 + j
        i = j
    return ranks


def envelope(first, second, outcome, eligible):
    """Yield changed count, min and max doubled concordance gap, denominator."""
    rows = list(zip(doubled_ranks(first), doubled_ranks(second),
                    outcome, eligible, strict=True))
    if any(y not in (0, 1) or (y and e) for _, _, y, e in rows):
        raise ValueError("only binary outcomes and eligible negatives")
    positives = sum(int(y) for _, _, y, _ in rows)
    n = len(rows)
    if not 0 < positives < n:
        raise ValueError("both classes required")
    gap = sum(a-b for a, b, y, _ in rows if y)
    shifts = sorted(a-b for a, b, _, e in rows if e)
    low = accumulate(shifts, initial=gap)
    high = accumulate(reversed(shifts), initial=gap)
    for k, (lo, hi) in enumerate(zip(low, high)):
        p = positives + k
        if p < n:
            yield k, lo, hi, 2*p*(n-p)

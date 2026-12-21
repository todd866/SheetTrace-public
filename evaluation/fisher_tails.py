"""Exact fixed-margin probabilities for two independent groups."""

from fractions import Fraction
from math import comb


def distribution(n, m, total):
    if min(n, m) < 1 or not 0 <= total <= n + m:
        raise ValueError("Bad margins")
    return {
        i: Fraction(comb(n, i) * comb(m, total - i), comb(n + m, total))
        for i in range(max(0, total - m), min(n, total) + 1)
    }


def tails(n, m, a, b):
    pmf = distribution(n, m, a + b)
    if a not in pmf:
        raise ValueError("Counts outside margins")
    low = sum(w for i, w in pmf.items() if i <= a)
    high = sum(w for i, w in pmf.items() if i >= a)
    two = sum(w for w in pmf.values() if w <= pmf[a])
    return low, high, two


def size(n, m, total, alpha=Fraction(1, 20)):
    """Conditional null rejection probability, strict inequality."""
    chosen = two = Fraction(0)
    for i, w in distribution(n, m, total).items():
        lo, hi, both = tails(n, m, i, total - i)
        if min(lo, hi) < alpha:
            chosen += w
        if both < alpha:
            two += w
    return chosen, two

"""Predictive values and inverse rounding bounds for a fixed event rate."""

from math import exp, log, sqrt
from statistics import NormalDist


def values(se, sp, p):
    if not (0 <= se <= 1 and 0 <= sp <= 1 and 0 < p < 1):
        raise ValueError("probabilities")
    a, b = se * p, sp * (1 - p)
    pos = a + (1 - sp) * (1 - p)
    neg = b + (1 - se) * p
    return (a / pos if pos else None, b / neg if neg else None)


def interval(x, n, y, m, prior):
    """Logit limits for a positive result, conditional on fixed prior.
    For negative results swap event and non-event and complement prior.
    """
    if not (0 < x <= n and 0 < y <= m and 0 < prior < 1):
        raise ValueError("interior predictive value required")
    z = log(x * m * prior / (y * n * (1 - prior)))
    h = NormalDist().inv_cdf(0.975) * sqrt((n - x) / (x * n) + (m - y) / (y * m))
    return tuple(1 / (1 + exp(-t)) for t in (z - h, z + h))


def inverse(s, f, v):
    """Event rate implied by true positive, false positive and predictive rates."""
    if not (0 < s <= 1 and 0 < f <= 1 and 0 <= v <= 1):
        raise ValueError("uninformative boundary")
    return f * v / (s * (1 - v) + f * v)


def bounds(se, sp, ppv, npv):
    """Each input is a (low, high) rounding interval, or None for missing PV.
    Intersect necessary bounds. Nonempty intersections need not be sufficient.
    """
    a, b = se
    c, d = sp
    if not (0 <= a <= b <= 1 and 0 <= c <= d <= 1):
        raise ValueError("rate bounds")
    lo, hi = 0.0, 1.0
    if ppv and b > 0 and c < 1:
        if d < 1:
            lo = max(lo, inverse(b, 1 - d, ppv[0]))
        if a > 0:
            hi = min(hi, inverse(a, 1 - c, ppv[1]))
    if npv and d > 0 and a < 1:
        if b < 1:
            hi = min(hi, 1 - inverse(d, 1 - b, npv[0]))
        if c > 0:
            lo = max(lo, 1 - inverse(c, 1 - a, npv[1]))
    return lo, hi

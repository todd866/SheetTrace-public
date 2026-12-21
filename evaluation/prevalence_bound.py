"""Analytic bounds for independent Freeman-Tukey proportions with DL pooling."""

from math import asin, sin, sqrt
from itertools import combinations


def bounds(ns, points, tolerance=0.01):
    """Inputs are study denominators and plotted proportions on the unit scale."""
    if (
        len(ns) != len(points)
        or len(ns) < 2
        or any(type(n) != int or n < 1 for n in ns)
    ):
        raise ValueError(
            "Require positive integer denominators for at least two studies"
        )
    if not 0 <= tolerance < 1 or any(not 0 <= p <= 1 for p in points):
        raise ValueError("Use proportions on the unit scale")
    k = len(ns)
    lo = [max(0, p - tolerance) * n / (n + 1) for p, n in zip(points, ns)]
    hi = [(min(1, p + tolerance) * n + 1) / (n + 1) for p, n in zip(points, ns)]
    w = [4 * n + 2 for n in ns]
    q, i, j = max(
        (max(0, lo[i] - hi[j], lo[j] - hi[i]) ** 2 / (1 / w[i] + 1 / w[j]), i, j)
        for i, j in combinations(range(k), 2)
    )
    c = sum(w) - sum(x * x for x in w) / sum(w)
    tau = max(0, q - k + 1) / c
    ratio = (tau + 1 / min(w)) / (tau + 1 / max(w))
    angle = sum(asin(sqrt(x)) for x in lo) / (k * ratio)
    lower = max(0, sin(angle) ** 2 - 1 / (min(ns) + 1))
    return dict(
        pair_indices=[i, j],
        Q_min=q,
        I2_min=max(0, 1 - (k - 1) / q) if q else 0,
        tau_squared_min=tau,
        weight_ratio_max=ratio,
        pooled_min=lower,
    )

"""Enumerate bounded subgroup counts compatible with a printed Pearson p-value."""

from itertools import product
from math import prod


def invert(reference, margins, size, printed, *, missing=0, limit=1_000_000):
    """The reference group is separate. Margins include the subgroup.
    Missing categories are excluded from the uncorrected test. Return all fits.
    """
    import numpy as np
    from scipy.stats import chi2

    if len(reference) != len(margins) or len(reference) < 2 or not size > missing >= 0:
        raise ValueError("Invalid shape or size")
    if (
        any(type(v) != int or v < 0 for v in (*reference, *margins, size, missing))
        or min(reference) == 0
    ):
        raise ValueError(
            "Expected nonnegative integer counts and positive reference cells"
        )
    if size > sum(margins) + missing:
        raise ValueError("Subgroup exceeds parent")
    if not 0 <= float(printed) <= 1 or not printed.partition(".")[2].isdigit():
        raise ValueError("Supply p as printed decimal text")
    digits = len(printed.partition(".")[2])
    order = sorted(range(len(margins)), key=lambda i: margins[i])
    tail = order.pop()
    if prod(min(size, margins[i]) + 1 for i in order) * (missing + 1) > limit:
        raise ValueError("Search space above enumeration limit")
    ref = np.array(reference, dtype=float)
    total = sum(reference)
    count = 0
    fits = []
    for excluded in range(missing + 1):
        n = size - excluded
        rows = []
        for t in product(*(range(min(n, margins[i]) + 1) for i in order)):
            rem = n - sum(t)
            if not 0 <= rem <= margins[tail]:
                continue
            row = [0] * len(margins)
            row[tail] = rem
            for j, m in zip(order, t):
                row[j] = m
            rows.append(row)
        if not rows:
            continue
        count += len(rows)
        arr = np.array(rows, dtype=float)
        statistic = (((ref * n - arr * total) ** 2) / (ref + arr) / (total * n)).sum(
            axis=1
        )
        for row, p in zip(rows, chi2.sf(statistic, len(margins) - 1)):
            if abs(float(p) - float(printed)) <= 0.5 * 10 ** (-digits):
                fits.append(dict(row=row, missing=excluded, p=float(p)))
    return count, fits

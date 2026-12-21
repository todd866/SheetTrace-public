"""Bounds on repairs by reordering two count columns."""
from bisect import bisect_left
from decimal import Decimal


def capacity(parents, children, threshold):
    p, c = sorted(parents), sorted(children)
    if not p or len(p) != len(c) or any(
        not Decimal(x).is_finite() or x < 0 for x in p + c
    ):
        raise ValueError("Require complete equal-length nonnegative counts")

    def above(arr, t):
        return len(arr) - bisect_left(arr, t)

    # Match the smallest outstanding child as soon as a parent can hold it.
    matched = 0
    for x in p:
        if x >= c[matched]:
            matched += 1
    lower = max(0, max(above(c, t) - above(p, t) for t in set(c)))
    if len(c) - matched != lower:
        raise ArithmeticError("Matching and threshold certificate disagree")
    return dict(
        parent_high=above(p, threshold),
        child_high=above(c, threshold),
        minimum_excess=lower,
    )


def assignments(parents, children):
    """Count valid bijections of labelled rows under child <= parent."""
    parents, children = sorted(parents), sorted(children, reverse=True)
    if len(parents) != len(children) or any(
        not Decimal(x).is_finite() or x < 0 for x in parents + children
    ):
        raise ValueError("Require complete equal-length nonnegative counts")
    total = 1
    for used, child in enumerate(children):
        # All earlier assignments meet this weaker threshold.
        choices = len(parents) - bisect_left(parents, child) - used
        if choices <= 0:
            return 0
        total *= choices
    return total

"""Exact compatibility of counts with one constant retained fraction."""
from fractions import Fraction


def window(pairs):
    lo, hi = Fraction(0), Fraction(1)
    n = 0
    for a, b in pairs:
        if type(a) is not int or type(b) is not int or a <= 0 or b < 0:
            raise ValueError("Require positive integer totals and nonnegative integer counts")
        lo = max(lo, Fraction(2*b-1, 2*a))
        hi = min(hi, Fraction(2*b+1, 2*a))
        n += 1
    if not n:
        raise ValueError("Empty series")
    return (lo,hi) if lo <= hi else None


def summary(pairs):
    band = window(pairs)
    if band is None:
        return dict(possible=False,whole_percent=[])
    lo,hi = band
    return dict(possible=True,whole_percent=[k for k in range(101)
                if lo <= Fraction(k,100) <= hi],
                low=str(lo),high=str(hi),width=float(hi-lo))

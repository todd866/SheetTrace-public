"""Crude odds and uncorrected Pearson test for a binary exposure."""
from math import erfc, sqrt


def candidates(m, n, a, cents):
    """All interior second counts compatible with either half-cent tie rule."""
    if not (0 < a < m and n > 1 and cents > 0):
        raise ValueError("Need positive finite odds and nondegenerate groups")
    return [b for b in range(1, n)
            if abs(200*a*(n-b) - 2*cents*(m-a)*b) <= (m-a)*b]


def crude(m, n, a, b):
    if not (0 < a < m and 0 < b < n):
        raise ValueError("Need four positive cells")
    chi2 = (m+n)*(n*a-m*b)**2/(m*n*(a+b)*(m+n-a-b))
    return a*(n-b)/((m-a)*b), erfc(sqrt(chi2/2))

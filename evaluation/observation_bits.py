"""Plug-in mutual information in bits from a two-way table of counts."""
from math import log2


def bits(rows):
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("nonempty rectangular table required")
    if any(v < 0 for row in rows for v in row):
        raise ValueError("negative count")
    n = sum(map(sum, rows))
    if not n:
        raise ValueError("empty population")
    cols = list(map(sum, zip(*rows)))
    return sum(v/n*log2(v*n/(sum(row)*col))
               for row in rows for col,v in zip(cols,row) if v)


def predictive_gain(rows):
    """Leave-one-out log-score gain vs intercept using Beta(1/2,1/2)."""
    bits(rows)
    if len(rows[0]) != 2:
        raise ValueError("binary outcome required")
    n = sum(map(sum, rows))
    totals = list(map(sum, zip(*rows)))
    return sum(v/n*log2(((v-0.5)/sum(row))/((total-0.5)/n))
               for row in rows for v,total in zip(row,totals) if v)

"""Inverse variance synthesis of positive-cell two-by-two tables at tau² = 0."""
from fractions import Fraction
from math import exp,log,sqrt


def pool(rows):
    effects=[]
    weights=[]
    for a,m,b,n in rows:
        cells=(a,m-a,b,n-b)
        if min(cells)<=0:raise ValueError("Specify a zero-cell method separately")
        effects.append(log(a*(n-b)/(b*(m-a))))
        weights.append(1/sum(Fraction(1,x) for x in cells))
    if not weights:raise ValueError("No estimable rows")
    total=sum(weights)
    point=sum(w*x for x,w in zip(effects,weights))/total
    return dict(estimate=[exp(point+z/sqrt(total)) for z in (0,-1.96,1.96)],
                q=sum(w*(x-point)**2 for x,w in zip(effects,weights)),
                shares=[w/total for w in weights])

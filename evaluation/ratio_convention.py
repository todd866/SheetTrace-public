"""Distinguish event/total from event/non-event using printed precision."""
from math import exp
from .fraction_cells import grade


def modes(z):
    a,b,q,s = z
    return [mode for mode in (0,1) if grade((a,b+mode*a,q,s))==0]


def pearson3(groups):
    """Pearson 3 by 2 independence test. Each input is (events, total)."""
    if len(groups)!=3 or any(not 0<=a<=n or n==0 for a,n in groups):
        raise ValueError("invalid counts")
    cases=sum(a for a,n in groups)
    total=sum(n for a,n in groups)
    if not 0<cases<total:
        raise ValueError("constant outcome")
    chi=sum((a*total-n*cases)**2/(n*cases*(total-cases)) for a,n in groups)
    return exp(-chi/2)

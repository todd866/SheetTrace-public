"""Integers consistent with adding a component to a binary endpoint."""
from evaluation.one_group import odds


def feasible(m,n,x,y,extra_x,extra_y,total):
    """Retain base counts, allow arbitrary overlap with the added component."""
    for size,base,extra in ((m,x,extra_x),(n,y,extra_y)):
        if not (0<=base<=size and 0<=extra<=size):
            raise ValueError("Counts outside population")
    lo=max(x,extra_x,total-min(n,y+extra_y))
    hi=min(m,x+extra_x,total-max(y,extra_y))
    return [(a,total-a) for a in range(lo,hi+1)]


def ratios(m,n,x,y,extra_x,extra_y,total):
    return [(a,b,odds(m,n,a,b)) for a,b in feasible(m,n,x,y,extra_x,extra_y,total)]

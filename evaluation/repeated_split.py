"""Invert a rounded two-group Pearson p-value conditional on known margins."""
from math import sqrt, erfc
from scipy.stats import chi2


def pearson(m,n,a,b,correct=False):
    if not (0<=a<=m and 0<=b<=n and 0<a+b<m+n):
        raise ValueError("Degenerate or inconsistent counts")
    d=max(0,abs(n*a-m*b)-((m+n)/2 if correct else 0))
    return erfc(sqrt((m+n)*d*d/(2*m*n*(a+b)*(m+n-a-b))))


def candidates(m,n,total,millis,correct=False):
    if not (0<total<m+n and m>0 and n>0 and 0<millis<1000):
        raise ValueError("Need positive margins and an interior rounded p")
    return [(a,total-a) for a in range(max(0,total-n), min(m,total)+1)
            if abs(1000*pearson(m,n,a,total-a,correct)-millis)<=0.5+1e-10]


def bounds(m,n,total,millis):
    scale=m*n*total*(m+n-total)/(m+n)
    return tuple(sqrt(chi2.isf((millis+offset)/1000,1)*scale) for offset in (.5,-.5))

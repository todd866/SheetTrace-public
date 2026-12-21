"""Compare unadjusted odds under a single within-group exchange."""
from math import exp, sqrt
from fractions import Fraction


def cells(m,n,a,b):
    if not (0 < a < m and 0 < b < n):
        raise ValueError("Four positive cells required")
    return a,m-a,b,n-b


def odds(m,n,a,b):
    x,y,z,w=cells(m,n,a,b)
    return Fraction(x*w,y*z)


def wald(m,n,a,b):
    ratio=float(odds(m,n,a,b))
    half=1.96*sqrt(sum(1/x for x in cells(m,n,a,b)))
    return ratio,ratio*exp(-half),ratio*exp(half)


def matches(m,n,a,b,cents):
    """Return every labelling that fits, including ties at half a cent."""
    return [label for label,x,y in [
        ("printed",a,b),("first",m-a,b),("second",a,n-b),("both",m-a,n-b)]
        if abs(200*odds(m,n,x,y)-2*cents)<=1]

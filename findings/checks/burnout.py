"""Upper bounds for the first slope's |t| in two-predictor OLS with intercept."""
import hashlib
import json
import subprocess
from fractions import Fraction as F
from math import sqrt

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC13834455.1/PMC13834455.1.pdf"


def rounded(value):
    half = F(1, 2*10**len(value.partition(".")[2]))
    x = abs(F(value))
    return max(0,x-half),x+half


def bounds(max_n, beta1, beta2, r2, adjusted, t1):
    """Conservative outer bounds, with decimals supplied as printed strings."""
    a,b = rounded(beta1)[1],rounded(beta2)[1]
    low,high = rounded(r2)
    gap = low-rounded(adjusted)[1]
    tmin = rounded(t1)[0]
    if high>=1 or max_n<4 or gap<=0:
        raise ValueError("Need positive residual df and separated R-squared intervals below one")
    rho = max(0,(low-a*a-b*b)/(2*a*b))
    if rho>=1:
        raise ValueError("Explained variance requires collinear or impossible predictors")
    u = (max_n-3)*a*a*(1-rho*rho)/(1-high)
    v = 2*a*a/gap
    return dict(minimum_abs_r=float(rho),minimum_abs_t=float(tmin),
                maximum_from_n=sqrt(u),maximum_from_adjusted=sqrt(v),
                exceeds_n_bound=tmin**2>u,exceeds_adjusted_bound=tmin**2>v)


def verify():
    pdf = subprocess.check_output(["curl","-fsSL","--max-time","35","--retry","2",URL])
    if hashlib.sha256(pdf).hexdigest() != "2524cd3d7b9495e87a161a5bc365c452826b20b656d5270b9b076eff364e8bee":
        raise ValueError("Source changed")
    body = " ".join(subprocess.check_output(["pdftotext","-layout","-","-"],input=pdf).decode().split())
    for fragment in ("180 (60.0%) completed","adjusted R2 = 0.313", "R2=33.2%",
                     "Burnout -6.32 1.08 -0.42 -5.88","Shift work -10.23 3.50 -0.20 -2.92",
                     "number of near-miss reports submitted during the last 12 months",
                     "Shift changes (n=180) -0.173 0.015","Management support (n=180) -0.194 0.006"):
        if fragment not in body:
            raise ValueError(fragment)


def pearson_ranges():
    from scipy.stats import t
    def p(r):
        return float(2*t.sf(r*sqrt(178/(1-r*r)),178))
    return [[p(r+.0005), p(r-.0005)] for r in (.173,.194)]


if __name__ == "__main__":
    verify()
    print(json.dumps(pearson_ranges()))
    print(json.dumps(bounds(180,"-0.42","-0.20","0.332","0.313","-5.88")))

"""Reconstruct analysis denominators from reported precision, without individual data."""
import hashlib
import json
import subprocess
from fractions import Fraction as F
from math import comb, sqrt

PDF = {
    "PMC10005086.1": "d89db628db99d5ecb6c99578fb06e3d14e821ed28fc3ff3d680f7ce22e642161",
    "PMC10239952.1": "b790f2ce52fc08f8a488e69307f7be5cb90e7ea741db8f120f8d918607ae14d7",
}
# Sensitivity and specificity, hundredths of a percent. CI limits in tenths.
DEATH = [(8462,546,981),(10000,753,1000),(9231,640,998),(10000,753,1000),(9231,640,998)]
SURVIVAL = [(8511,717,938),(8936,769,965),(7021,551,827),(7447,597,861),(10000,925,1000)]
# Table 5 upper triangle in order SpO2, Ct, age, CRP, D-dimer, BMI.
R = [.600,-.513,-.449,-.476,-.402,-.423,-.306,-.511,-.260,.292,.376,.182,.408,.335,-.031]
P = [0,0,0,0,.001,0,.009,0,.022,.012,.002,.082,.001,.004,.408]
ERRORS = [("0.781","0.474"),("1.326","0.776"),("1.573","0.915"),
          ("2.672","1.523"),("13.07","7.417"),("8.615","4.841")]


def verify():
    for k, sha in PDF.items():
        data = subprocess.check_output(["curl","-fsSL","--max-time","35","--retry","2",
                                        f"https://pmc-oa-opendata.s3.amazonaws.com/{k}/{k}.pdf"])
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError(k)
        body = " ".join(subprocess.check_output(["pdftotext","-layout","-","-"],input=data).decode().split())
        pieces = (["mortality of 120 COVID-19 patients", "92.31 64.0", "70.21 55.1",
                   "0.600 -0.513 -0.449 -0.476 -0.402", "0.781 30.54 ± 1.326"] if k.startswith("PMC100")
                  else ["43.92 ± 0.822","43.02 ± 1.203","0.474 30.54 ± 0.776","67.20 ± 7.417"])
        for piece in pieces:
            if piece not in body:
                raise ValueError(piece)


def lower_matches(x,n,printed):
    # The lower Clopper-Pearson endpoint solves Pr(Bin(n,p) >= x) = 1/40.
    # Compare both rounded boundaries by integer arithmetic, inclusive at ties.
    if not x:
        return printed == 0
    def sign(q):
        return 40*sum(comb(n,i)*q**i*(2000-q)**(n-i) for i in range(x,n+1))-2000**n
    return sign(max(0,2*printed-1)) <= 0 <= sign(min(2000,2*printed+1))


def compatible(n,row):
    pct,lo,hi = row
    return [x for x in range(n+1) if 2*abs(x*10000-pct*n) <= n
            and lower_matches(x,n,lo) and lower_matches(n-x,n,1000-hi)]


def candidates(rows,limit):
    return {n:counts for n in range(1,limit+1)
            if all(counts:=[compatible(n,row) for row in rows])}


def ratios(half=False):
    def edge(value,side):
        return F(value)+side*F(1,2*10**len(value.split(".")[1]))
    out=[]
    for n,m,(a,b) in zip([54,40,26]*2,[81,60,39]*2,ERRORS):
        if half:
            n //= 2
        out.append(float(F(m*(m-1),n*(n-1))*(edge(b,1)/edge(a,-1))**2))
    return out


def same_second_moment():
    # Assuming half the listed n in the smaller sample, (n-1)*SEM^2 is
    # the average squared deviation. Compare closed rounding intervals.
    def bounds(x,n):
        delta=F(1,2*10**len(x.split(".")[1]))
        return [(n-1)*(F(x)+sign*delta)**2 for sign in (-1,1)]
    results=[]
    for n,(a,b) in zip([27,20,13]*2,ERRORS):
        x,y=bounds(a,n),bounds(b,3*n)
        results.append(dict(expected=float(a)*sqrt((n-1)/(3*n-1)),
                            compatible=max(x[0],y[0]) <= min(x[1],y[1])))
    return results


def correlations():
    import numpy as np
    from scipy.stats import t
    n = np.arange(3,121)[:,None]
    def prob(r):
        return t.sf(r*np.sqrt((n-2)/(1-r*r)),n-2)
    r,p = np.abs(R),np.array(P)
    ok = (prob(r+.0005) <= p+.0005) & (prob(r-.0005) >= p-.0005)
    # Table 4 final ordinary least squares model with intercept, no CRP.
    mat = np.eye(6)
    mat[np.triu_indices(6,1)] = R
    order = [0,1,2,5,4]
    inv = np.linalg.inv((mat+mat.T-np.eye(6))[np.ix_(order,order)])
    partial = -inv[0,1:]/np.sqrt(inv[0,0]*inv.diagonal()[1:])
    def regression(size):
        df=size-5
        return (2*t.sf(abs(partial)*np.sqrt(df/(1-partial**2)),df)).tolist()
    return dict(common=n[ok.all(axis=1)].ravel().tolist(), hits120=int(ok[-1].sum()),
                model60=regression(60),model120=regression(120))


if __name__ == "__main__":
    verify()
    print(json.dumps(dict(deaths=candidates(DEATH,26),survivors=candidates(SURVIVAL,94),
          crp_larger=[compatible(39,(9231,791,984)),compatible(141,(7021,619,776))],
          moments=same_second_moment(),correlations=correlations(),max_ratios=ratios(),half_scenario=ratios(True),
          age=(81*43.02+60*44.27+39*52.67)/180),indent=2))

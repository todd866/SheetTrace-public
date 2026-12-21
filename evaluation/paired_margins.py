"""All complete paired binary tables with a known number of missing baselines."""
from fractions import Fraction
from math import comb, erfc, sqrt


def possibilities(before_pos, before_neg, after_pos, after_neg):
    values = (before_pos, before_neg, after_pos, after_neg)
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("Expected nonnegative integer counts")
    missing = after_pos + after_neg - before_pos - before_neg
    if missing < 0:
        raise ValueError("Only missing baselines are supported")
    for extra in range(max(0, missing-after_neg), min(after_pos, missing)+1):
        paired_pos = after_pos - extra
        for pp in range(max(0, paired_pos-before_neg), min(paired_pos,before_pos)+1):
            pn, np = before_pos-pp, paired_pos-pp
            discordant = pn+np
            mass = sum(comb(discordant,j) for j in range(min(pn,np)+1))
            exact = min(Fraction(1), Fraction(2*mass, 2**discordant))
            chi = Fraction((pn-np)**2,discordant) if discordant else Fraction(0)
            yield dict(missing_positive=extra, pp=pp, pn=pn, np=np, nn=before_neg-np,
                       exact=exact, chi=chi, asymptotic=erfc(sqrt(float(chi)/2)))


def envelope(a, b, n, missing_followup=0):
    """Complete pairs after dropping any baselines lacking a follow-up.

    a counts positives among n baselines. b counts observed positives among
    n - missing_followup follow-ups. Dropped baselines may have either sign.
    """
    if any(type(x) is not int for x in (a,b,n,missing_followup)) or not (
        0 <= missing_followup < n and 0 <= a <= n and 0 <= b <= n-missing_followup
    ):
        raise ValueError("Invalid margins")
    size = n - missing_followup
    count = 0
    emin, emax = Fraction(1), Fraction(0)
    amin, amax = 1., 0.
    for pos in range(max(0, a-missing_followup), min(size,a)+1):
        for r in possibilities(pos, size-pos, b, size-b):
            count += 1
            emin, emax = min(emin,r["exact"]), max(emax,r["exact"])
            d = abs(r["pn"]-r["np"])
            z = r["pn"]+r["np"]
            corrected = erfc(max(0,d-1)/sqrt(2*z)) if z else 1.
            amin = min(amin, r["asymptotic"])
            amax = max(amax, corrected)
    return dict(tables=count, exact=[float(emin),float(emax)],
                asymptotic_envelope=[amin,amax])

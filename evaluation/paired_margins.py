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

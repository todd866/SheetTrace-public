"""ST-047. Adjusted Table 4 and Table 3 entries in source order."""

from math import erfc, log, sqrt, ceil
from statistics import NormalDist
from decimal import Decimal as D

EARLY = {
    "Comorbidities": ("1.2", "0.55", "5.37", "0.12"),
    "Admission timing": ("1.1", "0.67", "1.96", "0.60"),
    "Absolute lymphocyte count": ("0.92", "0.24", "4.5", "0.12"),
    "Disease status": ("1.15", "0.23", "5.68", "0.09"),
    "Secondary infection": ("2.1", "2.45", "21.3", "0.023"),
    "Severity": ("1.8", "1.16", "10.35", "0.04"),
    "Ventilation": ("2.3", "1.8", "18.43", "0.01"),
}
LATE = {
    "Comorbidities": ("1.2", "0.55", "5.37", "0.12"),
    "Absolute lymphocyte count": ("1.1", "0.67", "1.96", "0.60"),
    "CD8 count": ("2.2", "1.03", "5.68", "0.01"),
    "CD4/CD8 ratio": ("1.8", "1.16", "10.35", "0.07"),
    "Activated CD8": ("2.1", "2.45", "21.3", "0.023"),
    "Ventilation": ("2.3", "1.8", "18.43", "0.01"),
}


def half(s):
    return D(5).scaleb(D(s).as_tuple().exponent - 1)


def binary_wald(hr, p, events):
    """Conservative over nearest-place rounding of both point estimate and p."""
    lo, hi = D(hr) - half(hr), D(hr) + half(hr)
    upper = D(p) + half(p)
    if lo <= 0 or upper >= 1 or D(p) < 0 or events <= 0:
        raise ValueError
    beta = max(abs(log(lo)), abs(log(hi)))
    zmax = beta * sqrt(events) / 2
    pmin = erfc(zmax / sqrt(2))
    zneed = NormalDist().inv_cdf(1 - float(upper) / 2)
    return dict(
        min_p=pmin,
        printed_upper=float(upper),
        events_needed=ceil((2 * zneed / beta) ** 2),
    )


def report():
    return {
        k: dict(
            match=[j for j, s in EARLY.items() if s[:3] == r[:3]],
            **binary_wald(r[0], r[3], 7),
        )
        for k, r in LATE.items()
    }


if __name__ == "__main__":
    for k, v in report().items():
        print(k, v)

"""ST-044. Reconstruct Figure 2 with the RevMan MH random odds ratio."""

from math import log, exp, sqrt
from statistics import NormalDist

PRINTED = dict(
    Gao=(4, 183, 19, 546),
    Jung=(33, 377, 51, 1577),
    Li=(21, 115, 56, 303),
    Mehta=(8, 211, 34, 1494),
    Tan=(1, 32, 11, 69),
    Yang=(2, 43, 11, 83),
)
SOURCE = dict(Gao=(4, 183, 19, 527), Li=(21, 115, 56, 247), Tan=(0, 31, 11, 69))


def fit(rows):
    terms = []
    x = y = 0
    for a, n, c, m in rows.values():
        b, d = n - a, m - c
        if not min(a, b, c, d):
            a, b, c, d = [z + 0.5 for z in (a, b, c, d)]
        x += a * d / (a + b + c + d)
        y += b * c / (a + b + c + d)
        terms.append((log(a * d / (b * c)), 1 / a + 1 / b + 1 / c + 1 / d))
    base = log(x / y)
    q = sum((z - base) ** 2 / v for z, v in terms)
    sw = sum(1 / v for _, v in terms)
    tau2 = max(0, (q - len(rows) + 1) / (sw - sum(1 / v**2 for _, v in terms) / sw))
    w = [1 / (v + tau2) for _, v in terms]
    mu = sum(i * z for i, (z, _) in zip(w, terms)) / sum(w)
    half = NormalDist().inv_cdf(0.975) / sqrt(sum(w))
    return dict(
        totals=list(map(sum, zip(*rows.values()))),
        odds=[exp(mu + d) for d in (0, -half, half)],
        q=q,
        tau2=tau2,
        weights=[round(i * 100 / sum(w), 1) for i in w],
    )


def report():
    return {
        key: fit({**PRINTED, **{k: SOURCE[k] for k in keys}})
        for key, keys in [
            ("printed", ()),
            ("denominators", ("Li", "Gao")),
            ("all_three", SOURCE),
        ]
    }


if __name__ == "__main__":
    print(report())

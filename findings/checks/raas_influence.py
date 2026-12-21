"""Review log effects and standard errors as printed. DL random effects."""

from math import sqrt, exp
from statistics import NormalDist

HR = dict(
    Fosbol=(-0.0619, 0.1882),
    Lee=(0.0649, 0.2329),
    Li=(-0.2718, 0.286),
    Mehra=(-1.4305, 0.168),
    Meng=(-0.7621, 1.6637),
    Pan=(-1.1861, 0.5462),
    Reynolds=(-0.0279, 0.1032),
    Yang=(-1.047, 0.7456),
    Zhang=(-1.0788, 0.4527),
    Zhou=(-1.9661, 1.4002),
)
OR = dict(
    Huang=(-0.07257, 0.229387),
    Li=(-0.27444, 0.282184),
    Mehra=(-1.18417, 0.455717),
    Meng=(-0.75502, 1.64044),
    Yang=(-1.13943, 0.783513),
    Zeng=(-1.02165, 0.304572),
    Zhang=(-0.99425, 0.454231),
)


def fit(rows, omit=None):
    r = {k: v for k, v in rows.items() if k != omit}

    def weights(t):
        return {k: 1 / (s * s + t) for k, (_, s) in r.items()}

    def mean(w):
        return sum(r[k][0] * v for k, v in w.items()) / sum(w.values())

    w = weights(0)
    m = mean(w)
    q = sum(v * (r[k][0] - m) ** 2 for k, v in w.items())
    sw = sum(w.values())
    t = max(0, (q - len(w) + 1) / (sw - sum(v * v for v in w.values()) / sw))
    w = weights(t)
    m = mean(w)
    half = NormalDist().inv_cdf(0.975) / sqrt(sum(w.values()))
    return dict(
        estimate=[exp(m + d) for d in (0, -half, half)],
        weights=[round(i * 100 / sum(w.values()), 1) for i in w.values()],
        q=q,
        tau2=t,
    )


if __name__ == "__main__":
    for rows in (HR, OR):
        for key in [None, *rows]:
            print(key, fit(rows, key))

SUBGROUP = {
    k: v
    for k, v in HR.items()
    if k in ("Mehra", "Meng", "Pan", "Yang", "Zhang", "Zhou")
}
if __name__ == "__main__":
    print("subgroup 2", fit(SUBGROUP), fit(SUBGROUP, "Mehra"))

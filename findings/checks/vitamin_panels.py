"""ST-037. Aggregate transcriptions from Figures 3, 5, 6, 15 and 18."""

from math import log, exp, sqrt, erfc
from statistics import NormalDist
import json

# Deaths / total in each arm, in Figure 3 order.
M = {
    "Singh": (11, 45, 20, 45),
    "Annweiler": (17, 122, 21, 122),
    "Murai": (9, 119, 6, 118),
    "Mariani": (5, 115, 2, 103),
    "Cannata": (22, 274, 15, 269),
    "Bugarin": (23, 75, 27, 77),
    "Alcala": (4, 79, 90, 458),
    "Castillo": (0, 50, 2, 26),
    "Guven": (43, 113, 30, 62),
    "Cervero": (1, 41, 1, 44),
    "Bychinin": (19, 52, 27, 54),
    "Gonen": (9, 163, 4, 151),
    "Sarhan": (26, 58, 30, 58),
    "Sabico": (1, 36, 0, 33),
    "DeNiet": (1, 21, 3, 22),
    "Fiore": (3, 58, 11, 58),
    "Nogues": (21, 447, 62, 391),
    "Elamir": (0, 25, 3, 25),
    "Maghbooli": (3, 53, 5, 53),
}
T = {
    "Singh": (22, 45, 17, 45),
    "Murai": (9, 119, 17, 118),
    "Mariani": (5, 115, 6, 103),
    "Alcala": (3, 79, 6, 458),
    "Guven": (44, 113, 31, 62),
    "Bychinin": (33, 52, 37, 54),
    "Sarhan": (14, 58, 39, 58),
    "Dilok": (8, 147, 6, 147),
    "Fiore": (4, 58, 8, 58),
    "Maghbooli": (2, 53, 5, 53),
}
LOW = set("Alcala Castillo Sabico Fiore Nogues Elamir Maghbooli".split())
COHORT = set("Alcala Guven Gonen Fiore Nogues".split())
DEF = set("Singh Murai Guven Cervero Bychinin Sabico DeNiet Fiore Maghbooli".split())
M6 = {**M, "Murai": M["Annweiler"], "Cervero": M["Bychinin"], "Fiore": M["DeNiet"]}
T18 = {
    **T,
    "Annweiler": T["Murai"],
    "Murai": T["Mariani"],
    "Guven": T["Alcala"],
    "Cervero": T["Guven"],
}
del T18["Bychinin"], T18["Mariani"]


def pooled(data):
    values = []
    x = y = 0
    for a, n, b, m in data.values():
        if a == 0 or b == 0:
            a, n, b, m = a + 0.5, n + 1, b + 0.5, m + 1
        x += a * m / (n + m)
        y += b * n / (n + m)
        values.append((log(a * m / b / n), 1 / a + 1 / b - 1 / n - 1 / m))
    base = log(x / y)
    q = sum((v - base) ** 2 / s for v, s in values)
    w = sum(1 / s for v, s in values)
    tau = max(0, (q - len(values) + 1) / (w - sum(1 / s**2 for v, s in values) / w))
    weights = [1 / (s + tau) for v, s in values]
    mu = sum(v * weight for (v, _), weight in zip(values, weights)) / sum(weights)
    se = 1 / sqrt(sum(weights))
    return dict(
        n=len(values),
        totals=list(map(sum, zip(*data.values()))),
        rr_ci=[
            exp(mu + z * se)
            for z in [0, -NormalDist().inv_cdf(0.975), NormalDist().inv_cdf(0.975)]
        ],
        q=q,
        tau2=tau,
        mu=mu,
        se=se,
        weights={k: 100 * wt / sum(weights) for k, wt in zip(data, weights)},
    )


def fixed(data):
    # Fixed-effect Mantel-Haenszel risk ratio without a zero-cell correction.
    x = y = v = 0
    for a, n, b, m in data.values():
        x += a * m / (n + m)
        y += b * n / (n + m)
        v += ((a + b) * n * m - a * b * (n + m)) / (n + m) ** 2
    mu = log(x / y)
    se = sqrt(v / (x * y))
    h = NormalDist().inv_cdf(0.975) * se
    return dict(rr_ci=[exp(mu + i * h) for i in (0, -1, 1)], mu=mu, se=se)


def split(data, group, model=pooled):
    a, b = [
        model({k: r for k, r in data.items() if (k in group) == flag})
        for flag in [True, False]
    ]
    return [
        a,
        b,
        erfc(abs(a["mu"] - b["mu"]) / sqrt(2 * (a["se"] ** 2 + b["se"] ** 2))),
    ]


def contrast(pair):
    a, b, _ = pair
    diff = a["mu"] - b["mu"]
    h = NormalDist().inv_cdf(0.975) * sqrt(a["se"] ** 2 + b["se"] ** 2)
    return [exp(diff + k * h) for k in [0, -1, 1]]


def report():
    trials = {k: r for k, r in M.items() if k not in COHORT}
    return dict(
        ratio_full=contrast(split(M, LOW)),
        ratio_trials=contrast(split(trials, LOW)),
        trials_no_cc=split(trials, LOW, fixed),
        dose_no_cc=split(M, LOW, fixed),
        cohort_weight_low=sum(
            v
            for k, v in pooled({k: M[k] for k in M if k in LOW})["weights"].items()
            if k in COHORT
        ),
        omit_each_cohort={
            k: split({key: r for key, r in M.items() if key != k}, LOW)[2]
            for k in sorted(COHORT)
        },
        main=pooled(M),
        fig6=pooled(M6),
        intubation=pooled(T),
        fig18=pooled(T18),
        dose=split(M, LOW),
        trials=split(trials, LOW),
        fiore_high=split(M, LOW - {"Fiore"}),
        fig6_split=split(M6, DEF),
        fig3_split=split(M, DEF),
        trial_total=pooled(trials),
    )


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

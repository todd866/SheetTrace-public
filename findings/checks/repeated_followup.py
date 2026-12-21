"""ST-042. Figures 3A, 5A (first review), Figure 3 (second review)."""

from math import exp, log, sqrt
from statistics import NormalDist

ICU = [
    (47, 274, 44, 269),
    (1, 41, 5, 44),
    (19, 119, 25, 118),
    (24, 58, 38, 58),
    (9, 115, 11, 103),
    (11, 57, 9, 58),
    (0, 56, 3, 54),
    (4, 39, 4, 39),
    (3, 20, 14, 25),
    (2, 21, 5, 22),
    (6, 53, 10, 53),
]
MORT = [
    (22, 274, 15, 269),
    (1, 41, 1, 44),
    (26, 58, 30, 58),
    (7, 122, 14, 122),
    (17, 121, 22, 121),
    (5, 115, 2, 103),
    (9, 119, 6, 118),
    (4, 57, 1, 58),
    (1, 39, 2, 39),
    (19, 52, 27, 54),
    (1, 20, 6, 25),
    (4, 21, 3, 22),
    (3, 53, 5, 53),
    (9, 75, 13, 77),
    (23, 75, 27, 77),
    (30, 75, 39, 77),
]
AGE = [
    (1, 50, 13, 26),
    (2, 36, 3, 33),
    (47, 274, 44, 269),
    (19, 119, 25, 118),
    (2, 16, 4, 16),
    (6, 53, 10, 53),
    (0, 56, 3, 54),
    (9, 115, 11, 103),
    (5, 25, 8, 25),
    (2, 41, 5, 44),
    (2, 21, 5, 22),
    (1, 41, 5, 44),
    (24, 58, 38, 58),
    (4, 39, 4, 39),
]


def fit(rows, odds=False, omit=()):
    cells = [x for i, x in enumerate(rows, 1) if i not in omit]
    stats = []
    for a, n, b, m in cells:
        if min(a, n - a, b, m - b) == 0:
            a, n, b, m = a + 0.5, n + 1, b + 0.5, m + 1
        if odds:
            stats.append(
                (
                    log(a * (m - b) / (b * (n - a))),
                    1 / a + 1 / b + 1 / (n - a) + 1 / (m - b),
                )
            )
        else:
            stats.append((log(a * m / (b * n)), 1 / a + 1 / b - 1 / n - 1 / m))

    def trial(t):
        w = [1 / (s + t) for _, s in stats]
        mu = sum(x * v for (x, _), v in zip(stats, w)) / sum(w)
        q = sum((x - mu) ** 2 * v for (x, _), v in zip(stats, w))
        return q + log(sum(w)) - sum(map(log, w)), mu, w

    # Minimise the negative restricted log likelihood over non-negative tau².
    lo, hi = 0.0, 1.0
    while trial(hi)[0] < trial(hi / 2)[0]:
        hi *= 2
    for _ in range(90):
        l = (2 * lo + hi) / 3
        h = (2 * hi + lo) / 3
        if trial(l)[0] < trial(h)[0]:
            hi = h
        else:
            lo = l
    t = (lo + hi) / 2
    if trial(0)[0] <= trial(t)[0] + 1e-10:
        t = 0
    _, mu, w = trial(t)
    half = NormalDist().inv_cdf(0.975) / sqrt(sum(w))
    return dict(
        nominal=sum(n + m for _, n, _, m in cells),
        estimate=[exp(mu + k * half) for k in (0, -1, 1)],
        tau2=t,
        weights=[round(100 * x / sum(w), 1) for x in w],
    )


def report():
    return dict(
        deficient=fit(MORT[7:]),
        **{
            str(day): fit(MORT[7:-3] + [row])
            for day, row in zip((14, 28, 60), MORT[-3:])
        },
        icu=fit(ICU),
        icu_once=fit(ICU, omit=(6,)),
        age=fit(AGE, True),
        age_once=fit(AGE, True, (5,)),
        death=fit(MORT),
        death_early=fit(MORT, omit=(5, 8, 15, 16)),
        death_late=fit(MORT, omit=(4, 8, 14, 15)),
        death_28=fit(MORT, omit=(4, 8, 14, 16)),
    )


if __name__ == "__main__":
    for k, v in report().items():
        print(k, v)

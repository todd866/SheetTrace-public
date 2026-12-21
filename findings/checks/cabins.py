"""ST-034. Published aggregate cells in figure order. Zhao placed last."""

from math import exp, sqrt, erfc
from statistics import NormalDist
import json

if __package__:
    from .prone_units import fixed
else:
    from prone_units import fixed

# Treatment events, total, control events, total.
REVIEWS = {
    "2022": [
        (3, 139, 5, 139),
        (0, 18, 0, 20),
        (0, 41, 2, 41),
        (0, 25, 1, 25),
        (0, 32, 2, 25),
        (21, 147, 35, 148),
        (5, 204, 16, 204),
    ],
    "2024": [
        (4, 24, 2, 8),
        (1, 28, 6, 29),
        (9, 82, 10, 41),
        (2, 37, 4, 36),
        (1, 32, 3, 33),
        (3, 142, 6, 142),
        (0, 96, 1, 96),
        (0, 70, 1, 70),
        (5, 58, 7, 63),
        (0, 50, 1, 50),
        (21, 148, 35, 147),
        (0, 120, 3, 120),
        (5, 204, 12, 204),
    ],
    "2025": [
        (0, 26, 1, 26),
        (3, 50, 10, 50),
        (21, 147, 35, 148),
        (0, 40, 3, 40),
        (1, 28, 3, 22),
        (0, 94, 0, 96),
        (4, 92, 2, 31),
        (0, 29, 0, 30),
        (0, 1411, 0, 1407),
        (9, 82, 10, 41),
        (0, 41, 2, 41),
        (9, 90, 19, 88),
        (2, 55, 4, 56),
        (5, 204, 16, 204),
    ],
}


def pool(year, rows):
    cells = {}
    for i, (a, n, c, m) in enumerate(rows):
        if not a and not c:
            continue
        if not a or not c:
            a, n, c, m = a + 0.5, n + 1, c + 0.5, m + 1
        cells[i] = (a, n, c, m)
    if year == "2025":
        num = sum(a * m / (n + m) for a, n, c, m in cells.values())
        w = {i: c * n / (n + m) for i, (a, n, c, m) in cells.items()}
        den = sum(w.values())
        variance = sum(
            (n * m * (a + c) - a * c * (n + m)) / (n + m) ** 2
            for a, n, c, m in cells.values()
        ) / (num * den)
        factor = exp(NormalDist().inv_cdf(0.975) * sqrt(variance))
        return (
            num / den,
            100 * w[len(rows) - 1] / den,
            [num / den / factor, num / den * factor],
        )
    out = fixed(cells)
    return out["OR"], out["weights"][len(rows) - 1], [out["lower"], out["upper"]]


def an(n, m):
    p, q = 4 / n, 2 / m
    h = NormalDist().inv_cdf(0.975) * sqrt(p * (1 - p) / n + q * (1 - q) / m)
    return dict(
        rr=p / q, points=100 * (p - q), wald=[100 * (p - q - h), 100 * (p - q + h)]
    )


def lottery(a, b):
    contrasts = [a - b, b - a]
    return dict(
        two_sided=sum(abs(x) >= abs(a - b) for x in contrasts) / 2,
        lower_tail=sum(x <= a - b for x in contrasts) / 2,
    )


def summary():
    p = 21 / 408
    z = (16 - 5) / 204 / sqrt(2 * p * (1 - p) / 204)
    result = dict(
        lottery=lottery(5, 16),
        individual_Pearson_p=erfc(z / sqrt(2)),
        confirmed=an(24, 8),
        enrolled=an(92, 31),
    )
    for year, rows in REVIEWS.items():
        estimate, weight, interval = pool(year, rows)
        omit, _, omit_interval = pool(year, rows[:-1])
        result[year] = dict(
            totals=list(map(sum, zip(*rows))),
            estimate=estimate,
            zhao_weight=weight,
            interval=interval,
            omit=omit,
            omit_interval=omit_interval,
        )
    return result


if __name__ == "__main__":
    print(json.dumps(summary(), indent=2))

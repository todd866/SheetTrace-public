"""ST-028. Figure 10 in 10.1186/s12871-026-03963-0, in plotted order."""

from math import exp, log, sqrt
import json
from itertools import product

if __package__:
    from .inspiration import pool
else:
    from inspiration import pool

FIGURE = {
    "Fralick": (6, 126, 5, 122),
    "Gad": (3, 15, 3, 15),
    "Gopalakrishnan": (26, 257, 25, 245),
    "Harris": (2, 31, 2, 30),
    "Ismail": (27, 192, 56, 81),
    "Kaur": (34, 92, 14, 33),
    "Rampon": (2, 159, 4, 134),
}


def fixed(rows):
    """Mantel–Haenszel OR with Robins–Breslow–Greenland log variance."""
    R = S = PR = PS_QR = QS = 0
    weights = {}
    for label, (a, n, c, m) in rows.items():
        b, d = n - a, m - c
        if min(a, b, c, d) <= 0:
            raise ValueError("this check requires positive cells")
        total = n + m
        r, s = a * d / total, b * c / total
        p, q = (a + d) / total, (b + c) / total
        R += r
        S += s
        PR += p * r
        PS_QR += p * s + q * r
        QS += q * s
        weights[label] = s
    se = sqrt((PR / R**2 + PS_QR / (R * S) + QS / S**2) / 2)
    half = 1.959963984540054 * se
    return dict(
        OR=R / S,
        lower=exp(log(R / S) - half),
        upper=exp(log(R / S) + half),
        weights={k: 100 * w / S for k, w in weights.items()},
        totals=list(map(sum, zip(*rows.values()))),
    )


def compatible(n, p):
    """Integer percentages rounded to nearest with half up."""
    return [a for a in range(n + 1) if (2 * p - 1) * n <= 200 * a < (2 * p + 1) * n]


def scenarios():
    yield "published", FIGURE
    for omit in [("Ismail",), ("Kaur",), ("Ismail", "Kaur")]:
        yield (
            "omit " + " and ".join(omit),
            {k: v for k, v in FIGURE.items() if k not in omit},
        )
    for n in [192, 81]:
        for a, c in product(compatible(n, 27), compatible(81, 56)):
            yield f"hypothetical {a}/{n} vs {c}/81", dict(FIGURE, Ismail=(a, n, c, 81))


if __name__ == "__main__":
    print(
        json.dumps(
            {
                key: dict(fixed=fixed(rows), random=pool(rows))
                for key, rows in scenarios()
            },
            indent=2,
        )
    )

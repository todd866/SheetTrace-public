"""ST-036. Figure 2c aggregate transcription. Row indices below start at one."""

from itertools import combinations_with_replacement
from math import log, sqrt, exp, erfc
from statistics import NormalDist
import json

# deaths, total in each arm
ROWS = {
    1: (26, 523, 5, 40),  # Qin
    2: (19, 80, 15, 40),  # Wang Yuan
    3: (11, 51, 16, 52),  # Yang
    4: (15, 156, 56, 156),  # Chen
    5: (15, 33, 68, 85),  # Feng
    6: (26, 523, 5, 40),  # Huang
    7: (0, 16, 2, 15),  # He arm A
    8: (0, 16, 2, 15),  # He arm B
    9: (2, 43, 9, 43),  # Wang Yuanyuan
    10: (22, 57, 41, 54),  # Zhou
}
Z = NormalDist().inv_cdf(0.975)
FULL = tuple(ROWS)
RCS = (1, 3, 4, 5, 6, 7, 8, 9)


def mh(rows, cc=0.5):
    x = y = v = 0.0
    weights = []
    for a, n, b, m in rows:
        if min(a, b, n - a, m - b) == 0:
            a, n, b, m = a + cc, n + 2 * cc, b + cc, m + 2 * cc
        x += a * m / (n + m)
        y += b * n / (n + m)
        weights.append(b * n / (n + m))
        v += ((a + b) * n * m - a * b * (n + m)) / (n + m) ** 2
    return log(x / y), v / (x * y), [100 * w / y for w in weights]


def iv(rows):
    values = []
    for a, n, b, m in rows:
        if min(a, b, n - a, m - b) == 0:
            a, n, b, m = a + 0.5, n + 1, b + 0.5, m + 1
        values.append((log(a * m / (b * n)), 1 / (1 / a + 1 / b - 1 / n - 1 / m)))
    w = sum(v for _, v in values)
    return sum(x * v for x, v in values) / w, 1 / w, []


def interval(fit, z=Z):
    x, v, _ = fit
    return [exp(x + k * z * sqrt(v)) for k in [0, -1, 1]]


def fit(ids, model=mh):
    return model([ROWS[i] for i in ids])


def matches(size, target, model=mh, z=Z):
    return [
        ids
        for ids in combinations_with_replacement(FULL, size)
        if all(
            abs(val - printed) <= 0.005
            for val, printed in zip(interval(fit(ids, model), z), target, strict=True)
        )
    ]


def subgroup(ids, hidden=None):
    return mh([hidden if i == 11 and hidden is not None else ROWS[i] for i in ids])


def between(groups, hidden=None):
    stats = [subgroup(ids, hidden) for ids in groups]
    mean = sum(x / v for x, v, _ in stats) / sum(1 / v for _, v, _ in stats)
    return sum((x - mean) ** 2 / v for x, v, _ in stats)


def scenarios(extra):
    return {
        "design": [(2, 10) + extra, RCS],
        "formulation": [(1,), (2,), (3, 4, 6, 7, 8), (5, 9, 10) + extra],
        "male_share_candidate": [(1, 4, 9), (2, 3, 5, 6, 7, 8, 10) + extra],
    }


# Synthetic witness, found by varying the four cells near the Zhou row.
# It is deliberately fitted to rounded summaries, not a proposed study.
WITNESS = (21, 54, 42, 55)


def partitions(extra, hidden=None):
    return {
        k: dict(
            q=between(groups, hidden),
            subgroups=[interval(subgroup(ids, hidden)) for ids in groups],
        )
        for k, groups in scenarios(extra).items()
    }


def report():
    merged = [ROWS[i] for i in FULL if i not in (7, 8)] + [(0, 32, 2, 15)]
    return dict(
        published=interval(fit(FULL)),
        weights=fit(FULL)[2],
        combine_he=interval(mh(merged)),
        combine_he_omit_one_523=interval(mh(merged[1:])),
        single_zhou=interval(fit((2, 10))),
        repeat_zhou=interval(fit((2, 10, 10))),
        searches={
            label: dict(
                rct=matches(3, [0.53, 0.42, 0.67], model, z),
                granule=matches(4, [0.51, 0.41, 0.63], model, z),
            )
            for label, model, z in [
                ("MH", mh, Z),
                ("MH_196", mh, 1.96),
                ("inverse_variance", iv, Z),
            ]
        },
        partitions=dict(
            ten=partitions(()),
            eleven=partitions((10,)),
            synthetic=partitions((11,), WITNESS),
        ),
        p_for_reported_q=erfc(sqrt(7.27 / 2)),
    )


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

"""ST-029. Aggregate transcriptions. No inference about individual identities."""

from math import exp, log, sqrt
import json

if __package__:
    from .prone_units import fixed
    from .inspiration import pool
else:
    from prone_units import fixed
    from inspiration import pool

# Trial, prone events and N, comparison events and N
INTUBATION = {
    "Agarwal": (70, 205, 80, 195),
    "Alhazzani": (70, 205, 79, 195),
    "Ehrmann": (185, 564, 223, 557),
    "Fralick": (6, 126, 5, 122),
    "Gad": (3, 15, 3, 15),
    "Harris": (2, 31, 2, 30),
    "Hashemian": (10, 45, 12, 30),
    "Ibarra": (65, 216, 92, 214),
    "Jayakumar": (4, 30, 4, 30),
    "Johnson": (2, 15, 1, 15),
    "Rampon": (2, 159, 4, 134),
    "Rosen": (12, 36, 13, 39),
    "Taylor": (0, 27, 0, 13),
}
MORTALITY = {
    "Agarwal": (45, 205, 47, 195),
    "Alhazzani": (46, 205, 46, 195),
    "Ehrmann": (117, 564, 132, 557),
    "Fralick": (1, 126, 1, 122),
    "Gad": (3, 15, 3, 15),
    "Harris": (1, 31, 0, 30),
    "Hashemian": (9, 45, 10, 30),
    "Ibarra": (71, 216, 79, 214),
    "Jayakumar": (3, 30, 2, 30),
    "Johnson": (2, 15, 0, 15),
    "Rampon": (2, 159, 2, 134),
    "Rosen": (6, 36, 3, 39),
}


def select(data, names):
    return {k: data[k] for k in names.split()}


def without(data, *names):
    assert set(names) <= data.keys()
    return {k: v for k, v in data.items() if k not in names}


# Preserve even suspect cells as printed to isolate overlap.
COMMON = "Alhazzani Ehrmann Fralick Gad Harris Hashemian Ibarra Johnson"
FIG5 = dict(
    select(INTUBATION, COMMON),
    Gopal=(26, 257, 25, 245),
    Harris25=(55, 224, 67, 221),
    Jayakumar=(0, 30, 1, 30),
    Liu=(35, 205, 56, 204),
    Nasrallah=(4, 45, 11, 45),
    Nay=(19, 135, 17, 132),
    Olmos=(41, 197, 115, 302),
    Qian=(31, 258, 30, 243),
    Rampon=(21, 36, 27, 39),
    Rosen=(0, 27, 0, 13),
    Taylor=(0, 0, 0, 0),
)
FIG3 = dict(
    select(MORTALITY, COMMON + " Jayakumar Rampon Rosen"),
    Gopal=(42, 257, 37, 245),
    Johnson=(2, 15, 1, 15),
    Harris25=(26, 224, 32, 221),
    Ismail=(28, 192, 64, 81),
    Javed=(2, 36, 10, 36),
    Kaur=(24, 92, 15, 33),
    Liu=(38, 205, 55, 204),
    Nasrallah=(3, 45, 10, 45),
    Nay=(0, 135, 4, 132),
    Olmos=(21, 197, 63, 302),
    Qian=(56, 239, 47, 222),
    Taylor=(0, 27, 0, 13),
    Yarahmadi=(3, 41, 8, 41),
)


def random_rr(rows):
    # Both 2022 RCT subgroups have estimated between-study variance zero.
    vals = []
    for a, n, c, m in rows.values():
        vals.append((log(a * m / (n * c)), 1 / (1 / a - 1 / n + 1 / c - 1 / m)))
    den = sum(w for e, w in vals)
    mu = sum(w * e for e, w in vals) / den
    q = sum(w * (e - mu) ** 2 for e, w in vals)
    if q > len(vals) - 1:
        raise ValueError("positive heterogeneity requires a different estimator")
    half = 1.959963984540054 / sqrt(den)
    return dict(
        RR=exp(mu),
        lower=exp(mu - half),
        upper=exp(mu + half),
        weights={k: 100 * w / den for k, (e, w) in zip(rows, vals)},
    )


def analyze(data, model):
    adjusted = {}
    for k, (a, n, c, m) in data.items():
        if a == c == 0:
            continue
        adjusted[k] = (
            (a + 0.5, n + 1, c + 0.5, m + 1)
            if min(a, n - a, c, m - c) == 0
            else (a, n, c, m)
        )
    result = model(adjusted)
    result["totals"] = list(map(sum, zip(*data.values())))
    return result


BASIC = "Taylor Gad Jayakumar Rosen Ibarra Alhazzani Ehrmann"
CAO = "Ehrmann Gad Jayakumar Rosen Alhazzani Fralick Ibarra Rampon"
PLOTS = {
    "2022 Fig 5 RCT": (select(INTUBATION, BASIC), random_rr),
    "2022 Fig 2 RCT": (
        dict(
            select(MORTALITY, BASIC.removeprefix("Taylor ") + " Fralick"),
            Taylor=INTUBATION["Taylor"],
        ),
        random_rr,
    ),
    "Peng Fig 4": (INTUBATION, fixed),
    "Peng Fig 5": (MORTALITY, fixed),
    "Cao Fig 4": (select(INTUBATION, CAO), fixed),
    "Cao Fig 3": (select(MORTALITY, CAO), fixed),
    "2026 Fig 5": (FIG5, pool),
    "2026 Fig 3": (FIG3, pool),
}


def results():
    for title, (data, model) in PLOTS.items():
        omit = ["Ibarra"]
        if "Agarwal" in data:
            omit.append("Agarwal")
        cases = {
            "printed": analyze(data, model),
            "retain parent reports": analyze(without(data, *omit), model),
        }
        if len(omit) > 1:
            cases.update({f"omit {k}": analyze(without(data, k), model) for k in omit})
        yield title, cases


if __name__ == "__main__":
    print(json.dumps(dict(results()), indent=2))

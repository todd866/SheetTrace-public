"""ST-052. Minimum sample size for an ordinary binary logistic Wald interval."""

from decimal import Decimal as D
from statistics import NormalDist
from math import log, ceil

# Geneva Table 2. Bologna Tables 3 and 5 in first- and second-wave order.
GENEVA = {
    "Unmarried": ("1.754", "1.331", "2.312"),
    "Behavioural disorder": ("2.066", "1.477", "2.890"),
    "Separated": ("1.938", "1.357", "2.766"),
    "Suicidal behaviour": ("2.410", "1.731", "3.354"),
}
BOLOGNA = [
    (1, "Male/female", ("1.754", "1.331", "2.312")),
    (1, "Self-harm", ("2.066", "1.477", "2.890")),
    (2, "Male/female", ("1.938", "1.357", "2.766")),
    (2, "Self-harm", ("2.410", "1.731", "3.354")),
]
N = {1: 63 + 68 + 81 + 47, 2: 88 + 85 + 89 + 84}


def minimum(lo, hi):
    # Widen each interval to allow independent rounding to three decimals.
    se = log(float((D(hi) + D(".0005")) / (D(lo) - D(".0005")))) / (
        2 * NormalDist().inv_cdf(0.975)
    )
    return ceil(16 / se**2)


def report():
    return [
        (
            wave,
            label,
            next(k for k, v in GENEVA.items() if v == r),
            N[wave],
            minimum(*r[1:]),
        )
        for wave, label, r in BOLOGNA
    ]


if __name__ == "__main__":
    print(report())

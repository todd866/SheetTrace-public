"""ST-053. Men versus women, in printed order, Tables 5 and 6."""
from decimal import Decimal
from math import ceil, log
from statistics import NormalDist

LIMITS = (
    "1.7-1.9 1.3-1.4 1.6-1.8 1.2-1.3 1.8-1.9 1.7-1.9 2.0-2.3 1.6-1.8 1.5-1.7 1.3-1.5 1.4-1.5 1.2-1.4 1.5-1.7 2.2-2.4 2.1-2.3 2.3-2.5 2.7-2.9",
    "1.5-1.9 1.4-1.7 1.3-1.4 1.1-1.4 1.6-2.0 1.6-1.8 2.0-2.3 1.4-1.7 1.4-1.6 1.2-1.4 1.3-1.7 1.3-1.5 1.4-1.6 2.1-2.4 1.9-2.1 2.2-2.5 2.6-2.8",
)
N = 1964


def minimum(pair):
    lo, hi = map(Decimal, pair.split("-"))
    half = Decimal("0.05")
    width = log(float((hi + half) / (lo - half)))
    return ceil(16 * (2 * NormalDist().inv_cdf(0.975) / width) ** 2)


def report():
    return [[minimum(pair) for pair in row.split()] for row in LIMITS]


if __name__ == "__main__":
    for table, values in enumerate(report(), 5):
        print(table, sum(k > N for k in values), values)

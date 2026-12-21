"""ST-048. Table II of the acute ischaemia study and four Rutherford rows."""

from math import comb, erfc, sqrt
from fractions import Fraction
from decimal import Decimal

# In each half: B, HR, two interval endpoints, p. Leading zeros normalised.
ROWS = {
    "chronic IV": "0.988 0.065 0.330 2.760 .931 0.597 0.065 0.226 10.060 .880",
    "chronic V": "0.988 0.065 0.330 2.760 .931 0.597 0.065 0.226 10.060 .880",
    "acute V": "0.988 0.065 0.330 2.760 0.931 0.597 0.065 0.226 10.060 0.880",
    "acute VI": "0.988 0.065 0.330 2.760 0.931 0.597 0.065 0.226 10.060 0.880",
}


def tests(a=7, n=23, b=8, m=49):
    deaths = a + b
    w = {
        i: comb(n, i) * comb(m, deaths - i)
        for i in range(max(0, deaths - m), min(n, deaths) + 1)
    }
    fisher = Fraction(sum(v for v in w.values() if v <= w[a]), sum(w.values()))

    def pearson(correction):
        delta = max(0, abs(a * m - b * n) - correction)
        q = (n + m) * delta**2 / (n * m * deaths * (n + m - deaths))
        return erfc(sqrt(q / 2))

    return dict(
        pearson=pearson(0),
        yates=pearson((n + m) / 2),
        fisher=float(fisher),
        risks=[a / n, b / m],
        distinct_rows=len({tuple(map(Decimal, row.split())) for row in ROWS.values()}),
    )


if __name__ == "__main__":
    print(tests())

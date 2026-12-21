"""Compare printed decimals with the neighbouring rows of two-group tables."""

from math import erfc, sqrt


def pearson(a, n, b, m):
    if any(type(x) is not int for x in (a, n, b, m)) or not (
        0 <= a <= n and 0 <= b <= m and n * m > 0
    ):
        raise ValueError("Invalid binary counts")
    s = a + b
    if s in (0, n + m):
        return None
    return erfc(sqrt((n + m) * (a * m - b * n) ** 2 / (2 * n * m * s * (n + m - s))))


def completions(a, n, b, m, missing):
    """Enumerate every marginal completion of the second arm."""
    if type(missing) is not int or missing < 0:
        raise ValueError("Invalid missing count")
    return [pearson(a, n, b + i, m + missing) for i in range(missing + 1)]


def shifted(rows, n, m):
    """Runs of >=3 distinct mismatches explained by a one-row shift."""
    expected = [pearson(a, n, b, m) for a, b, _ in rows]
    for offset in (-1, 1):
        run = []
        for i, (_, _, printed) in enumerate(rows + [(0, 0, None)]):
            j = i + offset
            if (
                printed is not None
                and 0 <= j < len(rows)
                and None not in (expected[i], expected[j])
            ):
                digits = len(printed.partition(".")[2])
                if digits >= 3 and round(expected[j], digits) == float(
                    printed
                ) != round(expected[i], digits):
                    run.append(i)
                    continue
            if len({float(rows[k][2]) for k in run}) >= 3:
                yield (offset, tuple(run))
            run = []

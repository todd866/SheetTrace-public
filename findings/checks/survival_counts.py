"""ST-043. Conditional bounds given Table 2 and the Figure 5A rows."""

if __package__:
    from .repeated_followup import fit, MORT
else:
    from repeated_followup import fit, MORT


def denominator(alive, tenths, size):
    # Percentage rounded to one decimal place.
    (n,) = [n for n in range(alive, size + 1) if abs(1000 * alive - tenths * n) * 2 < n]
    return n


def bounds():
    n = denominator(45, 738, 75)
    m = denominator(38, 594, 77)
    a, b = n - 45, m - 38
    base = MORT[7:-3]
    cases = [(x, 75, y, 77) for x in range(a, 76 - 45) for y in range(b, 78 - 38)]
    rd = [x / i - y / j for x, i, y, j in cases]
    ratios = [fit(base + [row])["estimate"] for row in cases]
    return dict(
        observed=(a, n, b, m),
        missing=(75 - n, 77 - m),
        available=fit(base + [(a, n, b, m)])["estimate"],
        completions=len(rd),
        difference=(min(rd), max(rd)),
        range_rr=[(min(s), max(s)) for s in zip(*ratios)],
        below_one=sum(hi < 1 for _, _, hi in ratios),
    )


if __name__ == "__main__":
    print(bounds())

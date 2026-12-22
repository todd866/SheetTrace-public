"""The main numbers on the pages, recalculated from cells the papers print. No network.

python findings/checks/main_numbers.py            every finding here
python findings/checks/main_numbers.py ST-042     one finding

Each line gives what was calculated, our result and the words on the page. tests/test_main_numbers.py fails if they differ,
or if the page no longer says so. Findings that are not here have a script of their own that gives their main numbers.
"""

import sys
from math import comb, erf, erfc, exp, log, pi, sqrt  # noqa: F401
from statistics import NormalDist

Z = NormalDist().inv_cdf(0.975)


def cells(a, n, c, m):
    """Events and totals of two groups to a 2x2 table, with half added everywhere if a cell is empty."""
    t = [a, n - a, c, m - c]
    return [x + 0.5 for x in t] if min(t) == 0 else t


def effect(a, n, c, m, odds=False):
    """Log ratio of the first group to the second, and its variance."""
    a, b, c, d = cells(a, n, c, m)
    if odds:
        return log(a * d / (b * c)), 1 / a + 1 / b + 1 / c + 1 / d
    return log(a * (c + d) / (c * (a + b))), 1 / a - 1 / (a + b) + 1 / c - 1 / (c + d)


def ratio(a, n, c, m, odds=False):
    """Risk ratio or odds ratio of one study with its 95% interval."""
    e, v = effect(a, n, c, m, odds)
    return [exp(e + k * Z * sqrt(v)) for k in (0, -1, 1)]


def pool(rows, odds=False, fixed=False, mh=False):
    """Pooled ratio with its 95% interval: random effects (DerSimonian-Laird) unless fixed. mh centres Q, and a fixed result, on Mantel-Haenszel."""
    stats = [effect(*r, odds) for r in rows]
    w = [1 / v for _, v in stats]
    centre = sum(x * e for x, (e, _) in zip(w, stats)) / sum(w)
    se = 1 / sqrt(sum(w))
    if mh:
        t = [cells(*r) for r in rows]
        if odds:
            r = [a * d / (a + b + c + d) for a, b, c, d in t]
            s = [b * c / (a + b + c + d) for a, b, c, d in t]
            p = [(a + d) / (a + b + c + d) for a, b, c, d in t]
            se = sqrt(
                sum(x * y for x, y in zip(p, r)) / (2 * sum(r) ** 2)
                + sum(x * z + (1 - x) * y for x, y, z in zip(p, r, s)) / (2 * sum(r) * sum(s))
                + sum((1 - x) * z for x, z in zip(p, s)) / (2 * sum(s) ** 2)
            )
        else:
            r = [a * (c + d) / (a + b + c + d) for a, b, c, d in t]
            s = [c * (a + b) / (a + b + c + d) for a, b, c, d in t]
            se = sqrt(
                sum(((a + b) * (c + d) * (a + c) - a * c * (a + b + c + d)) / (a + b + c + d) ** 2 for a, b, c, d in t) / (sum(r) * sum(s))
            )
        centre = log(sum(r) / sum(s))
    if not fixed:
        q = sum(x * (e - centre) ** 2 for x, (e, _) in zip(w, stats))
        tau2 = max(0, (q - len(rows) + 1) / (sum(w) - sum(x * x for x in w) / sum(w)))
        w = [1 / (v + tau2) for _, v in stats]
        centre, se = sum(x * e for x, (e, _) in zip(w, stats)) / sum(w), 1 / sqrt(sum(w))
    return [exp(centre + k * Z * se) for k in (0, -1, 1)]


def says(result, digits=2):
    """Written as on the pages: 0.61 (0.34 to 1.10)."""
    x, low, high = (f"{v:.{digits}f}" for v in result)
    return f"{x} ({low} to {high})"


def fisher(a, n, c, m):
    """Two-sided P of Fisher's exact test."""
    total, weight = a + c, lambda i: comb(n, i) * comb(m, a + c - i)
    span = range(max(0, total - m), min(total, n) + 1)
    return sum(w for w in map(weight, span) if w <= weight(a)) / comb(n + m, total)


def chi2(a, n, c, m, yates=False):
    """P of the chi-square test on a 2x2 table."""
    b, d, total = n - a, m - c, n + m
    x = total * max(0, abs(a * d - b * c) - (total / 2 if yates else 0)) ** 2 / (n * m * (a + c) * (b + d))
    return erfc(sqrt(x / 2))


def st003():
    """Two Shanghai trials with 368 controls each: their control columns, first one paper, then the other. Then a meta-analysis that uses the first."""
    # Table 1: men, symptoms, 13 symptoms, other illness, high blood pressure, diabetes, heart disease, chronic lung disease, interval in days
    start = "180 311 35 217 69 54 84 75 116 28 27 9 5 7 18 26 14 9 4 0 2.83±1.65", "180 311 35 217 69 54 84 75 116 28 27 9 5 7 18 26 14 9 4 0 2.83±1.65"
    negative = "34 61 133 223 257 304", "34 61 133 223 257 304"  # PCR negative by days 2 to 7
    gone = "33 154 59 52 79 71 105 26 26 9 5 7 15", "33 154 59 52 79 71 105 26 26 9 5 7 15"  # symptoms gone

    def same(columns):
        return sum(x == y for x, y in zip(*(c.split() for c in columns)))

    yield "Table 1, same number in both papers", f"{same(start)} baseline entries out of {len(start[0].split())}", "21 baseline entries out of 21"
    yield "PCR negative by days 2 to 7", f"All {'none one two three four five six'.split()[same(negative)]} daily counts", "All six daily counts"
    yield "symptoms gone, for each symptom", f"all {same(gone)} symptom results", "all 13 symptom results"

    def reml(rows):  # random effects, with the spread between studies estimated by restricted maximum likelihood
        s, t = [effect(*r) for r in rows], 0
        for _ in range(200):
            w = [1 / (v + t) for _, v in s]
            m = sum(x * e for x, (e, _) in zip(w, s)) / sum(w)
            t = max(0, sum(x * x * ((e - m) ** 2 - v) for x, (e, v) in zip(w, s)) / sum(x * x for x in w) + 1 / sum(w))
        return [exp(m + k * Z / sqrt(sum(w))) for k in (0, -1, 1)]

    trial = [(68, 490, 34, 368), (158, 490, 61, 368), (252, 490, 133, 368), (322, 490, 223, 368), (381, 490, 257, 368), (427, 490, 304, 368)]
    others = [(28, 30, 17, 23), (30, 31, 17, 23), (27, 30, 17, 23), (71, 105, 73, 103), (85, 104, 73, 103), (93, 105, 95, 103), (93, 104, 95, 103)]
    others += [(109, 142, 101, 142), (452, 1393, 258, 1407), (910, 1393, 776, 1407), (70, 214, 46, 217), (161, 214, 132, 217)]
    others += [(57, 150, 64, 150), (44, 91, 28, 90)]
    yield "meta-analysis, Figure 6A, all 20 rows", says(reml(others + trial)), "1.21 (1.10 to 1.32)"
    yield "without the six rows of this trial", says(reml(others)), "1.18 (1.06 to 1.31)"


def st006():
    """Famotidine trial, Table 3, day 14: people with the symptom and group size, without the drug, then with it."""
    fatigue, nose, joints = (15, 136, 19, 134), (7, 136, 7, 134), (0, 136, 3, 134)
    a, n, c, m = fatigue
    yield "fatigue, without against with", f"{a} ({100 * a / n:.1f}%) against {c} ({100 * c / m:.1f}%)", "15 (11.0%) against 19 (14.2%)"
    p = [chi2(*row) for row in (fatigue, nose, joints)]
    yield "fatigue, nasal symptoms, painful joints or muscles", "p {:.2f}, {:.2f} and {:.2f}".format(*p), "p 0.44, 0.98 and 0.08"
    yield "Table 1, autoimmune disease", f"4 + 6 = {4 + 6}, or {100 * (4 + 6) / 275:.1f}% of 275", "4 + 6 = 10, or 3.6% of 275"
    yield "Table 1, high blood pressure", f"32 + 29 does make {32 + 29}", "32 + 29 does make 61"


def st008():
    """Amniotic fluid trial, Table 1: people discharged on days 2 to 6. 22 treated people and 24 on placebo."""
    treated, printed = (3, 1, 4, 1, 13), (1, 1, 3, 2, 12)
    yield "placebo column as printed", f"{sum(printed)} of 24", "19 of 24"
    (day3,) = {7 - 1, 24 - (1 + 3 + 2 + 12)}  # the row (7 in all, 1 treated) and the column (24 less the other days) give one number
    yield "placebo, day 3", f"{day3} ({100 * day3 / 24:.1f}%)", "6 (25.0%)"

    def spread(counts):  # mean day of discharge and its variance
        n = sum(counts)
        mean = sum(day * k for day, k in enumerate(counts, 2)) / n
        return mean, sum(k * (day - mean) ** 2 for day, k in enumerate(counts, 2)) / (n - 1)

    def difference(placebo):
        (m, v), (k, w) = spread(placebo), spread(treated)
        return (m - k) / sqrt((v + w) / 2)

    text = f"{difference((1, day3, 3, 2, 12)):.2f} with {day3} on day 3 and {difference(printed):+.2f} with the printed 1"
    yield "standardised difference in day of discharge (printed: -0.11)", text, "-0.11 with 6 on day 3 and +0.22 with the printed 1"
    yield "serious events, 7 of 23 against 1 of 24", f"Fisher p {fisher(7, 23, 1, 24):.2f}", "Fisher p 0.02"
    yield "5 of 23 against 2 of 24", f"With 5 and 2 it is {fisher(5, 23, 2, 24):.2f}", "With 5 and 2 it is 0.24"


def st009():
    """Resistant infections after colonisation, Table 1: 183 patients colonised only, then 381 with infection."""
    fits = [n for n in range(60, 382) if f"{100 * n / 381:.1f}" == "56.2" and f"{ratio(n, 381, 60, 183, odds=True)[0]:.2f}" == "2.63"]
    yield "deaths that fit both 56.2% and the odds ratio 2.63", f"{fits[0]} of 381 ({100 * fits[0] / 381:.1f}%)", "214 of 381 (56.2%)"
    yield "their odds ratio", says(ratio(214, 381, 60, 183, odds=True)), "2.63 (1.82 to 3.80)"
    yield "the odds ratio with the printed 274", f"{ratio(274, 381, 60, 183, odds=True)[0]:.2f}", "5.25"
    yield "odds ratio for male sex", says(ratio(290, 381, 116, 183, odds=True)), "1.84 (1.26 to 2.70)"
    for day, alone, infected, page in (7, 23, 46, "0.867 for 7 day"), (14, 31, 86, "0.122 for 14 day"), (28, 44, 139, "0.003 for 28 day"):
        yield f"deaths by day {day}, chi-square P", f"{chi2(alone, 183, infected, 381):.3f} for {day} day", page
    yield "colonised within 12 days, chi-square P", f"{chi2(97, 183, 254, 381):.3f}", "0.002"


def st010():
    """Remdesivir plus antibodies (Viruses paper), Figure 5: no therapy, monotherapy, combination. Then ranges that do not fit their estimates."""
    nothing, single = 63, 42
    both = 114 - nothing - single  # the figure prints 11, Table 4 has 114 patients in all
    yield "patients on combination in this group", f"{nothing} + {single} + {both} = 114", "63 + 42 + 9 = 114"
    a, b, c = round(0.59 * nothing), round(0.38 * single), round(0.11 * both)
    yield "got worse (59%, 38% and 11%)", f"{a} of {nothing}, {b} of {single} and {c} of {both}", "37 of 63, 16 of 42 and 1 of 9"
    p = chi2(b, single, c, both), chi2(a, nothing, c, both), chi2(a, nothing, b, single)  # the first is monotherapy against combination
    yield "chi-square tests, one pair each", "same p-values ({:.3f}, {:.3f} and {:.3f})".format(*p), "same p-values (0.119, 0.007 and 0.038)"
    half = Z * log(0.06) / NormalDist().inv_cdf(0.002 / 2)  # half the width of the range on the log scale
    yield "Table 4, range that fits 0.06 with p 0.002", f"{0.06 / exp(half):.2f} to {0.06 * exp(half):.2f}", "0.01 to 0.36"
    yield "middle of the range printed there", f"0.02–0.77 is {sqrt(0.02 * 0.77):.2f}", "0.02–0.77 is 0.12"
    low = 0.13**2 / 1.02
    yield "Table 4, lower limit that fits 0.13 and 1.02", f"{low:.2f} ({low:.3f})", "0.02 (0.017)"
    x, low, high = ratio(3, 18, 13, 37, odds=True)
    yield "Journal of Fungi paper, 3 of 18 against 13 of 37", f"{x:.3f} ({low:.2f} to {high:.2f})", "0.369 (0.09 to 1.51)"
    yield "Annals ATS paper, upper limit that fits 2.31 and 1.91", f"near {2.31**2 / 1.91:.2f}", "near 2.79"
    yield "Hepatology International paper, middle of 0.99 and 1.07", f"near {sqrt(0.99 * 1.07):.2f}", "near 1.03"


def st012():
    """Two Dubai intensive care papers: ferritin, D-dimer and LDH in those who died and in survivors, then how well each of them predicts death."""
    levels_2024 = """2087.79 4130.03 1288.00 18.00 43678.00 1280.76 2286.46 954.85 20.80 21890.00 0.001 7838.26 19518.34 2626.50 72.00 151800.00
        2095.68 2466.11 1681.50 94.00 21890.00 <0.001 5.02 6.30 1.98 0.40 20.00 3.37 5.05 1.50 0.20 20.00 0.031 11.87 7.11 12.53 0.68 20.00 8.59 7.18 4.95
        0.98 20.00 <0.001 511.25 225.45 490.00 141.00 1572.00 501.59 579.22 406.50 94.00 5732.00 0.013 898.25 1454.87 648.00 141.00 12512.00 691.00 577.72
        632.00 241.00 5732.00 0.165"""
    levels_2025 = """2087.79 4130.03 1288.00 18.00 43678.00 1280.76 2286.46 954.85 20.80 21890.00 0.001 7838.26 19518.34 2626.50 72.00 151800.00
        2095.68 2466.11 1681.50 94.00 21890.00 <0.001 5.02 6.30 1.98 0.40 20.00 3.37 5.05 1.50 0.20 20.00 0.031 11.87 7.11 12.53 0.68 20.00 8.59 7.18 4.95
        0.98 20.00 <0.001 511.25 225.45 490.00 141.00 1572.00 501.59 579.22 406.50 94.00 5732.00 0.013 898.25 1454.87 648.00 141.00 12512.00 691.00 577.72
        632.00 241.00 5732.00 0.165"""
    tests_2024 = """0.624 0.001 0.552 0.695 1297.5 50.7 65.7 68.47 47.89 56.92 0.588 0.018 0.515 0.661 1.61 59.9 57.6 67.16 49.58 58.89 0.592 0.015
        0.518 0.666 456.5 54.9 60.6 66.67 47.69 56.92 0.691 <0.001 0.626 0.757 2598.5 52.1 79 78.00 52.94 62.85 0.635 <0.001 0.564 0.707 7.935 64.8 62 71.32
        54.70 63.64 0.556 0.131 0.483 0.629"""
    tests_2025 = """0.624 0.001 0.552 0.695 1297.5 50.7 65.7 68.47 47.89 56.92 0.588 0.018 0.515 0.661 1.61 59.9 57.6 67.16 49.58 58.89 0.592 0.015
        0.518 0.666 456.5 54.9 60.6 66.67 47.69 56.92 0.691 <0.001 0.626 0.757 2598.5 52.1 79 78.00 52.94 62.85 0.635 <0.001 0.564 0.707 7.935 64.8 62 71.32
        54.70 63.64 0.556 0.131 0.483 0.629"""

    def same(a, b):
        return sum(x == y for x, y in zip(a.split(), b.split()))

    levels, tests = same(levels_2024, levels_2025), same(tests_2024, tests_2025)
    yield "both papers, all lab figures they share", f"{levels + tests} identical", "120 identical"
    yield "2024 Table 5 against 2025 Table 4", f"{levels} numbers are the same", "66 numbers are the same"
    yield "2024 Table 8 against 2025 Table 5", f"{tests} numbers are the same", "54 numbers are the same"

    def shares(percent):
        return [(k, n) for n in range(1, 257) for k in range(n + 1) if abs(100 * k / n - percent) < 0.00501]

    pairs = [(k, m, j, n) for k, m in shares(68.47) for j, n in shares(47.89) if m + n <= 257]  # predictive values, ferritin on admission
    fits = {(k + n - j, m - k + j) for k, m, j, n in pairs if abs(100 * (k + j) / (m + n) - 56.92) < 0.00501}  # and its accuracy
    yield "groups of up to 257 patients that fit them", " or ".join(f"{d} deaths and {s} survivors" for d, s in fits), "150 deaths and 103 survivors"

    # mean of all 253 patients, from the 76 with ketosis and the 177 without in 2024 Table 3: age, stay, glucose on admission, peak glucose
    parts = (52.49, 54.36), (23.26, 25.67), (257.13, 189.79), (385.30, 300.67)
    age, stay, first, peak = [(76 * ketosis + 177 * none) / 253 for ketosis, none in parts]
    yield "all patients of the 2024 paper", f"mean age ({age:.2f}) and mean stay ({stay:.2f} days)", "mean age (53.80) and mean stay (24.95 days)"
    # size of the diabetes group that turns its means in Table 2 into the same whole
    by_age = round(253 * (age - 48.25) / (55.27 - 48.25))
    (by_glucose,) = {round(253 * (first - 176.81) / (231.73 - 176.81)), round(253 * (peak - 270.19) / (362.63 - 270.19))}
    text = f"{by_age} people, while the glucose rows fit only {by_glucose}"
    yield "size of the diabetes group", text, "200 people, while the glucose rows fit only 153"
    text = f"{100 * by_age / 253:.0f}% in its abstract and {100 * by_glucose / 253:.1f}% in Table 1"
    yield "the same as shares of 253", text, "79% in its abstract and 60.5% in Table 1"


def st013():
    """Heparin review: deaths and patients, full dose, then usual dose, in two trials with low and two with high D-dimer. The largest trial joins both."""
    low, high = [(2, 32, 1, 33), (3, 103, 2, 106)], [(4, 228, 18, 237), (25, 129, 31, 124)]
    yield "low D-dimer, largest trial 32 of 570 against 28 of 505", says(pool([(32, 570, 28, 505), *low], fixed=True, mh=True)), "1.08 (0.68 to 1.71)"
    yield "with its whole control arm, 28 of 1,046", says(pool([(32, 570, 28, 1046), *low], fixed=True, mh=True)), "2.05 (1.28 to 3.27)"
    yield "high D-dimer, largest trial 34 of 339 against 31 of 291", says(pool([(34, 339, 31, 291), *high], mh=True)), "0.66 (0.37 to 1.19)"
    yield "Figure 1, full-dose patients in the five rows", f"{1180 + 32 + 103 + 228 + 129:,}, not 1,577", "1,672, not 1,577"
    yield "Figure 1 as printed, 86 of 1,180", says(pool([(86, 1180, 86, 1048), *low, *high], fixed=True, mh=True)), "0.80 (0.63 to 1.01)"
    yield "with 86 of 1,085", says(pool([(86, 1085, 86, 1048), *low, *high], fixed=True, mh=True)), "0.85 (0.67 to 1.07)"
    yield "RAPID, Table 1, the three higher D-dimer bands", f"{61 + 25 + 27} and {55 + 27 + 43}", "113 and 125"
    below, above = ratio(23, 115, 26, 112, odds=True)[0], ratio(14, 113, 26, 125, odds=True)[0]
    yield "RAPID, odds ratios if Table 1 is right", f"{below:.2f} below the cutoff and {above:.2f} above it", "0.83 below the cutoff and 0.54 above it"


def st016():
    """Two reports on COVID-19 markers: the first prints 120 patients, 26 deaths; the second 180 patients in groups of 81, 60 and 39."""
    def exact(x, n):  # exact 95% interval of a percentage, by bisection
        def solve(tail):
            low, high = 0.0, 1.0
            for _ in range(50):
                mid = (low + high) / 2
                low, high = (mid, high) if tail(mid) else (low, mid)
            return 100 * low
        def upto(k, p):
            return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))
        return f"{solve(lambda p: 1 - upto(x - 1, p) < 0.025):.1f} to {solve(lambda p: upto(x, p) > 0.025):.1f}"

    yield "CRP sensitivity, 12 of 13 deaths", f"{1200 / 13:.2f} ({exact(12, 13)})", "92.31 (64.0 to 99.8)"
    yield "CRP specificity, 33 of 47 survivors", f"{3300 / 47:.2f} ({exact(33, 47)})", "70.21 (55.1 to 82.7)"
    yield "the same from 26 deaths and 94 survivors", f"{exact(24, 26)} and {exact(66, 94)}", "74.9 to 99.1 and 59.9 to 79.2"
    def variation(*groups):  # total sum of squares about the common mean, from size, mean and standard error
        mean = sum(n * m for n, m, _ in groups) / sum(n for n, *_ in groups)
        return sum(n * (n - 1) * se**2 + n * (m - mean) ** 2 for n, m, se in groups)

    ct = [[(60, 22.22, 1.113), (60, 22.24, 0.961)], [(94, 24.05, 0.455), (26, 15.64, 2.139)], [(42, 20.54, 1.461), (78, 23.14, 0.776)]]
    ct += [[(64, 19.84, 1.092), (56, 24.96, 0.639)], [(64, 19.80, 1.099), (56, 25.01, 0.606)], [(54, 24.65, 0.6444), (40, 23.25, 0.593), (26, 15.64, 2.139)]]
    for what, size, page in ("printed", 1, "7655, 6224, 7477, 6849, 6812 and 6198"), ("half", 2, "1881, 1882, 1881, 1883, 1881 and 1882"):
        *most, last = [f"{variation(*[(n // size, m, se) for n, m, se in split]):.0f}" for split in ct]
        yield f"variation of the Ct value in six splits of the same patients, {what} sizes", f"{', '.join(most)} and {last}", page
    tripled = [f"{se * sqrt((n - 1) / (3 * n - 1)):.3f}" for n, se in ((27, 2.672), (20, 13.07), (13, 8.615))]
    yield "CRP standard errors of the first report, each value counted three times", ", ".join(tripled), "1.523, 7.417, 4.841"


def st017():
    """Burnout and shift work in at most 180 nurses, Tables 2 to 4, minus signs left out: slopes 0.42 and 0.20, burnout's own correlation 0.445."""
    def explained(a, b, r):  # R2 of a model with two factors: each slope times that factor's own correlation with the score
        return a * r + b * (b + a * (r - a) / b)

    yield "R2 from the printed numbers", f"about {100 * explained(0.42, 0.20, 0.445):.0f}%", "about 24%"
    ends = [explained(a, b, r) for a in (0.415, 0.425) for b in (0.195, 0.205) for r in (0.4445, 0.4455)]
    yield "with every rounding", f"between {min(ends):.3f} and {max(ends):.3f}", "between 0.235 and 0.240"
    between, within = 21 * 159 / 180 * (3.40 - 2.94) ** 2, 20 * 0.89**2 + 158 * 1.23**2  # Table 2: burnout in 21 and 159 nurses by shift
    yield "burnout with shift work, from Table 2", f"correlation of {sqrt(between / (between + within)):.2f}", "correlation of 0.12"
    yield "the same from the slopes and Table 3", f"{(0.445 - 0.42) / 0.20:.3f}", "0.125"

    def needed(r2, a, b):  # correlation between the two factors that R2 requires
        return (r2 - a * a - b * b) / (2 * a * b)

    usual, least = needed(0.332, 0.42, 0.20), needed(0.3315, 0.425, 0.205)
    yield "needed for the printed 0.332", f"about {usual:.2f} (at least {least:.2f} after rounding)", "about 0.69 (at least 0.62 after rounding)"
    yield "largest t for burnout with that R2 and 180 nurses", f"{0.425 * sqrt((1 - least**2) * 177 / (1 - 0.3315)):.1f} in size", "5.4 in size"
    nurses = 3 + 5.88**2 * (1 - explained(0.42, 0.20, 0.445)) / (0.42**2 * (1 - 0.125**2))
    yield "nurses for which t is 5.88 with the lower R2", f"about {nurses:.0f} nurses", "about 155 nurses"
    gap = {k: abs(1 - (1 - 0.332) * 179 / (179 - k) - 0.313) for k in range(1, 9)}
    words = "no one two three four five six seven eight".split()
    yield "size of model that fits R2 0.332 and adjusted R2 0.313", f"{words[min(gap, key=gap.get)]} factors", "five factors"


def st020():
    """CHEST guideline, clots after discharge: extra bleeds (rate x 1.04) over the share of clots prevented (0.39), for different bleeding rates."""
    def threshold(rate):  # reference 52 gives risk ratios of 2.04 for major bleeding and 0.61 for clots
        return 100 * rate * (2.04 - 1) / (1 - 0.61)

    yield "from 12 bleeds in 1,827 and from 0.7%", f"{threshold(12 / 1827):.1f} to {threshold(0.007):.1f}%", "1.8 to 1.9%"
    yield "MARINER, 9 bleeds in 5,980 after discharge", f"{threshold(9 / 5980):.1f}% with the MARINER rate", "0.4% with the MARINER rate"
    yield "reference 52, standard care", f"{threshold(0.003):.1f}% with the 0.3% standard-care rate", "0.8% with the 0.3% standard-care rate"
    n, p = 5980, 9 / 5980
    middle, half = p + Z**2 / (2 * n), Z * sqrt(p * (1 - p) / n + (Z / (2 * n)) ** 2)  # Wilson's 95% interval for a proportion
    low, high = [threshold(x / (1 + Z**2 / n)) for x in (middle - half, middle + half)]
    yield "95% interval of the MARINER figure", f"from {low:.1f} to {high:.1f}%", "from 0.2 to 0.8%"
    late = 15 - 11
    yield "bleeds after day 10, second report", f"{late} of 3,229 ({100 * late / 3229:.2f}%)", "4 of 3,229 (0.12%)"
    most = 12 - (11 - (15 - 12))  # 3 of the 15 bleeds were outside the high-risk group, so at least 8 of the 11 early ones were inside it
    yield "high-risk group, bleeds after day 10", f"at most {most} of the 12 bleeds", "at most 4 of the 12 bleeds"
    yield "of 1,827 patients", f"{100 * most / 1827:.2f}% or less", "0.22% or less"


def st023():
    """Proxalutamide trial NCT04870606, 365 people in each arm, drug, then placebo. 348 and 345 of them were treated for more than seven days."""
    yield "4 and 8 events among all treated", f"one-sided p = {chi2(4, 365, 8, 365) / 2:.2f}", "one-sided p = 0.12"
    people, events = 2 * 365 - 348 - 345, 4 + 8 - (348 - 348) - (345 - 339)  # 348 of 348 and 339 of 345 were free of events
    yield "left out of the 100% figure", f"({people} of 730) had {events} of the 12 events", "(37 of 730) had 6 of the 12 events"
    yield "difference, more than seven days", f"{100 * (348 / 348 - 339 / 345):.1f} percentage points", "1.7 percentage points"
    yield "difference, everyone treated", f"{100 * (8 - 4) / 365:.1f} percentage points", "1.1 percentage points"


def st025():
    """COVID-19 in people aged 60 or over in Bogota, Table 1 of the 2024 paper: 1,563 patients, 811 deaths, 727 ventilated with 543 deaths."""
    yield "deaths among ventilated patients", f"{100 * 543 / 727:.1f}%", "74.7%"
    # The paper cuts its percentages after one decimal: 66.95 is printed as 66.9 and 45.99 as 45.9.
    yield "ventilated patients among the dead, cut after one decimal", f"{1000 * 543 // 811 / 10}%", "66.9%"
    yield "deaths without ventilation", f"{811 - 543} of {1563 - 727} died ({100 * (811 - 543) / (1563 - 727):.1f}%)", "268 of 836 died (32.1%)"
    yield "survivors given steroids", f"{100 * 574 / 752:.1f}%", "76.3%"
    yield "survivors among all patients given steroids, cut the same way", f"{1000 * 574 // 1248 / 10}%", "45.9%"


def st027():
    """Review of blood thinners: Table 4 (clots over 65) and Figure 3C (deaths), intermediate or full dose against standard."""
    gabara, llitjos, hep = (6, 29, 14, 78), (10, 18, 8, 8), (14, 129, 36, 124)
    yield "clots, age 65 or older, as in Table 4", says(pool([gabara, llitjos], odds=True, mh=True)), "0.41 (0.03 to 6.56)"
    yield "with HEP-COVID added", says(pool([gabara, llitjos, hep], odds=True, mh=True)), "0.43 (0.12 to 1.48)"
    others = [(93, 180, 112, 192), (17, 94, 17, 78), (3, 91, 2, 106)]
    day90, day30 = (127, 276, 123, 286), (119, 276, 117, 286)
    myers, perepu = (907, 6754, 968, 8655), (13, 87, 18, 86)
    printed = [*others, day90, day30, (649, 6754, 381, 8655), (13, 87, 2, 86)]
    yield "deaths, Figure 3C as printed", says(pool(printed, odds=True, mh=True)), "1.34 (0.83 to 2.17)"
    yield "two studies corrected, one trial counted once at 30 days", says(pool([*others, day30, myers, perepu], odds=True, mh=True)), "1.02 (0.82 to 1.28)"
    yield "the same at 90 days", says(pool([*others, day90, myers, perepu], odds=True, mh=True)), "1.03 (0.83 to 1.29)"
    ward = (3, 91, 2, 106)
    yield "Table 4, ICU share below 100%, corrected", says(pool([myers, perepu, ward], odds=True, mh=True)), "1.13 (0.81 to 1.59"
    yield "Table 4, not critically ill, corrected", says(pool([perepu, ward], odds=True, mh=True, fixed=True)), "0.78 (0.38 to 1.59"


def st028():
    """Awake proning review, Figures 10 (ventilation), 5 (intubation) and 7 (days in hospital): each study's numbers, prone, then usual care."""
    others = [(6, 126, 5, 122), (3, 15, 3, 15), (26, 257, 25, 245), (2, 31, 2, 30), (34, 92, 14, 33), (2, 159, 4, 134)]
    typed = (27, 192, 56, 81)  # one study, where 27 and 56 are percentages

    def whole(percent, n):
        return " or ".join(str(k) for k in range(n + 1) if round(100 * k / n) == percent)

    text = f"27% of 192 is {whole(27, 192)} patients and 56% of 81 is {whole(56, 81)}"
    yield "ventilated, from the percentages in the source", text, "27% of 192 is 51 or 52 patients and 56% of 81 is 45"
    yield "odds ratio of that study with 52 and 45", f"about {ratio(52, 192, 45, 81, odds=True)[0]:.2f}", "about 0.30"
    yield "Figure 10 as printed, fixed effect", says(pool([*others, typed], odds=True, fixed=True, mh=True)), "0.42 (0.31 to 0.58)"
    yield "random effects", says(pool([*others, typed], odds=True, mh=True)), "0.56 (0.20 to 1.61)"
    real = [*others, (51, 192, 45, 81)]
    yield "percentages converted, random effects", says(pool(real, odds=True, mh=True)), "0.67 (0.39 to 1.15)"
    yield "percentages converted, fixed effect", says(pool(real, odds=True, fixed=True, mh=True)), "0.61 (0.44 to 0.84)"
    yield "without that study", says(pool(others, odds=True, mh=True)), "0.91 (0.61 to 1.36)"

    tubes = [(70, 205, 79, 195), (185, 564, 223, 557), (6, 126, 5, 122), (3, 15, 3, 15), (26, 257, 25, 245), (2, 31, 2, 30), (55, 224, 67, 221)]
    tubes += [(10, 45, 12, 30), (65, 216, 92, 214), (0, 30, 1, 30), (2, 15, 1, 15), (35, 205, 56, 204), (4, 45, 11, 45), (19, 135, 17, 132)]
    tubes += [(41, 197, 115, 302), (31, 258, 30, 243)]
    yield "Figure 5 as printed", says(pool([*tubes, (21, 36, 27, 39)], odds=True, mh=True)), "0.69 (0.60 to 0.79)"
    yield "with its shifted rows put right", f"still {pool([*tubes, (2, 159, 4, 134), (12, 36, 13, 39)], odds=True, mh=True)[0]:.2f}", "still 0.69"

    stay = [(16.4, 10.5, 567, 16.5, 9.7, 557), (5.7, 4.4, 126, 5.054, 3.7, 122), (28, 5, 15, 26, 5, 15), (11, 4.66, 31, 13.06, 5.4, 30)]
    stay += [(11.35, 3.7, 216, 13.35, 5.2, 214), (5.28, 4.4, 15, 4.2, 1.55, 15), (16.29, 11.5, 92, 14.25, 9.2, 33), (7.7, 4.5, 135, 8.4, 3, 132)]
    stay += [(14.053, 8.2, 197, 19.7, 11.2, 302), (8.2, 10.16, 258, 9.18, 13.09, 243), (3.7, 2.99, 159, 3.64, 3.7, 137)]
    stay += [(16.3554, 8.5, 36, 19.775, 14.6, 39), (7.1, 7, 27, 5.3, 5.8, 13)]  # mean, standard deviation and patients
    t = 0
    for model, page in ("fixed effect", "-0.70 days (-1.07 to -0.32)"), ("random effects", "-0.71 days (-1.71 to 0.29)"):
        w = [1 / (b * b / n + d * d / m + t) for _, b, n, _, d, m in stay]
        mean = sum(x * (r[0] - r[3]) for x, r in zip(w, stay)) / sum(w)
        yield f"Figure 7, {model}", "{:.2f} days ({:.2f} to {:.2f})".format(*(mean + k * Z / sqrt(sum(w)) for k in (0, -1, 1))), page
        q = sum(x * (r[0] - r[3] - mean) ** 2 for x, r in zip(w, stay))
        t = (q - len(w) + 1) / (sum(w) - sum(x * x for x in w) / sum(w))  # spread between studies, for the second round


def st029():
    """Four reviews of awake proning: events and patients, prone, then usual care. Row 2 is the Mexican trial, row 1 the six-trial report that contains it."""
    tubes = [(185, 564, 223, 557), (65, 216, 92, 214), (70, 205, 79, 195), (3, 15, 3, 15), (4, 30, 4, 30), (12, 36, 13, 39), (6, 126, 5, 122)]
    tubes += [(2, 159, 4, 134), (2, 31, 2, 30), (10, 45, 12, 30), (2, 15, 1, 15), (70, 205, 80, 195)]  # the last row repeats the trial in row 3
    deaths = [(117, 564, 132, 557), (71, 216, 79, 214), (46, 205, 46, 195), (3, 15, 3, 15), (3, 30, 2, 30), (6, 36, 3, 39), (1, 126, 1, 122)]
    deaths += [(2, 159, 2, 134), (1, 31, 0, 30), (9, 45, 10, 30), (2, 15, 0, 15), (45, 205, 47, 195)]

    def both(plots, once, **model):  # intubation and deaths. A row without events in either group does not count and is left out above
        plots = [[r for i, r in enumerate(p) if not (once and i in (1, 11))] for p in plots]
        return " and ".join(says(pool(p, mh=True, **model)) for p in plots)

    first, second, third, odds = (tubes[:6], deaths[:7]), (tubes, deaths), (tubes[:8], deaths[:8]), {"odds": True, "fixed": True}
    yield "2022 review, risk ratios as printed", both(first, False), "0.81 (0.72 to 0.90) and 0.91 (0.78 to 1.06)"
    yield "each patient once", both(first, True), "0.83 (0.73 to 0.95) and 0.92 (0.77 to 1.10)"
    yield "2023 review in Frontiers in Medicine, odds ratios as printed", both(second, False, **odds), "0.72 (0.61 to 0.84) and 0.88 (0.74 to 1.06)"
    yield "each patient once", both(second, True, **odds), "0.75 (0.62 to 0.91) and 0.90 (0.72 to 1.12)"
    yield "2023 review in BMC Infectious Diseases, each patient once", both(third, True, **odds), "0.76 (0.62 to 0.92) and 0.90 (0.72 to 1.14)"

    stay = [(16.4, 10.5, 567, 16.5, 9.7, 557), (11.35, 3.7, 216, 13.35, 5.2, 214), (5.7, 4.4, 126, 5.054, 3.7, 122), (28, 5, 15, 26, 5, 15)]
    stay += [(11, 4.66, 31, 13.06, 5.4, 30), (5.28, 4.4, 15, 4.2, 1.55, 15), (16.29, 11.5, 92, 14.25, 9.2, 33), (7.7, 4.5, 135, 8.4, 3, 132)]
    stay += [(14.053, 8.2, 197, 19.7, 11.2, 302), (8.2, 10.16, 258, 9.18, 13.09, 243), (3.7, 2.99, 159, 3.64, 3.7, 137)]
    stay += [(16.3554, 8.5, 36, 19.775, 14.6, 39), (7.1, 7, 27, 5.3, 5.8, 13)]  # 2026 review, Figure 7: mean days, standard deviation, patients

    def days(rows):  # fixed effect, like the figure
        w = [1 / (b * b / n + d * d / m) for _, b, n, _, d, m in rows]
        mean = sum(x * (r[0] - r[3]) for x, r in zip(w, rows)) / sum(w)
        return "{:.2f} days ({:.2f} to {:.2f})".format(*(mean + k * Z / sqrt(sum(w)) for k in (0, -1, 1)))

    yield "2026 review, hospital stay as printed", days(stay), "-0.70 days (-1.07 to -0.32)"
    yield "without the second Mexican row", days(stay[:1] + stay[2:]), "-0.39 days (-0.80 to 0.03)"
    yield "skin breakdown, the six-trial report alone", says(ratio(8, 564, 10, 557, odds=True)), "0.79 (0.31 to 2.01)"


def st030():
    """Review of COVID deaths in Africa, plots for diabetes and kidney disease: each study's ratio and its limits. Then three misprinted intervals."""
    diabetes, kidney = [(1.25, 1.03, 1.53), (2.90, 1.00, 8.50), (9.01, 1.73, 47.07)], [(5.58, 1.70, 18.37), (5.33, 1.85, 15.35)]

    def average(rows, scale=float, back=float, random=False):  # each study weighted by the width of its printed interval
        s = [(scale(x), ((scale(high) - scale(low)) / 2 / Z) ** 2) for x, low, high in rows]
        w = [1 / v for _, v in s]
        centre = sum(x * e for x, (e, _) in zip(w, s)) / sum(w)
        if random:
            q = sum(x * (e - centre) ** 2 for x, (e, _) in zip(w, s))
            spread = max(0, (q - len(w) + 1) / (sum(w) - sum(x * x for x in w) / sum(w)))
            w = [1 / (v + spread) for _, v in s]
            centre = sum(x * e for x, (e, _) in zip(w, s)) / sum(w)
        return says([back(centre + k * Z / sqrt(sum(w))) for k in (0, -1, 1)])

    yield "diabetes, averaged without logs", average(diabetes), "1.26 (1.01 to 1.51)"
    yield "kidney disease, averaged without logs", average(kidney), "5.43 (0.18 to 10.67)"
    yield "one diabetes study alone, without logs", average(diabetes[2:]), "9.01 (-13.66 to 31.68)"
    yield "diabetes on the log scale, random effects", average(diabetes, log, exp, random=True), "2.51 (0.88 to 7.17)"
    yield "kidney disease on the log scale, fixed effect", average(kidney, log, exp), "5.44 (2.47 to 11.99)"
    yield "diabetes on the log scale, fixed effect", average(diabetes, log, exp), "1.32 (1.09 to 1.60)"
    yield "Gulu preprint, slope -2.008 with standard error 0.812", f"{exp(-2.008):.3f}, {exp(-2.008 - Z * 0.812):.3f}", "0.134, 0.027"
    yield "US survey", f"The middle of 2.41 and 4.64 is {sqrt(2.41 * 4.64):.2f}", "The middle of 2.41 and 4.64 is 3.34"
    half = Z * log(0.65) / NormalDist().inv_cdf(0.026 / 2)  # half the width of the interval on the log scale
    yield "North India survey, 0.65 with P = 0.026", f"near {0.65 / exp(half):.2f} to {0.65 * exp(half):.2f}", "near 0.44 to 0.95"
    yield "its printed interval, 0.74 to 3.87", f"fits {sqrt(0.74 * 3.87):.2f}", "fits 1.69"


def st033():
    """COVID death model for older adults: the share of deaths in the test set that accuracy, precision and recall imply."""
    def deaths(accuracy, precision, recall):
        return 100 * (1 - accuracy) / (1 - recall + recall * (1 - precision) / precision)

    def span(*rows):
        return f"{min(deaths(*r) for r in rows):.1f}% to {max(deaths(*r) for r in rows):.1f}%"

    main, low, high = deaths(0.918, 0.912, 0.924), deaths(0.9185, 0.9115, 0.9235), deaths(0.9175, 0.9125, 0.9245)
    yield "Table 3, main model", f"{main:.1f}% ({low:.1f} to {high:.1f} after rounding)", "49.6% (49.0 to 50.3 after rounding)"
    others = (0.786, 0.776, 0.805), (0.908, 0.908, 0.909), (0.877, 0.868, 0.889), (0.917, 0.909, 0.928)
    yield "Table 3, the other four models", span(*others), "50.0% to 50.3%"
    ten = (0.900, 0.892, 0.910), (0.772, 0.773, 0.769), (0.889, 0.886, 0.892), (0.806, 0.797, 0.820), (0.901, 0.892, 0.913)
    yield "Table 4, five models with ten features", span(*ten), "49.8% to 50.1%"
    raw = (0.8668, 0.6249, 0.3639), (0.8678, 0.6422, 0.3542), (0.8676, 0.6843, 0.2827), (0.8608, 0.7068, 0.1849), (0.8676, 0.6340, 0.3620)
    yield "Table 2, data left as they were", span(*raw), "15.6% to 15.7%"
    over, under = deaths(0.9241, 0.9112, 0.9397), deaths(0.9265, 0.9113, 0.9448)
    yield "Table 2, the two random sampling rows", f"{over:.1f}% and {under:.1f}%", "50.0% and 49.9%"
    died, lived = 252 + 120, 1145 + 876  # men and women in Supplementary Table 1
    yield "the whole cohort", f"{died} deaths in {died + lived:,} patients ({100 * died / (died + lived):.1f}%)", "372 deaths in 2,393 patients (15.5%"
    odds = 0.912 / 0.088 * (100 - main) / main * died / lived
    right = odds / (1 + odds)
    yield "main model's precision with that share of deaths", f"{('none', 'one third', 'two thirds', 'all')[round(3 * right)]} ({right:.2f})", "two thirds"


def st034():
    """Herbal medicine Huashibaidu: severe COVID-19 in its two trials, drug then control. In the first, one lottery placed two whole cabins."""
    cabins, second = (5, 204, 16, 204), (0, 99, 0, 96)
    yield "both trials, each patient counted as randomised separately", says(pool([cabins, second], odds=True, fixed=True)), "0.32 (0.12 to 0.86)"
    for correlation, page in (0.002, "0.10 to 1.04"), (0.01, "0.07 to 1.83"):
        design = 1 + 203 * correlation  # each cabin of 204 counts as 204 / design independent patients
        _, low, high = pool([[x / design for x in cabins], second], odds=True, fixed=True)
        yield f"the same if patients in a cabin are alike (correlation {correlation})", f"{low:.2f} to {high:.2f}", page
    yield "cabin trial, chi-square test that leaves out the cabins", f"P = {chi2(*cabins):.4f}", "P = 0.0137"


def st042():
    """Vitamin D review, Figure 5B: COVID deaths and patients, vitamin D then control. One trial fills rows 2 (day 14) and 3 (day 28)."""
    first, day14, day28, last = (1, 20, 4, 25), (6, 121, 14, 122), (14, 118, 21, 121), (1, 21, 3, 22)
    yield "as printed", says(pool([first, day14, day28, last])), "0.56 (0.34 to 0.91)"
    yield "that trial once, at day 28", says(pool([first, day28, last])), "0.61 (0.34 to 1.10)"
    yield "that trial once, at day 14", says(pool([first, day14, last])), "0.40 (0.18 to 0.88)"


def st043():
    """Vitamin D reviews: one trial's deaths, from its survivors and percentages in Table 2, against the numbers the reviews use."""
    def known(alive, percent, size):  # the only group size that gives the printed percentage
        (n,) = [n for n in range(alive, size + 1) if f"{100 * alive / n:.1f}" == percent]
        return n - alive, n

    day60, day28 = known(45, "73.8", 75) + known(38, "59.4", 77), known(52, "75.4", 75) + known(50, "71.4", 77)
    yield "deaths by day 60", "{}/{} v {}/{}".format(*day60), "16/61 v 26/64"
    yield "deaths by day 28", "{}/{} v {}/{}".format(*day28), "17/69 v 20/70"
    yield "both groups", f"{day60[0] + day60[2]} among {day60[1] + day60[3]} patients", "42 among 125 patients"
    yield "both groups, day 28", f"{day28[0] + day28[2]} among {day28[1] + day28[3]}", "37 among 139"
    yield "risk ratio of the trial, day 60, as the reviews count", says(ratio(30, 75, 39, 77)), "0.79 (0.55 to 1.13)"
    yield "with known outcomes", says(ratio(*day60)), "0.65 (0.39 to 1.08)"
    panel = [(4, 57, 1, 58), (1, 39, 2, 39), (19, 52, 27, 54), (1, 20, 6, 25), (4, 21, 3, 22), (3, 53, 5, 53)]
    yield "first review, deficiency panel, trial once at day 60", says(pool([*panel, (30, 75, 39, 77)])), "0.77 (0.60 to 1.01)"
    yield "with known outcomes", says(pool([*panel, day60])), "0.71 (0.52 to 0.97)"
    second = [(19, 52, 27, 54), (1, 41, 1, 44), (3, 53, 5, 53), (4, 57, 1, 58), (4, 21, 3, 22), (0, 16, 0, 24), (11, 45, 20, 45), (7, 40, 3, 16)]
    yield "second review, main mortality result (it prints 0.97 as the upper limit)", says(pool([*second, (30, 75, 39, 77)], fixed=True)), "0.76"
    yield "with known outcomes", says(pool([*second, day60], fixed=True)), "0.71 (0.54 to 0.93)"
    third = [(11, 45, 20, 45), (17, 122, 21, 122), (9, 119, 6, 118), (5, 115, 2, 103), (22, 274, 15, 269), (4, 79, 90, 458), (0, 50, 2, 26)]
    third += [(43, 113, 30, 62), (1, 41, 1, 44), (19, 52, 27, 54), (9, 163, 4, 151), (26, 58, 30, 58), (1, 36, 0, 33), (1, 21, 3, 22)]
    third += [(3, 58, 11, 58), (21, 447, 62, 391), (0, 25, 3, 25), (3, 53, 5, 53)]
    yield "third review, as printed", f"{pool([*third, (23, 75, 27, 77)], mh=True)[0]:.2f}", "0.72"
    yield "with known outcomes", says(pool([*third, day28], mh=True)), "0.71 (0.54 to 0.94)"


def st047():
    """Survival tables of two hospital studies: hazard ratio, lower and upper limit for each predictor, unadjusted, then adjusted."""
    def read(table):
        rows = (row.split(":") for row in table.split(";"))
        return {name.strip(): [tuple(map(float, x.split())) for x in cells.split(",")] for name, cells in rows}

    later = read("""age: 1.2 0.42 6.66; comorbidity: 1.62 0.56 13.2, 1.2 0.55 5.37; time: 1.4 0.86 9.43; lymphocytes: 1.9 1.02 9.86, 1.1 0.67 1.96;
        CD4: 2.3 1.23 18.32; CD8: 3.5 1.1 36.5, 2.2 1.03 5.68; CD4/CD8: 2.1 1.02 19.34, 1.8 1.16 10.35; activated CD8: 3.9 2.78 16.8, 2.1 2.45 21.3;
        ferritin: 1.3 0.25 23.2; D-dimer: 1.23 0.62 8.96; CRP: 1.32 0.89 11.2; ICU stay: 1.23 0.23 3.46; ventilation: 5.2 3.45 26.76, 2.3 1.8 18.43""")
    earlier = read("""age: 1.8 0.42 6.66; comorbidity: 2.2 1.1 24.8, 1.2 0.55 5.37; time: 1.9 1.24 8.43, 1.1 0.67 1.96; chemotherapy: 1.16 0.45 4.86;
        lymphocytes: 0.46 0.17 0.96, 0.92 0.24 4.5; remission: 2.1 1.1 5.8, 1.15 0.23 5.68; drug type: 1.1 0.19 2.28; infection: 3.9 2.78 16.8, 2.1 2.45 21.3;
        severity: 2.8 3.5 12.6, 1.8 1.16 10.35; cancer type: 1.13 0.62 4.23; ICU stay: 1.23 0.23 3.46; ventilation: 5.2 3.45 26.76, 2.3 1.8 18.43;
        blood group: 1.12 0.65 12.3""")
    same = [(p, q) for p, x in later.items() for q, y in earlier.items() for a, b in zip(x, y) if a == b]
    other = [f"{p} = {q}" for p, q in same if p != q]
    words = "no one two three four five six seven eight nine ten".split()
    yield "same three numbers in the same column", f"{words[len(same)]} hazard ratios identical", "eight hazard ratios identical"
    yield "of these, under another name", f"{words[len(other)]} of them for different predictors: {', '.join(other)}", "four of them for different predictors"
    spread = [x[1][2] / x[1][1] for x in later.values() if len(x) == 2]
    yield "upper limit divided by lower limit, later study, adjusted", f"{min(spread):.1f} to {max(spread):.1f}", "2.9 to 10.2"
    yield "smallest standard error with seven deaths", f"{2 / sqrt(7):.2f}", "0.76"
    yield "so the upper limit is at least", f"{int(exp(4 * Z / sqrt(7)))} times the lower limit", "19 times the lower limit"
    yield "needed for the lymphocyte row, rounding allowed", f"at least {int((4 * Z / log(1.965 / 0.665)) ** 2) + 1} deaths", "at least 53 deaths"


def st049():
    """Two long COVID papers print the same Table 5. Its 95% intervals against those in an earlier survey, then what its counts allow."""
    table5 = """0.34-074 0.62-0.88 1.71-4.20 1.64-4.23 0.48-0.61 0.62-0.82 3.72-6.97 1.78-5.10 1.00-1.49 1.05-1.45 0.60-1.69
        1.34-6.74 1.48-2.16 0.77-0.91 0.46-0.77 0.08-0.94 0.12-1.81 0.99-3.11 1.00-2.2 1.9-11.7 1.0-3.6"""
    survey_table4 = """1.07-2.62 1.18-2.72 1.43-3.38 1.71-4.20 1.06-2.82 1.13-2.80 1.36-3.45 1.59-4.25 0.48-0.61 0.63-0.82 0.72-0.97 0.79-1.10
        1.00-1.49 1.05-1.45 0.60-1.69 0.34-074 0.36-0.56 0.08-0.94 0.50-0.69 0.44-0.74 0.38-0.67 0.47-1.19 0.47-0.77 0.15-1.50 0.63-0.89
        0.61-1.09 0.49-0.91 0.88-0.91 0.90-0.92 0.42-0.62 0.41-0.76 0.22-0.61 0.19-1.09 1.00-1.08 0.98-1.11 0.37-0.89 0.37-1.68 0.12-0.50
        0.41-1.26 0.23-0.66"""
    survey_text = "1.59-4.25 0.63-0.82 0.21-0.59 0.89-0.92 0.46-0.77 0.62-0.88 0.49-0.90"
    same = set(table5.split()) & set(survey_table4.split() + survey_text.split())
    words = "no one two three four five six seven eight nine ten eleven twelve".split()
    yield "intervals found in both", f"{words[len(same)]} results from an earlier survey", "nine results from an earlier survey"
    yield "middle of the interval printed with 12.68", f"{sqrt(1.71 * 4.20):.2f}", "2.68"
    yield "65 or older against adults, from the counts not recovered", says(ratio(38, 265, 500, 4399, odds=True)), "1.31 (0.91 to 1.86)"
    yield "upper limit divided by lower limit at most", f"{0.915 / 0.765:.2f} and {0.615 / 0.475:.2f}", "1.20 and 1.29"
    people, ill = 1245 + 4399 + 265, 70 + 500 + 38
    smallest = exp(2 * Z * sqrt(16 / people))  # two groups of equal size, half of each not recovered
    yield f"smallest possible with {people:,} people", f"{int(100 * smallest) / 100} times the lower one", "1.22 times the lower one"
    yield f"smallest possible with {ill} not recovered", f"about {exp(2 * Z * sqrt(4 / ill + 4 / (people - ill))):.1f}", "about 1.4"


def st052():
    """Bologna psychiatric ward, Tables 2 and 4: total admissions and six percentages, for three earlier years and then the pandemic."""
    wave1 = [(63, 85.7, 14.3, 7.2, 25.1, 28.2, 5.8), (68, 75.0, 25, 13.3, 31.5, 28.0, 5.9)]
    wave1 += [(81, 86.4, 13.6, 10.1, 32.1, 27.9, 5.2), (47, 71.8, 28.2, 19.7, 39.5, 28.6, 8.0)]
    wave2 = [(88, 80.7, 19.3, 9.1, 35.9, 30.1, 4.1), (85, 81.2, 18.8, 10.7, 35.6, 29.4, 3.7)]
    wave2 += [(89, 81.5, 18.5, 9.9, 33.7, 28.8, 4.2), (84, 80.7, 19.3, 10.4, 36.1, 32.9, 9.0)]

    def test(wave, column, year, yates=True):
        now, before = [(round(row[column] * row[0] / 100), row[0]) for row in (wave[3], wave[year])]
        return chi2(*now, *before, yates)

    three = test(wave2, 6, 2), test(wave2, 5, 2), test(wave1, 2, 1)
    yield "anxiety, mood, emergencies: P with Yates correction", "{:.2f}, {:.2f} and {:.2f}".format(*three), "0.32, 0.67 and 0.92"
    printed = [(wave1, c, y) for c in (2, 3, 4) for y in range(3)] + [(wave2, c, y) for c in (5, 6) for y in range(3)]  # as significant
    p = [test(*t) for t in printed]
    found = f"{sum(x < 0.05 for x in p) or 'None'} of the {len(p)} is below 0.05 (range {min(p):.2f} to {max(p):.2f})"
    yield "every comparison printed as significant", found, "None of the 15 is below 0.05 (range 0.08 to 0.92)"
    yield "the smallest without the correction", f"{min(test(*t, yates=False) for t in printed):.3f}", "0.049"
    fits = [any(abs(100 * k / n - x) < 0.0501 for k in range(n + 1)) for n, *row in wave1 + wave2 for x in row]
    yield "a whole number of patients", f"{sum(fits)} of {len(fits)} percentages", "15 of 48 percentages"
    for now, before, page in (47, 212, "at least 3.5 times"), (84, 262, "at least 2.6 times"):
        floor = exp(2 * Z * sqrt(4 / now + 4 / before))
        yield f"upper limit with {now} admissions against {before}", f"at least {int(10 * floor) / 10} times the lower limit", page
    yield "Geneva, Table 1, unmarried against married", says(ratio(335, 335 + 109, 353, 353 + 210, odds=True)), "1.83 (1.39 to 2.41)"
    yield "Geneva, Table 1, suicidal behaviour", says(ratio(122, 579, 82, 702, odds=True)), "2.02 (1.49 to 2.74)"


def st053():
    """Diet study of 963 men and 1,001 women: odds ratios from the percentages of Table 4, set against Table 5."""
    def odds(men, women):
        return ratio(round(men * 963 / 100), 963, round(women * 1001 / 100), 1001, odds=True)

    yield "high visceral fat, 23.7% against 3.7%", says(odds(23.7, 3.7), 1), "8.1 (5.6 to 11.6)"
    yield "high fatty liver index, 28.4% against 8.4%", says(odds(28.4, 8.4), 1), "4.3 (3.3 to 5.6)"
    yield "hypertension, 25.5% against 12.1%", says(odds(25.5, 12.1), 1), "2.5 (2.0 to 3.2)"
    yield "visceral fat after the intervention, 19.0% against 2.6%", f"{odds(19.0, 2.6)[0]:.1f}", "8.8"

    def affected(base, *mix):  # age, class, smoking, exercise and diet: shares from Table 2, odds ratios from the visceral fat row of Table 5
        groups = [(1, base)]
        for shares, ratios in zip(mix, ((1, 1.4, 1.7, 2.1, 3.3), (1, 1, 1.5), (1, 1.2), (1, 1.7, 3.0), (1, 1.9))):
            groups = [(w * s / sum(shares), x + log(r)) for w, x in groups for s, r in zip(shares, ratios)]
        return sum(w / (1 + exp(-x)) for w, x in groups)

    women = (17.9, 26.4, 33.0, 18.5, 4.4), (57.6, 13.5, 28.9), (84.8, 15.2), (39.1, 27.7, 33.2), (41.8, 58.2)
    men = (15.6, 28.0, 33.0, 18.2, 5.2), (64.2, 11.0, 24.8), (84.7, 15.3), (46.7, 27.7, 25.5), (38.8, 61.2)
    low, high = -20, 20  # find the baseline that gives 3.7% of women
    while high - low > 1e-9:
        middle = (low + high) / 2
        low, high = (middle, high) if affected(middle, *women) < 0.037 else (low, middle)
    yield "men affected if their odds ratio were 1.2", f"about {100 * affected(low + log(1.2), *men):.0f}% of men affected", "about 4% of men affected"
    yield "narrowest possible interval with 1,964 people", f"{exp(2 * Z * 4 / sqrt(1964)):.2f} times the lower limit", "1.42 times the lower limit"


def st054():
    """COVID-19 in 119 children. 2024 paper, Table 4: sensitivity, the column headed specificity, and Youden index, in per cent."""
    rows = {
        "lymphocytes": (70.6, 31.4, 39.2), "HCT-ALB": (88.2, 22.5, 65.7), "C-reactive protein": (88.2, 16.7, 71.6), "procalcitonin": (100, 5.9, 94.1),
        "IL-6": (82.4, 7.8, 74.5), "lactate": (64.7, 0, 64.7), "CK-MB": (70.6, 10.8, 59.8), "immunoglobulin": (82.4, 22.5, 59.7),
    }
    # Youden index is sensitivity + specificity - 100. The last row is 0.2 points off, the others are within rounding.
    fits = [abs(a - b - y) < 0.25 < abs(a + b - 100 - y) for a, b, y in rows.values()]
    count = "All eight" if sum(fits) == 8 else f"{sum(fits)} of {len(fits)}"
    page = " rows only fit if the printed column is 100% minus specificity"
    yield "Youden index", count + page, "All eight" + page
    names = "HCT-ALB", "C-reactive protein", "procalcitonin", "IL-6"
    right = ", ".join(f"{name} {100 - rows[name][1]:.1f}%" for name in names)
    yield "specificity put right", right, "HCT-ALB 77.5%, C-reactive protein 83.3%, procalcitonin 94.1%, IL-6 92.2%"
    yield "immunoglobulin, from Table 1 (23 of 102 survivors had it)", f"{100 * (102 - 23) / 102:.1f}%", "77.5%"
    yield "2025 paper, Table 3, middle of the IL-6 interval", f"{sqrt(1.004 * 1.022):.3f}", "1.013"
    yield "middles of the LDH and Diagnosis intervals", f"{sqrt(1.000 * 1.010):.3f} and {sqrt(0.957 * 1.255):.3f}", "1.005 and 1.096"


def st055():
    """Two reports on one Dutch cohort of 1,122 ventilated patients. Neither uses the 20 whose state at day 28 is unknown."""
    yield "patients the two reports must share", f"at least {825 + 734 - (1122 - 20)} patients", "at least 457 patients"
    yield "women, as the review prints them", f"94 of 734 is {100 * 94 / 734:.1f}%", "94 of 734 is 12.8%"


def st056():
    """A review of lung scans after COVID-19. Supplementary Figure S1, page 15: abnormal scans at 12-24 months, 34 studies."""
    late = """44/190 24/347 6/84 140/233 17/36 48/63 60/64 178/270 18/18 41/41 45/62 56/144 47/57 13/25 96/256 68/105 49/91 30/31 30/47 46/125
        50/60 53/209 52/101 19/19 114/123 123/156 27/32 20/83 10/121 114/199 67/94 55/97 34/64 33/66""".split()

    def pooled(rows):
        """The review's model: the studies' log odds are spread normally. Fitted by repeated averaging over a grid of log odds."""
        grid, mean, var = [i / 10 for i in range(-120, 121)], 0, 1
        fits = [[exp(a * z - n * log(1 + exp(z))) for z in grid] for a, n in (map(int, r.split("/")) for r in rows)]
        for _ in range(20):
            weights = [[x * exp(-((z - mean) ** 2) / (2 * var)) for x, z in zip(fit, grid)] for fit in fits]
            parts = [(z, w / sum(row) / len(rows)) for row in weights for z, w in zip(grid, row)]
            mean = sum(z * w for z, w in parts)
            var = sum((z - mean) ** 2 * w for z, w in parts)
        return f"{100 / (1 + exp(-mean)):.1f}%"

    no71, no79 = (pooled([r for r in late if r != study]) for study in ("46/125", "123/156"))
    page = "63.2% with both, 64.0% without reference 71, 62.7% without reference 79"
    yield "pooled rate at 12-24 months", f"{pooled(late)} with both, {no71} without reference 71, {no79} without reference 79", page
    fixed = pooled(["46/126" if r == "46/125" else r for r in late])
    yield "with 126 patients in reference 71", f"Using 126 leaves the pooled rate at {fixed}", "Using 126 leaves the pooled rate at 63.2%"
    fit = [n for n in range(100, 151) if (f"{3100 / n:.1f}", f"{3700 / n:.1f}") == ("24.6", "29.4")]
    yield "patients for which 31 is 24.6% and 37 is 29.4%", f"24.6% and 29.4% only fit {fit[0] if len(fit) == 1 else fit}", "24.6% and 29.4% only fit 126"
    yield "patients of both reports, of 448 in the cohort", f"at least {325 + 135 - 448} at 1-6 months", "at least 12 at 1-6 months"
    yield "the study's own shares", f"{100 * 200 / 325:.0f}% (200 of 325) to {100 * 123 / 156:.0f}% (123 of 156)", "62% (200 of 325) to 79% (123 of 156)"


def st058():
    """Dental staff. Tables 2 to 5: how many of 184 clinical and 136 non-clinical staff agreed, and the odds ratio headed Adjusted."""
    rows = """166 130 0.42, 166 106 2.61, 128 68 2.28, 116 68 1.70, 148 128 0.25, 40 10 3.50, 74 62 0.80, 140 106 0.90, 174 134 0.26, 174 114 3.35,
        176 134 0.32, 180 126 3.57, 176 128 1.37, 178 132 0.89, 178 132 0.89, 90 64 1.07, 120 60 2.37, 88 34 2.75, 48 22 1.82, 120 58 2.52,
        108 70 1.34, 138 86 1.74, 134 88 1.46, 108 68 1.42, 154 126 0.40, 116 128 0.10, 118 110 0.42, 116 90 0.87, 136 122 0.32, 88 90 0.46,
        174 128 1.08, 180 128 2.10, 116 112 0.36, 144 120 0.48"""
    rows = [(int(a), int(c), float(x)) for a, c, x in map(str.split, rows.split(","))]
    yield "afraid of falling ill, unadjusted", says(ratio(166, 184, 106, 136, odds=True)), "2.61 (1.39 to 4.92)"
    # The paper mostly cuts off the third digit instead of rounding, so less than 0.01 apart counts as the same.
    same = sum(abs(ratio(a, 184, c, 136, odds=True)[0] - x) < 0.01 for a, c, x in rows)
    page = " rows the 'Adjusted' figure is the plain odds ratio"
    yield "Tables 2 to 5", f"In {same} of {len(rows)}{page}", f"In 33 of 34{page}"
    abstract = {"falling ill": (166, 106), "another job": (40, 10), "children": (180, 126), "family avoided": (88, 34)}
    plain = [f"{ratio(a, 184, c, 136, odds=True)[0]:.2f} ({name})" for name, (a, c) in abstract.items()]
    yield "abstract, unadjusted", ", ".join(plain), "2.61 (falling ill), 3.50 (another job), 3.57 (children), 2.75 (family avoided)"
    table1 = "34 128 64 0 62 6 16 0 8 2 110 110 74 26 44 118 136 18 4 0 154 136 30 0 136 128 48 8 92 82 12 22 42 16 38 16"
    pairs = [(176, 136), *((a, c) for a, c, _ in rows)]  # the first pair, close friends, has no odds ratio
    counts = [*map(int, table1.split()), *(n for a, c in pairs for n in (a, c, a + c))]
    even = "All" if not any(n % 2 for n in counts) else "Not all"
    yield "Tables 1 to 5, with the totals", f"{even} {len(counts)} printed counts are even", "All 141 printed counts are even"


def st060():
    """Quality of life in China. Only the direction of the income result: people and per cent with anxiety from low to high income, Tables 1 and 2."""

    def step(group):
        """Mean income step, from 1 (low) to 5 (high)."""
        return sum(i * n for i, n in enumerate(group, 1)) / sum(group)

    people, percent = (58, 614, 318, 90, 59), (13.8, 15.3, 19.5, 31.1, 13.6)
    anxious = [round(n * p / 100) for n, p in zip(people, percent)]
    calm = [n - a for n, a in zip(people, anxious)]
    way = "more" if step(anxious) > step(calm) else "less"
    ours = f"{way} anxiety with higher income: the mean step from 1 to 5 is {step(anxious):.2f} with anxiety and {step(calm):.2f} without"
    yield "family income, copies included", ours, "more anxiety with higher income"


def st061():
    """Quality of life review: mean, plotted limits and Table 2 spread (SD, or half the interquartile range; 0 if none) of each study."""
    figure2 = [(39.00, 38.38, 39.62, 0), (69.44, 62.41, 76.47, 12.78), (73.21, 65.30, 81.12, 16.17), (61.685, 54.16, 69.21, 14.6275)]
    figure2 += [(54.48, 48.98, 59.98, 7.77), (73.50, 66.14, 80.86, 14), (13.20, 9.85, 16.55, 2.8325), (25.10, 20.72, 29.48, 4.9), (72.56, 65.90, 79.22, 11.54)]
    figure3 = [(0.86, 0.24, 1.48, 0), (0.79, 0.17, 1.41, 0), (0.84, 0.22, 1.46, 0), (0.99, 0.37, 1.61, 0)]
    figure3 += [(0.86, 0.16, 1.56, 0.027), (0.949, 0.07, 1.83, 0.102), (0.95, 0.14, 1.76, 0.07), (0.95, 0.33, 1.57, 0)]
    rows = figure2 + figure3
    fit = sum(abs((high - low) / 2 - Z * sqrt(sd + 0.1)) < 0.005 for _, low, high, sd in rows)
    yield "rows whose interval comes from a variance of SD + 0.1", f"{fit} of {len(rows)} rows", "15 of 17 rows"
    weights = [1 / (sd + 0.1) for *_, sd in figure3]
    mean, se = sum(w * r[0] for w, r in zip(weights, figure3)) / sum(weights), 1 / sqrt(sum(weights))
    yield "EQ-5D pooled with those variances", says([mean, mean - Z * se, mean + Z * se], 4), "0.8930 (0.6566 to 1.1295)"
    yield "their Q", f"{sum(w * (r[0] - mean) ** 2 for w, r in zip(weights, figure3)):.4f}", "0.3149"
    yield "Belgium, plotted interval against the real one, 0.77 to 0.81", f"{(1.41 - 0.17) / (0.81 - 0.77):.0f} times too wide", "31 times too wide"
    yield "Q of Belgium and the Netherlands alone, with their real intervals", f"Q = {(0.84 - 0.79) ** 2 / (2 * (0.02 / Z) ** 2):.1f}", "Q = 12.0"


def st062():
    """Caregivers in Saudi Arabia. Counts from Tables 3, 5 and 7. Which answer is which comes from the paper's own data file, table rows 2 and 3."""
    yes, no, unknown = 25, 106, 65  # Table 3, Q5. The file labels the 106 as present
    yield "a clinic in the area", f"{100 * no / (yes + no + unknown):.0f}% said a clinic was available", "54% said a clinic was available"
    q20 = 35, 57, 57, 20, 20  # Table 7, from totally agree to totally disagree as printed. The scores in the file run the other way
    against, favour = 100 * sum(q20[:2]) / sum(q20), 100 * sum(q20[3:]) / sum(q20)
    yield "video instead of clinic visits", f"{against:.0f}% against, {favour:.0f}% in favour", "49% against, 21% in favour"
    q19 = 23, 42, 86, 21, 17
    yield "whether video is useful, the row printed as Q19", f"{100 * sum(q19[:2]) / sum(q19):.0f}% agreed", "34% agreed"
    yield "Table 5, all caregivers", f"{100 * (70 + 146 + 17) / 385:.0f}% wanted telehealth sessions", "61% wanted telehealth sessions"


def st064():
    """Survey of 874 women: the counts in Table 1 and the F values in Table 3, which compares four groups."""
    table1 = "348 492 24 10 136 210 82 446 234 178 290 172 490 384 696 52 56 28 42 510 364 470 247 157 26 48 757 43 210 290 374"
    *some, last = [n for n in table1.split() if int(n) % 2]
    yield "the only odd counts in Table 1", f"{', '.join(some)} and {last}", "247, 157, 757 and 43"
    # Copying every row doubles all sums of squares, so F grows only through its degrees of freedom: 870 instead of 433.
    single = [f * (437 - 4) / (874 - 4) for f in (108.73, 93.49, 221.33, 240.86)]
    yield "F values with one row of each pair", "{:.1f}, {:.1f}, {:.1f} and {:.1f}".format(*single), "54.1, 46.5, 110.2 and 119.9"


def st067():
    """Heart injury in COVID-19, Figure 11 and again Figure 12: ICU admissions and patients, with heart injury and then without."""
    rows = [(10, 16, 21, 85), (6, 6, 2, 47), (11, 15, 15, 276), (47, 68, 125, 255), (25, 52, 26, 57), (8, 10, 28, 128), (94, 119, 175, 429)]
    stats = [effect(*r) for r in rows]
    w = [1 / v for _, v in stats]
    centre = sum(x * e for x, (e, _) in zip(w, stats)) / sum(w)
    q = sum(x * (e - centre) ** 2 for x, (e, _) in zip(w, stats))
    i2 = 100 * (1 - (len(rows) - 1) / q)
    yield "the seven studies pooled", f"{says(pool(rows))}, I2 {i2:.1f}%", "2.99 (1.85 to 4.83), I2 92.7%"


def st073():
    """Vitamin D risk score: severe COVID-19 by risk group in Table 1, and Table 8 (sensitivity, specificity, both predictive values)."""
    size, first, second = (178, 245, 89), (98, 204, 72), (15, 112, 70)  # rows "Severe" and "Severe COVID-19"
    found = f"{first[0]} of the {size[0]} low-risk patients ({100 * first[0] / size[0]:.0f}%)"
    yield "severe in the low-risk group, first row", found, "98 of the 178 low-risk patients (55%)"
    yield "severe in the low-risk group, second row", f"{second[0]} ({100 * second[0] / size[0]:.1f}%)", "15 (8.4%)"
    for what, row, page in ("second row", second, "197 of 512, or 38%"), ("first row", first, "374 of 512, or 73%"):
        yield f"all three groups, {what}", f"{sum(row)} of {sum(size)}, or {100 * sum(row) / sum(size):.0f}%", page
    right = 100 * 157 / (157 + 18), 100 * 62 / (62 + 64)  # counts in the text before Table 7
    yield "predictive values at the chosen cutoff", "{:.0f}% positive and {:.0f}% negative".format(*right), "90% positive and 49% negative"
    table8 = (94, 38, 62, 85), (88, 52, 67, 79), (81, 64, 72, 75), (76, 73, 77, 72), (71, 78, 79, 70), (64, 82, 81, 66), (52, 89, 86, 59)
    ill, well = 221, 301 - 221
    positive = [100 * a * ill / (a * ill + (100 - b) * well) for a, b, *_ in table8]
    negative = [100 * b * well / (b * well + (100 - a) * ill) for a, b, *_ in table8]
    yield "Table 8, positive, with 221 of 301 severe", ", ".join(f"{x:.0f}" for x in positive), "81, 84, 86, 89, 90, 91, 93"
    yield "Table 8, negative, with 221 of 301 severe", ", ".join(f"{x:.0f}" for x in negative), "70, 61, 55, 52, 49, 45, 40"
    implied = [p * (100 - b) / (p * (100 - b) + (100 - p) * a) for a, b, p, _ in table8]
    implied += [(100 - n) * b / ((100 - n) * b + n * (100 - a)) for a, b, _, n in table8]
    yield "share severe that the printed values need", f"{100 * min(implied):.0f} to {100 * max(implied):.0f} percent", "52 to 57 percent"


def st082():
    """Kenyan hospital study, 107 deaths: the fewest events that allow each printed interval, reading the limits as wide as rounding allows."""
    def spread(low, high, step=0.01):  # standard error of the log hazard ratio
        return log((high + step / 2) / (low - step / 2)) / (2 * Z)

    def fewest(*limits):
        return -int(-4 // spread(*limits) ** 2)

    yield "standard error for cough, 0.93 to 1.67", f"{spread(0.93, 1.67):.4f}", "0.1515"
    yield "fewest events for it", f"at least {fewest(0.93, 1.67)} events", "at least 175 events"
    table3 = [(9.06, 16.6 + 0.045), (2.52, 4.68), (1.92, 3.58), (1.39, 2.65), (1.17, 2.24), (1.38, 2.67), (1.44, 2.85)]
    names = ["ventilation", "loss of taste or smell", "chronic conditions", "fever", "male sex", "clinical symptoms", "diabetes"]
    pages = ["166 for ventilation", "159 for loss of taste or smell", "157 for chronic conditions", "146 for fever", "143 for male sex"]
    for name, limits, page in zip(names, table3, [*pages, "139 for clinical symptoms", "130 for diabetes"]):
        yield f"fewest events, {name}", f"{fewest(*limits)} for {name}", page
    yield "fewest events, the three in the abstract", "{}, {} and {}".format(*(fewest(*x) for x in ((1.13, 2.19), (1.68, 3.25), (1.27, 2.44)))), "138, 140 and 142"
    yield "smallest standard error for cough with 53 and 54 deaths", f"{sqrt(1 / 53 + 1 / 54):.4f}", "0.1934"
    exposed = [(1.17, 2.24, 75), (1.92, 3.58, 73), (1.44, 2.85, 29), (9.06, 16.6, 46), (1.38, 2.67, 79), (0.93, 1.67, 53), (0.25, 1.50, 3), (2.52, 4.68, 71)]
    events = [1 / (spread(low, high, 0) ** 2 * n / 107 * (1 - n / 107)) for low, high, n in exposed]
    yield "events that fit eight rows of Table 3, with the shares of Table 1", f"{min(events):.0f} to {max(events):.0f} events", "167 to 183 events"


def st084():
    """Cirrhosis, patients who left hospital after COVID-19 (180) or other sepsis (156): deaths and losses to follow-up at 12 months."""
    covid, other = 180, 156
    counted, recorded = (101, 55), (45, 38)  # Table 1, where losses count as deaths, and section 5.4
    rates = [100 * counted[0] / covid, 100 * counted[1] / other, 100 * recorded[0] / covid, 100 * recorded[1] / other]
    yield "rates in the abstract", f"{rates[0]:.1f}% vs {rates[1]:.1f}%", "56.1% vs 35.3%"
    yield "recorded deaths", f"{recorded[0]}/{covid} ({rates[2]:.1f}%) and {recorded[1]}/{other} ({rates[3]:.1f}%)", "45/180 (25.0%) and 38/156 (24.4%)"
    yield "their difference tested", f"chi-square p = {chi2(recorded[0], covid, recorded[1], other):.2f}", "chi-square p = 0.89"
    gap = rates[0] - rates[1]
    lost = gap - (rates[2] - rates[3])
    yield "part of the gap that is losses", f"{lost:.1f} of the {gap:.1f} points", "20.2 of the 20.9 points"
    yield "P for the rates in the abstract", f"{chi2(counted[0], covid, counted[1], other):.4f}", "0.0001"
    alive = covid - counted[0]
    yield "curve at 12 months if losses were deaths", f"{alive}/{covid} = {alive / covid:.2f}", "79/180 = 0.44"


def st086():
    """COVID-19 in intensive care, 50 deaths: adjusted hazard ratios with their limits in Table 6, and the same model drawn in Figure 1."""
    def read(text):
        rows = [row.rsplit(None, 3) for row in text.split(";")]
        return {name.strip(): [float(x) for x in numbers] for name, *numbers in rows}

    table6 = read("""gender 0.976 0.951 1; age 1.894 0.75 4.78; cough 0.969 0.381 2.463; septic shock 9.502 2.958 30.524; ARDS 1.2 0.226 6.364;
        AKI 2.059 0.641 6.612; neutrophils 1.053 1.023 1.085; D-dimer 1.015 0.841 1.225; BUN 1.009 0.966 1.053; culture 1.642 0.247 10.902""")
    figure1 = read("""age 0.98 0.95 1.00; gender 1.89 0.75 4.78; cough 0.97 0.38 2.46; septic shock 9.50 2.96 30.52; ARDS 1.20 0.23 6.36;
        AKI 2.06 0.64 6.61; neutrophils 1.05 1.02 1.08; D-dimer 1.02 0.84 1.23; BUN 1.01 0.97 1.05; culture 1.64 0.25 10.90""")

    def agree(name, other):  # equal after rounding to two decimals, either way at a tie
        return all(abs(x - y) < 0.0051 for x, y in zip(table6[name], figure1[other]))

    crossed = agree("gender", "age") and agree("age", "gender")
    yield "Table 6, gender row" + ", which is age in Figure 1" * crossed, says(table6["gender"]), "0.98 (0.95 to 1.00)"
    yield "Table 6, age row" + ", which is gender in Figure 1" * crossed, says(table6["age"]), "1.89 (0.75 to 4.78)"
    words = "no one two three four five six seven eight nine ten".split()
    same = words[sum(agree(name, name) for name in table6)]
    yield "the other rows", f"{same} rows of Figure 1 match Table 6 with the same labels", "eight rows of Figure 1 match Table 6 with the same labels"
    yield "smallest standard error with 50 deaths", f"{2 / sqrt(50):.2f}", "0.28"
    yield "standard error in the gender row", f"{log(1 / 0.951) / (2 * Z):.3f}", "0.013"


def st087():
    """COVID-19, 399 patients with 157 deaths, Table 3: hazard ratio, limits, P, and deaths among those with the factor (Table 2). * is adjusted."""
    table3 = """men 1.53 1.29 1.80 .01 99; age 1.04 1.03 1.05 6.4e-8; region 0.52 0.39 0.68 .06 142; any-symptom 2.65 0.97 7.23 .33 156;
        fever 0.76 0.63 0.93 .16 123; cough 0.89 0.75 1.05 .49 102; breath 1.86 1.59 2.18 1e-4 79; fatigue 0.90 0.75 1.08 .55 42;
        myalgia 0.64 0.49 0.82 .08 17; chills 0.92 0.74 1.14 .69 25; diarrhea 0.63 0.48 0.81 .07 17; headache 0.81 0.59 1.11 .49 11;
        nausea 0.78 0.56 1.09 .46 10; appetite 0.64 0.50 0.82 .08 18; any-comorbidity 1.79 1.49 2.15 .002 117; hypertension 1.23 1.05 1.45 .19 69;
        diabetes 1.27 1.06 1.51 .18 47; heart 1.74 1.44 2.10 .004 37; stroke 4.11 3.23 5.24 5.1e-9 20; liver 1.90 1.29 2.80 .09 7;
        digestive 1.93 1.23 3.05 .15 5; cancer 1.50 1.10 2.05 .20 11; bronchitis 1.76 1.25 2.48 .10 9; COPD 3.45 2.44 4.88 3.6e-4 9;
        tuberculosis 1.28 0.71 2.29 .68 3; men* 1.41 1.19 1.67 .039; age* 1.03 1.02 1.04 3e-5; breath* 1.74 1.47 2.05 .0008;
        stroke* 3.28 2.55 4.23 2.9e-6; COPD* 2.19 1.53 3.15 .03"""
    rows = {name: [float(x) for x in numbers] for name, *numbers in (row.split() for row in table3.split(";"))}
    half = {name: log(r[2] / r[1]) / 2 for name, r in rows.items()}  # half the width of the interval, on the log scale
    proper = {name: "{:.2f} to {:.2f}".format(*(r[0] * exp(k * Z * half[name]) for k in (-1, 1))) for name, r in rows.items()}
    yield "diabetes, if the half-width is one standard error", proper["diabetes"], "0.90 to 1.80"
    count = sum(not r[1] < 1 < r[2] and r[3] > 0.05 for r in rows.values())
    yield "interval without 1 but P above 0.05", f"{'Eleven' if count == 11 else count} rows", "Eleven rows"
    errors = [half[name] * NormalDist().inv_cdf(1 - r[3] / 2) / abs(log(r[0])) for name, r in rows.items()]
    one = [x for x in errors if abs(x - 1) < 0.05]
    found = f"{len(one)} of {len(rows)} estimates the answer is {min(one):.2f} to {max(one):.2f}"
    yield "half-width in standard errors, from P", found, "27 of 30 estimates the answer is 0.97 to 1.04"
    error = {name: sqrt(1 / r[4] + 1 / (157 - r[4])) for name, r in rows.items() if len(r) == 5}
    found = f"{error['men']:.3f} for men. The printed half-width is {half['men']:.3f}"
    yield "standard error from the deaths", found, "0.165 for men. The printed half-width is 0.167"
    off = sorted((abs(half[name] / error[name] - 1), name) for name in error)
    found = f"All {len(off)} yes/no rows agree within {int(100 * off[-1][0]) + 1}%, and all but {off[-1][1]} within {int(100 * off[-2][0]) + 1}%"
    yield "the same for every such row", found, "All 24 yes/no rows agree within 3%, and all but region within 2%"
    found = "{}, {}, {} and {}".format(*(proper[name] for name in ("men*", "breath*", "stroke*", "COPD*")))
    yield "adjusted rows", found, "1.01 to 1.97, 1.26 to 2.41, 2.00 to 5.39 and 1.08 to 4.44"


def st088():
    """Review of blood thinners, Figure 3: events and patients, intermediate then standard dose. INSPIRATION is there twice, at 90 and 30 days."""
    def result(*rows, **kind):
        x = pool(rows, odds=True, mh=True, **kind)
        return f"{says(x)}, P = {erfc(abs(log(x[0])) * Z * sqrt(2) / log(x[2] / x[1])):.2f}"

    bleeds, icu = (7, 276, 4, 286), [(6, 180, 6, 192), (14, 94, 4, 78)]
    yield "bleeding in intensive care, Table 4", result(*icu, bleeds, bleeds), "1.85 (1.02 to 3.35), P = 0.04"
    yield "with the trial counted once", result(*icu, bleeds), "1.85 (0.94 to 3.65), P = 0.08"
    yield "the same studies as critically ill, Table 4, fixed effect", result(*icu, bleeds, bleeds, fixed=True), "1.89 (1.05 to 3.39), P = 0.03"
    yield "with the trial counted once", result(*icu, bleeds, fixed=True), "1.90 (0.98 to 3.70), P = 0.06"
    clots, clot = [(33, 180, 38, 192), (21, 94, 14, 78), (58, 6754, 99, 8655), (11, 87, 6, 86)], (9, 276, 10, 286)
    yield "clots, Figure 3A", result(*clots, clot, clot), "0.89 (0.70 to 1.12)"
    yield "with the trial counted once", result(*clots, clot), "0.90 (0.69 to 1.16)"
    ward = (3, 91, 4, 106), (160, 6754, 189, 8655), (2, 87, 2, 86)
    yield "bleeding, Figure 3B", result(*icu, *ward, bleeds, bleeds), "1.15 (0.94 to 1.40)"
    yield "with the trial counted once", result(*icu, *ward, bleeds), "1.13 (0.93 to 1.38)"
    deaths, day90, day30 = [(93, 180, 112, 192), (17, 94, 17, 78), (3, 91, 2, 106)], (127, 276, 123, 286), (119, 276, 117, 286)
    myers, perepu = (649, 6754, 381, 8655), (13, 87, 2, 86)
    yield "deaths, Figure 3C", result(*deaths, myers, perepu, day90, day30), "1.34 (0.83 to 2.17)"
    yield "with the trial counted once, at 30 days", result(*deaths, myers, perepu, day30), "1.41 (0.79 to 2.51)"
    myers, perepu = (907, 6754, 968, 8655), (13, 87, 18, 86)  # from that study's own Table 2 and the trial registry
    yield "and with two other studies put right", result(*deaths, myers, perepu, day30), "1.02 (0.82 to 1.28)"


def st089():
    """Review of blood thinners, Figure 3: events and patients, higher then lower dose. INSPIRATION is there twice, at 90 and at 30 days."""
    def result(*rows):  # fixed effect, without studies that had no events, as in the review
        return pool([r for r in rows if r[0] + r[2]], fixed=True, mh=True)

    mild = [(0, 143, 0, 135), (86, 1180, 86, 1046), (35, 310, 23, 304), (1, 33, 2, 32), (5, 91, 1, 92)]
    severe = [(199, 534, 200, 564), (18, 110, 22, 114), (2, 10, 5, 10), (10, 42, 14, 42), (13, 87, 18, 86), (25, 129, 31, 124)]
    day90, day30 = (127, 276, 123, 286), (119, 276, 117, 286)
    people = sum(r[1] + r[3] for r in [*mild, *severe, day90, day30])
    yield "patients, Figure 3A", f"{people:,} - {276 + 286} = {people - 276 - 286:,}", "6,342 - 562 = 5,780"
    yield "deaths, trial counted once at 30 days", says(result(*mild, *severe, day30)), "1.00 (0.90 to 1.10)"
    yield "deaths in the severe group, at 30 or 90 days", " or ".join(f"{result(*severe, x)[0]:.2f}" for x in (day30, day90)), "0.98 or 0.99"
    clots = [(13, 1180, 22, 1046), (23, 310, 30, 304), (2, 33, 0, 32), (0, 91, 12, 92)]
    severe_clots, clot = [(38, 530, 62, 559), (6, 110, 23, 114), (2, 10, 2, 10), (12, 87, 9, 86), (14, 129, 36, 124)], (9, 276, 10, 286)
    yield "clots in the severe group, Figure 3B", says(result(*severe_clots, clot, clot)), "0.61 (0.47 to 0.78)"
    yield "with the trial counted once", says(result(*severe_clots, clot)), "0.58 (0.45 to 0.75)"
    bleeds = [(13, 143, 9, 135), (22, 1180, 9, 1047), (36, 310, 9, 304), (2, 91, 2, 92)]
    severe_bleeds, bleed = [(20, 529, 13, 562), (4, 110, 3, 114), (2, 10, 0, 10), (8, 87, 8, 86), (6, 129, 2, 124)], (7, 276, 4, 286)
    yield "bleeding in the severe group, Figure 3C", says(result(*severe_bleeds, bleed, bleed)), "1.63 (1.07 to 2.47)"
    yield "with the trial counted once", says(result(*severe_bleeds, bleed)), "1.60 (1.03 to 2.50)"
    for what, rows, x in ("clots", clots + severe_clots, clot), ("bleeding", bleeds + severe_bleeds, bleed):
        twice, once = round(result(*rows, x, x)[0], 2), round(result(*rows, x)[0], 2)
        yield f"{what}, all patients, {twice} to {once}", f"Totals move by {abs(twice - once):.2f}", "Totals move by 0.01"


def st091():
    """Review of kidney injury, Figures 2A (men, women) and 2D (obese, not obese): injured and all patients. Numbers are the review's references."""
    mount_sinai, northwell, wuhan = (827, 1868, 579, 1367), (1270, 3317, 723, 2132), (19, 56, 7, 29)  # 17, 18 and 30, each in a larger row too
    men = [(45, 163, 10, 48), (1101, 2289, 734, 1704), (67, 711, 32, 681), (12, 66, 9, 50), (67, 123, 34, 78), (59, 80, 13, 16), (131, 569, 79, 463)]
    men += [(73, 159, 42, 124), (6, 23, 10, 24), (59, 70, 22, 30), (179, 657, 125, 504), (208, 619, 86, 383), (32, 69, 16, 38), (20, 66, 10, 64)]
    men += [(5, 23, 1, 10), (61, 127, 19, 54), (40, 44, 11, 13), (2381, 5747, 1473, 3910), (101, 182, 78, 145), (16, 210, 12, 494), (60, 115, 50, 108)]
    men += [(161, 1912, 124, 2108), (46, 55, 11, 16), (62, 131, 30, 79), (21, 44, 8, 29), (26, 198, 14, 219), (81, 161, 55, 114), (10, 62, 2, 54)]
    men += [(30, 54, 11, 27), (173, 434, 90, 237), (15, 39, 3, 23), (89, 268, 39, 201), (24, 186, 13, 208)]
    yield "men, as printed", says(pool([*men, mount_sinai, northwell, wuhan], odds=True, mh=True)).replace(" (", " [").replace(" to ", ", "), "1.37 [1.25, 1.49"
    yield "men, each group once", says(pool(men, odds=True, mh=True)), "1.44 (1.30 to 1.59)"
    yield "men, without reference 30 only", f"{pool([*men, mount_sinai, northwell], odds=True, mh=True)[0]:.2f}", "1.37"
    obese = [(908, 2679, 747, 2537), (16, 22, 56, 74), (54, 132, 61, 151), (18, 21, 63, 79), (71, 184, 223, 818), (29, 68, 51, 113), (63, 113, 116, 214), (2, 3, 27, 70)]
    smaller, larger = (559, 1475, 1434, 3974), (1329, 3323, 2525, 6334)  # the two Northwell reports, 18 and 39
    yield "obesity, as printed", says(pool([*obese, smaller, larger], odds=True, mh=True)), "1.12 (1.01 to 1.25)"
    yield "with the larger Northwell report only", says(pool([*obese, larger], odds=True, mh=True)), "1.15 (0.99 to 1.33)"
    yield "with the smaller one only", says(pool([*obese, smaller], odds=True, mh=True)), "1.17 (1.06 to 1.29)"
    repeated = sum(a[1] + a[3] for a in (mount_sinai, northwell)) + 107
    yield "patients counted again", f"about {round(repeated, -2):,}", "about 8,800"


def st093():
    """Survey of 1,690 people in Bangladesh, Table 4: odds ratio, limits and P for 12 factors one at a time, then for 7 factors together."""
    table4 = """1.91 1.13 2.74 .005; 2.93 1.95 4.24 .002; 0.71 0.39 1.61 .486; 1.23 0.46 2.67 .001; 0.02 0.01 0.43 .041; 0.18 0.09 0.93 .013;
        0.04 0.01 0.33 .005; 0.07 0.02 0.19 .001; 0.17 0.09 0.41 .017; 0.10 0.04 0.63 .341; 0.39 0.75 2.30 .001; 0.41 0.12 0.89 .049;
        2.47 1.14 4.74 .004; 2.74 1.43 5.06 .037; 0.43 0.12 0.98 .647; 1.76 0.91 3.87 .001; 0.04 0.02 0.43 .005; 0.23 0.17 0.91 .001;
        0.46 0.27 0.97 .049"""
    rows = [[float(x) for x in row.split()] for row in table4.split(";")]
    words = "no one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen".split()
    clash = sum(p < 0.05 if low < 1 < high else p > 0.05 for _, low, high, p in rows)
    yield "interval and P disagree", f"{words[clash]} of {len(rows)} rows", "five of 19 rows"
    h = 0.00499  # the printed numbers can be this far off through rounding

    def middle(low, high):
        return sqrt((low - h) * (high - h)), sqrt((low + h) * (high + h))

    yield "mask users, middle of the interval 0.02 to 0.43", "{:.2f} to {:.2f}".format(*middle(0.02, 0.43)), "0.08 to 0.10"
    off = sum(not middle(low, high)[0] - h <= x <= middle(low, high)[1] + h for x, low, high, _ in rows)
    yield "ratio not in the middle of its interval", f"{words[off].capitalize()} of the {len(rows)} rows", "Seventeen of the 19 rows"

    def possible(x, low, high):  # every P from the printed ratio to the middle of the interval
        ends = [(a, b) for a in (low - h, low + h) for b in (high - h, high + h)]
        return [erfc(abs(log(r)) * Z * sqrt(2) / log(b / a)) for a, b in ends for r in (x - h, x + h, sqrt(a * b))]

    wrong = sum(not min(possible(*r)) - 0.0005 <= p <= max(possible(*r)) + 0.0005 for *r, p in rows)
    yield "P does not fit, counted generously", f"at least {wrong} of the {len(rows)} p-values", "at least 13 of the 19 p-values"


def st094():
    """Vitamins, zinc and COVID-19 in Bangladesh: odds ratio, limits and P in Tables 4 and 5, then users and non-users in Table 2."""
    table4 = """3.87 1.91 5.84 .0001; 2.51 1.21 4.67 .03; 0.34 0.042 0.57 .003; 0.51 0.014 0.76 .001; 0.72 0.16 1.85 .005; 0.04 0.01 0.17 .00001;
        0.006 0.03 0.11 .004; 0.97 0.51 1.85 .09; 0.84 0.01 0.17 .67; 0.02 0.001 0.6 .02; 0.07 0.01 0.94 .03; 0.01 0.006 0.09 .001;
        0.05 0.01 0.67 .0007; 0.001 0.03 0.09 .0005; 0.43 0.14 0.97 .00005; 0.6 0.23 1.73 .000001; 0.02 0.03 0.6 .0001; 0.43 0.1 0.9 .0004;
        0.01 0.001 0.2 .31; 1.8 0.4 3.47 .0006; 1.92 0.57 4.28 .008; 0.7 0.24 1.8 .03; .03 0.01 0.4 .00001; 0.07 0.02 0.6 .0007"""
    table5 = """5.61 2.91 7.14 .05; 2.51 1.21 4.67 .02; 0.54 0.01 0.92 .001; 0.72 0.3 0.98 .001; 0.6 0.11 1.2 .0001; 0.01 0.001 0.09 .00001;
        0.03 0.01 0.22 .005; 0.95 0.72 2.52 .09; 1.07 0.68 2.9 .87; 0.8 0.3 1.9 .005; 0.01 0.008 0.07 .001; 0.002 0.001 0.009 .005;
        0.6 0.1 1.9 .54; 0.1 0.01 0.8 .04; 0.23 0.1 0.9 .05; 0.03 0.01 0.6 .007; 0.4 0.1 1.9 .001; 3.9 1.01 6.8 .05; 1.9 1.1 5.4 .001;
        0.4 0.2 0.96 .001"""
    first, second = ([[float(x) for x in row.split()] for row in table.split(";")] for table in (table4, table5))
    a, b = (sum(p < 0.05 if low < 1 < high else p > 0.05 for _, low, high, p in rows) for rows in (first, second))
    words = "no one two three four five six seven eight nine ten eleven twelve".split()
    yield "interval and P contradict each other", f"{words[a + b]} of {len(first + second)} rows", "ten of 44 rows"
    found = f"{words[a].capitalize()} rows in Table 4 and {words[b]} in Table 5 fail"
    yield "the same by table", found, "Seven rows in Table 4 and three in Table 5 fail"
    found = f"{sqrt(0.03 * 0.11):.2f} sits in the middle of 0.03 to 0.11, and {sqrt(0.003 * 0.011):.3f} in the middle of 0.003 to 0.011"
    yield "vitamins C, D and zinc", found, "0.06 sits in the middle of 0.03 to 0.11, and 0.006 in the middle of 0.003 to 0.011"
    found = f"{4 + 271} / {7 + 221} for vitamin D and {5 + 259} / {6 + 233} for zinc"
    yield "Table 2, deaths and recoveries added", found, "275 / 228 for vitamin D and 264 / 239 for zinc"
    found = f"{7 + 271} / {4 + 221} and {6 + 233} / {5 + 259}"
    yield "with yes and no swapped, vitamin D deaths and both zinc rows", found, "278 / 225 and 239 / 264"


def st099():
    """COVID-19 in Bangladesh: deaths and survivors by age in Table 3, then odds ratio, limits and P for death in Table 4b."""
    dead, alive = (0, 2, 22, 4, 11, 25, 23, 14), (5, 49, 297, 201, 150, 114, 40, 9)  # 0-9, 10-19 ... 60-69, over 70
    a, b, c, d = sum(dead[6:]), sum(alive[6:]), sum(dead[:6]), sum(alive[:6])
    found = f"{a} deaths in {a + b} patients aged 60 or over ({100 * a / (a + b):.0f}%) and {c} in {c + d} younger ({100 * c / (c + d):.0f}%)"
    yield "Table 3", found, "37 deaths in 86 patients aged 60 or over (43%) and 64 in 880 younger (7%)"
    odds = ratio(a, a + b, c, c + d, odds=True)
    yield "odds ratio for age", "{:.2f}, 95% interval {:.2f} to {:.2f}".format(*odds), "9.63, 95% interval 5.86 to 15.82"
    left = []  # patients left out so that the odds ratio is 5.43, and how many of them are older patients who died
    for i, j, k in ((i, j, k) for i in range(20) for j in range(20 - i) for k in range(20 - i - j)):
        stay = min(d, int(5.435 * (b - j) * (c - k) / (a - i)))  # younger survivors
        if (a - i) * stay / ((b - j) * (c - k)) > 5.425:
            left.append((i + j + k + d - stay, i))
    found = "at least {} patients would have to be left out, {} of them older patients who died".format(*min(left))
    yield "to reach 5.43", found, "at least 19 patients would have to be left out, 17 of them older patients who died"
    single = """1.84 0.91 2.94 .003; 5.43 2.85 7.68 .001; 1.38 0.65 2.86 .037; 0.71 0.39 1.61 .346; 1.83 0.76 2.21 .067; 2.92 1.43 4.19 .008;
        4.62 3.09 6.33 .005; 5.98 3.65 7.63 .011; 2.04 1.41 3.53 .004; 2.57 1.42 3.83 .009; 2.92 1.71 4.34 .029; 1.16 0.67 1.73 .391;
        1.39 0.75 2.30 .005; 1.34 0.92 2.49 .019; 1.51 0.73 2.82 .008; 1.20 0.63 2.16 .001; 1.45 0.81 2.67 .004; 2.19 0.97 3.82 .342;
        2.64 1.54 4.03 .005; 1.29 0.76 2.67 .014; 1.11 0.63 2.49 .037; 1.62 0.82 2.76 .001; 1.72 0.64 2.93 .006; 1.39 0.91 2.86 .277;
        1.05 0.46 2.18 .160; 1.23 0.53 2.61 .005; 1.84 0.92 3.84 .006"""
    joint = """3.77 1.07 6.34 .007; 2.04 0.83 4.26 .001; 0.73 0.22 1.96 .043; 1.19 0.61 3.57 .009; 2.34 0.81 4.63 .004; 5.23 3.77 8.09 .001;
        2.16 0.97 4.91 .035"""
    tables = [[[float(x) for x in row.split()] for row in text.split(";")] for text in (single, joint)]
    m, n = (sum(low < 1 < high and p < 0.05 for _, low, high, p in rows) for rows in tables)
    found = f"{m} of {len(tables[0])} univariate rows and {n} of {len(tables[1])} multivariable rows"
    yield f"interval with 1 but P below 0.05, {m + n} in all", found, "13 of 27 univariate rows and 5 of 7 multivariable rows"
    for what, size, page in ("tuberculosis", 9, "at least 14 times"), ("cancer", 11, "at least 11 times"):
        error = min(sqrt(1 / k + 1 / (size - k) + 1 / (101 - k) + 1 / (865 - size + k)) for k in range(1, size))
        yield f"{what}, {size} patients, upper limit over lower limit", f"at least {int(exp(2 * Z * error))} times", page


def st101():
    """Ventilated COVID-19 patients, died then survived, by band: Table 2 on admission, Table 3 before ventilation."""
    def bands(died, survived):  # chi-square P and Fisher's exact P for three bands
        total, (n, m) = [a + b for a, b in zip(died, survived)], (sum(died), sum(survived))
        x = sum((a - t * k / (n + m)) ** 2 / (t * k / (n + m)) for row, k in ((died, n), (survived, m)) for a, t in zip(row, total))
        weight = {(i, j): comb(total[0], i) * comb(total[1], j) * comb(total[2], m - i - j) for i in range(m + 1) for j in range(m + 1 - i)}
        return exp(-x / 2), sum(w for w in weight.values() if w <= weight[survived[0], survived[1]]) / comb(n + m, m)

    yield "neutrophil bands on admission", "{:.2f} and {:.2f} for neutrophils".format(*bands((0, 25, 35), (1, 7, 6))), "0.08 and 0.13 for neutrophils"
    p = bands((0, 0, 52), (1, 3, 10))[0]
    yield "neutrophil bands before ventilation, chi-square", "< 0.001" if p < 0.001 else f"{p:.3f}", "< 0.001"
    yield "interleukin-8 at 62 or more, as printed", f"14/23 is {1400 / 23:.1f}%", "14/23 is 60.9%"
    (fits,) = [n for n in range(24) if f"{100 * n / 23:.1f}" == "39.1"]
    yield "the count that gives the printed 39.1%", f"{fits}/23", "9/23"
    yield "most of 23 patients above a median of 54.2", f"at most {23 // 2}", "at most 11"
    yield "14/23 against 2/10", f"{fisher(14, 23, 2, 10):.3f} (Fisher) or {chi2(14, 23, 2, 10):.3f} (chi-square)", "0.057 (Fisher) or 0.031 (chi-square)"
    yield "9/23 against 2/10", f"{fisher(9, 23, 2, 10):.2f} (Fisher)", "0.43 (Fisher)"


def st102():
    """Survey in Poland and Italy, Tables 1 and 2: Italian counts worked out as the total column less the Polish one."""
    sex = 587, 347, 10
    italians = sum(sex)
    yield "sex rows of the Italian column, headed 920", f"587 + 347 + 10 = {italians}", "587 + 347 + 10 = 944"
    total, poland = (3303, 3215, 270, 324), (2690, 3166, 255, 58)  # rows labelled single, married, divorced, widowed
    italy = [t - p for t, p in zip(total, poland)]
    married, divorced, widowed, single = italy  # each belongs one row further down, the last one at the top
    share = [100 * x / italians for x in (single, married, divorced, widowed)]
    text = "single {} ({:.1f}%), married {} (about {:.0f}%), divorced {} ({:.1f}%) and widowed {} ({:.1f}%)"
    ours = text.format(single, share[0], married, share[1], divorced, share[2], widowed, share[3])
    page = "single 266 (28.2%), married 613 (about 65%), divorced 49 (5.2%) and widowed 15 (1.6%)"
    yield "marital rows, total less Poland, moved one row down", ours, page
    yield "the two largest groups", f"{share[0]:.0f}% single and {share[1]:.0f}% married", "28% single and 65% married"
    education = sum((1868, 366, 4793, 86)) - sum((1834, 76, 4194, 65))
    yield "education rows, total less Poland", f"gives {education} for education", "gives 944 for education"
    centre = 730 + 150
    yield "smaller towns, printed total 88", f"730 + 150 = {centre}, which is {100 * centre / (6169 + 939):.1f}%", "730 + 150 = 880, which is 12.4%"
    yield "larger towns, printed Italian count 305", f"989 - 604 = {989 - 604}, which is {100 * (989 - 604) / 939:.0f}%", "989 - 604 = 385, which is 41%"
    answers, italian = (119, 550, 1879, 4653), (14, 64, 222, 618)  # My Job: no, partly disagree, partly agree, yes
    yes = 100 * (answers[3] - italian[3]) / (sum(answers) - sum(italian))
    yield "My Job, total less Italy", f"about {yes:.0f}% of Poles said yes", "about 64% of Poles said yes"


def st107():
    """Children tested for COVID-19 in four periods, the third with the Delta variant: Table 3, Figure 2 and Supplementary Table 4."""
    children, no_contact = (1825, 1453, 1236, 822), (1559, 1194, 172, 451)  # 172 is the first of the five Delta contact counts
    contact = [100 * (1 - x / n) for x, n in zip(no_contact, children)]
    delta = contact.pop(2)
    ours = f"{delta:.0f}% of children had a confirmed contact, against {min(contact):.0f}% to {max(contact):.0f}%"
    yield "Delta contact counts read literally", ours, "86% of children had a confirmed contact, against 15% to 45%"
    yield "the other three periods", "{:.0f}%, {:.0f}% and {:.0f}%".format(*contact), "15%, 18% and 45%"
    older = (805, 392, 224, 73), (588, 316, 235, 51), (426, 316, 246, 76), (315, 144, 114, 39)  # the four older age groups in each period
    ours = "{:,}, {:,}, {:,} and {:,}".format(*map(sum, zip(*older)))
    yield "the four older age groups, all periods together", ours, "2,134, 1,168, 819 and 239"
    symptoms, tested = 234 + 7, 1234 + 98  # supplement: test-negative and test-positive children
    yield "dyspnea or wheezing, Alpha", f"{symptoms} of {tested:,} ({100 * symptoms / tested:.1f}%)", "241 of 1,332 (18.1%)"
    yield "the count printed as yes", f"1,091/1,332 is {100 * 1091 / 1332:.1f}%", "1,091/1,332 is 81.9%"


def st108():
    """Brazilian hospital patients, Table 1: 49,197 patients (21,875 women, 27,322 men) and 8,823 deaths."""
    yield "deaths in hospital", f"{100 * (3958 + 4865) / 49197:.1f}%", "17.9%"
    yield "women", f"21,875/49,197 is {100 * 21875 / 49197:.1f}%", "21,875/49,197 is 44.5%"
    yield "men", f"27,322/49,197 is {100 * 27322 / 49197:.1f}%", "27,322/49,197 is 55.5%"
    best = {0: 0}  # patients used, most deaths: age 18 to 29, 1,387 patients in four groups with these rounded death rates
    for rate in 0.1, 1.4, 5.5, 5.7:
        sizes = [(d, int(100 * d / (rate + 0.05)) + 1) for d in range(1, 90)]  # fewest patients for d deaths
        sizes = [(d, n) for d, n in sizes if f"{100 * d / n:.1f}" == str(rate)]
        found = {}
        for used, deaths in best.items():
            for d, n in sizes:
                if used + n <= 1387:
                    found[used + n] = max(found.get(used + n, 0), deaths + d)
        best = found
    yield "most deaths that the four rates allow", f"at most {max(best.values())} deaths", "at most 39 deaths"


def st109():
    """Stroke care in Zanjan, Table 1: February to July 2020 and 2019, then the months between."""
    yield "mild strokes, first cell", f"33/144 is {3300 / 144:.1f}%", "33/144 is 22.9%"
    yield "the same 33 of all patients", f"33 + 144 = {33 + 144}, and 33/177 is {3300 / 177:.2f}%", "33 + 144 = 177, and 33/177 is 18.64%"
    weeks, people = 151 / 7, 5.2  # 18 February to 18 July; 520,000 people
    yield "33 mild strokes in five months", f"{33 / weeks / people:.2f} a week per 100,000", "0.29 a week per 100,000"
    yield "mild strokes at the 2019 rate in the text", f"about {0.793 * weeks * people:.0f}", "about 89"
    for what, a, b, page in ("deaths", 58, 377, "58/(58 + 377) = 58/435 is 13.3%"), ("ischemic", 41, 325, "41/366 is 11.2%"), ("hemorrhagic", 17, 52, "17/69 is 24.6%"):
        yield f"{what}, last column", (f"{a}/({a} + {b}) = " if a == 58 else "") + f"{a}/{a + b} is {100 * a / (a + b):.1f}%", page
    def p(*groups):  # chi-square for three periods
        share = sum(a for a, _ in groups) / sum(n for _, n in groups)
        return exp(-sum((a - n * share) ** 2 / (n * share * (1 - share)) for a, n in groups) / 2)

    yield "deaths in the three periods, with 435, then with 377", f"{p((24, 229), (38, 352), (58, 435)):.3f}, as printed; with 377 it is {p((24, 229), (38, 352), (58, 377)):.3f}", "0.426, as printed; with 377 it is 0.098"


def st111():
    """FebriDx test, 94 patients: 32 with COVID-19 and 62 without. Vaccine doses (Table 1 and text) and test results (Table 2)."""
    yield "two or more doses, the two group cells", f"19 + 36 = {19 + 36}, which is {80 - 19 - 36} short of 80", "19 + 36 = 55, which is 25 short of 80"
    yield "from the text: 14 with no or one dose, 11 of them positive", f"{32 - 11} ({100 * 21 / 32:.0f}%) and {62 - 3} ({100 * 59 / 62:.0f}%)", "21 (66%) and 59 (95%)"
    yield "their total", f"94 - 14 = {32 - 11 + 62 - 3}", "94 - 14 = 80"
    yield "Table 2, totals of the viral and negative rows", f"18 + 5 = {18 + 5} and 12 + 34 = {12 + 34}", "18 + 5 = 23 and 12 + 34 = 46"
    yield "sensitivity", f"18/32, {100 * 18 / 32:.0f}%", "18/32, 56%"
    yield "specificity", f"57/62, {100 * 57 / 62:.0f}%", "57/62, 92%"


def st114():
    """Cohort of 1,590 patients (254 severe, 99 in intensive care), Tables 1 and 3: patients with each disease, and how many of them were severe."""
    yield "hypertension, share admitted to intensive care", f"38/269 ({100 * 38 / 269:.1f}%)", "38/269 (14.1%)"
    diseases = [("Diabetes", 130, 45, "Diabetes 45/254 (17.7%) vs 85/1,336 (6.4%)"), ("Hypertension", 269, 88, "Hypertension 88/254 (34.6%) vs 181/1,336 (13.5%)")]
    diseases += [("Cardiovascular disease", 59, 20, "Cardiovascular disease 20/254 (7.9%) vs 39/1,336 (2.9%)")]
    for name, n, severe, page in diseases:
        mild = n - severe
        yield f"{name.lower()} in severe and other patients", f"{name} {severe}/254 ({100 * severe / 254:.1f}%) vs {mild}/1,336 ({100 * mild / 1336:.1f}%)", page
    yield "COPD in severe patients: 15 of 254", f"{100 * 15 / 254:.1f}%", "5.9%"
    yield "severe patients among those with COPD: 15 of 24", f"{100 * 15 / 24:.1f}%", "62.5%"
    yield "any other disease in severe patients: 131 of 254", f"{100 * 131 / 254:.1f}%", "51.6%"
    yield "and in the others", f"{399 - 131} of 1,336 non-severe cases, {100 * (399 - 131) / 1336:.1f}%", "268 of 1,336 non-severe cases, 20.1%"
    yield "hypertension by intensive care", f"38/99, {100 * 38 / 99:.1f}%, vs {269 - 38}/1,491, {100 * (269 - 38) / 1491:.1f}%", "38/99, 38.4%, vs 231/1,491, 15.5%"


def st115():
    """Omicron pneumonia, 254 immunocompromised and 831 other patients: deaths by day 30 (Table 1) and on a ventilator (Tables 5-1 and 5-2)."""
    yield "deaths on a ventilator, both groups", f"{25 + 29}/{31 + 44} ({100 * (25 + 29) / (31 + 44):.1f}%)", "54/75 (72.0%)"
    yield "the printed total", f"{100 * 31 / 75:.1f}%", "41.3%"
    yield "deaths on a ventilator, immunocompromised", f"25/31 = {100 * 25 / 31:.1f}%", "25/31 = 80.6%"
    yield "the two groups on a ventilator, chi-square P", f"{chi2(25, 31, 29, 44):.4f}", "0.1616"
    yield "deaths by day 30, 50 of 254 against 114 of 831, chi-square", f"P {chi2(50, 254, 114, 831):.3f}", "P 0.020"


def st116():
    """Risk markers in 95 patients, 12 deaths, Table 1. The two blood markers: 10 patients who died and 76 survivors."""
    yield "deaths with the highest risk score", f"12 of 61 is {100 * 12 / 61:.1f}%", "12 of 61 is 19.7%"
    yield "survivors with that score", f"{100 * 49 / 61:.1f}% is 49 of 61", "80.3% is 49 of 61"
    yield "raised methemoglobin", f"57 + 4 = {57 + 4}, not 25. 61/86 is {100 * (57 + 4) / 86:.1f}%", "57 + 4 = 61, not 25. 61/86 is 70.9%"
    yield "raised carboxyhemoglobin", f"60 + 6 = {60 + 6}, not 20. 66/86 is {100 * (60 + 6) / 86:.1f}%", "60 + 6 = 66, not 20. 66/86 is 76.7%"
    yield "odds ratio for death, methemoglobin", says(ratio(4, 10, 57, 76, odds=True)), "0.22 (0.06 to 0.87)"
    yield "odds ratio for death, carboxyhemoglobin", says(ratio(6, 10, 60, 76, odds=True)), "0.40 (0.10 to 1.59)"
    yield "turned round", f"{1 / ratio(6, 10, 60, 76, odds=True)[0]:.2f}", "2.50"


def st117():
    """COVID-19 with and without cancer, Table 3 (noncancer and cancer counts, medians) and Table 5 (odds ratios, 12 severe events)."""
    yield "C-reactive protein below 4", f"23 + 5 = {23 + 5}, so the total should be 28/45 ({100 * (23 + 5) / 45:.1f}%)", "23 + 5 = 28, so the total should be 28/45 (62.2%)"
    yield "C-reactive protein 4 or more", f"12 + 5 = {12 + 5}, so the total should be 17/45 ({100 * (12 + 5) / 45:.1f}%)", "12 + 5 = 17, so the total should be 17/45 (37.8%)"

    def tables(target):  # patients, raised, severe among raised and among the rest: every table with 12 severe events that gives the odds ratio
        for n in range(40, 53):
            for raised in range(2, n - 1):
                for a in range(max(1, 13 - n + raised), min(raised, 12)):
                    if all(abs(x - y) < 0.0006 for x, y in zip(ratio(a, raised, 12 - a, n - raised, odds=True), target)):
                        yield n, raised, a, n - raised, 12 - a

    (fit,) = tables((18.571, 3.284, 105.013))
    text = "{} patients, {} above 4 ({} with severe events) and {} not above 4 ({} with severe events)"
    yield "the only table behind 18.571 (3.284 to 105.013)", text.format(*fit), "45 patients, 17 above 4 (10 with severe events) and 28 not above 4 (2 with severe events)"
    ((n, raised, *_),) = tables((11.000, 2.142, 56.496))
    yield "the only table behind 11.000 (2.142 to 56.496), prothrombin time", f"{raised} of {n} patients", "9 of 48 patients"
    medians = [(5.9, 5.8, 6.0), (3.9, 3.9, 3.9), (0.5, 0.5, 0.5), (1.2, 1.1, 1.1), (192, 194, 210), (35.4, 33.8, 33.1), (10.9, 11.1, 13.4), (65, 66.1, 57.6)]
    medians += [(5.6, 5.1, 6.2), (43, 40.5, 50), (207.5, 225, 362.5), (0.9, 1.2, 1.5), (11.5, 11.9, 11.7), (1.7, 2.4, 21.8), (5.2, 5.4, 37.4), (575, 656, 923)]
    outside = sum(not min(pair) <= whole <= max(pair) for whole, *pair in medians) - 1  # lymphocytes, 1.2 against 1.1, may be rounding
    yield "medians of all patients outside those of both groups", f"{ {9: 'nine'}.get(outside, outside)} of {len(medians)} rows", "nine of 16 rows"


def st118():
    """Pregnant women with COVID-19: 32 admitted and 217 not (Tables 1 to 3); 240 births, and 5,880 to women without COVID-19."""
    yield "bilateral pneumonia", f"{0 + 8}/249 = {100 * 8 / 249:.1f}%", "8/249 = 3.2%"
    yield "the printed count", f"{100 * 25 / 249:.1f} (25/249)", "10.0 (25/249)"
    yield "preterm births, Table 1", f"{2 + 42} of the 240 births", "44 of the 240 births"
    yield "preterm births left by the 216 term births of Table 3", f"{240 - 216} (240 less 216)", "24 (240 less 216)"
    yield "admitted, 5 of 32, against not admitted, 19 of 217", f"{100 * 5 / 32:.1f}% against {100 * 19 / 217:.1f}%", "15.6% against 8.8%"
    yield "that difference, chi-square", f"P {chi2(5, 32, 19, 217):.2f}", "P 0.22"
    without = 56 + 458
    yield "with and without COVID-19, Table 1", f"{100 * 44 / 240:.1f}% vs. {100 * without / 5880:.1f}%", "18.3% vs. 8.7%"
    yield "with 24 preterm births, chi-square", f"{100 * 24 / 240:.1f}% against {100 * without / 5880:.1f}%, P {chi2(24, 240, without, 5880):.2f}", "10.0% against 8.7%, P 0.50"


def st119():
    """Two papers on the same patients: diabetes in 6 of 37 with HIV and 48 of 122 without; IL-19 and sex in the second paper's Table 2."""
    yield "without HIV", f"48/122 = {100 * 48 / 122:.1f}%", "48/122 = 39.3%"
    yield "with HIV", f"6/37 = {100 * 6 / 37:.1f}%", "6/37 = 16.2%"
    yield "whole cohort", f"(6 + 48)/159 = {100 * (6 + 48) / 159:.1f}%", "(6 + 48)/159 = 34.0%"
    yield "difference, chi-square", f"{chi2(6, 37, 48, 122):.4f}", "0.0093"
    yield "difference, Fisher", f"{fisher(6, 37, 48, 122):.4f}", "0.0099"
    yield "with 7 of 37", f"{chi2(7, 37, 48, 122):.3f}", "0.022"
    yield "IL-19 odds ratio, the centre of 0.961 to 0.993", f"{sqrt(0.961 * 0.993):.3f}", "0.977"
    yield "the same from the limits and z = -2.77", f"{exp(-2.77 * log(0.993 / 0.961) / (2 * Z)):.3f}", "0.977"
    yield "upper limit for sex, from 0.220 and its standard error 0.176", f"{0.220 * exp(Z * 0.176 / 0.220):.3f}", "1.055"


def st123():
    """Long COVID review: the 14 points of Figure 2 (percent, read off the plot) and the sample sizes of Table 1, pooled by the method it names."""
    from math import asin, sin

    percent = [34, 38, 25, 48, 55, 38, 42, 45, 35, 22, 40, 36, 30, 10]
    size = [132, 382, 78, 323, 16764, 254, 364, 816, 215, 83, 1192, 555, 96, 441583]

    def pooled(rows, common=False):  # Freeman-Tukey, DerSimonian-Laird, turned back at the harmonic mean of the sample sizes
        angle = [asin(sqrt(x / (n + 1))) + asin(sqrt((x + 1) / (n + 1))) for x, n in rows]
        w = [n + 0.5 for _, n in rows]
        mean = sum(a * b for a, b in zip(w, angle)) / sum(w)
        q = sum(a * (b - mean) ** 2 for a, b in zip(w, angle))
        tau2 = 0 if common else max(0, (q - len(rows) + 1) / (sum(w) - sum(a * a for a in w) / sum(w)))
        w = [1 / (1 / a + tau2) for a in w]
        t, n = sum(a * b for a, b in zip(w, angle)) / sum(w), len(rows) / sum(1 / n for _, n in rows)
        return 50 * (1 - sqrt(1 - (sin(t) + (sin(t) - 1 / sin(t)) / n) ** 2))  # all angles here are below a right angle

    rows = [(round(p * n / 100), n) for p, n in zip(percent, size)]
    yield "all 14 studies", f"{pooled(rows):.1f}%", "35.1%"
    without = [pooled(rows[:i] + rows[i + 1 :]) for i in range(14)]
    yield "leaving out one study at a time", f"{min(without):.1f}% to {max(without):.1f}%", "33.7% to 38.0%"
    yield "if the largest study were allowed to dominate", f"about {pooled(rows, common=True):.0f}%", "about 11%"


def st132():
    """Pneumonia study, Table 3: patients with a risk factor among the 33 with MRSA or Pseudomonas and the 1,100 without."""
    def odds(a, c):
        return says(ratio(a, 33, c, 1100, odds=True))

    yield "intensive care within 48 hours, as printed", odds(22, 767), "0.87 (0.42 to 1.81)"
    yield "with 333 and 767 exchanged", odds(22, 333), "4.61 (2.21 to 9.61)"
    yield "tracheostomy, as printed", odds(18, 40), "31.80 (14.95 to 67.62)"
    yield "with 15 and 18 exchanged", odds(15, 40), "22.08 (10.39 to 46.96)"
    every = {(a, c): odds(a, c) for a in range(34) for c in range(1101)}  # all counts the two groups can have
    icu = [a + c for (a, c), x in every.items() if x == "4.61 (2.21 to 9.61)"]
    tube = [a for (a, c), x in every.items() if x == "22.08 (10.39 to 46.96)"]
    yield "all patients in intensive care, of every possible pair of counts", "fits only " + " or ".join(map(str, icu)), "fits only 355"
    ours = "The printed odds ratios fit {} and {}".format(*icu, *tube)
    yield "and isolated patients with a tracheostomy", ours, "The printed odds ratios fit 355 and 15"
    ward = 1133 - 193  # not admitted to intensive care at first
    moved, true = 789 - 193, icu[0] - 193
    yield "moved within two days if 789 is right", f"{moved} of the {ward} ward patients ({100 * moved / ward:.0f}%)", "596 of the 940 ward patients (63%)"
    yield "and if 355 is right", f"{icu[0]} means {true} did ({100 * true / ward:.0f}%)", "355 means 162 did (17%)"


def st139():
    """Heart injury study, Table 5: patients with a complication among the 105 without and the 396 with acute cardiac injury."""
    without, injured, kidney, shock = 105, 396, 153, 21
    yield "kidney injury, in neither group", f"{kidney - shock} patients are missing", "132 patients are missing"
    yield "if all 105 without cardiac injury had it", f"at least {kidney - without} with cardiac injury", "at least 48 with cardiac injury"
    n = without + injured
    counts = (shock, injured, shock), (without, without, n - shock), (injured - shock, injured, n - shock)  # count, its group, its row; the 0 adds nothing
    p = erfc(sqrt(sum(x * log(x * n / (group * row)) for x, group, row in counts)))
    yield "likelihood-ratio form of the chi-square test", f"{p:.5f} for 0 of {without} against {shock} of {injured}", "0.00147 for 0 of 105 against 21 of 396"


def st140():
    """Review of chronic kidney disease in COVID-19, Figure 5: deaths with kidney disease, all deaths, then the same for survivors."""
    cao, chen, mei, wang, yan, zhou = (3, 17, 1, 85), (4, 113, 1, 161), (69, 132, 14, 91), (1, 19, 2, 88), (3, 108, 1, 85), (5, 54, 3, 137)
    printed = [cao, chen, mei, wang, yan, zhou]
    diagnosed = [cao, chen, wang, yan, (2, 54, 0, 137)]  # last: the kidney disease row in Zhou's own table. Mei's table has none

    def share(rows):
        ill, died = sum(r[0] for r in rows), sum(r[1] for r in rows)
        return ill, died, 100 * ill / died

    def odds(rows):
        return pool(rows, odds=True, mh=True)  # random effects as in RevMan, which the review used

    yield "as printed", "{} of {} people who died of COVID-19 ({:.0f}%)".format(*share(printed)), "85 of 443 people who died of COVID-19 (19%)"
    yield "high urea (Mei) and creatinine (Zhou)", f"{mei[0] + zhou[0]} were counted from blood tests", "74 were counted from blood tests"
    yield "with the survivors", f"{sum(mei[::2] + zhou[::2])} of the {sum(r[0] + r[2] for r in printed)}", "91 of the 107"
    yield "diagnosed disease only", "{} of {} ({:.1f}%)".format(*share(diagnosed)), "13 of 311 (4.2%)"
    yield "odds ratio for death, as printed", "{:.2f} (95% CI {:.2f}-{:.2f})".format(*odds(printed)), "5.58 (95% CI 3.27-9.54)"
    yield "with Zhou's true counts and without Mei", says(odds(diagnosed)), "5.67 (1.92 to 16.73)"
    yield "without both", says(odds(diagnosed[:4])), "5.03 (1.58 to 15.99)"
    # Figure 3, severe cases and then the others. Huang's row is high creatinine again.
    severe, huang = [(3, 8, 3, 8), (1, 43, 2, 102), (2, 20, 4, 94), (3, 172, 4, 151), (1, 53, 3, 567), (6, 286, 4, 166)], (2, 13, 2, 28)
    severe += [(2, 37, 26, 163), (4, 16, 6, 134), (2, 49, 5, 438), (3, 40, 3, 95), (2, 36, 2, 102), (3, 38, 1, 180), (5, 55, 1, 166)]
    ours = f"{says(odds(severe))} against {odds([*severe, huang])[0]:.2f}"
    yield "odds ratio for severe illness, without Huang and with", ours, "2.16 (1.11 to 4.19) against 2.15"


def st148():
    """Review of antibody studies: the size of each study in Table 1, then positive/tested in the forest plots, once for each antibody."""
    figure2, s4, s6, s7, vaccinated = """
        285 32/67; 160 11/44; 191 5/8 5/8 7/8; 214 15/21; 118 0/4; 118 11/86; 427 32/138; 173 18/94; 1850 34/48; 132 7/48 7/48; 349 3/9 1/9;
        66 31/38; 131 2/18; 1435 13/27; 1000 796/2906; 221 19/58; 100 154/200; 129 11/33; 214 23/26 19/26; 98 98/98; 97 25/43 |
        160 52/55; 191 45/45 45/45 45/45; 214 162/166; 52 46/52; 118 23/45; 118 55/61; 427 349/350; 1850 1787/1838; 349 182/185 179/185;
        131 98/105; 1435 2307/2331; 76 30/31 31/31; 20 14/20; 342 111/135; 138 64/70 |
        52 21/22; 427 12/13; 349 183/187 165/187; 76 37/37 37/37; 20 3/18; 342 61/82; 531 163/241; 138 29/32; 34 23/34; 98 65/98; 585 568/648 |
        349 11/13 12/13; 76 84/94 85/94; 20 4/52; 214 203/211 204/211; 531 245/351; 34 44/58; 97 32/41; 585 345/387 |
        59 0/59; 270 23/72 2/72; 23368 175/4211; 14894 76/1959; 353 4/209; 1093 68/82; 32 0/32; 69 0/69""".split("|")  # last: Figure 2, vaccinated

    def rate(plot, people):
        """Pooled share and its variance: random effects by restricted maximum likelihood, as in the review."""
        rows, tau2 = [], 0.05
        for size, *tests in map(str.split, plot.split(";")):
            tests = [tuple(map(int, t.split("/"))) for t in tests]
            if people:  # one row per study: the mean of its antibodies, and no more people than it enrolled
                n = min(tests[0][1], int(size))
                tests = [(round(n * sum(x / m for x, m in tests) / len(tests)), n)]
            rows += [(x, n, 0.5 * (x in (0, n))) for x, n in tests]
        rows = [(x / n, (x + half) * (n - x + half) / (n + 2 * half) ** 3) for x, n, half in rows]
        for _ in range(500):
            w = [1 / (v + tau2) for _, v in rows]
            mean = sum(a * y for a, (y, _) in zip(w, rows)) / sum(w)
            tau2 = max(0, sum(a * a * ((y - mean) ** 2 - v) for a, (y, v) in zip(w, rows)) / sum(a * a for a in w) + 1 / sum(w))
        return mean, 1 / sum(w)

    def test(people):
        (a, v), (b, u) = rate(figure2, people), rate(vaccinated, people)
        return f"{erfc(abs(a - b) / sqrt(2 * (v + u))):.3f}"[1:]

    printed, once = ([f"{rate(plot, people)[0]:.2f}" for plot in (figure2, s4, s6, s7)] for people in (False, True))
    yield "infection rates as printed", ", ".join(printed), "0.46, 0.94, 0.81, 0.79"
    yield "people counted once", ", ".join(once), "0.44, 0.92, 0.78, 0.76"
    yield "P for infection against vaccination in the first week", f"{test(False)} becomes {test(True)}", ".004 becomes .009"


def st153():
    """Score for intensive care in patients over 60, of whom 145 died and 98 survived: Figure 1B and Tables 3 and 4."""
    died, lived = 145, 98
    hit, alarm = round(0.959 * died), round(0.786 * lived)  # deaths and survivors above the cutoff of 4.5
    own = 100 * hit / died, 100 - 100 * alarm / lived
    ours = f"{own[0]:.0f}% of those who died but also {100 - own[1]:.0f}% of survivors"
    yield "flagged at 4.5", ours, "96% of those who died but also 79% of survivors"
    yield "survivors wrongly flagged", f"{alarm} of {lived}", "77 of 98"
    yield "specificity, printed as 78.6", f"{own[1]:.1f}%", "21.4%"
    ours = f"{100 * hit / (hit + alarm):.0f} and {100 * (lived - alarm) / (lived - alarm + died - hit):.0f}"
    yield "positive and negative predictive value at 4.5", ours, "64 and 78"
    scores = {"NEWS": (66.7, 69.0), "COVID-GRAM": (88.1, 61.3), "ISARIC-4C": (88.1, 55.9), "qCSI": (69.0, 77.4), "ABC-GOALScl": own}  # the cited study, Table 2
    balance = {name: a + b - 100 for name, (a, b) in scores.items()}
    ours = ", ".join(f"{name} {balance[name]:.0f}" for name in sorted(balance, key=balance.get, reverse=True))
    yield "sensitivity plus specificity minus 100", ours, "COVID-GRAM 49, qCSI 46, ISARIC-4C 44, NEWS 36, ABC-GOALScl 17"
    a, b = 100 * round(0.807 * died) / died, 100 - 100 * round(0.449 * lived) / lived
    ours = f"sensitivity {a:.1f} and specificity {b:.1f}, a balance of {a + b - 100:.0f}"
    yield "cutoff 6.5", ours, "sensitivity 80.7 and specificity 55.1, a balance of 36"
    low, middle, high = (2, 10), (74, 74), (69, 14)  # Table 3: died, survived
    ours = f"PPV {100 * high[0] / sum(high):.1f} and NPV {100 * (low[1] + middle[1]) / sum(low + middle):.1f}"
    yield "high risk against the two lower groups", ours, "PPV 83.1 and NPV 52.5"
    missed, clear = 42 - round(0.667 * 42), round(0.690 * 168)  # NEWS in the cited study: 42 died, 168 survived
    yield "NEWS, negative predictive value from its sensitivity and specificity", f"49.2% for {100 * clear / (clear + missed):.1f}%", "49.2% for 89.2%"


FINDINGS = {f"ST-{name[2:]}": f for name, f in sorted(globals().items()) if name[:2] == "st" and name[2:].isdigit()}

if __name__ == "__main__":
    for key in sys.argv[1:] or FINDINGS:
        print(key, FINDINGS[key].__doc__.strip())
        for what, ours, page in FINDINGS[key]():
            print(f"  {what}: {ours}   (page: {page.rstrip()})")

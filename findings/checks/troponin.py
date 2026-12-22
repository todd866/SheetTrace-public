"""ST-026. The shared file's 826 rows as 206 patient records, and the paper's tables against the file.

python findings/checks/troponin.py

Needs openpyxl. Fetches the supplemental file from PubMed Central, checks that it is the one we read, and prints only counts
and summary numbers.
"""

from collections import Counter
from hashlib import sha256
from io import BytesIO
from math import comb
from urllib.request import urlopen

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10615494.1/medi-102-e35553-s001.xlsx"
DIGEST = "6b1265b169f0dccbe193b3a315d1d6f6f6f6eab4f6ae3373d5cc2bf9261bdcb5"
# Columns of the file, counted from 0.
SEX, DIMER, TROPONIN, INJURY, KIDNEY, RESPIRATORY, DEATH = 1, 18, 19, 48, 49, 50, 51
SAME = [0, SEX, *range(10, 18), *range(20, 31), *range(31, 43)]  # age, sex, 8 illnesses, 11 blood tests, 12 medicines
# Table 1: column of the file, women, men and P.
ILLNESSES = {
    "hypertension": (13, 165, 96, "<.001"), "diabetes": (16, 104, 56, ".001"), "coronary artery disease": (12, 32, 36, ".313"),
    "heart failure": (15, 36, 12, ".002"), "atrial fibrillation": (17, 40, 20, ".031"), "COPD": (10, 49, 24, ".014"),
    "chronic kidney failure": (14, 24, 4, "<.001"), "stroke": (11, 8, 4, ".395"),
}
EVENTS = {
    "cough": (2, 20, 40, ".031"), "fever": (3, 68, 84, ".025"), "joint pain": (4, 132, 118, ".940"),
    "fatigue": (5, 133, 118, "1.000"), "chest pain": (6, 46, 34, ".412"), "dyspnea": (7, 97, 78, ".496"),
    "taste": (8, 118, 130, ".040"), "smell": (9, 109, 116, ".117"), "inotropic drugs": (47, 96, 76, ".440"),
    "cardiac injury": (INJURY, 100, 102, ".257"), "acute renal failure": (KIDNEY, 56, 60, ".272"),
    "respiratory failure": (RESPIRATORY, 75, 116, ".016"), "death": (DEATH, 88, 64, ".208"),
}
# Table 2, 'Drug usages', women and men in turn.
DRUGS = [129, 104, 20, 12, 96, 48, 76, 48, 116, 84, 80, 84, 48, 24, 52, 48, 32, 16, 76, 56, 36, 28, 16, 8]


def number(value):
    try:
        return float(str(value).replace(",", "."))
    except ValueError:  # such as '< 2'
        return value


def fetch():
    import openpyxl

    with urlopen(URL, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The shared file has changed")
    sheet = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True)["Sayfa1"]
    return [[number(v) for v in r] for r in sheet.iter_rows(min_row=2, max_row=827, max_col=52, values_only=True)]


def fisher(x, n, y, m):
    """P of Fisher's exact test, two-sided, for x of n against y of m."""
    ways = {i: comb(n, i) * comb(m, x + y - i) for i in range(max(0, x + y - m), min(x + y, n) + 1)}
    return sum(w for w in ways.values() if w <= ways[x]) / comb(n + m, x + y)


def curve(group, outcome, cut):
    """Troponin for an outcome: area under the curve, and sensitivity and specificity of values from `cut` up, in percent."""
    ill, others = ([r[TROPONIN] for r in group if r[outcome] == code] for code in (1, 0))
    area = sum((a > b) + (a == b) / 2 for a in ill for b in others) / (len(ill) * len(others))
    return area, 100 * sum(x >= cut for x in ill) / len(ill), 100 * sum(x < cut for x in others) / len(others)


def results(rows):
    def equal(columns, first, second, n):
        """How many of the n rows from sheet row `second` on are equal to those from sheet row `first` on."""
        a, b = ([[r[j] for j in columns] for r in rows[start - 2 : start - 2 + n]] for start in (first, second))
        return sum(x == y for x, y in zip(a, b))

    def split(data):
        return [[r for r in data if r[SEX] == code] for code in (0, 1)]

    def cases(data, column):
        """Women with the event, women, men with the event, men."""
        return [int(n) for g in split(data) for n in (sum(r[column] for r in g), len(g))]

    def show(x, n, y, m):
        return f"{x} of {n} women ({100 * x / n:.1f}%) and {y} of {m} men ({100 * y / m:.1f}%)"

    women, men = split(rows)
    yield "rows", f"{len(rows)}, {len(women)} women and {len(men)} men"
    for start in (208, 414, 620):
        same = [equal(columns, 2, start, 206) for columns in (SAME, SAME + [KIDNEY, DEATH])]
        what = f"rows {start} to {start + 205} equal to rows 2 to 207, in the same order"
        yield what, f"{same[0]} of 206 in {len(SAME)} columns, {same[1]} with kidney failure and death added"
    yield "rows 826 and 827 equal to rows 331 and 332 in the first 43 columns", f"{equal(range(43), 331, 826, 2)} of 2"
    copies = Counter(tuple(r[j] for j in SAME) for r in rows)
    sexes, times = Counter(r[1] for r in copies), Counter(copies.values())
    yield "different records in the 33 columns", f"{len(copies)}, {sexes[0]} women and {sexes[1]} men"
    yield "how often each is in the file", ", ".join(f"{n} records {t} times" for t, n in sorted(times.items()))
    yield "deaths", f"{sum(r[DEATH] for r in rows):.0f} rows, {sum(r[DEATH] for r in rows[:206]):.0f} different records"
    for name, j in (("troponin", TROPONIN), ("D-dimer", DIMER)):
        n = 206 - equal([j], 2, 208, 206)
        yield f"{name} values that differ between rows 2 to 207 and 208 to 413", f"{n} of 206, {100 * n / 206:.0f}%"
    cells = sum(equal([j], 2, 414, 412) for j in range(43))
    yield "rows 2 to 413 against rows 414 to 825, equal cells in the first 43 columns", f"{cells:,} of {412 * 43:,}"

    for what, counts in (("drug counts in Table 2", DRUGS), ("illness counts in Table 1", [n for x in ILLNESSES.values() for n in x[1:3]])):
        yield f"{what} that are multiples of four", f"{sum(n % 4 == 0 for n in counts)} of {len(counts)}"
    same, exchanged, tests = [], [], []
    for name, (j, a, b, p) in {**ILLNESSES, **EVENTS}.items():
        x, n, y, m = cases(rows, j)
        same += [name] * ((x, y) == (a, b))
        exchanged += [name] * ((y, x) == (a, b))
        exact = fisher(x, n, y, m)
        tests.append(exact < 0.001 if p == "<.001" else f"{exact:.3f}" == f"{float(p):.3f}")
    result = f"{len(same + exchanged)} of {len(tests)}, with the sexes exchanged in {' and '.join(exchanged)}"
    yield "rows of Table 1 whose counts come out of the file", result
    yield "their printed P equal to Fisher's exact test on all rows", f"{sum(tests)} of {len(tests)}"
    x, n, y, m = cases(rows, RESPIRATORY)
    yield "respiratory failure, all rows", show(x, n, y, m)
    yield "respiratory failure, the printed counts out of the same groups", show(75, n, 116, m)
    once, second = cases(rows[:206], RESPIRATORY), cases(rows[206:412], RESPIRATORY)
    yield "respiratory failure, each patient once", f"{show(*once)}, P {fisher(*once):.2f}"
    yield "the same with the second copy", f"P {fisher(*second):.2f}"
    for who, group, cut in (("women", women, 93), ("men", men, 28)):
        area, sensitivity, specificity = curve(group, INJURY, cut)
        result = f"AUC {area:.3f}, sensitivity {sensitivity:.1f}%, specificity {specificity:.1f}%"
        yield f"Table 3, cardiac injury in the file, {who}, cut-off {cut}", result
    areas = [curve(g, RESPIRATORY, 0)[0] for g in (women, men)]
    yield "Table 3, respiratory failure in the file, AUC", "women {:.3f}, men {:.3f}".format(*areas)


if __name__ == "__main__":
    for what, result in results(fetch()):
        print(f"{what}: {result}")

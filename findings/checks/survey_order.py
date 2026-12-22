"""ST-058, ST-059 and ST-060. Repeated rows in three shared survey files, and the results with each record counted once.

python findings/checks/survey_order.py            all three
python findings/checks/survey_order.py ST-060     one

Needs pyreadstat and pandas. Fetches each file from PubMed Central, checks that it is the one we read, and prints only
counts and summary numbers. The odds ratios of ST-058 have three decimals, because the paper cuts its own off after two.
"""

from collections import Counter
from hashlib import sha256
from math import erfc, exp, sqrt
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen

# ST-058, Tables 2 to 5, column 'Unadjusted OR' from top to bottom. 'Close friends' (NWC5) has none, because one group all agreed.
PRINTED = """0.12 2.16 3.66 1.49 0.43 3.77 0.68 1.27 0.55 1.84 0.76 3.39 0.52 0.56 0.56 1.75 4.50 2.44 7.79 2.66 1.37 4.54 2.38
    1.47 0.22 0.10 0.50 1.13 0.68 0.54 0.72 0.81 0.51 1.65"""
FACTORS = ["Age", "Gender", "Maritalstatus", "Workplace", "Stayingwith", "Location"]
ABSTRACT = {
    "WRC2": "falling ill", "WRC6": "another job", "NWC4": "children", "PI3": "family avoided", "P2": "infection training",
    "P9": "protective equipment training", "P10": "someone to ask about protective equipment, printed as 0.48",
}
TOTALS = {"SHX1", "SHX2", "SHY"}  # ST-059, sums of answers
# ST-059, all percentages in Tables 1, 2 and 4.
PERCENT = """12.1 87.9 24.0 72.0 4.0 24.0 76.0 63.9 36.1 4.0 19.9 24.0 52.0 8.1 91.9 59.8 40.2 3.8 16.2 20.2 12.1 8.1 24 28.3 59.5
    8.1 4.0 48.0 35.8 12.1 4.0 19.9 51.7 20.2 8.1 36.1 63.9 52.0 28.0 7.8 12.1 32.1 47.7 12.1 8.1 16.2 55.5 4.0 24.3 7.8 36.1 11.8
    40.2 4.0 15.9 24.0 24.0 32.1 7.8 63.9 16.2 12.1 56.1 32.1 7.8 4.0 27.5 48.6 12.1 11.8 40.2 36.1 32.1 32.1 28.3 24.3 24.3 24.3
    24.0 20.2 19.9 19.9 16.2 16.2 12.1 12.1 12.1"""


def fetch(name, digest):
    import pyreadstat

    with urlopen("https://pmc-oa-opendata.s3.amazonaws.com/" + name, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError("The shared file has changed")
    with TemporaryDirectory() as folder:
        path = Path(folder) / "shared.sav"
        path.write_bytes(data)
        return pyreadstat.read_sav(str(path), disable_datetime_conversion=True)[0]


def alike(d):
    """One number per row, the same for rows that are equal in every field, blanks included."""
    return d.groupby(list(d.columns), dropna=False, sort=False).ngroup().to_numpy()


def logistic(y, *x):
    """Logistic regression: coefficient, standard error and P of the first predictor, adjusted for the others."""
    import numpy as np

    x = np.column_stack([np.ones(len(y)), *x]).astype(float)
    b = np.zeros(x.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-x @ b))
        cov = np.linalg.inv(x.T @ (x * (p * (1 - p))[:, None]))
        step = cov @ x.T @ (y - p)
        b += step
        if abs(step[1]) < 1e-9:  # another one may grow without end, when everybody in a small group agreed
            se = sqrt(cov[1, 1])
            return b[1], se, erfc(abs(b[1] / se) / sqrt(2))
    raise ValueError("The fit did not converge")


def dental(d):
    first, second = (x.reset_index(drop=True) for x in (d[:160], d[160:]))
    same = ((first == second) | (first.isna() & second.isna())).to_numpy()
    yield "rows and fields", f"{len(d)} and {len(d.columns)}, {d.isna().all().sum()} fields empty"
    result = f"{same.all(axis=1).sum()} of 160, {same.sum():,} of {same.size:,} pairs of cells"
    yield "rows 161 to 320 equal to rows 1 to 160, in the same order", result
    items = [c for c in d.columns[8:43] if c != "NWC5"]

    def models(data, factors):
        """For each question, agreeing in clinical against non-clinical staff."""
        for c in items:
            x = data[data[c].notna()]
            yield logistic(x[c] == 1, x.clinicalnonclinical == 1, *(x[f] for f in factors))

    plain, five, six, once = (list(models(*x)) for x in ((d, []), (d, FACTORS[:5]), (d, FACTORS), (d[:160], FACTORS)))
    # The paper cuts off the last digits instead of rounding, so less than 0.01 apart counts as the same.
    hits = [sum(abs(exp(b) - float(x)) < 0.01 for (b, _, _), x in zip(m, PRINTED.split())) for m in (six, five)]
    yield "adjusted for six factors, rows that give the figure printed as 'Unadjusted OR'", f"{hits[0]} of {len(items)}"
    yield "the same without location, as in the footnotes", f"{hits[1]} of {len(items)}"
    for c, name in ABSTRACT.items():
        b, se, _ = six[items.index(c)]
        yield f"adjusted odds ratio, {name}", "{:.3f} ({:.3f} to {:.3f})".format(*(exp(b + k * se) for k in (0, -1.96, 1.96)))
    p = [(name, once[items.index(c)][2]) for c, name in ABSTRACT.items() if c != "P10"]
    yield "adjusted, each person counted once, P", ", ".join(f"{x:.{3 if x < 0.005 else 2}f} ({name})" for name, x in p)
    for what, m in (("unadjusted, all 320 rows", plain), ("adjusted, each person counted once", once)):
        yield f"{what}, P below 0.05", f"{sum(x[2] < 0.05 for x in m)} of {len(items)}"


def teaching(d):
    rest = d.drop(columns=[c for c in d if c.startswith("acceptance")])
    yield "rows and fields", f"{len(d)} and {len(d.columns)}"
    whole, most = alike(d), alike(rest)
    for what, x in (("in all fields", whole), ("without the four acceptance columns", most)):
        yield f"rows equal to the row 25 places earlier, {what}", f"{(x[25:] == x[:-25]).sum()} of {len(x) - 25}"
    yield "rows 51 to 75 equal to rows 26 to 50, in all fields", f"{(whole[50:75] == whole[25:50]).sum()} of 25"
    cells, changed = [tuple(r) for r in rest.astype(str).to_numpy()], []
    for i in range(25):
        usual = Counter(cells[i::25]).most_common(1)[0][0]
        changed += [{c for c, a, b in zip(rest, r, usual) if a != b} for r in cells[i::25] if r != usual]
    result = f"{len(changed)}, {sum(len(x - TOTALS) == 1 for x in changed)} of them in one answer and its total"
    yield "rows that differ from the usual row at their place, apart from those columns", result
    answers = alike(rest.drop(columns=[*TOTALS, "Agegroup", "WorkDur"]))
    yield "different questionnaires, calculated columns left out", len(set(answers))
    off = [abs(x - 4 * round(x / 4)) for x in map(float, PERCENT.split())]
    result = f"{sum(x < 0.601 for x in off)} of {len(off)}"
    yield "printed percentages within 0.6 points of a multiple of 4%, one person in 25", result

    def split(column, yes):
        """Not accepting and accepting, for the lower code and then the higher."""
        code = d[column].astype(float)
        return [((code == v) & (yes == w)).sum() for v in (code.min(), code.max()) for w in (False, True)]

    stored, rule = d.acceptance4 == 1, d[["Y.1", "Y.2", "Y.3", "Y.4"]].mean(axis=1) > 2.5
    rows = [split(c, stored) for c in ("Agegroup", "Gender", "WorkDur", "Worksector", *d.columns[7:9])]
    yield "Table 5, odds ratios of not accepting, from the acceptance4 column", ", ".join(f"{a * e / (b * c):.3f}" for a, b, c, e in rows)
    yield "rows where that column breaks the paper's rule, an average above 2.5", f"{(stored != rule).sum()} of {len(d)}"
    yield "not accepting by the rule", f"{(~rule).sum()} rows, {len(set(answers[~rule]))} questionnaire"
    for what, yes in (("that column", stored), ("the rule", rule)):
        a, b, c, e = split("WorkDur", yes)
        result = f"{b} of {a + b} ({100 * b / (a + b):.0f}%) and {e} of {c + e} ({100 * e / (c + e):.0f}%)"
        yield f"accepting by {what}, under 10 years of teaching and more", result


def health(d):
    raw = d.drop(columns="no")
    copied = raw.duplicated(keep=False)
    sets = Counter(Counter(alike(raw)).values())
    yield "rows and fields", f"{len(d):,} and {len(d.columns)}, {d.no.nunique():,} different serial numbers"
    yield "rows equal to another row, serial number left out", f"{copied.sum():,}"
    yield "sets of equal rows", f"{sets[2]} of two, {sets[4]} of four, {sets[3]} of three"
    near = {c: raw.drop(columns=c).duplicated(keep=False) & ~copied for c in raw}
    fields = " and ".join(c.replace("年龄（周岁）", "age in years") for c, x in near.items() if x.any())
    twins = copied.sum() + sum(map(any, zip(*near.values())))
    yield "rows with a twin if one more field may differ", f"{twins:,} of {len(d):,}, the field is {fields}"
    samples = ("all rows", d), ("each distinct record once", d[~raw.duplicated()])
    # By position, because the names are Chinese: 77 EQ-5D, 79 marital status, 80 employment, 81 chronic disease,
    # 82 effects of the epidemic, 5 worry about infection, 92 income from 1 (low) to 5 (high).
    for what, x in samples:
        score = x.iloc[:, 77]
        result = f"{len(x):,}, {score.mean():.3f} ({score.std():.3f}), {x.self2.sum():.0f}"
        yield f"{what}, mean EQ-5D (SD) and people with self-care problems", result

    def fits(y, *fields):
        return [logistic(x[y], *(x.iloc[:, i] for i in fields)) for _, x in samples]

    (b, se, p), (_, _, once) = fits("self2", 80, 79, 81)
    yield "employment and self-care, all rows", f"B {b:.3f}, SE {se:.3f}, P {p:.3f}"
    yield "the same, each distinct record once", f"P {once:.2f}"
    (b, _, _), (once, _, p) = fits("anxiety2", 92, 81, 5, 82)
    yield "odds ratio of anxiety for one step up in income, all rows (the paper prints 1.259)", f"{exp(b):.2f}"
    yield "the same, each distinct record once", f"{exp(once):.2f}, P {p:.2f}"


FILES = {
    "ST-058": (dental, "PMC8194414.1/peerj-09-11584-s002.sav", "364213bf066b586b3e5c22af69f9024ed716a1107d47e8ba45bb36765d980437"),
    "ST-059": (teaching, "PMC7997029.1/pone.0248758.s001.sav", "892b38681b02e71ae6fcdf4433bc6cf3f6cb943c66ced0a5fbf33f71f721894c"),
    "ST-060": (health, "PMC7302485.1/pone.0234850.s003.sav", "5767cbed1b61d8a73e08cf856953b59e5134a0939b15e59df68203e60d74a1fb"),
}

if __name__ == "__main__":
    for key in sys.argv[1:] or FILES:
        check, name, digest = FILES[key]
        print(key)
        for what, result in check(fetch(name, digest)):
            print(f"  {what}: {result}")

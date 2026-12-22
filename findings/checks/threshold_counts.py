"""ST-074. Table 7 from the posted patient data, as printed and with each patient counted once, and the point for men.

python findings/checks/threshold_counts.py

Needs openpyxl. Fetches S1 File from PubMed Central, checks that it is the file we read, and prints only counts and rates.
"""

from collections import Counter
from hashlib import sha256
from io import BytesIO
from math import ceil
from urllib.request import urlopen

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC8893609.1/pone.0261508.s001.xlsx"
DIGEST = "5e9e2fbdb03a9d4b34696a09ea9cf086316901966276287734c39bbc611e4081"
# Table 7, thresholds 3 to 12: sensitivity, specificity, positive and negative predictive value, % of positives.
PRINTED = """95.0 28.5 7.5 98.9 72.8, 89.1 45.7 9.3 98.5 56.3, 80.6 62.8 12.1 98.1 39.8, 71.1 76.2 16.6 97.5 26.7,
    60.9 84.1 20.6 97.0 18.7, 51.4 89.2 24.4 96.4 13.4, 41.4 92.8 28.2 95.9 9.4, 32.3 95.2 31.7 95.4 6.5,
    25.0 97.0 36.1 94.9 4.4, 17.4 98.1 38.5 94.6 2.9"""
# Table 6, apart from sex, age and communities of color.
TWO_POINTS = ["Diabetes", "IMMUNOSUPP", "OBESITY"]
ONE_POINT = ["HYPERTENSION", "MYOCARDIAL_INFARCTION", "CARDIAC_ARRHYTHMIA", "CHF", "RENAL_DISEASE", "CHRONIC_PULMONARY"]
ONE_POINT += ["LIVER_DISEASE", "CEREBROVASCULAR", "NEURO_DISORDERS", "SOB_FLG"]


def fetch():
    import openpyxl

    with urlopen(URL, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The shared file has changed")
    names, *rows = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True).active.values
    return [dict(zip(names, r)) for r in rows]


def count(patients, start, end):
    """True and false positives with a score of `start` or more, false and true negatives with a score below `end`."""
    positive, negative = Counter(y for s, y in patients if s >= start), Counter(y for s, y in patients if s < end)
    return positive[1], positive[0], negative[1], negative[0]


def rates(tp, fp, fn, tn):
    """The five columns of Table 7, in percent."""
    pairs = (tp, tp + fn), (tn, tn + fp), (tp, tp + fp), (tn, tn + fn), (tp + fp, tp + fp + fn + tn)
    return [100 * a / b for a, b in pairs]


def area(patients):
    """Area under the curve: how often an admitted patient scores higher than one who was not, ties counted as half."""
    no, yes = (Counter(s for s, y in patients if y == admitted) for admitted in (0, 1))
    higher = sum(a * b * ((s > t) + (s == t) / 2) for s, a in yes.items() for t, b in no.items())
    return higher / yes.total() / no.total()


def without_sex(r):
    """Points by Table 6, without the point for men."""
    color = r["RACE"] not in (None, "White") or (r["ETHNICITY"] or "").startswith("Hispanic")
    age = min(ceil(r["AGE"] / 10), 11) / 2
    return age + 2 * color + 2 * sum(r[c] for c in TWO_POINTS) + sum(r[c] for c in ONE_POINT)


def results(rows):
    def once(patients, t):
        return rates(*count(patients, t, t))

    def best(patients):
        """The threshold with the highest sum of sensitivity and specificity, half points included."""
        return max((t / 2 for t in range(6, 25)), key=lambda t: sum(once(patients, t)[:2]))

    def show(values):
        return ", ".join(f"{x:.1f}" for x in values)

    posted = [(r["Risk Score"], r["Hospitalized_14_days"]) for r in rows]
    half = [y for s, y in posted if s == 5.5]
    yield "patients", f"{len(posted):,}, {sum(y for _, y in posted):,} of them admitted"
    yield "patients with a score of exactly 5.5", f"{len(half):,}, {sum(half)} of them admitted"
    tp, fp, fn, tn = twice = count(posted, 5.5, 6)
    yield "true and false positives with 5.5 or more", f"{tp:,} and {fp:,}, together {tp + fp:,}"
    yield "false and true negatives below 6", f"{fn:,} and {tn:,}"
    yield "all four together", f"{sum(twice):,}"
    yield "Table 7 from these, threshold 6", show(rates(*twice))
    yield "Table 7 in the same way, threshold 3", show(rates(*count(posted, 2.5, 3)))
    table = [line.split() for line in PRINTED.split(",")]
    same = [f"{x:.1f}" == y for t, line in enumerate(table, 3) for x, y in zip(rates(*count(posted, t - 0.5, t)), line)]
    yield "cells of Table 7 that come out in this way", f"{sum(same)} of {len(same)}"
    yield "each patient counted once, admitted with 6 or more", count(posted, 6, 6)[0]
    yield "each patient counted once, threshold 6", show(once(posted, 6))
    t = best(posted)
    yield "best threshold by Youden's index", f"{t:g}, sensitivity and specificity {show(once(posted, t)[:2])}"
    yield f"Youden's index at {t:g} and at 6", show(sum(once(posted, x)[:2]) - 100 for x in (t, 6))

    equal = sum(r["Risk Score"] == without_sex(r) for r in rows)
    yield "patients whose posted score is Table 6 without the point for men", f"{equal:,}"
    men = [(s + (r["SEX"] == "Male"), y) for (s, y), r in zip(posted, rows)]
    sensitivity, specificity, _, _, flagged = once(men, 6)
    yield "with that point, threshold 6, sensitivity, specificity and % of positives", show([sensitivity, specificity, flagged])
    yield "with that point, best threshold by Youden's index", f"{best(men):g}"
    for part in ("Derivation", "Validation"):
        a, b = (area([p for p, r in zip(x, rows) if r["Data_Type"] == part]) for x in (posted, men))
        yield f"area under the curve for admission, {part.lower()} set, without and with that point", f"{a:.3f} and {b:.3f}"


if __name__ == "__main__":
    for what, result in results(fetch()):
        print(f"{what}: {result}")

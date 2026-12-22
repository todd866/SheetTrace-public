"""ST-064, ST-065 and ST-066. Three shared survey files: copied rows, and the tables against the file.

python findings/checks/paired_surveys.py            all three
python findings/checks/paired_surveys.py ST-064     one

Needs pyreadstat, pandas and SciPy. Fetches each file from PubMed Central, checks that it is the one we read, and prints only
counts and summary numbers.
"""

from hashlib import sha256
from math import exp, log, sqrt
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen

FILES = {
    "survey": ("PMC10234543", "pone.0286289.s005.sav", "5e20b3075b2b2c096047346c09ddce721eeb7f9b29ee5fd67f11f354cce28f99"),
    "anxiety": ("PMC11644838", "pone.0264916.s001.sav", "952f793bd2fa20afd1b7d17ad880e8952c02be9d3df35c780c2c486498db536f"),
    "program": ("PMC9997991", "pone.0282627.s001.sav", "b32ac443e7c70b1f0e17540342dc7c83856496373cf5a6070897d7c237072eed"),
}


def fetch(pmc, name, digest):
    import pyreadstat

    with urlopen(f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{name}", timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError("The shared file has changed")
    with TemporaryDirectory() as folder:
        path = Path(folder) / "shared.sav"
        path.write_bytes(data)
        return pyreadstat.read_sav(str(path), disable_datetime_conversion=True)[0]


def alike(d):
    """One number per row, the same for rows that are equal in every field, blanks included."""
    return d.groupby(list(d.columns), dropna=False, sort=False).ngroup().tolist()


def equal(first, second):
    return sum(a == b for a, b in zip(first, second))


def runs(rows):
    """Start and size of runs that are each followed at once by their own copy. Takes the longest one each time.
    Raises ValueError if the runs and their copies do not cover every row."""
    found, start = [], 0
    while start < len(rows):
        sizes = range(1, (len(rows) - start) // 2 + 1)
        size = max(n for n in sizes if rows[start : start + n] == rows[start + n : start + 2 * n])
        found.append((start, size))
        start += 2 * size
    return found


def survey(d):
    from scipy.stats import f_oneway

    most, whole = alike(d.drop(columns=["Education", "years.education", "Residency"])), alike(d)
    found = runs(most)
    pairs = [(i, i + size) for start, size in found for i in range(start, start + size)]
    yield "rows and fields", f"{len(d)} and {len(d.columns)}"
    yield "runs of rows, each followed at once by its copy, equal in 14 fields", len(found)
    yield "rows that these runs and copies cover", 2 * len(pairs)
    yield "pairs equal in all fields", f"{sum(whole[i] == whole[j] for i, j in pairs)} of {len(pairs)}"
    yield "rows 31 to 60 equal to rows 1 to 30, in those 14 fields", f"{equal(most[:30], most[30:60])} of 30"
    yield "rows 669 to 702 equal to rows 635 to 668, in all fields", f"{equal(whole[634:668], whole[668:702])} of 34"
    for what, x, digits in (("all rows", d, 2), ("one row of each pair", d.iloc[[i for i, _ in pairs]], 1)):
        groups = [g for _, g in x.groupby("pre.status")]
        tests = [f_oneway(*(g[score] for g in groups)) for score in ("perception", "hesitancy", "benifits", "motivation")]
        result = ", ".join(f"{t.statistic:.{digits}f}" for t in tests) + f", P below 0.001 in {sum(t.pvalue < 0.001 for t in tests)} of 4"
        yield f"Table 3, F for perception, hesitancy, benefits and motivation, {what}", result
    yield "rows where the motivation and benefits scores are equal", f"{(d.motivation == d.benifits).sum()} of {len(d)}"


def anxiety(d):
    from scipy.stats import norm, t

    same = d[:179].to_numpy() == d[179:].to_numpy()
    yield "rows and fields", f"{len(d)} and {len(d.columns)}"
    different = " and ".join(str(i + 1) for i in range(179) if not same[i].all())
    yield "rows 180 to 358 equal to rows 1 to 179, in the same order", f"{same.all(axis=1).sum()} of 179, all but pairs {different}"
    yield "answers that differ", f"{(~same[:, :40]).sum()} of {same[:, :40].size:,}"
    scores = d[["Obviousanxiety", "Hiddenanxiety"]]
    yield "means of obvious and hidden anxiety", " and ".join(f"{m:.4f}" for m in scores.mean())
    for what, x in (("all 358 rows", scores), ("the first 179 rows", scores[:179])):
        half = t.ppf(0.975, len(x) - 1) * x.sem()
        result = " and ".join(f"{a:.2f} to {b:.2f}" for a, b in zip(x.mean() - half, x.mean() + half))
        yield f"their 95% intervals, {what}", result
    # Half as many people make the standard errors of Tables 5 to 7 larger by the square root of 2.
    printed = {"gender and hidden anxiety, unadjusted": 0.008, "gender and hidden anxiety, adjusted": 0.016}
    printed |= {"gender and obvious anxiety": 0.042, "history of anxiety and obvious anxiety": 0.007}
    for what, p in printed.items():
        yield f"{what}, P {p} as printed, with half the sample", f"{2 * norm.sf(norm.isf(p / 2) / sqrt(2)):.2f}"
    b, half = log(1.602), log(2.432 / 1.055) / 2 * sqrt(2)
    result = f"{exp(b - half):.2f} to {exp(b + half):.2f}, P {2 * norm.sf(1.96 * b / half):.2f}"
    yield "gender and hidden anxiety, odds ratio 1.602, interval with half the sample", result


def program(d):
    from scipy.stats import chi2_contingency, ttest_ind, ttest_ind_from_stats

    groups = [g for _, g in d.groupby("Group")]
    table = [[(g["pre.status"] == code).sum() for g in groups] for code in (2, 1, 3)]
    for name, row in zip(("planning a pregnancy", "pregnant", "breastfeeding"), table):
        yield f"{name}, programme and control", "{} and {}".format(*row)
    printed = [[76, 80], [96, 94], [33, 46]]
    p = [chi2_contingency(x).pvalue for x in (printed, table)]
    yield "chi-square P of these three rows, Table 1 as printed and the file", f"{p[0]:.2f} and {p[1]:.9f}"
    for name, code in (("diabetes", 2), ("hypertension", 1)):
        n = (d["chronic.dis"] == code).sum()
        yield f"{name}, both groups", f"{n} of {len(d)} ({100 * n / len(d):.1f}%)"
    result = " and ".join(f"{(g['COVID.vacc.post'] == 2).sum()} of {len(g)}" for g in groups)
    yield "vaccinated after the programme, programme and control", result
    ages = [g.age for g in groups]
    result = " and ".join(f"{x.mean():.2f} (SD {x.std():.2f})" for x in ages)
    yield "age, programme and control", f"{result}, P {ttest_ind(*ages).pvalue:.4f}"
    t = ttest_ind_from_stats(24.67, 5.11, 205, 27.45, 4.92, 220), ttest_ind(*(g["hesitancy.post"] for g in groups))
    result = " and ".join(f"{x.statistic:.2f}" for x in t)
    yield "Table 2, t after the programme, from the printed means and SDs and from the file", result


PAGES = {"ST-064": survey, "ST-065": anxiety, "ST-066": program}

if __name__ == "__main__":
    for key in sys.argv[1:] or PAGES:
        print(key)
        for what, result in PAGES[key](fetch(*FILES[PAGES[key].__name__])):
            print(f"  {what}: {result}")

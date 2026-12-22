"""ST-024. Counts identical sets of values in the paper's data file, then repeats its random forests with identical sets kept together.

Downloads the file and prints totals only. The forests need scikit-learn and take a minute or two."""

from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
import math, zipfile
from statistics import mean, median, stdev
from urllib.request import urlopen

SOURCES = ["https://pmc-oa-opendata.s3.amazonaws.com/PMC11139268.1/pone.0302977.s015.xlsx"]
SHA = "06dbcbff99b9147dcc32814799c6c31cbe8ed9c7433b4c3e1335e1fac33748e2"


def load():
    from openpyxl import load_workbook
    from defusedxml import ElementTree as ET

    for url in SOURCES:
        with urlopen(url, timeout=40) as response:
            b = response.read(8000000)
        if sha256(b).hexdigest() != SHA:
            raise ValueError("Source version changed")
    book = load_workbook(BytesIO(b), read_only=True, data_only=True)
    try:
        (sheet,) = book.worksheets
        assert (sheet.max_column, sheet.max_row) == (69, 298)
        data = list(sheet.values)[3:]
    finally:
        book.close()
    assert len(set(r[0] for r in data)) == 295
    assert all(
        len(r) == 69
        and all(isinstance(x, (int, float)) and math.isfinite(x) for x in r[2:])
        for r in data
    )
    with zipfile.ZipFile(BytesIO(b)) as z:
        rows = ET.fromstring(z.read("xl/worksheets/sheet1.xml")).findall(
            ".//{*}sheetData/{*}row"
        )[3:]
    assert len(rows) == len(data)
    raw = []
    for row, r in zip(rows, data):
        cells = row.findall("{*}c")[2:]
        assert len(cells) == 67 and not any(c.find("{*}f") is not None for c in cells)
        values = tuple(Decimal(c.findtext("{*}v")) for c in cells)
        assert tuple(map(float, values)) == r[2:]
        raw.append(values)
    for width in (50, 67):

        def partition(xs):
            groups = defaultdict(list)
            for i, x in enumerate(xs):
                groups[x[:width]].append(i)
            return list(groups.values())

        assert partition(raw) == partition([r[2:] for r in data])
    return [(r[1], r[2:]) for r in data]


def copies(rows):
    """How often each set of values occurs, by label."""
    found = defaultdict(Counter)
    for label, values in rows:
        found[values][label] += 1
    return found


def counts(data):
    metabolites = [(label, x[:50]) for label, x in data]
    yield f"{len(data)} people, {len(copies(metabolites))} different sets of metabolite values"
    for group in ("Control", "Non-severe", "Severe", "Critical"):
        some = [r for r in metabolites if r[0] == group]
        yield f"  {group}: {len(copies(some))} sets in {len(some)} people"
    ill = copies(r for r in metabolites if r[0] in ("Severe", "Critical"))
    yield (
        f"  severe and critical together: {len(ill)} sets in {sum(sum(c.values()) for c in ill.values())} people, "
        f"each at least {min(sum(c.values()) for c in ill.values())} times, {sum(len(c) > 1 for c in ill.values())} under both labels"
    )
    blood = defaultdict(set)
    for label, x in data:
        if label == "Non-severe":
            blood[x[:50]].add(x[50:])
    yield (
        f"  non-severe: {len(set().union(*blood.values()))} sets of blood results, "
        f"{sum(len(b) > 1 for b in blood.values())} of the {len(blood)} metabolite sets come with more than one"
    )
    once = {x[:50]: x for _, x in data}.values()
    for name, rows in (("with all rows", [x for _, x in data]), ("with each metabolite set once", once)):
        columns = list(zip(*rows))
        yield (
            f"scaling to mean 0 and standard deviation 1, {name}: a column is typically off by "
            f"{median(abs(mean(c)) for c in columns):.3f} and {median(abs(stdev(c) - 1) for c in columns):.3f}"
        )


def forest(rows, together, runs):
    """Accuracy of five-fold random forests, one value for each run. Together: no set of metabolite values is on both sides of a split."""
    import numpy as np
    from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
    from sklearn.ensemble import RandomForestClassifier

    X = np.asarray([x for _, x in rows])
    y = np.asarray([v for v, _ in rows])
    groups = np.unique(X[:, :50], axis=0, return_inverse=True)[1].ravel() if together else None
    scores = []
    for seed in range(runs):
        splitter = (StratifiedGroupKFold if together else StratifiedKFold)(n_splits=5, shuffle=True, random_state=seed)
        correct = 0
        for train, test in splitter.split(X, y, groups):
            if together:
                assert not set(groups[train]) & set(groups[test])
            model = RandomForestClassifier(n_estimators=150, max_features="sqrt", random_state=seed)
            model.fit(X[train], y[train])
            correct += int((model.predict(X[test]) == y[test]).sum())
        scores.append(correct / len(y))
    return scores


if __name__ == "__main__":
    data = load()
    print(*counts(data), sep="\n")
    print(f"always guessing the commoner label, severe against critical: {50 / 96:.2f}")
    line = "  {:45}{:9}{:14}{}".format
    print("accuracy of random forests")
    print(line("", "Table 2", "ours, by row", "ours, identical sets kept together"), flush=True)
    for name, labels, width, printed, runs in (
        ("severe against critical", ("Severe", "Critical"), 50, "0.92", 20),
        ("severe against critical, blood results added", ("Severe", "Critical"), 67, "0.92", 20),
        ("non-severe against severe", ("Non-severe", "Severe"), 50, "1", 5),
        ("control against non-severe", ("Control", "Non-severe"), 50, "1", 5),
        ("all four groups", ("Control", "Non-severe", "Severe", "Critical"), 50, "0.97", 5),
    ):
        rows = [(y, x[:width]) for y, x in data if y in labels]
        kept = forest(rows, True, runs)
        spread = f"{mean(kept):.2f} ({min(kept):.2f} to {max(kept):.2f} in {runs} runs)"
        print(line(name, printed, f"{mean(forest(rows, False, 5)):.2f}", spread), flush=True)

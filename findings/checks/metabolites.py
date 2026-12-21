"""Audit exact profile multiplicities and sensitivity to validation units. Aggregates only."""

from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
import json, math, sys, zipfile
from statistics import mean
from urllib.request import urlopen

SOURCES = [
    "https://pmc-oa-opendata.s3.amazonaws.com/PMC11139268.1/pone.0302977.s015.xlsx",
    "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0302977.s015",
]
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


def summary(rows):
    labels = defaultdict(Counter)
    for y, x in rows:
        labels[x][y] += 1
    n = len(rows)
    exposure = (
        sum(
            m * (1 - 0.1 ** (m - 1))
            for m in map(lambda l: sum(l.values()), labels.values())
        )
        / n
    )
    return dict(
        n=n,
        profiles=len(labels),
        mixed=sum(len(v) > 1 for v in labels.values()),
        multiplicities=dict(Counter(sum(v.values()) for v in labels.values())),
        mixed_counts=sorted(
            [dict(v) for v in labels.values() if len(v) > 1],
            key=lambda a: sorted(a.items()),
        ),
        maximum_correct=sum(max(v.values()) for v in labels.values()),
        expected_twin=exposure,
        random_label_lookup=(1 + exposure) / 2,
        sizes={
            y: dict(Counter(v[y] for v in labels.values() if v[y]))
            for y in sorted({y for y, x in rows})
        },
    )


def nearest(rows, group):
    scores = defaultdict(list)
    for i, (label, x) in enumerate(rows):
        distances = [
            (math.dist(x, w), y)
            for j, (y, w) in enumerate(rows)
            if j != i and not (group and x == w)
        ]
        d = min(z for z, y in distances)
        vote = mean(int(y == label) for z, y in distances if z == d)
        scores[label].append(float(vote > 0.5) + 0.5 * (vote == 0.5))
    return dict(
        accuracy=mean(sum(scores.values(), [])),
        balanced=mean(map(mean, scores.values())),
    )


def forest(rows, group, groups):
    import numpy as np
    from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
    from sklearn.ensemble import RandomForestClassifier

    X = np.asarray([x for _, x in rows])
    y = np.asarray([v for v, _ in rows])
    scores = []
    for seed in range(20):
        splitter = (StratifiedGroupKFold if group else StratifiedKFold)(
            n_splits=5, shuffle=True, random_state=seed
        )
        correct = 0
        for i, (train, test) in enumerate(
            splitter.split(X, y, groups if group else None)
        ):
            if group:
                assert not set(groups[train]) & set(groups[test])
            model = RandomForestClassifier(
                n_estimators=200,
                max_features="sqrt",
                random_state=100 * seed + i,
                n_jobs=1,
            )
            model.fit(X[train], y[train])
            correct += int((model.predict(X[test]) == y[test]).sum())
        scores.append(correct / len(y))
    return dict(mean=mean(scores), lo=min(scores), hi=max(scores))


if __name__ == "__main__":
    data = load()
    for width in (50, 67):
        rows = [(y, x[:width]) for y, x in data]
        binary = [(y, x) for y, x in rows if y in ("Critical", "Severe")]
        print(
            json.dumps(
                dict(
                    width=width,
                    all=summary(rows),
                    binary=summary(binary),
                    row=nearest(binary, False),
                    profile=nearest(binary, True),
                )
            ),
            flush=True,
        )
        if "--forest" in sys.argv:
            import numpy as np, sklearn

            groups = np.unique(
                np.array([x[:50] for y, x in binary]), axis=0, return_inverse=True
            )[1].ravel()
            print(
                json.dumps(
                    dict(
                        width=width,
                        sklearn=sklearn.__version__,
                        numpy=np.__version__,
                        row=forest(binary, False, groups),
                        profile=forest(binary, True, groups),
                    )
                ),
                flush=True,
            )

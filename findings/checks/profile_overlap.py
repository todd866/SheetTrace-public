"""ST-032. Counts the patients that stand in both the training and the test file, then tests the model on patients it has not seen.

Downloads four supplementary files and prints totals only. The forests need scikit-learn and take a minute or two."""

import csv, io, math, statistics
from hashlib import sha256
from urllib.request import urlopen

HASHES = {
    4: "ce731f940df8943de2ad06b68137a0093e2f3d5e1b4e438ed56858074f196a2a",
    6: "a5a1923219a5760535dd0c75af192f49cd87232a3a5c538a243f3b95a6663b6c",
    7: "f45fe6a8183aa965d2cbd313d7b76f95b2656e6cd48fec1cc1694db4a5f7c047",
    9: "7f1d8b5f9b875dc3a3dc6505963b00f01a715ed6d7ab48b5c94922b570527cd5",
}
COLS = (2, 3, 5, 7, 9, 10, 11, 12, 13, 14, 15)


def fetch(i):
    suffix = "r" if i == 9 else "csv"
    url = f"https://pmc-oa-opendata.s3.amazonaws.com/PMC7486830.1/peerj-08-9945-s{i:03d}.{suffix}"
    with urlopen(url, timeout=30) as r:
        b = r.read(500000)
    if sha256(b).hexdigest() != HASHES[i]:
        raise ValueError("source hash mismatch")
    return b.decode("utf-8-sig", errors="replace")


def read(i):
    reader = csv.reader(io.StringIO(fetch(i)))
    next(reader)
    return list(reader)


def profile(row):
    return tuple(map(float, row[:11]))


def audit(raw, train, test):
    medians = {
        i: statistics.median(float(r[i]) for r in raw if r[i] not in ("", "NA"))
        for i in COLS
    }
    original = {
        tuple(float(r[i]) if r[i] not in ("", "NA") else medians[i] for i in COLS)
        + (r[-1],)
        for r in raw
    }
    observed = {profile(r) + (r[11],) for r in train + test}
    if (
        len(original) != len(raw)
        or original != observed
        or len({z[:-1] for z in original}) != len(raw)
    ):
        raise ValueError("profile reconciliation failed")
    known = {profile(r) for r in train}
    out = {}
    for label in ["death", "survival"]:
        a = [r for r in train if r[11] == label]
        b = [r for r in test if r[11] == label]
        out[label] = dict(
            train=len(a),
            train_unique=len(set(map(profile, a))),
            test=len(b),
            test_unique=len(set(map(profile, b))),
            seen=sum(profile(r) in known for r in b),
        )
    positives = [float(r[12]) for r in test if r[11] == "death"]
    negatives = [float(r[12]) for r in test if r[11] == "survival"]
    out.update(
        reconciled_profiles=len(original),
        stored_correct=sum(r[11] == r[14] for r in test),
        stored_auc=sum((x > y) + 0.5 * (x == y) for x in positives for y in negatives)
        / (len(positives) * len(negatives)),
        membership_correct=sum(
            (profile(r) in known) == (r[11] == "death") for r in test
        ),
    )
    return out


def number(text):
    """Gaps, and one CD4 value with two decimal points, count as missing."""
    try:
        return float(text)
    except ValueError:
        return math.nan


def fair_test(raw):
    """Twenty runs each of three designs: the paper's, every patient on one side only, and the same with the predictors chosen again."""
    import numpy as np
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedKFold

    every = np.array([[number(v) for v in r[1:-1]] for r in raw])
    chosen = every[:, [i - 1 for i in COLS]]
    y = np.array([r[-1] == "death" for r in raw])
    seeds = range(1, 21)

    def forest(X, y, seed, trees=500, features=1):
        return RandomForestClassifier(trees, max_features=features, random_state=seed).fit(X, y)

    def fill(X, source):
        return np.where(np.isnan(X), np.nanmedian(source, axis=0), X)

    def copy_deaths(y, rng):
        return np.r_[np.arange(len(y)), rng.choice(np.flatnonzero(y), (~y).sum() - y.sum())]

    def copied_first(seed):
        rng = np.random.default_rng(seed)
        rows = copy_deaths(y, rng)
        X, z = fill(chosen, chosen)[rows], y[rows]
        test = np.r_[rng.permutation(np.flatnonzero(z))[:20], rng.permutation(np.flatnonzero(~z))[:20]]
        train = np.setdiff1d(np.arange(len(z)), test)
        return roc_auc_score(z[test], forest(X[train], z[train], seed).predict_proba(X[test])[:, 1])

    def kept_apart(seed, X, choose):
        scores = np.zeros(len(y))
        for fold, (train, test) in enumerate(StratifiedKFold(4, shuffle=True, random_state=seed).split(X, y)):
            rows = train[copy_deaths(y[train], np.random.default_rng(1000 * seed + fold))]
            A, B = fill(X[rows], X[train]), fill(X[test], X[train])
            if choose:
                best = np.argsort(-forest(A, y[rows], seed, 300, "sqrt").feature_importances_)[:11]
                A, B = A[:, best], B[:, best]
            scores[test] = forest(A, y[rows], 7 * seed + fold).predict_proba(B)[:, 1]
        return scores

    def spread(aucs, d=2):
        return f"AUC {statistics.median(aucs):.{d}f} ({min(aucs):.{d}f} to {max(aucs):.{d}f} in {len(aucs)} runs)"

    yield "copies made before the split, as in the paper's code: " + spread([copied_first(seed) for seed in seeds], 3)
    runs = [kept_apart(seed, chosen, False) for seed in seeds]
    yield "every patient on one side only: " + spread([roc_auc_score(y, s) for s in runs])
    # The paper's cut-off, 0.385 in Figure 2D, is a probability of survival.
    for cut, name in ((0.5, "cut-off 0.5"), (1 - 0.385, "the paper's own cut-off"), (0.3, "cut-off 0.3")):
        found, false = (statistics.median(int((s[group] >= cut).sum()) for s in runs) for group in (y, ~y))
        yield f"  {name}: {found:g} of {y.sum()} deaths found and {false:g} false alarms among {(~y).sum()} survivors in the middle run"
    yield "the same, predictors chosen again each time: " + spread([roc_auc_score(y, kept_apart(seed, every, True)) for seed in seeds])


def ratios(raw, column, limit):
    """Deaths at or above a limit against below it."""
    high = [r[-1] == "death" for r in raw if number(r[column]) >= limit]
    low = [r[-1] == "death" for r in raw if number(r[column]) < limit]
    a, n, c, m = sum(high), len(high), sum(low), len(low)

    def line(ratio, variance, d):
        low, high = (ratio * math.exp(z * variance ** 0.5) for z in (-1.96, 1.96))
        return f"{ratio:.{d}f} ({low:.{d}f} to {high:.{d}f})"

    return (
        f"{a} of {n} v {c} of {m} died, relative risk {line(a * m / (n * c), 1 / a - 1 / n + 1 / c - 1 / m, 2)}, "
        f"odds ratio {line(a * (m - c) / (c * (n - a)), 1 / a + 1 / (n - a) + 1 / c + 1 / (m - c), 1)}"
    )


if __name__ == "__main__":
    raw, train, test = map(read, [4, 6, 7])
    code = fetch(9)
    out = audit(raw, train, test)
    print(f"{len(raw)} patients, {len(train) + len(test)} rows: {len(train)} for training, {len(test)} for testing")
    for label, name in (("death", "deaths"), ("survival", "survivors")):
        x = out[label]
        print(f"{name}: {x['train']} training rows from {x['train_unique']} patients, {x['test']} test rows from {x['test_unique']} patients; {x['seen']} test rows have the same 11 values as a training row")
    print(f"AUC in the test file: {out['stored_auc']:.0%}")
    lines = [code.count("\n", 0, code.index(s)) + 1 for s in ("upSample(", "createDataPartition(")]
    print("R code: upSample in line {}, createDataPartition in line {}".format(*lines))
    print("myoglobin 80 or more:", ratios(raw, 14, 80))
    print("LDH 500 or more:", ratios(raw, 12, 500), flush=True)
    for line in fair_test(raw):
        print(line, flush=True)

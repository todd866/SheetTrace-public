"""ST-032. Aggregate checks of training membership. No individual output."""

import csv, io, json, statistics, sys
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


def validate(raw, train, test):
    import numpy as np
    import sklearn
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedKFold

    def model(seed):
        return RandomForestClassifier(
            n_estimators=300, max_features=1, random_state=seed, n_jobs=1
        )

    def metrics(y, scores):
        z = scores >= 0.5
        return dict(
            auc=float(roc_auc_score(y, scores)),
            sensitivity=float(z[y].mean()),
            specificity=float((~z[~y]).mean()),
            accuracy=float((z == y).mean()),
            detected=int(z[y].sum()),
        )

    m = model(3100).fit(list(map(profile, train)), [r[11] == "death" for r in train])
    supplied = metrics(
        np.array([r[11] == "death" for r in test]),
        m.predict_proba(list(map(profile, test)))[:, 1],
    )
    X = np.array(
        [[float(r[i]) if r[i] not in ("", "NA") else np.nan for i in COLS] for r in raw]
    )
    y = np.array([r[-1] == "death" for r in raw])
    runs = []
    for seed in range(3100, 3120):
        scores = np.full(len(y), np.nan)
        for j, (a, b) in enumerate(
            StratifiedKFold(4, shuffle=True, random_state=seed).split(X, y)
        ):
            rng = np.random.default_rng(seed * 10 + j)
            med = np.nanmedian(X[a], axis=0)
            ix = np.r_[
                a, rng.choice(a[y[a]], int((~y[a]).sum() - y[a].sum()), replace=True)
            ]
            if np.intersect1d(ix, b).size or y[b].sum() != 4:
                raise ValueError("fold mismatch")
            m = model(seed * 10 + j).fit(np.where(np.isnan(X[ix]), med, X[ix]), y[ix])
            scores[b] = m.predict_proba(np.where(np.isnan(X[b]), med, X[b]))[:, 1]
        runs.append(metrics(y, scores))
    return dict(
        sklearn=sklearn.__version__,
        numpy=np.__version__,
        supplied=supplied,
        baseline=float((~y).mean()),
        summary={
            k: [f([r[k] for r in runs]) for f in (min, statistics.median, max)]
            for k in runs[0]
        },
        runs=runs,
    )


if __name__ == "__main__":
    raw, train, test = map(read, [4, 6, 7])
    code = fetch(9)
    out = audit(raw, train, test)
    out["script_lines"] = {
        s: code.count("\n", 0, code.index(s)) + 1
        for s in ["na.roughfix(", "upSample(", "rfe(", "createDataPartition("]
    }
    if "--validate" in sys.argv:
        out["validation"] = validate(raw, train, test)
    print(json.dumps(out))

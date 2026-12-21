"""ST-058 to ST-060. Public SAV supplements only. No rows or identifiers emitted."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

SOURCES = {
    "dental": ("PMC8194414", "peerj-09-11584-s002.sav",
               "364213bf066b586b3e5c22af69f9024ed716a1107d47e8ba45bb36765d980437"),
    "teaching": ("PMC7997029", "pone.0248758.s001.sav",
                 "892b38681b02e71ae6fcdf4433bc6cf3f6cb943c66ced0a5fbf33f71f721894c"),
    "health": ("PMC7302485", "pone.0234850.s003.sav",
               "5767cbed1b61d8a73e08cf856953b59e5134a0939b15e59df68203e60d74a1fb"),
}


def labels_for(d):
    return d.groupby(list(d.columns), dropna=False, sort=False).ngroup().to_numpy()


def order(labels, lag, strata=None, repeats=2000):
    import numpy as np
    if not 0 < lag < len(labels):
        raise ValueError("invalid lag")
    def score(x):
        return int((x[lag:]==x[:-lag]).sum())
    groups = [np.arange(len(labels))] if strata is None else [
        np.flatnonzero(strata==v) for v in np.unique(strata)]
    rng = np.random.default_rng(5801)
    x = labels.copy()
    observed = score(x)
    null = []
    for _ in range(repeats):
        for g in groups:
            x[g] = rng.permutation(labels[g])
        null.append(score(x))
    return dict(observed=observed, comparisons=len(labels)-lag,
                shuffle_mean=float(np.mean(null)), shuffle_max=max(null))


def logistic(d):
    import numpy as np
    from scipy.special import expit
    from scipy.stats import norm
    x = np.column_stack([np.ones(len(d)), d.iloc[:,[79,80,81]].values])
    y = d.self2.to_numpy()
    b = np.zeros(x.shape[1])
    for _ in range(80):
        p = expit(x@b)
        cov = np.linalg.inv(x.T@(x*(p*(1-p))[:,None]))
        step = cov@x.T@(y-p)
        b += step
        if abs(step).max() < 1.e-10:
            break
    else:
        raise ValueError("fit did not converge")
    se = np.sqrt(cov.diagonal())
    return dict(events=int(y.sum()), coefficients=b[1:].round(6).tolist(),
                se=se[1:].round(6).tolist(), p=(2*norm.sf(abs(b[1:]/se[1:]))).round(6).tolist())


def odds(d):
    import pandas as pd
    from scipy.stats import fisher_exact
    result = []
    for j in [0,1,65,4,7,8]:
        counts = pd.crosstab(d.iloc[:,j],d.acceptance4).to_numpy()
        if counts.shape != (2,2):
            raise ValueError("unexpected table")
        result.append([round(float(x),6) for x in fisher_exact(counts)])
    return result


def audit(d, key):
    import numpy as np
    raw = d.drop(columns="no") if key=="health" else d
    labels = labels_for(raw)
    unique = d.loc[~raw.duplicated()]
    assert len(set(labels))==len(unique)
    out = dict(shape=d.shape, profiles=len(unique),
               multiplicity=dict(Counter(Counter(labels).values())))
    if key=="dental":
        out.update(equal=d.iloc[:160].reset_index(drop=True).equals(
            d.iloc[160:].reset_index(drop=True)), order=order(labels,160),
            empty=int(d.isna().all().sum()), clinical=int((d.clinicalnonclinical==1).sum()))
    elif key=="teaching":
        out.update(order=order(labels,25), crude=odds(d), one_per_profile=odds(unique),
                   varying=int((d.nunique()>1).sum()))
    else:
        age = d.iloc[:,2]
        out.update(serials=d.no.nunique(), age_ordered=age.is_monotonic_decreasing,
                   order=order(labels,1,age.to_numpy()), full=logistic(d),
                   one_per_profile=logistic(unique),
                   event_sizes=sorted(Counter(labels[d.self2.to_numpy()==1]).values()))
    return out


def verify(path, key):
    import pyreadstat
    if sha256(Path(path).read_bytes()).hexdigest() != SOURCES[key][2]:
        raise ValueError("wrong revision")
    frame,_=pyreadstat.read_sav(str(path),disable_datetime_conversion=True)
    return audit(frame,key)


if __name__=="__main__":
    print(verify(sys.argv[2],sys.argv[1]))

"""ST-063. Aggregate checks on the public ICU supplement. Requires pyreadstat, pandas, NumPy, SciPy."""
from hashlib import sha256
import json
import tempfile
import urllib.request

HASH = '3d5226e0354404e6400dd537222bc3baaec3c8eb8f27bbc17ffe7ba9e723cdfa'
URL = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC9514640.1/pone.0275131.s001.sav'
PREDICTORS = """Agecatanew triagescore complicationofCOVID19 pronepostion hxofpreviousadmission
DM hypertension cardiovasculardisease asthma delayICUadmission vasopressoruse PRcata
SPO2cata cr.cata platelatecata ALTCATANEW Hgbcata Na_basecata RBScata""".split()


def analyse(d):
    import numpy as np
    from scipy.special import expit
    from scipy.stats import norm

    group = d.groupby(list(d.columns), sort=False, dropna=False).ngroup().to_numpy()
    counts = np.bincount(group)
    matches = group[200:] == group[:-200]
    out = dict(rows=len(d), fields=len(d.columns), distinct=len(counts),
               equal_at_200=int(matches.sum()), prefix=int(np.logical_and.accumulate(matches).sum()),
               distinct_in_prefix=int(len(set(group[:37]))),
               collision_bits=float(-np.log2(np.sum((counts / len(d))**2))))
    for label, data in [('all', d), ('one_per_pattern', d.drop_duplicates())]:
        a = data[['early_mortality'] + PREDICTORS].to_numpy(dtype=float)
        if set(np.unique(a)) != {0, 1}:
            raise ValueError('expected binary variables')
        y = a[:, 0].copy()
        x = a.copy()
        x[:, 0] = 1
        b = np.zeros(x.shape[1])
        for _ in range(100):
            p = expit(x @ b)
            info = x.T @ (x * (p * (1-p))[:, None])
            delta = np.linalg.solve(info, x.T @ (y-p))
            b += delta
            if np.max(abs(delta)) < 1e-11:
                break
        else:
            raise ValueError('fit did not converge')
        j = PREDICTORS.index('cardiovasculardisease') + 1
        se = np.sqrt(np.linalg.inv(info)[j,j])
        out[label] = dict(early=int(y.sum()), late=int(len(y)-y.sum()),
                          cardiac_late_early=[int(x[y == v,j].sum()) for v in (0,1)],
                          design_rank=int(np.linalg.matrix_rank(x)),
                          cardiac_or=float(np.exp(b[j])),
                          wald95=np.exp(b[j]+np.array([-1,1])*1.96*se).tolist(),
                          p=float(2*norm.sf(abs(b[j]/se))))
    return out


if __name__ == '__main__':
    import pyreadstat
    with urllib.request.urlopen(URL, timeout=40) as response:
        content = response.read()
    if sha256(content).hexdigest() != HASH:
        raise ValueError('supplement changed')
    with tempfile.NamedTemporaryFile(suffix='.sav') as f:
        f.write(content)
        f.flush()
        frame, _ = pyreadstat.read_sav(f.name, disable_datetime_conversion=True)
        print(json.dumps(analyse(frame), indent=2))

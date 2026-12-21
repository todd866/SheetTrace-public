"""ST-064 through ST-066. Compare complete public profiles and test sensitivity of reported summaries."""
from collections import Counter
from itertools import groupby


def labels(d):
    return d.groupby(list(d.columns), sort=False, dropna=False).ngroup().to_numpy()


def audit(d):
    a = labels(d)
    n = len(a)
    counts = Counter(a)
    h = n // 2
    same = a[:h] == a[h:2*h]
    return dict(n=n, columns=len(d.columns), distinct=len(counts),
                odd=sum(x % 2 for x in counts.values()),
                adjacent=int((a[1:] == a[:-1]).sum()),
                half_equal=int(same.sum()) if n % 2 == 0 else None,
                half_run=max((sum(1 for _ in g) for v,g in groupby(same) if v),
                             default=0) if n % 2 == 0 else None)


FILES = {
    'survey': ('PMC10234543', 'pone.0286289.s005.sav',
               '5e20b3075b2b2c096047346c09ddce721eeb7f9b29ee5fd67f11f354cce28f99'),
    'anxiety': ('PMC11644838', 'pone.0264916.s001.sav',
                '952f793bd2fa20afd1b7d17ad880e8952c02be9d3df35c780c2c486498db536f'),
    'program': ('PMC9997991', 'pone.0282627.s001.sav',
                'b32ac443e7c70b1f0e17540342dc7c83856496373cf5a6070897d7c237072eed'),
}


def t_range():
    """Absolute pooled t bounds allowing rounding of both means and SDs."""
    from math import sqrt
    def se(e):
        return sqrt((204*(5.11+e)**2 + 219*(4.92+e)**2)/423*(1/205+1/220))
    return 2.77/se(.005), 2.79/se(-.005)


def bounds(strata):
    """Each cell supplies (program n, vaccinated, control n, vaccinated)."""
    from fractions import Fraction
    lo = hi = n = shared = 0
    for t, a, c, b in strata:
        if not (0 <= a <= t and 0 <= b <= c and t+c > 0):
            raise ValueError('invalid stratum')
        n += t+c
        if t and c:
            shared += t+c
            delta = (t+c)*(Fraction(a,t)-Fraction(b,c))
            lo += delta
            hi += delta
        elif t:
            lo += a-t
            hi += a
        else:
            lo -= b
            hi += c-b
    if not n:
        raise ValueError('no strata')
    return dict(shared=shared, lower=float(lo/n), upper=float(hi/n))


def support(d, fields):
    for _, g in d.groupby(fields,dropna=False):
        t = g.Group == 1
        y = g['COVID.vacc.post'] == 2
        yield tuple(int(v.sum()) for v in (t,t & y,~t,~t & y))


def analyse(key, d):
    from scipy.stats import f_oneway, ttest_ind
    import numpy as np
    result = audit(d)
    if key == 'survey':
        z = d.drop(columns=['Education', 'Residency', 'years.education'])
        groups = z.groupby(list(z), sort=False, dropna=False)
        if (groups.size() % 2).any():
            raise ValueError('odd pattern count')
        half = z.loc[groups.cumcount() % 2 == 0]
        def f(x):
            return float(f_oneway(*(g.hesitancy for _, g in x.groupby('pre.status'))).statistic)
        a = labels(d)
        result.update(projected=audit(z), f_all=f(d), f_half=f(half),
                      f_distinct=f(d.drop_duplicates()),
                      run34=max(sum(1 for _ in g) for v,g in groupby(a[34:] == a[:-34]) if v),
                      vaccination=d['COVID.vacc'].value_counts().sort_index().tolist())
    elif key == 'anxiety':
        a = d.to_numpy()
        result['different_items'] = int((a[:179,:40] != a[179:,:40]).sum())
        if d.isna().any().any():
            raise ValueError('missing values')
        for name in ('Obviousanxiety','Hiddenanxiety'):
            v = d[name].to_numpy()
            result[name] = dict(mean=float(v.mean()), sd=float(v.std(ddof=1)),
                                se=float(v.std(ddof=1)/np.sqrt(len(v))),
                                paired_se=float(v.reshape(2,179).mean(axis=0).std(ddof=1)/np.sqrt(179)))
    elif key == 'program':
        result['t_range'] = t_range()
        arms = [g for _,g in d.groupby('Group')]
        for var in ('age','hesitancy','hesitancy.post'):
            result[var] = dict(means=[float(g[var].mean()) for g in arms],
                               t=float(ttest_ind(*(g[var] for g in arms)).statistic))
        for var in ('pre.status','COVID.vacc.post','previous.infec','employment'):
            result[var] = [g[var].value_counts().sort_index().tolist() for g in arms]
        base = ['age','pre.status','employment','previous.infec','chronic.dis']
        for fields in (base[:2], base, base+['Education','years.education','Residency']):
            result['bounds_'+str(len(fields))] = bounds(support(d,fields))
    return result


if __name__ == '__main__':
    from hashlib import sha256
    import json
    import tempfile
    from urllib.request import urlopen
    import pyreadstat
    for key,(pmc,asset,digest) in FILES.items():
        with urlopen(f'https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{asset}',timeout=35) as r:
            b = r.read(16000001)
        if sha256(b).hexdigest() != digest:
            raise ValueError('file changed')
        with tempfile.NamedTemporaryFile(suffix='.sav') as f:
            f.write(b)
            f.flush()
            d,_ = pyreadstat.read_sav(f.name,disable_datetime_conversion=True)
            print(json.dumps([key, analyse(key,d)]),flush=True)

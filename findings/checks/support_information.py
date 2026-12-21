"""ST-066. Exact counts of possible group assignments with little common support."""
from collections import defaultdict
from math import comb, log2, fsum


def entropy(t, n):
    return -sum((j/n)*log2(j/n) for j in (t,n-t) if j)


def distribution(sizes, treated, cap):
    """Coefficient counts by supported row count, truncated above cap."""
    n = sum(sizes)
    if min(sizes) <= 0 or not 0 <= treated <= n or cap < 0:
        raise ValueError("invalid counts")
    left = n
    counts = {(0, 0): 1}
    for m in sorted(sizes, reverse=True):
        left -= m
        nxt = defaultdict(int)
        for (used, score), v in counts.items():
            low, high = max(0, treated-used-left), min(m, treated-used)
            choices = (0,m) if score+m > cap else range(low,high+1)
            for j in choices:
                if low <= j <= high:
                    gain = m if 0 < j < m else 0
                    nxt[used+j,score+gain] += v*comb(m,j)
        counts = nxt
    return {s:v for (u,s),v in counts.items() if u==treated}


def benchmark(blocks):
    """Each block fixes its group counts. Each cell gives (program count, total)."""
    cap = sum(m for block in blocks for j,m in block if 0 < j < m)
    total = sum(m for block in blocks for _,m in block)
    denom, hist = 1, {0:1}
    expected = null_entropy = actual_entropy = 0
    for block in blocks:
        if any(not 0 <= j <= m for j,m in block):
            raise ValueError("invalid cell")
        t = sum(j for j,_ in block)
        sizes = [m for _,m in block]
        n = sum(sizes)
        whole = comb(n,t)
        denom *= whole
        tail = distribution(sizes,t,cap)
        nxt = defaultdict(int)
        for a, x in hist.items():
            for b, y in tail.items():
                if a+b <= cap:
                    nxt[a+b] += x*y
        hist = nxt
        for j,m in block:
            expected += m*(1-(comb(t,m)+comb(n-t,m))/comb(n,m))
            actual_entropy += m*entropy(j,m)
            null_entropy += m*fsum(entropy(i,m)*comb(m,i)*comb(n-m,t-i)/whole
                                   for i in range(max(0,t-n+m),min(t,m)+1))
    t = sum(j for block in blocks for j,_ in block)
    return dict(shared=cap, expected=expected, fraction=sum(hist.values())/denom,
                bits=entropy(t,total)-actual_entropy/total,
                reference_bits=entropy(t,total)-null_entropy/total)


def compare(d, fields, fixed=()):
    blocks = defaultdict(list)
    for _, g in d.groupby(list(fields),dropna=False):
        key = tuple(g[col].iloc[0] for col in fixed)
        if any(g[col].nunique(dropna=False)!=1 for col in fixed):
            raise ValueError("conditioning variable splits a cell")
        blocks[key].append((int((g.Group==1).sum()),len(g)))
    return benchmark(list(blocks.values()))


def results(d):
    base = ['age','pre.status','employment','previous.infec','chronic.dis',
            'Education','years.education','Residency']
    if set(d.Group) != {1,2} or d[base+['Group']].isna().any().any():
        raise ValueError("check coding")
    for n in (2,5,8):
        for fixed in ([], ['pre.status'], base[:2]):
            if n == len(fixed):
                continue
            yield n, fixed, compare(d,base[:n],fixed)

def sensitivity(d):
    base = ['age','pre.status','employment','previous.infec','chronic.dis',
            'Education','years.education','Residency']
    for removed in [None,*base]:
        fields = [x for x in base if x != removed]
        g = d.groupby(fields,dropna=False).Group.agg(['size','nunique'])
        yield removed,len(g),int(sum(g['size']==1)),int(g.loc[g['nunique']==2,'size'].sum())
    yield 'distinct_full_rows',compare(d.drop_duplicates(),base)


if __name__ == '__main__':
    from hashlib import sha256
    from tempfile import NamedTemporaryFile
    from urllib.request import urlopen
    import pyreadstat
    from paired_surveys import FILES
    key,name,h = FILES['program']
    with urlopen(f'https://pmc-oa-opendata.s3.amazonaws.com/{key}.1/{name}',timeout=35) as r:
        b = r.read(16000001)
    if sha256(b).hexdigest() != h:
        raise ValueError('file changed')
    with NamedTemporaryFile(suffix='.sav') as f:
        f.write(b)
        f.flush()
        d,_ = pyreadstat.read_sav(f.name,disable_datetime_conversion=True)
        print(list(results(d)))
        print(list(sensitivity(d)))

"""ST-068. Pooled and collection-stratified checks of published scores."""
from collections import Counter
from math import comb, prod
from statistics import mean


def u2(g):
    return sum(2*(a>b)+(a==b) for a,p in g if p for b,q in g if not q)


def reference(g):
    """Counts for twice U under uniform status permutations within a group."""
    m = sum(p for _,p in g)
    counts = [Counter() for _ in range(m+1)]
    counts[0][0] = 1
    for x,_ in g:
        rank2 = 1 + sum(2*(y<x)+(y==x) for y,_ in g)
        for i in range(m,0,-1):
            for r,n in counts[i-1].items():
                counts[i][r+rank2] += n
    return {r-m*(m+1):v for r,v in counts[m].items()}


def conditional(groups):
    null = Counter({0:1})
    pairs = 0
    for g in groups:
        m = sum(p for _,p in g)
        pairs += m*(len(g)-m)
        tmp = Counter()
        for u,c in reference(g).items():
            for old,n in null.items():
                tmp[old+u] += c*n
        null = tmp
    actual = sum(u2(g) for g in groups)
    total = prod(comb(len(g),sum(p for _,p in g)) for g in groups)
    if total != sum(null.values()):
        raise ValueError('permutation count')
    extreme = sum(v for k,v in null.items() if abs(k-pairs)>=abs(actual-pairs))
    return dict(pairs=pairs, u=actual/2, extreme=extreme, assignments=total, p=extreme/total)


def check(data):
    from hashlib import sha256
    from io import BytesIO
    import openpyxl
    from scipy.stats import mannwhitneyu
    if sha256(data).hexdigest()!='817c9eecc91edbfedb3638b808232af193e37dbfd08be903444b48d0a219c112':
        raise ValueError('changed source')
    s = openpyxl.load_workbook(BytesIO(data),read_only=True,data_only=True).active
    rows = list(s.values)[2:]
    groups = [[(r[i+3],r[i+4]>.1106) for r in rows if r[i] is not None] for i in range(0,24,6)]
    a,b = [[x for g in groups for x,y in g if y==p] for p in (True,False)]
    test = mannwhitneyu(a,b,method='asymptotic',alternative='two-sided')
    return dict(collection_means=[mean(x for x,p in g) for g in groups],
                status_means=[mean(a),mean(b)], sizes=[len(a),len(b)],
                pairs=len(a)*len(b), u=float(test.statistic), p=float(test.pvalue),
                within=conditional(groups))


if __name__ == '__main__':
    from urllib.request import urlopen
    with urlopen('https://journals.plos.org/plosone/article/file?type=supplementary&id=info:doi/10.1371/journal.pone.0257016.s001',timeout=35) as f:
        print(check(f.read()))

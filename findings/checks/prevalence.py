from fractions import Fraction as F


def envelope(values):
    """Conservative prevalence limits. Require four rates on one unambiguous scale."""
    scale = {100 if v.endswith('%') or F(v.rstrip('%'))>1 else 1 for v in values}
    if len(scale)!=1:
        raise ValueError('mixed scale')
    den, = scale
    def bounds(s):
        x = s.rstrip('%')
        half = F(1,2*10**len(x.partition('.')[2]))
        lo,hi = (F(x)-half)/den,(F(x)+half)/den
        if not 0<lo<=hi<1:
            raise ValueError('endpoints')
        return lo,hi
    (a,A),(b,B),(c,C),(d,D) = map(bounds,values)
    # Disease odds from PPV and from NPV. Each bound permits its own rounding errors.
    lo = max(c*(1-B)/((1-c)*A),(1-D)*b/(D*(1-a)))
    hi = min(C*(1-b)/((1-C)*a),(1-d)*B/(d*(1-A)))
    return lo/(1+lo),hi/(1+hi)


UTAH = [
    ('95.0','28.5','7.5','98.9','72.8'),
    ('89.1','45.7','9.3','98.5','56.3'),
    ('80.6','62.8','12.1','98.1','39.8'),
    ('71.1','76.2','16.6','97.5','26.7'),
    ('60.9','84.1','20.6','97.0','18.7'),
    ('51.4','89.2','24.4','96.4','13.4'),
    ('41.4','92.8','28.2','95.9','9.4'),
    ('32.3','95.2','31.7','95.4','6.5'),
    ('25.0','97.0','36.1','94.9','4.4'),
    ('17.4','98.1','38.5','94.6','2.9'),
]


def disjoint(rows):
    intervals = [(i, *envelope(row[:4])) for i,row in enumerate(rows,3)]
    if any(a>b for _,a,b in intervals):
        raise ValueError('empty row envelope')
    result = []
    for i,a,b in sorted(intervals,key=lambda v:v[2]):
        if not result or a>result[-1][2]:
            result.append((i,a,b))
    return result


def utah_bounds(row):
    # Fraction of admissions = fraction flagged * PPV / sensitivity.
    a,_,c,_,f = [int(F(s)*10) for s in row]
    return (F((2*f-1)*(2*c-1),2000*(2*a+1)), F((2*f+1)*(2*c+1),2000*(2*a-1)))


if __name__ == '__main__':
    for i,a,b in disjoint(UTAH):
        print(i,float(a)*100,float(b)*100)
    for i in (3,6,11):
        print(i,[float(x)*100 for x in utah_bounds(UTAH[i-3])])

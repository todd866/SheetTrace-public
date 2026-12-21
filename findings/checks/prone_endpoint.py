"""Recompute the displayed intubation forest plot and omit its reference 28."""
if __package__:
    from .prone_overlap import analyze
    from .inspiration import pool
else:
    from prone_overlap import analyze
    from inspiration import pool

# Figure 3 in plot order. Events, total, comparator events, comparator total.
ROWS = [
    (70,205,79,195),(185,564,223,557),(5,126,6,122),(4,30,4,30),
    (2,15,1,15),(12,36,13,39),
    (9,21,4,17),(13,47,0,9),(22,55,60,144),(3,15,3,15),
    (10,45,12,30),(8,81,44,162),(13,25,4,40),(4,50,12,43),
    (8,25,19,23),(7,97,12,47),(6,10,5,10),(7,20,0,20),
    (39,114,32,422),(11,40,26,65),(4,40,200,339),(33,57,53,109),
    (109,505,130,322),(7,48,8,120),(1,18,2,11),(7,38,30,76),(8,23,4,37)
]


def sensitivity():
    for start in (0,14):
        for drop in (False,True):
            data = {i:r for i,r in enumerate(ROWS) if i>=start and not(drop and i==18)}
            result = analyze(data,pool)
            result.pop('weights')
            yield len(data),result


def feasible_icu():
    # Death or ICU: 39 and 124. Death: 23 and 102.
    # ICU equals ICU survivors plus those admitted who died.
    return [(x,60-x) for x in range(61) if 39-23<=x<=39 and 124-102<=60-x<=124]


def omissions():
    return [analyze({i:r for i,r in enumerate(ROWS) if i!=j},pool) for j in range(len(ROWS))]


if __name__ == '__main__':
    print('Smallest OR and Q after single omissions (zero-based indices)')
    for key in ('OR','Q'):
        print(key,min((x[key],i) for i,x in enumerate(omissions())))
    for n, result in sensitivity():
        print(n,result)
    print(min(feasible_icu()),max(feasible_icu()))

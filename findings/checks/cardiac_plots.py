"""ST-067. Published group counts transcribed from the two cardiac injury plots."""
from math import log, exp, sqrt

ROWS = [(10,6,21,64),(6,0,2,45),(11,4,15,261),(47,21,125,130),
        (25,27,26,31),(8,2,28,100),(94,25,175,254)]


def pool(rows):
    effects, weights = [], []
    for row in rows:
        a,b,c,d = [v + (0.5 if min(row)==0 else 0) for v in row]
        effects.append(log(a/(a+b)/(c/(c+d))))
        weights.append(1/(1/a-1/(a+b)+1/c-1/(c+d)))
    def average(w):
        return sum(v*x for v,x in zip(w,effects))/sum(w)
    mu = average(weights)
    q = sum(w*(x-mu)**2 for w,x in zip(weights,effects))
    df = len(rows)-1
    tau = max(0,(q-df)/(sum(weights)-sum(w*w for w in weights)/sum(weights)))
    random = [1/(1/w+tau) for w in weights]
    se = sqrt(1/sum(random))
    return dict(ratios=[round(exp(x),2) for x in effects],
                percent=[round(100*w/sum(random),2) for w in random],
                interval=[round(exp(average(random)+k*se),2) for k in (-1.96,0,1.96)],
                i2=round(100*max(0,1-df/q),1) if q else 0)


if __name__ == '__main__':
    print(pool(ROWS))

"""ST-061. Numerical reconstruction, not a claim about unpublished software."""
from math import sqrt
from statistics import NormalDist

Z = NormalDist().inv_cdf(.975)
MEANS = (.86,.79,.84,.99,.86,.949,.95,.95)
SD_OR_ZERO = (0,0,0,0,.027,.102,.07,0)
PLOT = ((.24,1.48),(.17,1.41),(.22,1.46),(.37,1.61),
        (.16,1.56),(.07,1.83),(.14,1.76),(.33,1.57))


def reconstruct():
    v = [x+.1 for x in SD_OR_ZERO]
    rows = [(round(m-Z*sqrt(s),2),round(m+Z*sqrt(s),2))
            for m,s in zip(MEANS,v)]
    weight = sum(1/s for s in v)
    mean = sum(m/s for m,s in zip(MEANS,v))/weight
    q = sum((m-mean)**2/s for m,s in zip(MEANS,v))
    return rows, [round(x,4) for x in
                  (mean,mean-Z/sqrt(weight),mean+Z/sqrt(weight),mean*sqrt(weight),q)]


if __name__ == "__main__":
    print(reconstruct())

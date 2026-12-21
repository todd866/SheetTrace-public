"""ST-081. Aggregate arithmetic only. No individual outcomes are inferred."""

from fractions import Fraction as F
from math import ceil
from hashlib import sha256
from urllib.request import urlopen

PMC = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10965409.1/"
NCT = "https://cdn.clinicaltrials.gov/large-docs/28/NCT04472728/"
FILES = {
    PMC
    + "PMC10965409.1.pdf": "61fef0c1aa9a528cbec9fba0018c297b6ba2f133d93eeba114ade6f55bce95bc",
    PMC
    + "mmc4.pdf": "4cb555b2c697693a6e7b68bfe0c3d5985148b287f273d325de271d9162322487",
    NCT
    + "SAP_001.pdf": "a9785d9c086dbe8a5a217e2a5f9d615f3bc7e07616fabd57b5c0194aa6ed32a3",
    NCT
    + "Prot_000.pdf": "3b766d5da47155edfbd9ca60d7667902aabf2736f34b877e5eb270daf4cdb871",
}

# Rows in treatment then placebo order, early then late versions within each.
# Arm size, observed first negative, observed first positive, mean first negative.
VERSIONS = [
    (67, 7, 53, "8.51"),
    (59, 10, 40, "11.34"),
    (59, 11, 44, "12.12"),
    (48, 15, 27, "15.74"),
]
ARMS = [(126, 17, 93, "19.85", "100.94"), (107, 26, 71, "27.86", "75.91")]


def minimum(observed, means):
    """Least count of binary additions. Each mean rounded separately, ties admitted."""
    low = high = F(0)
    for s in means:
        step = F(1, 2 * 10 ** len(s.partition(".")[2]))
        low += F(s) - step
        high += F(s) + step
    if high < observed:
        raise ValueError("a decrease cannot follow from additions alone")
    return max(0, ceil(low - observed))


def bounds():
    out = dict(primary=[], discharge=[], joint=[], version=[])
    for i, (n, a, b, neg, pos) in enumerate(ARMS):
        sub = VERSIONS[2 * i : 2 * i + 2]
        assert (n, a, b) == tuple(sum(row[j] for row in sub) for j in range(3))
        assert F(neg) == sum(F(t) for _, _, _, t in sub)
        out["primary"].append(minimum(a, [neg]))
        out["discharge"].append(minimum(b, [pos]))
        out["joint"].append(minimum(a + b, [neg, pos]))
        out["version"].extend(minimum(u, [t]) for _, u, _, t in sub)
    return out


def witness():
    # An aggregate construction only. For each version group distribute additions
    # over 100 hypothetical completed files without exceeding the group's capacity.
    # No claim about the number of imputations or sampling model used by the trial.
    missing = [5, 6, 3, 4]
    extra_positive = [340, 454, 180, 311]  # hundredths
    means = []
    for (n, a, b, neg), m, extra in zip(VERSIONS, missing, extra_positive):
        delta = (F(neg) - a) * 100
        assert delta.denominator == 1 and a + b + m <= n
        total = int(delta) + extra
        assert 0 <= total <= 100 * m
        # Contiguous slots allocated to negative, then positive, then neither.
        counts = []
        for j in range(100):
            slots = range(j * m, (j + 1) * m)
            x = sum(t < delta for t in slots)
            y = sum(delta <= t < total for t in slots)
            assert x + y <= m
            counts.append((a + x, b + y))
        means.append(tuple(F(sum(col), 100) for col in zip(*counts)))
        assert means[-1][0] == F(neg)
    for i, (_, _, _, neg, pos) in enumerate(ARMS):
        assert tuple(map(sum, zip(*means[2 * i : 2 * i + 2]))) == (F(neg), F(pos))
    return sum(missing)


if __name__ == "__main__":
    for url, digest in FILES.items():
        with urlopen(url, timeout=40) as r:
            if sha256(r.read(24000001)).hexdigest() != digest:
                raise ValueError("file changed " + url)
    print(bounds(), witness())

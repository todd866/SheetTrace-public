"""ST-097 to ST-099. Recover numerator sums and check binary univariate odds ratios."""

from fractions import Fraction
from hashlib import sha256
from urllib.request import urlopen
from xml.etree import ElementTree as ET
import re

if __package__:
    from .partitions import rows
else:
    from partitions import rows

FILES = {
    "PMC8106201": (
        "4fa60cfee97caec6e61ec4a70af7d9c46c6508172a55471db4e1ab767cc6e6ba",
        "1f7cc74def34942aafaf34820fa9289f5b6c16fc693071315ca0c80b0d2b1174",
    ),
    "PMC10641795": (
        "2f12e229d81e5c79d71dc97ebff3a4dc3da3ac828fde82ae27516635e1c5f1ad",
        "a057eb51a5e88935c86fe682aecd039fdc96efe2a6e144b28beb16aca729479d",
    ),
    "PMC8236060": (
        "a0af23ea2e851b225a6d131392a4144665d00e520d3793530cacd0dc85639303",
        "981da6e8e9413371f10b9c257a8382ba7218c85a12c468d9315717e9fa517ac3",
    ),
}


def source(k):
    for ext, h in zip(["pdf", "xml"], FILES[k]):
        with urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=45
        ) as r:
            data = r.read(20000001)
        if sha256(data).hexdigest() != h:
            raise ValueError(k)
    return ET.fromstring(data)


def nums(row):
    return [int(re.match(r"[0-9,]+", v)[0].replace(",", "")) for v in row]


def deaths(root):
    t = rows(root, 2)
    cvd, diabetes, both, dc, dd, db = [nums(t[i][1:9]) for i in (6, 9, 12, 24, 27, 30)]
    n = 318  # Results, page 1010
    return dict(
        cases=list(map(sum, (cvd, diabetes, both))),
        deaths=list(map(sum, (dc, dd, db))),
        union=sum(dc) + sum(dd) - sum(db),
        required=sum(dc) + sum(dd) - n,
        excess_by_age=[max(0, a - b) for a, b in zip(db, both)],
        impossible_cells=[
            i for i, (a, b, c) in enumerate(zip(dc, dd, db)) if c > min(a, b)
        ],
    )


def duration(root):
    a, b, c = [rows(root, i) for i in (1, 2, 3)]
    all_counts = nums([row[3] for row in a[3:9]])
    infected = nums([row[5] for row in b[1:7]])
    acute = nums([row[1] for row in b[1:7]])
    both, short, long = [nums(c[i][1:7]) for i in (9, 21, 24)]
    return dict(
        cohort=all_counts,
        infected=infected,
        acute=acute,
        joint=[both, short, long],
        need_overlap=[max(0, x + y - z) for x, y, z in zip(short, long, both)],
        complication_counts=nums(c[15][1:8]),
    )


def alloc(n, m, d):
    """Positive cells a,b,c,e with a+b=m and a+c=d."""
    if not (0 < m < n and 0 < d < n):
        raise ValueError("bad margins")
    for a in range(max(1, d + m - n + 1), min(d, m)):
        yield a, Fraction(a * (n - m - d + a), (m - a) * (d - a))


def matches(n, m, d, target):
    x = Fraction(target)
    return [
        (a, o)
        for a, q in alloc(n, m, d)
        for o in (q, 1 / q)
        if abs(x - o) <= Fraction(1, 200)
    ]


def loss_grid(n, d, contrasts, limit=30):
    """For each predictor retain every feasible (omitted, omitted deaths).
    Do not assume joint compatibility between predictor-specific 2x2 tables.
    """
    possible = {}
    for label, m, target, *_ in contrasts:
        t = Fraction(target)
        lo = 200 * t - 1
        hi = 200 * t + 1
        if lo.denominator != 1:
            raise ValueError("expected hundredths")
        lo, hi = int(lo), int(hi)
        options = set()
        for k in range(limit + 1):
            for j in range(max(0, k - (n - d)), min(k, d - 1) + 1):
                D = d - j
                N = n - k
                if D >= N:
                    continue
                for M in range(max(2, m - k), min(m, N - 2) + 1):
                    for a in range(max(1, D + M - N + 1), min(D, M)):
                        x = a * (N - M - D + a)
                        y = (M - a) * (D - a)
                        if lo * y <= 200 * x <= hi * y or lo * x <= 200 * y <= hi * x:
                            options.add((k, j))
                            break
                    if (k, j) in options:
                        break
        possible[label] = options
    return possible


def common_subsets(n, d, contrasts):
    # Prune using the three smallest groups, then test each survivor.
    ordered = sorted(contrasts, key=lambda c: c[1])
    grid = loss_grid(n, d, ordered[:3], n - 1)
    left = set.intersection(*grid.values())
    trace = [("three smallest", len(left), min(left, default=None))]
    for label, m, target, *_ in ordered[3:]:
        if not left:
            break
        left = {
            (k, j)
            for k, j in left
            if any(
                matches(n - k, M, d - j, target)
                for M in range(max(2, m - k), min(m, n - k - 2) + 1)
            )
        }
        trace.append((label, len(left), min(left, default=None)))
    return trace


def crude(root):
    t, u, v = [rows(root, i) for i in (2, 3, 5)]
    n = sum(nums(u[2][1:9]))
    d = sum(nums(u[17][2:10]))
    out = []
    for i, j in [(2, None), (9, 15), (11, 3)] + [(k, k - 7) for k in range(12, 20)]:
        m = sum(nums(u[3][2:10])) if j is None else sum(nums(t[j][1:9]))
        target = v[i][1].split()[0]
        nearest = min(
            (o for _, q in alloc(n, m, d) for o in (q, 1 / q)),
            key=lambda z: abs(z - Fraction(target)),
        )
        out.append((v[i][0], m, target, len(matches(n, m, d, target)), float(nearest)))
    options = loss_grid(n, d, out)
    common = set.intersection(*options.values())
    return dict(
        n=n,
        deaths=d,
        contrasts=out,
        minimum_omitted={k: min(v, default=None) for k, v in options.items()},
        first_common=min(common, default=None),
        subset_trace=common_subsets(n, d, out),
    )


if __name__ == "__main__":
    import json

    print(
        json.dumps(
            [f(source(k)) for k, f in zip(FILES, (deaths, duration, crude))], indent=2
        )
    )

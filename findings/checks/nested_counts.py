"""ST-097 to ST-099. Add up the printed counts and check the univariate odds ratios against every whole number of deaths."""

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
    groups = {
        name: (nums(t[i][1:9]), nums(t[j][1:9]))
        for name, i, j in (("cardiovascular disease", 6, 24), ("diabetes", 9, 27), ("both", 12, 30))
    }
    (_, heart), (_, sugar), (people, both) = groups.values()
    alone = sum(heart) + sum(sugar)
    print("ST-097. Deaths:", ", ".join(f"{sum(d)} with {name}" for name, (_, d) in groups.items()))
    print(f"  so at least {alone - sum(both)} deaths; the paper reports 318")  # Results, page 1010
    print(f"  to fit 318 deaths, at least {alone - 318} of the {sum(people)} patients with both would have had to die")
    for name, (patients, dead) in groups.items():
        more = [f"{d} of {n} at {band}" for band, n, d in zip(t[1], patients, dead) if d > n]
        print(f"  more deaths than patients, {name}:", ", ".join(more))


def duration(root):
    a, b, c = [rows(root, i) for i in (1, 2, 3)]
    both, acute, chronic, died = [nums(c[i][1:7]) for i in (9, 21, 24, 27)]
    print(f"ST-098. People with both illnesses: {sum(both)}")
    print(f"  with acute long COVID {sum(acute)}, with chronic {sum(chronic)}, together {sum(acute + chronic)}")
    print("  the same by age band:", ", ".join(f"{x + y} of {n}" for x, y, n in zip(acute, chronic, both)))
    print(f"  deaths of people with both illnesses and COVID-19: {sum(died)} of 585 ({sum(died) / 585:.0%})")  # Results, page 3
    print(f"  above 70: {nums(b[6][1:2])[0]} people with acute long COVID, {acute[5]} of them with both illnesses")
    print(f"  age 20-29: {nums(a[3][3:])[0]} participants, {nums(b[1][5:])[0]} of them infected")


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
    omitted = {k: min(v)[0] for k, v in loss_grid(n, d, out).items()}
    print(f"ST-099. {n} patients, {d} deaths. Table 4b, odds ratios for death against every possible number of deaths:")
    for name, m, target, hits, near in out:
        print(f"  {name}, {m} patients: printed {target}, nearest possible {near:.2f} (it fits only with at least {omitted[name]} left out)")
    print(f"  rows that some number of deaths can give: {sum(hits > 0 for *_, hits, _ in out)} of {len(out)}")


if __name__ == "__main__":
    for k, show in zip(FILES, (deaths, duration, crude)):
        show(source(k))

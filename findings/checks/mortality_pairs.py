"""ST-084 through ST-087. Aggregate checks only, using the archived PDF versions."""

from urllib.request import urlopen
from hashlib import sha256
from fractions import Fraction as F
from math import ceil, log, erfc, sqrt

if __package__:
    from .cox_events import information
else:
    from cox_events import information

DIGESTS = {
    "PMC11932954": "cef9fac1c986408dd54aca40452f2c3b713e7844a2005b83aac85c2f96bdf702",
    "PMC10083414": "c0e3de6ec675c598234e38dff43cc3f0d1b120a8ddc0cffaba9190224776c776",
    "PMC8313378": "3eb88e4110a6d62c263de26b985e43cadacd1eb31aa48bd3684786ec18058028",
    "PMC7835001": "bdf2d6b66de6b208e6339a77998a75e33ca7fd1b09b78574df57845970db7d29",
}


def contrast(x, y):
    return F(45 + x, 180) - F(38 + y, 156)


def followup():
    assert 252 - 72 == 180 and 214 - 58 == 156
    assert 45 + 56 == 101 and 55 - 38 == 17
    full = [180, 175, 79, 77, 72]
    matched = [83, 76, 56, 52, 51]
    other = [156, 122, 101, 92, 96]
    rest = [a - b for a, b in zip(full, matched)]
    possible = [contrast(x, y) for x in range(57) for y in range(18)]
    return dict(
        increase=other[4] - other[3],
        unmatched_increase=rest[1] - rest[0],
        scenarios=len(possible),
        min_pp=float(min(possible) * 100),
        max_pp=float(max(possible) * 100),
        confirmed_component_pp=float(contrast(0, 0) * 100),
        loss_component_pp=float(100 * (contrast(56, 17) - contrast(0, 0))),
    )


def p_max(x, l, h):
    # All point estimates used here are above 1 and printed to two places.
    return erfc(log(float(x) - 0.005) * sqrt(float(information(l, h)) / 2))


def widths():
    return [
        ceil(4 * information(l, h))
        for l, h in [
            ("0.75", "1.59"),
            ("0.951", "1"),
            ("0.585", "2.903"),
            ("0.75", "4.78"),
            ("1.29", "1.80"),
            ("1.19", "1.67"),
        ]
    ]


if __name__ == "__main__":
    for k, digest in DIGESTS.items():
        with urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.pdf", timeout=45
        ) as r:
            if sha256(r.read(24000001)).hexdigest() != digest:
                raise ValueError(k)
    print(followup(), widths())
    print(
        [
            p_max(*r)
            for r in [
                ("1.53", "1.29", "1.80"),
                ("1.41", "1.19", "1.67"),
                ("2.19", "1.53", "3.15"),
            ]
        ]
    )

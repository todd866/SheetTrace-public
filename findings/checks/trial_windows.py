"""Reconstruct aggregate Mantel-Haenszel forest plots and leave-one-report analyses."""

from math import exp, log, sqrt, erfc

Z = 1.95996398454


def pool(rows, random=True):
    # Event, total in group 1, then event, total in group 2.
    if not rows or any(not (0 < a < n and 0 < c < m) for a, n, c, m in rows):
        raise ValueError("requires positive cells")
    vals = []
    for a, n, c, m in rows:
        b, d, N = n - a, m - c, n + m
        vals.append(
            (
                a * d / N,
                b * c / N,
                (a + d) / N,
                (b + c) / N,
                log(a * d / (b * c)),
                1 / (1 / a + 1 / b + 1 / c + 1 / d),
            )
        )
    R, S, _, _, _, W = map(sum, zip(*vals))
    mu = log(R / S)
    q = sum(w * (v - mu) ** 2 for r, s, p, t, v, w in vals)
    if random:
        if len(rows) < 2:
            raise ValueError("need multiple rows")
        tau = max(0, (q - len(rows) + 1) / (W - sum(w * w for *_, w in vals) / W))
        weights = [1 / (1 / w + tau) for *_, w in vals]
        mu = sum(w * row[4] for w, row in zip(weights, vals)) / sum(weights)
        se = 1 / sqrt(sum(weights))
    else:
        weights = [v[1] for v in vals]
        tau = 0
        se = sqrt(
            sum(
                p * r / R**2 + (p * s + t * r) / (R * S) + t * s / S**2
                for r, s, p, t, v, w in vals
            )
            / 2
        )
    return dict(
        odds=exp(mu),
        low=exp(mu - Z * se),
        high=exp(mu + Z * se),
        q=q,
        tau2=tau,
        p=erfc(abs(mu / se) / sqrt(2)),
        weights=[100 * w / sum(weights) for w in weights],
        totals=list(map(sum, zip(*rows))),
    )


# Figure 3, put 90 and 30 day reports last.
DATA = {
    "VTE": [
        (33, 180, 38, 192),
        (21, 94, 14, 78),
        (58, 6754, 99, 8655),
        (11, 87, 6, 86),
        (9, 276, 10, 286),
        (9, 276, 10, 286),
    ],
    "Bleeding": [
        (6, 180, 6, 192),
        (14, 94, 4, 78),
        (3, 91, 4, 106),
        (160, 6754, 189, 8655),
        (2, 87, 2, 86),
        (7, 276, 4, 286),
        (7, 276, 4, 286),
    ],
    "Mortality": [
        (93, 180, 112, 192),
        (17, 94, 17, 78),
        (3, 91, 2, 106),
        (649, 6754, 381, 8655),
        (13, 87, 2, 86),
        (127, 276, 123, 286),
        (119, 276, 117, 286),
    ],
}


def variants(rows):
    return {
        name: pool(group)
        for name, group in [
            ("both", rows),
            ("90 only", rows[:-1]),
            ("30 only", rows[:-2] + rows[-1:]),
        ]
    }


HIP30 = [
    (7, 19, 9, 78),
    (9, 27, 24, 290),
    (4, 21, 3, 182),
    (25, 82, 35, 340),
    (2, 10, 9, 66),
    (6, 11, 2, 26),
    (30, 86, 36, 596),
    (37, 114, 21, 290),
    (4, 12, 3, 31),
    (7, 23, 6, 113),
    (17, 46, 9, 86),
    (5, 17, 3, 51),
    (11, 31, 6, 107),
    (11, 31, 6, 105),
]
HIPIN = [(2, 19, 3, 78), (6, 10, 1, 50), (7, 31, 1, 107), (7, 31, 1, 105)]
HIP9 = [
    (9, 31),
    (11, 31),
    (9, 27),
    (25, 82),
    (6, 10),
    (30, 86),
    (4, 12),
    (7, 23),
    (14, 32),
    (10, 20),
    (14, 34),
    (7, 19),
    (4, 21),
    (2, 10),
    (37, 114),
    (17, 46),
    (6, 11),
    (5, 17),
]


def prop(rows):
    w = [n**3 / (x * (n - x)) for x, n in rows]
    mu = sum(wi * x / n for wi, (x, n) in zip(w, rows)) / sum(w)
    dx = Z / sqrt(sum(w))
    return sum(x for x, n in rows), sum(n for x, n in rows), mu, mu - dx, mu + dx


def hip_results():
    return {
        name: [pool(r, random) for r in [rows, rows[:-1], rows[:-2] + rows[-1:]]]
        for name, rows, random in [
            ("30 days", HIP30, True),
            ("in hospital", HIPIN, False),
        ]
    }


# JTD Figure 3, severe subgroup. Last two are 90 and 30 days.
SEVERE = {
    "Mortality": [
        (199, 534, 200, 564),
        (18, 110, 22, 114),
        (2, 10, 5, 10),
        (10, 42, 14, 42),
        (13, 87, 18, 86),
        (25, 129, 31, 124),
        (127, 276, 123, 286),
        (119, 276, 117, 286),
    ],
    "Thrombosis": [
        (38, 530, 62, 559),
        (6, 110, 23, 114),
        (2, 10, 2, 10),
        (12, 87, 9, 86),
        (14, 129, 36, 124),
        (9, 276, 10, 286),
        (9, 276, 10, 286),
    ],
    "Bleeding": [
        (20, 529, 13, 562),
        (4, 110, 3, 114),
        (2, 10, 0, 10),
        (8, 87, 8, 86),
        (6, 129, 2, 124),
        (7, 276, 4, 286),
        (7, 276, 4, 286),
    ],
}


def rr(rows):
    R = S = V = 0
    for a, n, c, m in rows:
        if not (0 <= a <= n and 0 <= c <= m and n > 0 and m > 0):
            raise ValueError("bad counts")
        if a == c == 0 or (a == n and c == m):
            continue
        if min(a, n - a, c, m - c) == 0:
            a, n, c, m = a + 0.5, n + 1, c + 0.5, m + 1
        N = n + m
        R += a * m / N
        S += c * n / N
        V += ((a + c) * n * m - a * c * N) / N**2
    if R * S * V == 0:
        raise ValueError("no information")
    se = sqrt(V / (R * S))
    return dict(
        risk_ratio=R / S,
        low=R / S * exp(-Z * se),
        high=R / S * exp(Z * se),
        p=erfc(abs(log(R / S)) / (sqrt(2) * se)),
        totals=list(map(sum, zip(*rows))),
    )


def severe_variants(rows):
    return {
        name: rr(group)
        for name, group in [
            ("both", rows),
            ("90 only", rows[:-1]),
            ("30 only", rows[:-2] + rows[-1:]),
            ("without INSPIRATION", rows[:-2]),
            (
                "without intermediate labels",
                [r for r in rows[:-2] if r[1:4:2] != (87, 86)],
            ),
        ]
    }


def verify():
    from hashlib import sha256
    from urllib.request import urlopen

    for k, digest in {
        "PMC11026614": "abab7c24a455640f4d3c9f0ba11fc3de6091ea815b195e14f960f97848a716b7",
        "PMC11565368": "649498feae73aa62477243cc48f3e22656d26ccb029c5b545972605013ad8345",
        "PMC7926082": "379e0bc29107bb1c56a4522f52881d88356a4b794909c42335178e3e28d55339",
    }.items():
        with urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.pdf", timeout=45
        ) as r:
            if sha256(r.read(24000001)).hexdigest() != digest:
                raise ValueError(k)


if __name__ == "__main__":
    import json

    verify()
    print(
        json.dumps(
            dict(
                trial={k: variants(r) for k, r in DATA.items()},
                hip=hip_results(),
                severe={k: severe_variants(r) for k, r in SEVERE.items()},
                rates=[prop(HIP9), prop(HIP9[1:]), prop([(9, 17)] + HIP9[2:])],
            ),
            indent=2,
        )
    )

"""ST-027. Transcription of Figure 3C, intermediate then standard dose."""

from math import exp, log, sqrt
import json

FIGURE = {
    "Alrashed": (93, 180, 112, 192),
    "Bikdeli": (127, 276, 123, 286),
    "Gabara": (17, 94, 17, 78),
    "Munoz-Rivas": (3, 91, 2, 106),
    "Myers": (649, 6754, 381, 8655),
    "Perepu": (13, 87, 2, 86),
    "Sadeghipour": (119, 276, 117, 286),
}
DAY1 = (907, 6754, 968, 8655)
DETERIORATION = (649, 2010, 381, 1837)
PEREPU = (13, 87, 18, 86)


def pool(rows):
    """MH-centred Q and DL random effects for these nonzero cells."""
    effects, weights = [], []
    num = den = 0
    for a, n, c, m in rows.values():
        b, d = n - a, m - c
        if min(a, b, c, d) <= 0:
            raise ValueError("positive cells required")
        effects.append(log(a * d / (b * c)))
        weights.append(1 / (1 / a + 1 / b + 1 / c + 1 / d))
        num += a * d / (n + m)
        den += b * c / (n + m)
    q = sum(w * (e - log(num / den)) ** 2 for w, e in zip(weights, effects))
    scale = sum(weights) - sum(w * w for w in weights) / sum(weights)
    tau2 = max(0, (q - len(rows) + 1) / scale)
    random = [1 / (1 / w + tau2) for w in weights]
    mean = sum(w * e for w, e in zip(random, effects)) / sum(random)
    half = 1.959963984540054 / sqrt(sum(random))
    return dict(
        OR=exp(mean),
        lower=exp(mean - half),
        upper=exp(mean + half),
        Q=q,
        tau2=tau2,
        totals=list(map(sum, zip(*rows.values()))),
        weights={k: 100 * w / sum(random) for k, w in zip(rows, random)},
    )


def scenarios():
    trials = dict(FIGURE, Perepu=PEREPU)
    both = dict(trials, Myers=DAY1)
    return {
        "published": FIGURE,
        "30d only": {k: v for k, v in FIGURE.items() if k != "Bikdeli"},
        "90d only": {k: v for k, v in FIGURE.items() if k != "Sadeghipour"},
        "Perepu only": trials,
        "Myers only": dict(FIGURE, Myers=DAY1),
        "both changes": both,
        "both plus 30d only": {k: v for k, v in both.items() if k != "Bikdeli"},
        "both plus 90d only": {k: v for k, v in both.items() if k != "Sadeghipour"},
        "deterioration plus Perepu and 30d": {
            k: v for k, v in dict(trials, Myers=DETERIORATION).items() if k != "Bikdeli"
        },
    }


if __name__ == "__main__":
    print(json.dumps({k: pool(v) for k, v in scenarios().items()}, indent=2))

"""ST-038. Figure 7 and Figure 9 transcribed separately from the mortality plot."""

import json

if __package__:
    from .vitamin_panels import M, LOW, COHORT, pooled, split, contrast
else:
    from vitamin_panels import M, LOW, COHORT, pooled, split, contrast

ICU = {
    "Murai": (19, 119, 25, 118),
    "Mariani": (9, 115, 11, 103),
    "Cannata": (47, 274, 44, 269),
    "Castillo": (1, 50, 13, 26),
    "Cervero": (1, 41, 5, 44),
    "Gonen": (18, 163, 8, 151),
    "Sarhan": (24, 58, 38, 58),
    "Sabico": (2, 36, 3, 33),
    "DeNiet": (2, 21, 5, 22),
    "Fiore": (4, 58, 8, 58),
    "Nogues": (20, 447, 82, 391),
    "Elamir": (5, 25, 8, 25),
    "Maghbooli": (6, 53, 10, 53),
}
FIG9 = {
    "Murai": (19, 119, 25, 118),
    "Mariani": (9, 115, 11, 103),
    "Cannata": (47, 274, 44, 269),
    "Cervero": (1, 41, 5, 44),
    "Gonen": (18, 163, 8, 151),
    "Sarhan": (24, 58, 38, 58),
    "DeNiet": (22, 2, 21, 5),
    "Castillo": (0, 50, 2, 26),
    "Sabico": (1, 36, 0, 33),
    "Fiore": (3, 58, 11, 58),
    "Nogues": (21, 447, 62, 391),
    "Elamir": (0, 25, 3, 25),
    "Maghbooli": (3, 53, 5, 53),
}


def analyse(data):
    if any(not (0 <= a <= n and 0 <= b <= m) for a, n, b, m in data.values()):
        raise ValueError("Impossible event counts")
    pair = split(data, LOW)
    return dict(
        full=pooled(data), low=pair[0], high=pair[1], p=pair[2], ratio=contrast(pair)
    )


def report():
    published = {k: r for k, r in FIG9.items() if k != "DeNiet"}
    swap = {k: ICU[k] if k in LOW else r for k, r in published.items()}
    return dict(
        lower_rows={
            k: dict(matches_mortality=FIG9[k] == M[k], matches_icu=FIG9[k] == ICU[k])
            for k in FIG9
            if k in LOW
        },
        printed_totals=list(map(sum, zip(*FIG9.values()))),
        published_estimable=analyse(published),
        swap_low=analyse(swap),
        figure7=analyse(ICU),
        figure7_trials=analyse({k: r for k, r in ICU.items() if k not in COHORT}),
    )


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

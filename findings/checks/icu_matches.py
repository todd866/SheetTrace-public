"""Review-figure transcriptions. Totals include events. See ST-040."""

from collections import Counter
import json

if __package__:
    from .icu_endpoints import ICU, M, FIG9
    from .mortality_rows import iv, interval
else:
    from icu_endpoints import ICU, M, FIG9
    from mortality_rows import iv, interval

PRIMARY = {"Castillo", "Elamir", "Nogues", "Sabico"}
# Active events, active total, comparator events, comparator total.
# Figures with yes/no columns are converted to events/total.
PANELS = {
    "PMC10027755": {
        "Castillo": (1, 50, 13, 26),
        "Elamir": (5, 25, 8, 25),
        "Nogues": (20, 447, 82, 391),
    },
    "PMC10421164": {
        "Elamir": (5, 25, 8, 25),
        "Castillo": (1, 50, 13, 26),
        "Maghbooli": (6, 53, 10, 53),
    },
    "PMC11124475": {"Maghbooli": (6, 53, 10, 53)},
    "PMC11444563": {
        "Castillo": (1, 50, 13, 26),
        "Elamir": (5, 25, 8, 25),
        "Maghbooli": (6, 53, 10, 53),
        "Sabico": (2, 36, 3, 33),
    },
    "PMC11597733": {
        "Castillo": (1, 1 + 49, 13, 13 + 13),
        "Sabico": (2, 2 + 34, 3, 3 + 30),
        "Maghbooli": (6, 6 + 47, 10, 10 + 43),
        "Elamir": (5, 5 + 20, 8, 8 + 17),
        "Nogues": (20, 20 + 427, 82, 82 + 309),
        "Fiore": (4, 4 + 54, 8, 8 + 50),
    },
    "PMC11950963": {"Maghbooli": (6, 53, 10, 63)},
    "PMC8557713": {"Castillo": (1, 50, 13, 26)},
    "PMC9147949": {"Castillo": (1, 50, 13, 26), "Nogues": (20, 447, 82, 391)},
    "PMC9659578": {
        "Castillo": (1, 50, 13, 26),
        "Elamir": (5, 25, 8, 25),
        "Sabico": (2, 36, 3, 33),
    },
    "PMC9743115": {"Castillo": (1, 50, 13, 26), "Maghbooli": (11, 53, 10, 53)},
}


def classify(name, row):
    if row[1::2] != ICU[name][1::2]:
        return "different_denominators"
    if row == ICU[name]:
        return "icu"
    if row == M[name]:
        return "mortality"
    return "neither"


def audit(panels):
    counts = Counter()
    reviews = set()
    for paper, studies in panels.items():
        for name, row in studies.items():
            key = "primary" if name in PRIMARY else "secondary"
            result = classify(name, row)
            counts[key + "_" + result] += 1
            if key == "primary" and result != "different_denominators":
                reviews.add(paper)
    return dict(counts=counts, primary_reviews=len(reviews))


# Figure 2, ICU block only. Murai is the deficient subgroup.
PRINTED = [(1, 41, 5, 49), (6, 53, 10, 63), (11, 57, 9, 67), (2, 21, 5, 27)]
SOURCE = [(1, 41, 5, 44), (6, 53, 10, 53), (11, 57, 9, 58), (2, 21, 5, 22)]


def summary():
    return dict(
        controls=audit(PANELS),
        index={k: classify(k, FIG9[k]) for k in PRIMARY},
        added_events=[
            p[:3] == s[:3] and p[3] == s[2] + s[3]
            for p, s in zip(PRINTED, SOURCE, strict=True)
        ],
        printed=interval(iv(PRINTED)),
        source=interval(iv(SOURCE)),
    )


if __name__ == "__main__":
    print(json.dumps(summary(), indent=2, sort_keys=True))

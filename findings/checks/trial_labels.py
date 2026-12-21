"""ST-035. Trial-level data from the 2020 review's Figure 3."""

from math import exp, sqrt
import json


def rr(a, n, c, m):
    estimate = (a / n) / (c / m)
    width = 1.95996398454 * sqrt(1 / a - 1 / n + 1 / c - 1 / m)
    return [round(estimate * x, 2) for x in (1, exp(-width), exp(width))]


# Within each panel the figure lists Hu first and Yu second.
rows = {
    "overall": [(130, 142, 117, 142), (119, 147, 96, 147)],
    "ct": [(102, 147, 93, 148), (119, 142, 91, 142)],
    "aggravation": [(21, 147, 35, 148), (3, 142, 6, 142)],
}
hu = {
    "overall": (130, 142, 117, 142),
    "ct": (119, 142, 91, 142),
    "aggravation": (3, 142, 6, 142),
}


def trace():
    return {
        panel: {
            "hu_primary_row_label": ["Hu", "Yu"][pair.index(hu[panel])],
            "row_rr_ci": [rr(*r) for r in pair],
        }
        for panel, pair in rows.items()
    }


if __name__ == "__main__":
    print(json.dumps(trace(), indent=2))

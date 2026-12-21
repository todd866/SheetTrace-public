"""ST-041. Figures 4 and 3a of Hosseini et al., in printed order."""

import json

if __package__:
    from .vitamin_panels import pooled
else:
    from vitamin_panels import pooled

ICU = {
    "Lakkireddy": (4, 44, 5, 43),
    "Castillo": (1, 50, 13, 26),
    "Murai": (19, 119, 25, 118),
    "preprint": (30, 551, 80, 379),
    "Giannini": (8, 37, 19, 54),
    "Hernandez": (1, 19, 50, 197),
    "journal": (20, 447, 82, 391),
}
DEATH = {
    "Castillo": (0, 50, 2, 26),
    "Lakkireddy": (2, 44, 5, 43),
    "Murai": (9, 119, 6, 118),
    "preprint": (36, 551, 57, 379),
    "Guven": (9, 113, 9, 62),
    "Annweiler1": (2, 29, 10, 32),
    "Annweiler2": (3, 16, 10, 32),
    "Giannini": (11, 37, 11, 54),
    "AnnweilerFU": (16, 67, 13, 28),
    "Hernandez": (2, 19, 20, 197),
    "journal": (21, 447, 62, 391),
    "Alcala": (4, 79, 90, 458),
}


def analyse(data):
    trial_rows = dict(list(data.items())[:4])

    def scenario(remove):
        return {
            name: pooled({k: v for k, v in d.items() if k not in remove})
            for name, d in [("all", data), ("labelled_rct", trial_rows)]
        }

    return dict(
        published=scenario(set()),
        omit_preprint=scenario({"preprint"}),
        omit_both=scenario({"preprint", "Lakkireddy"}),
    )


if __name__ == "__main__":
    print(json.dumps(dict(icu=analyse(ICU), mortality=analyse(DEATH)), indent=2))

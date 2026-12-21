"""ST-045. Figure 2 as printed and leave-one-out comparisons."""

if __package__:
    from .vitamin_panels import pooled
else:
    from vitamin_panels import pooled

ROWS = dict(
    Li=(21, 115, 56, 247),
    Mehra=(54, 1326, 159, 2833),
    Mehta=(8, 211, 34, 1494),
    Meng=(0, 17, 1, 25),
    Richardson=(130, 413, 254, 953),
    Tao=(7, 19, 43, 168),
    Yang=(2, 43, 11, 83),
    Zhang=(7, 188, 92, 940),
)


def report():
    return {
        key: pooled({k: r for k, r in ROWS.items() if k != key})
        for key in ["printed", *ROWS]
    }


if __name__ == "__main__":
    for k, v in report().items():
        print(k, v["rr_ci"], v["q"], v["weights"].get("Mehra"))

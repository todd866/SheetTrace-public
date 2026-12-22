"""ST-054, table rows 3, 5 and 6. Univariate odds ratios with both limits, Table 3 of the two papers."""

# In order: white cells, lymphocytes, C-reactive protein, ferritin, procalcitonin, D-dimer, cough and IL-6.
# Integer thousandths preserve the precision of the two tables.
EARLY = [
    (1107, 1025, 1195), (1436, 1131, 1823), (1022, 1010, 1034), (1003, 1001, 1006),
    (1112, 1054, 1173), (2240, 1485, 3380), (292, 96, 890), (1013, 1004, 1022),
]
LATE = [
    (1107, 1025, 1195), (1436, 1131, 1823), (1022, 1010, 1034), (1003, 1001, 1006),
    (1112, 1054, 1173), (2240, 1485, 3380), (292, 96, 890), (1034, 1004, 1022),
]


def report():
    estimate, _, upper = (x / 1000 for x in LATE[-1])
    return [
        f"both papers: {sum(a == b for a, b in zip(EARLY, LATE, strict=True))} univariate odds ratios with identical limits",
        f"2025 paper, IL-6: odds ratio {estimate}, its own upper limit {upper}",
        f"2025 paper, kidney injury: 8 of 119 is {100 * 8 / 119:.2f}%",
    ]


if __name__ == "__main__":
    print(*report(), sep="\n")

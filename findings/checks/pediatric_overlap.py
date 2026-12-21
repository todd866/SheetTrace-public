"""ST-054. Compare aligned univariate ORs and both limits in Table 3."""
from fractions import Fraction

# In order WBC, lymphocytes, CRP, PCT, D-dimer, cough and IL-6.
# Integer thousandths preserve the precision of the two tables.
EARLY = [
    (1107, 1025, 1195), (1436, 1131, 1823), (1022, 1010, 1034),
    (1112, 1054, 1173), (2240, 1485, 3380), (292, 96, 890), (1013, 1004, 1022),
]
LATE = [
    (1107, 1025, 1195), (1436, 1131, 1823), (1022, 1010, 1034),
    (1112, 1054, 1173), (2240, 1485, 3380), (292, 96, 890), (1034, 1004, 1022),
]


def report():
    # A positive score for cough, predicting death. Ties get half credit.
    sensitivity = Fraction(5, 17)
    specificity = Fraction(102 - 60, 102)
    return {
        "equal": sum(a == b for a, b in zip(EARLY, LATE, strict=True)),
        "cough_or": round(float(Fraction(5 * 42, 12 * 60)), 3),
        "cough_auc": round(float((sensitivity + specificity) / 2), 3),
        "aki_percent": round(100 * (0 + 8) / (102 + 17), 2),
        "il6_gap_thousandths": LATE[-1][0] - LATE[-1][2],
    }


if __name__ == "__main__":
    print(report())

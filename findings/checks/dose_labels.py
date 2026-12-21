"""ST-049. Two versions of Table 5. Values follow the printed row labels."""

from math import exp, sqrt
from statistics import NormalDist

# Crude and adjusted odds ratios and confidence intervals
SURVEY = {
    1: (3.7, 1.34, 6.74, 1.75, 1.48, 2.16),
    2: (0.84, 0.77, 0.91, 0.60, 0.46, 0.77),
    3: (0.27, 0.08, 0.94, 0.47, 0.12, 1.81),
    4: None,
}
CLINICS = {
    0: (3.7, 1.34, 6.74, 1.75, 1.48, 2.16),
    1: (0.84, 0.77, 0.91, 0.60, 0.46, 0.77),
    2: (0.27, 0.08, 0.94, 0.47, 0.12, 1.81),
    3: None,
}
SURVEY_N = [(619, 80, 17), (35, 65, 12), (525, 2826, 91), (66, 1417, 139), (1, 11, 6)]
CLINICS_N = [718, 114, 620, 1624, 17]


def report():
    ref = sum(SURVEY_N[4])
    return dict(
        matches=[
            (i, j) for i, x in SURVEY.items() for j, y in CLINICS.items() if x == y
        ],
        clinic_total=sum(CLINICS_N),
        survey_total=sum(map(sum, SURVEY_N)),
        min_width=exp(2 * NormalDist().inv_cdf(0.975) * sqrt(4 / ref)),
        max_printed_width=(SURVEY[2][2] + 0.005) / (SURVEY[2][1] - 0.005),
    )


if __name__ == "__main__":
    print(report())

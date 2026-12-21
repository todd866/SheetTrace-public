import unittest
from findings.checks import raas, raas_influence as impact, retracted_weight as risk


class RAAS(unittest.TestCase):
    def test_totals_and_weights(self):
        r = raas.report()
        self.assertEqual(r["printed"]["weights"], [16.0, 22.9, 21.9, 19.4, 8.1, 11.6])
        self.assertEqual(r["printed"]["totals"], [69, 961, 182, 4072])
        for k in ["Li", "Gao"]:
            self.assertEqual(raas.PRINTED[k][3] - raas.SOURCE[k][3], raas.SOURCE[k][2])
        self.assertEqual(r["all_three"]["totals"], [68, 960, 182, 3997])
        self.assertEqual(
            [round(v, 2) for v in r["all_three"]["odds"]], [0.91, 0.41, 2.02]
        )

    def test_influence(self):
        for rows, expected, after in [
            (impact.HR, [0.55, 0.34, 0.90], [0.78, 0.59, 1.02]),
            (impact.SUBGROUP, [0.26, 0.19, 0.34], [0.32, 0.18, 0.58]),
            (impact.OR, [0.52, 0.35, 0.79], [0.57, 0.37, 0.87]),
        ]:
            for key, goal in [(None, expected), ("Mehra", after)]:
                self.assertEqual(
                    [round(x, 2) for x in impact.fit(rows, key)["estimate"]], goal
                )
        self.assertEqual(
            [k for k in impact.HR if impact.fit(impact.HR, k)["estimate"][2] >= 1],
            ["Mehra"],
        )
        self.assertEqual(impact.fit(impact.SUBGROUP)["weights"][0], 76.5)
        self.assertEqual(round(impact.fit(impact.HR)["q"], 2), 63.90)
        r = risk.report()
        self.assertEqual(r["printed"]["totals"], [229, 2332, 650, 6743])
        self.assertEqual([round(x, 2) for x in r["Mehra"]["rr_ci"]], [0.93, 0.64, 1.36])

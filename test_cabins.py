import unittest
from findings.checks.cabins import summary, lottery


class Cabins(unittest.TestCase):
    def test_lottery(self):
        self.assertEqual(lottery(5, 16), {"two_sided": 1, "lower_tail": 0.5})
        self.assertEqual(lottery(7, 7)["lower_tail"], 1)
        self.assertAlmostEqual(summary()["individual_Pearson_p"], 0.014, places=3)

    def test_forest(self):
        results = summary()
        for year, total, weight, effect in [
            ("2022", [29, 606, 61, 602], 27.3, 0.44),
            ("2024", [51, 1091, 91, 1039], 13.2, 0.45),
            ("2025", [54, 2389, 105, 2280], 14.4, 0.45),
        ]:
            r = results[year]
            self.assertEqual(r["totals"], total)
            self.assertEqual(round(r["zhao_weight"], 1), weight)
            self.assertEqual(round(r["estimate"], 2), effect)
            self.assertLess(r["estimate"], r["omit"])
            self.assertLess(r["omit"], 1)
            expected = {
                "2022": [0.27, 0.69, 0.29, 0.83],
                "2024": [0.31, 0.65, 0.31, 0.67],
                "2025": [0.33, 0.62, 0.34, 0.66],
            }
            self.assertEqual(
                [round(x, 2) for x in r["interval"] + r["omit_interval"]],
                expected[year],
            )

    def test_absolute(self):
        a = summary()
        for k in ["confirmed", "enrolled"]:
            self.assertEqual(round(a[k]["rr"], 2), 0.67)
        self.assertEqual(
            [round(v, 3) for v in a["confirmed"]["wald"]], [-41.839, 25.173]
        )
        self.assertGreater(a["confirmed"]["points"] / a["enrolled"]["points"], 3.9)


class TrialLabels(unittest.TestCase):
    def test_crosswalk(self):
        from findings.checks.trial_labels import trace

        result = trace()
        self.assertEqual(
            [r["hu_primary_row_label"] for r in result.values()], ["Hu", "Yu", "Yu"]
        )
        self.assertEqual(
            result["aggravation"]["row_rr_ci"], [[0.60, 0.37, 0.99], [0.50, 0.13, 1.96]]
        )
        self.assertEqual(
            result["ct"]["row_rr_ci"], [[1.10, 0.94, 1.30], [1.31, 1.13, 1.51]]
        )

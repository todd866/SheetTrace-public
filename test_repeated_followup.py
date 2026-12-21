import unittest
from findings.checks.repeated_followup import report, MORT
from findings.checks.survival_counts import bounds


class Followup(unittest.TestCase):
    def test_reproduction(self):
        r = report()
        for key, expected in {
            "icu": [0.73, 0.57, 0.95],
            "age": [0.55, 0.37, 0.79],
            "death": [0.85, 0.72, 1.00],
            "deficient": [0.79, 0.64, 0.98],
        }.items():
            self.assertEqual([round(x, 2) for x in r[key]["estimate"]], expected)
        self.assertEqual(r["death"]["weights"][-3:], [4.4, 13.2, 21.9])
        for day in ("14", "28", "60"):
            self.assertEqual(r[day]["nominal"], 645)
            self.assertGreater(r[day]["estimate"][2], 1)

    def test_counts(self):
        b = bounds()
        self.assertEqual(MORT[-1], (75 - 45, 75, 77 - 38, 77))
        self.assertEqual(b["observed"], (16, 61, 26, 64))
        self.assertEqual(b["missing"], (14, 13))
        self.assertEqual(b["completions"], 210)
        self.assertAlmostEqual(b["difference"][0], 16/75 - 39/77)
        self.assertAlmostEqual(b["difference"][1], 30/75 - 26/77)
        self.assertEqual(b["below_one"], 113)

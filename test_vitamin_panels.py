import unittest
from findings.checks.vitamin_panels import M, M6, T, T18, report


class Panels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = report()

    def test_figures(self):
        for name, totals, ci, q in [
            ("main", [218, 1946, 359, 2169], [0.72, 0.54, 0.94], 39.53),
            ("fig6", [242, 1923, 392, 2147], [0.72, 0.57, 0.90], 35.48),
            ("intubation", [144, 839, 172, 1156], [0.78, 0.56, 1.08], 22.67),
            ("fig18", [114, 866, 141, 1560], [0.82, 0.55, 1.24], 24.39),
        ]:
            panel = self.r[name]
            self.assertEqual(panel["totals"], totals)
            self.assertEqual([round(x, 2) for x in panel["rr_ci"]], ci)
            self.assertEqual(round(panel["q"], 2), q)
        self.assertEqual(len(set(M.values())), 19)
        self.assertEqual(len(set(M6.values())), 16)
        self.assertEqual(len(set(T.values())), 10)
        self.assertEqual(len(set(T18.values())), 9)

    def test_dose(self):
        low, high, p = self.r["dose"]
        self.assertEqual(low["totals"], [32, 748, 173, 1044])
        self.assertEqual(high["totals"], [186, 1198, 186, 1125])
        self.assertAlmostEqual(
            (low["mu"] - high["mu"]) ** 2 / (low["se"] ** 2 + high["se"] ** 2),
            24.06,
            places=2,
        )
        self.assertLess(p, 0.000001)
        self.assertEqual(
            [round(v, 2) for v in self.r["ratio_full"]], [0.35, 0.23, 0.54]
        )
        self.assertEqual(
            [round(v, 2) for v in self.r["ratio_trials"]], [0.55, 0.18, 1.64]
        )
        self.assertAlmostEqual(self.r["cohort_weight_low"], 87.7914, places=4)
        self.assertLess(max(self.r["omit_each_cohort"].values()), 0.003)
        self.assertLess(self.r["fiore_high"][2], 0.00001)

    def test_trials(self):
        low, high, p = self.r["trials"]
        self.assertEqual((low["n"], high["n"]), (4, 10))
        self.assertEqual(low["totals"], [4, 164, 10, 137])
        self.assertAlmostEqual(p, 0.281167, places=6)
        self.assertAlmostEqual(self.r["trials_no_cc"][2], 0.12741, places=5)
        self.assertAlmostEqual(self.r["fig6_split"][2], 0.999639, places=6)

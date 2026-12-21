import unittest
from findings.checks.trial_windows import (
    DATA,
    SEVERE,
    variants,
    severe_variants,
    hip_results,
    prop,
    HIP9,
    pool,
    rr,
)


class TrialWindows(unittest.TestCase):
    def test_first_review(self):
        for name, estimate, lo, hi, q, total in [
            ("VTE", 0.89, 0.70, 1.12, 4.25, [141, 7667, 177, 9583]),
            ("Bleeding", 1.15, 0.94, 1.40, 4.62, [199, 7758, 213, 9689]),
            ("Mortality", 1.34, 0.83, 2.17, 54.63, [1021, 7758, 754, 9689]),
        ]:
            cases = variants(DATA[name])
            v = cases["both"]
            self.assertEqual(
                [round(v[k], 2) for k in ["odds", "low", "high", "q"]],
                [estimate, lo, hi, q],
            )
            self.assertEqual(v["totals"], total)
            if name != "Mortality":
                self.assertEqual(cases["90 only"], cases["30 only"])
            else:
                self.assertEqual([round(w, 1) for w in v["weights"][-2:]], [18.4, 18.4])

    def test_second_review(self):
        for k, result in [
            ("Mortality", [1, 0.91, 1.11]),
            ("Thrombosis", [0.61, 0.47, 0.78]),
            ("Bleeding", [1.63, 1.07, 2.47]),
        ]:
            d = severe_variants(SEVERE[k])
            self.assertEqual(
                [round(d["both"][i], 2) for i in ("risk_ratio", "low", "high")], result
            )
            self.assertEqual(
                sum(d["both"]["totals"][1::2]) - sum(d["90 only"]["totals"][1::2]), 562
            )
            self.assertEqual(
                sum(d["both"]["totals"][1::2])
                - sum(d["without intermediate labels"]["totals"][1::2]),
                1297,
            )
        self.assertEqual(
            severe_variants(SEVERE["Mortality"])["30 only"]["totals"],
            [386, 1188, 407, 1226],
        )

    def test_hip(self):
        a = hip_results()
        self.assertEqual(
            [round(v["odds"], 2) for v in a["30 days"]], [6.09, 5.97, 5.96]
        )
        self.assertEqual(
            [round(v["odds"], 2) for v in a["in hospital"]], [18.22, 15.43, 15.35]
        )
        self.assertEqual(prop(HIP9)[:2], (217, 626))
        self.assertAlmostEqual(prop(HIP9)[2], 0.341, places=3)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            pool([(1, 1, 1, 3)])
        with self.assertRaises(ValueError):
            rr([(1, 3, 5, 4)])
        with self.assertRaises(ValueError):
            rr([(0, 3, 0, 3)])

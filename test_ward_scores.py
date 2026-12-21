import unittest
from findings.checks.ward_scores import test_range as calculate_range, check


class Scores(unittest.TestCase):
    def test_different_precision(self):
        lo, hi = calculate_range("91.27(10.80)", "82.50(9.9)")
        self.assertLess(lo, -3.276)
        self.assertGreater(hi, -3.276)

    def test_reversal(self):
        lo, hi = calculate_range("40.77(7.80)", "30.07(7.70)")
        self.assertTrue(-5.36 < lo < hi < -5.33)
        self.assertEqual(calculate_range("30.07(7.70)", "40.77(7.80)"), (-hi, -lo))

    def test_tie(self):
        lo, hi = calculate_range("3.00(1.00)", "3.00(1.00)")
        self.assertTrue(lo < 0 < hi)

    def test_changed(self):
        with self.assertRaises(ValueError):
            check(b"updated source")

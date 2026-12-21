import unittest
from findings.checks.burnout import bounds


class Burnout(unittest.TestCase):
    def test_printed_model(self):
        b = bounds(180,"-0.42","-0.20","0.332","0.313","-5.88")
        self.assertTrue(b["exceeds_n_bound"] and b["exceeds_adjusted_bound"])
        self.assertAlmostEqual(b["maximum_from_n"], 5.40425646)
        self.assertAlmostEqual(b["maximum_from_adjusted"], 4.47989335)

    def test_orthogonal_model(self):
        # 75 residual df, independent standardized predictors, residual fraction .75.
        b = bounds(78,"0.30","0.40","0.250","0.230","3.00")
        self.assertFalse(b["exceeds_n_bound"] or b["exceeds_adjusted_bound"])

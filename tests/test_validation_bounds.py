import unittest
from fractions import Fraction as Q
from findings.checks.validation_bounds import bounds


class Validation(unittest.TestCase):
    def test_order(self):
        b = bounds(*map(Q, [".9241", ".9112", ".9397", ".9252"]))
        self.assertLess(b["death_max"], b["reported_min"])
        self.assertLess(b["reported_max"], b["survival_min"])

    def test_guard(self):
        with self.assertRaises(ValueError):
            bounds(*map(Q, [".9241", ".9112", ".9397", ".9000"]))

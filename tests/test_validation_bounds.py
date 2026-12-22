import unittest
from fractions import Fraction as Q
from findings.checks.validation_bounds import bounds, possible_count


class Validation(unittest.TestCase):
    def test_order(self):
        b = bounds(*map(Q, [".9241", ".9112", ".9397", ".9252"]))
        self.assertLess(b["death_max"], b["reported_min"])
        self.assertLess(b["reported_max"], b["survival_min"])

    def test_guard(self):
        with self.assertRaises(ValueError):
            bounds(*map(Q, [".9241", ".9112", ".9397", ".9000"]))

    def test_counts(self):
        self.assertTrue(possible_count(10000, Q(".9241")))
        self.assertFalse(possible_count(4790, Q(".9241")))

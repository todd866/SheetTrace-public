import unittest
from findings.checks.lsalt import analysis


class Lsalt(unittest.TestCase):
    def test_sign_and_percentages(self):
        days, swapped, outcome = analysis()
        self.assertIn("1.9 (-2.6 to 6.4)", days)
        self.assertTrue(swapped.endswith(" -1.9"))
        self.assertIn("27 of 31 is 87.1%, 28 of 31 is 90.3%", outcome)

from unittest import TestCase
from findings.checks.periods import check
from fractions import Fraction


class Contacts(TestCase):
    def test_direction(self):
        self.assertEqual(check(), (Fraction(268, 387), Fraction(893, 368)))

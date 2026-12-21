import unittest
from fractions import Fraction
from findings.checks.conditioning import stats


class Orientation(unittest.TestCase):
    def test_diabetes(self):
        s = stats(19,111,80,1380)
        self.assertEqual(s,stats(19,80,111,1380))
        self.assertEqual(s[0],Fraction(437,148))
        self.assertNotEqual(Fraction(19,130),Fraction(19,99))

    def test_null(self):
        self.assertEqual(stats(1,1,1,1),(1,0,Fraction(1,3)))

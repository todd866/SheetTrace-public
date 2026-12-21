from evaluation.rounding_window import window, summary
from fractions import Fraction as F
import unittest


class Rounding(unittest.TestCase):
    def test_both_ties_allowed(self):
        self.assertEqual(window([(3,1),(3,2)]),(F(1,2),F(1,2)))
        self.assertIsNone(window([(4,1),(4,3)]))

    def test_search(self):
        for a in range(1,17):
            for b in range(a+2):
                expected=[k for k in range(101) if abs(k*a-100*b)<=50]
                self.assertEqual(summary([(a,b)])["whole_percent"],expected)
        self.assertEqual(summary([(10000,9900),(10001,9901)])["whole_percent"],[99])

    def test_errors(self):
        for xs in ([],[(0,1)],[(1,-1)],[(3.4,1)]):
            with self.assertRaises(ValueError):
                window(xs)

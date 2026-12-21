import unittest
from findings.checks.diabetes_pair import compatible,tests


class DiabetesPair(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual(compatible((6,37,19,1)),[7])
        self.assertEqual(compatible((48,122,39,1)),[47,48])
        self.assertEqual(compatible((48,122,459,10)),[56])

    def test_both_readings(self):
        self.assertAlmostEqual(tests(6,48,37,122)[1],.0092650344674)
        self.assertGreater(min(p for y in (47,48) for p in tests(7,y,37,122)),.022)

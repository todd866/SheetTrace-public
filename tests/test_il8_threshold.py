import unittest
from findings.checks.il8_threshold import tests


class ThresholdTests(unittest.TestCase):
    def test_observed(self):
        for actual, expected in zip(tests(14, 2), (0.05702633, 0.03085641, 0.07508247)):
            self.assertAlmostEqual(actual, expected)
        self.assertEqual(tests(14, 2), tests(9, 8))

    def test_small(self):
        self.assertAlmostEqual(tests(0, 2, 2, 2)[0], 1/3)
        self.assertEqual(tests(1, 1, 2, 2), (1, 1, 1))
        with self.assertRaises(ValueError):
            tests(0, 0)

    def test_grid(self):
        results = [tests(x, y) for x in range(24) for y in range(11)
                   if 0 < x+y < 33]
        self.assertEqual(len(results), 262)
        self.assertTrue(all(abs(p-.453) > .0005 for row in results for p in row))

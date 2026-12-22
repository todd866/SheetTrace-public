from findings.checks.troponin import curve, fisher, number
import unittest


class Stripes(unittest.TestCase):
    def test_number(self):
        self.assertEqual([number(x) for x in ("4", 4, "1,5", "< 2")], [4, 4, 1.5, "< 2"])

    def test_fisher(self):
        self.assertAlmostEqual(fisher(116, 438, 75, 388), 0.01646869282992877)
        self.assertEqual(fisher(1, 2, 1, 2), 1)

    def test_rank_tie(self):
        rows = [[0] * 19 + [2, 1], [0] * 19 + [2, 0]]
        self.assertEqual(curve(rows, 20, 2), (0.5, 100, 0))

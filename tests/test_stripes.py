from findings.checks.troponin import repeated, fisher, choices, auc
from itertools import product
import unittest


class Stripes(unittest.TestCase):
    def test_raw_types(self):
        self.assertEqual(repeated([("4",), (4,)], 1, 1), (0, 0))

    def test_range(self):
        rows = [(0, 0), (0, 1), (1, 0), (1, 1), (0, 1), (1, 1)]
        ps = [fisher([(1 + i, 2), (1 + j, 2)]) for i, j in product([0, 1], repeat=2)]
        self.assertEqual(choices(rows, 2, 0), [min(ps), max(ps)])
        self.assertAlmostEqual(fisher([(116, 438), (75, 388)]), 0.01646869282992877)

    def test_rank_tie(self):
        rows = [[1] + [0] * 18 + [2], [0] + [0] * 18 + [2]]
        self.assertEqual(auc(rows, 0, 2)["auc"], 0.5)

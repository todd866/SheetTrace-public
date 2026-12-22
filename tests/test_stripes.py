from evaluation.stripes import number, detect
from findings.checks.troponin import repeated, fisher, choices, auc
from random import Random
from itertools import product
import unittest


class Stripes(unittest.TestCase):
    def test_shuffled_and_static(self):
        rng = Random(386)
        x = [list(range(48)) * 2 for _ in range(5)]
        rng.shuffle(x[4])

        def run():
            return detect(
                {j: dict(reversed(list(enumerate(v)))) for j, v in enumerate(x)}
            )

        self.assertEqual(run(), dict(length=48, lag=48, ncols=4, cols=[0, 1, 2, 3]))
        for v in x:
            rng.shuffle(v)
        self.assertIsNone(run())
        self.assertIsNone(
            detect({j: {i: i % 4 for i in range(100)} for j in range(10)})
        )

    def test_not_disjoint_or_missing(self):
        self.assertIsNone(detect({j: {i: i % 10 for i in range(20)} for j in range(4)}))
        self.assertIsNone(
            detect({j: {i: i % 15 for i in range(30) if i != 7} for j in range(4)})
        )
        self.assertEqual(number("1,3"), 1.3)
        self.assertIsNone(number("3,000.00"))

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

    def test_repeated_panel_axis(self):
        labels = {j: dict(enumerate(list(range(35)) * 2)) for j in range(4)}
        self.assertIsNotNone(detect(labels))
        self.assertIsNone(detect(labels, distinct=True))
        distinct = {
            j: {i: v * (j + 1) for i, v in col.items()} for j, col in labels.items()
        }
        self.assertEqual(detect(distinct, distinct=True)["length"], 35)

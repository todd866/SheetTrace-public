import unittest
from findings.checks.five_events import ranking, reconstruct
from statistics import variance
from math import sqrt


class Validation(unittest.TestCase):
    def test_pairwise(self):
        for xs in [[0, 1, 1, 1, 55], [1, 11, 12, 12, 22]]:
            matrix = [[float(i >= k) for i in range(415)] for k in xs]
            event = [sum(row) / 415 for row in matrix]
            stable = [sum(col) / 5 for col in zip(*matrix)]
            auc, se = ranking(xs)
            self.assertAlmostEqual(auc, 2017 / 2075)
            self.assertAlmostEqual(
                se, sqrt(variance(event) / 5 + variance(stable) / 415)
            )

    def test_incompatible(self):
        t = [
            [],
            ["Cutoff value > 12"],
            ["", "", "Sensitivity", "81.0%"],
            ["", "", "Specificity", "94.7%"],
            ["", "", "PPV", "15.4%"],
            ["", "", "NPV", "99.7%"],
        ]
        with self.assertRaises(AssertionError):
            reconstruct(t)

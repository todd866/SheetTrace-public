import unittest
from evaluation.column_shifts import compare, chain


class Shifts(unittest.TestCase):
    def test_chain(self):
        x = [[t, t * t, t + 0.25, t * t + 0.25, t + 0.5, t * t + 0.5] for t in range(7)]
        self.assertEqual(len(compare(x)["pairs"]), 6)
        self.assertEqual(chain(x, 0, 2, 0.25), dict(comparisons=28, max_error=0.0))
        x[4][4] += 0.01
        self.assertEqual(len(compare(x)["pairs"]), 4)
        self.assertGreater(chain(x, 0, 2, 0.25)["max_error"], 0.009)

    def test_controls(self):
        self.assertEqual(compare([[1, 2], [2, 1]])["pairs"], [])
        for x in ([[1, 1], [1, 2]], [[1, 2], [2, float("nan")]]):
            with self.assertRaises(ValueError):
                compare(x)
        with self.assertRaises(ValueError):
            chain([[1, 2], [2, 1]], 0, 2, 0)

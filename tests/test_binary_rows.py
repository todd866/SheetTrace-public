import unittest
from scipy.stats import chi2_contingency
from evaluation.binary_rows import pearson, shifted, completions


class BinaryRows(unittest.TestCase):
    def test_reference(self):
        for a in range(8):
            for b in range(10):
                p = pearson(a, 7, b, 9)
                if a + b in (0, 16):
                    self.assertIsNone(p)
                else:
                    self.assertAlmostEqual(
                        p,
                        chi2_contingency([[a, 7 - a], [b, 9 - b]], correction=False)[1],
                    )
                    self.assertEqual(p, pearson(9 - b, 9, 7 - a, 7))

    def test_direction(self):
        cells = [(2, 3), (8, 3), (7, 1), (8, 8)]
        ps = [f"{pearson(a, 10, b, 10):.3f}" for a, b in cells]

        def hits(col):
            return list(shifted([(a, b, p) for (a, b), p in zip(cells, col)], 10, 10))

        self.assertFalse(hits(ps))
        self.assertEqual(hits(ps[1:] + [None]), [(1, (0, 1, 2))])
        self.assertEqual(hits([None] + ps[:-1]), [(-1, (1, 2, 3))])
        self.assertFalse(hits([ps[1], None, ps[3], None]))

    def test_missing(self):
        self.assertEqual(completions(2, 4, 0, 3, 0), [pearson(2, 4, 0, 3)])
        self.assertEqual(len(completions(1, 3, 2, 4, 8)), 9)
        for v in [-1, True, 2.5]:
            with self.assertRaises(ValueError):
                completions(2, 3, 1, 3, v)
        with self.assertRaises(ValueError):
            pearson(4, 3, 1, 2)

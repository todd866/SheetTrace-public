import unittest
from evaluation.forest_dependence import fit


class Forest(unittest.TestCase):
    def test_boundary(self):
        for rows in [
            [],
            [(1, 2)],
            [(0, 3), (2, 4)],
            [(1, 2), (2, 2)],
            [(1.5, 4), (2, 3)],
        ]:
            with self.assertRaises(ValueError):
                fit(rows)

    def test_constant(self):
        m, l, h, t = fit([(1, 2), (5, 10), (3, 6)])
        self.assertAlmostEqual(m, 0.5)
        self.assertAlmostEqual(t, 0.0)
        self.assertAlmostEqual(h - l, 2 * 1.95996398454 * (0.25 / 18) ** 0.5)

    def test_equal_variances(self):
        m, l, h, t = fit([(1, 10), (9, 10)])
        self.assertAlmostEqual(m, 0.5)
        self.assertAlmostEqual(t, 0.32 - 0.009, places=6)

    def test_corrected_variance(self):
        m, l, h, t = fit([(4, 4), (4, 4)], boundary=True)
        self.assertAlmostEqual(m, 1.0)
        self.assertAlmostEqual(t, 0.0)
        self.assertAlmostEqual(h - l, 2 * 1.95996398454 * (0.9 * 0.1 / 10) ** 0.5)

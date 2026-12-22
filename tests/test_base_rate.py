from evaluation.base_rate import bounds, interval, values
import unittest
from random import Random


class TestRates(unittest.TestCase):
    def test_rounding(self):
        rng = Random(154)
        for _ in range(1000):
            se, sp, p = [rng.random() for _ in range(3)]

            def band(x):
                y = round(x, 2)
                return max(0, y - 0.005), min(1, y + 0.005)

            l, h = bounds(*map(band, (se, sp, *values(se, sp, p))))
            self.assertTrue(l - 1e-12 <= p <= h + 1e-12)

    def test_no_positives(self):
        self.assertEqual(values(0, 1, 0.1), (None, 0.9))
        l, h = bounds((0, 0), (1, 1), None, (0.8995, 0.9005))
        self.assertAlmostEqual(l, 0.0995)
        self.assertAlmostEqual(h, 0.1005)

    def test_incompatible(self):
        l, h = bounds((0.8, 0.8), (0.8, 0.8), (0.9, 0.9), (0.9, 0.9))
        self.assertGreater(l, h)

    def test_fixed(self):
        self.assertEqual(
            [round(x * 100, 1) for x in interval(13, 18, 32, 231, 0.1)], [27.4, 47.1]
        )
        with self.assertRaises(ValueError):
            interval(0, 18, 0, 231, 0.1)

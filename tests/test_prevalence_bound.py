from evaluation.prevalence_bound import bounds
from math import asin, sqrt, sin
from random import Random
import unittest


class Bound(unittest.TestCase):
    def test_study(self):
        r = bounds(
            [132, 382, 78, 323, 16764, 254, 364, 816, 215, 83, 1192, 555, 96, 441583],
            [
                0.34,
                0.38,
                0.25,
                0.48,
                0.55,
                0.38,
                0.42,
                0.45,
                0.35,
                0.22,
                0.40,
                0.36,
                0.30,
                0.10,
            ],
        )
        self.assertEqual(r["pair_indices"], [4, 13])
        self.assertGreater(r["Q_min"], 11942)
        self.assertGreater(r["pooled_min"], 0.30)
        self.assertGreater(bounds([600, 600], [0.55, 0.10])["Q_min"], 200)

    def test_random(self):
        rng = Random(127)
        for _ in range(300):
            ns = [rng.randint(20, 2000) for _ in range(rng.randint(2, 16))]
            xs = [rng.randint(1, n - 1) for n in ns]
            z = bounds(ns, [round(x / n, 2) for n, x in zip(ns, xs)])
            y = [
                sum(asin(sqrt((x + i) / (n + 1))) for i in (0, 1)) / 2
                for x, n in zip(xs, ns)
            ]
            w = [4 * n + 2 for n in ns]
            m = sum(a * b for a, b in zip(y, w)) / sum(w)
            q = sum(b * (a - m) ** 2 for a, b in zip(y, w))
            t = max(0, q - len(w) + 1) / (sum(w) - sum(b * b for b in w) / sum(w))
            rw = [1 / (1 / b + t) for b in w]
            angle = sum(a * b for a, b in zip(y, rw)) / sum(rw)
            self.assertLessEqual(z["Q_min"], q + 1e-9)
            self.assertLessEqual(
                z["pooled_min"], max(0, sin(angle) ** 2 - 1 / (min(ns) + 1)) + 1e-12
            )

    def test_equal(self):
        self.assertEqual(bounds([40, 40], [0.5, 0.5])["I2_min"], 0)
        with self.assertRaises(ValueError):
            bounds([4, 4], [33, 22])

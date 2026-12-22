from evaluation.fisher_tails import distribution, tails, size
from scipy.stats import fisher_exact
import unittest


class Tails(unittest.TestCase):
    def test_exact(self):
        for n, m in ((3, 4), (6, 2)):
            for k in range(n + m + 1):
                pmf = distribution(n, m, k)
                self.assertEqual(sum(pmf.values()), 1)
                for i, w in pmf.items():
                    j = k - i
                    a, b, t = tails(n, m, i, j)
                    self.assertEqual(a + b, 1 + w)
                    self.assertEqual((b, a, t), tails(m, n, j, i))
                    ref = fisher_exact([[i, n - i], [j, m - j]])[1]
                    self.assertAlmostEqual(float(t), ref)

    def test_size(self):
        self.assertEqual(size(36, 42, 0), (0, 0))
        self.assertEqual(tails(36, 42, 15, 18)[2], 1)
        self.assertEqual(tails(36, 42, 0, 9)[0], distribution(36, 42, 9)[0])
        with self.assertRaises(ValueError):
            tails(3, 4, 4, 0)

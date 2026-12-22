import unittest
import importlib.util


@unittest.skipUnless(importlib.util.find_spec("scipy"), "requires SciPy")
class Ordinal(unittest.TestCase):
    def test_reversal(self):
        from findings.checks.ordinal_groups import fit

        n = [167, 57, 91, 58]
        a = fit(n, [47, 18, 26, 15])
        b = fit(n, [120, 39, 65, 43])
        self.assertEqual([round(float(x), 2) for x in a[0]], [0.96, 0.64, 1.45])
        self.assertAlmostEqual(a[3], b[3])
        for x, y in zip(a[0], b[0][[0, 2, 1]]):
            self.assertAlmostEqual(x * y, 1, places=6)
        self.assertAlmostEqual(fit(n, [11, 4, 3, 11])[3], 0.004531435, places=8)
        self.assertAlmostEqual(fit(n, [8, 7, 18, 8])[0][0], 2.431222, places=5)

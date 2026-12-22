import unittest
from findings.checks.prone_units import FIGURE, compatible, fixed, pool, scenarios


class Ventilation(unittest.TestCase):
    def test_plot(self):
        f = fixed(FIGURE)
        self.assertEqual(f["totals"], [100, 872, 109, 660])
        self.assertEqual(
            [round(f[k], 2) for k in ("OR", "lower", "upper")], [0.42, 0.31, 0.58]
        )
        self.assertEqual(
            [round(x, 1) for x in f["weights"].values()],
            [4.1, 2.0, 19.6, 1.6, 57.8, 11.1, 3.7],
        )
        self.assertEqual(round(pool(FIGURE)["Q"], 2), 45.40)

    def test_rounded_rates(self):
        self.assertEqual(compatible(192, 27), [51, 52])
        self.assertEqual(compatible(81, 27), [22])
        self.assertEqual(compatible(81, 56), [45])
        self.assertEqual(compatible(200, 1), [1, 2])
        self.assertEqual(compatible(3, 50), [])

    def test_sensitivity(self):
        cases = dict(scenarios())
        self.assertEqual(len(cases), 7)
        self.assertAlmostEqual(fixed(cases["omit Ismail"])["OR"], 0.90632525930257)
        for name, rows in cases.items():
            if name.startswith("hypothetical"):
                self.assertLess(fixed(rows)["upper"], 1)
                self.assertLess(pool(rows)["lower"], 1)
                self.assertGreater(pool(rows)["upper"], 1)

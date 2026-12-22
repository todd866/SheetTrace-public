import unittest
from findings.checks.inspiration import FIGURE, pool, scenarios


class Inspiration(unittest.TestCase):
    def test_figure(self):
        r = pool(FIGURE)
        self.assertEqual(r["totals"], [1021, 7758, 754, 9689])
        self.assertEqual(
            [round(r[k], 2) for k in ("OR", "lower", "upper", "Q", "tau2")],
            [1.34, 0.83, 2.17, 54.63, 0.30],
        )
        self.assertEqual(
            [round(v, 1) for v in r["weights"].values()],
            [17.7, 18.4, 13.6, 5.3, 19.9, 6.7, 18.4],
        )

    def test_sensitivity(self):
        for key, expected in [
            ("both plus 30d only", 1.024),
            ("both plus 90d only", 1.033),
        ]:
            r = pool(scenarios()[key])
            self.assertEqual(r["totals"][1::2], [7482, 9403])
            self.assertEqual(round(r["OR"], 3), expected)
        self.assertEqual(pool({"a": (1, 4, 1, 4), "b": (2, 6, 2, 6)})["OR"], 1)

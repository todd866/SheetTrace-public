import unittest
from evaluation.ratio_reuse import scan
from findings.checks import (
    survival_reuse as survival,
    limb_outcomes as limb,
    dose_labels as dose,
)


class Reuse(unittest.TestCase):
    def test_rare(self):
        rows = [("1.1", "0.95", "1.21"), ("2", "1", "3"), ("1.8", "1.3", "2.5")]
        data = [("x", rows * 3), ("y", [("1.10", ".95", "1.210"), *rows[1:]])]
        self.assertEqual(len(list(scan(data))), 1)
        self.assertEqual(list(scan(data + [("z", rows)], limit=2)), [])
        self.assertEqual(list(scan([("x", rows * 3), ("y", rows[:1] * 3)])), [])

    def test_cox(self):
        results = survival.report()
        self.assertEqual(sum(bool(x["match"]) for x in results.values()), 5)
        self.assertEqual(
            sum(bool(x["match"]) and k not in x["match"] for k, x in results.items()), 3
        )
        self.assertTrue(all(x["min_p"] > x["printed_upper"] for x in results.values()))
        self.assertEqual(results["Activated CD8"]["events_needed"], 36)
        self.assertAlmostEqual(results["Activated CD8"]["min_p"], 0.311242289, 8)
        self.assertGreater(survival.binary_wald("2.1", "0.023", 35)["min_p"], 0.0235)
        self.assertLess(survival.binary_wald("2.1", "0.023", 36)["min_p"], 0.0235)
        self.assertEqual(
            len(
                list(
                    scan(
                        [
                            (k, [r[:3] for r in rows.values()])
                            for k, rows in enumerate([survival.EARLY, survival.LATE])
                        ]
                    )
                )[0][2]
            ),
            5,
        )

    def test_counts(self):
        r = limb.tests()
        self.assertEqual(r["distinct_rows"], 1)
        for method, expected in [
            ("pearson", 0.1693124),
            ("yates", 0.2876786),
            ("fisher", 0.2164896),
        ]:
            self.assertAlmostEqual(r[method], expected, 6)
            self.assertGreater(limb.tests(m=48)[method], 0.05)

    def test_categories(self):
        r = dose.report()
        self.assertEqual(r["matches"], [(1, 0), (2, 1), (3, 2), (4, 3)])
        self.assertEqual((r["clinic_total"], r["survey_total"]), (3093, 5910))
        self.assertGreater(r["min_width"], 6.34)
        self.assertLess(r["max_printed_width"], 1.2)

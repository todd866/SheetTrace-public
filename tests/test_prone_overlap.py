import unittest
from findings.checks.prone_overlap import results, PLOTS, analyze, fixed, random_rr


class ReportOverlap(unittest.TestCase):
    def test_source_figures(self):
        expected = {
            "2022 Fig 5 RCT": ([339, 1093, 414, 1063], 0.81, 0.72, 0.90, 20.4),
            "2022 Fig 2 RCT": ([247, 1219, 266, 1185], 0.91, 0.78, 1.06, 33.2),
            "Peng Fig 4": ([431, 1674, 518, 1589], 0.72, 0.61, 0.84, 17.9),
            "Peng Fig 5": ([306, 1647, 325, 1576], 0.88, 0.74, 1.06, 21.1),
            "Cao Fig 4": ([347, 1351, 423, 1306], 0.72, 0.60, 0.86, 22.1),
            "Cao Fig 3": ([249, 1351, 268, 1306], 0.88, 0.72, 1.08, 26.0),
            "2026 Fig 5": ([575, 2631, 766, 2652], 0.69, 0.60, 0.79, 11.2),
            "2026 Fig 3": ([504, 3132, 624, 2956], 0.60, 0.42, 0.86, 7.3),
        }
        self.assertEqual(set(expected), set(PLOTS))
        for title, cases in results():
            r = cases["printed"]
            effect = r.get("OR", r.get("RR"))
            self.assertEqual(
                (
                    r["totals"],
                    round(effect, 2),
                    round(r["lower"], 2),
                    round(r["upper"], 2),
                    round(r["weights"]["Ibarra"], 1),
                ),
                expected[title],
                title,
            )
            reduced = cases["retain parent reports"]
            self.assertIn("Ehrmann", reduced["weights"])
            self.assertIn("Alhazzani", reduced["weights"])
            self.assertFalse({"Agarwal", "Ibarra"} & reduced["weights"].keys())
            self.assertEqual(
                sum(r["totals"][1::2]) - sum(reduced["totals"][1::2]),
                830 if title.startswith("Peng") else 430,
            )
            self.assertEqual(r["upper"] < 1, reduced["upper"] < 1)

    def test_zero_event_rows(self):
        r = analyze({"none": (0, 3, 0, 6), "some": (2, 4, 2, 4)}, fixed)
        self.assertEqual(r["totals"], [2, 7, 2, 10])
        self.assertEqual(r["weights"], {"some": 100})
        with self.assertRaises(ValueError):
            random_rr({"a": (1, 100, 90, 100), "b": (90, 100, 1, 100)})

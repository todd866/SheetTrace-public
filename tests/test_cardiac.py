import unittest
from findings.checks.cardiac_tables import chi, feasible, effects, stats
from findings.checks.valladolid import remove, bounds, reconstruct


class Cardiac(unittest.TestCase):
    def test_statistics(self):
        self.assertAlmostEqual(float(chi(40, 2, 43, 72)), 41.31383523)
        self.assertAlmostEqual(float(chi(461, 6, 22, 11)), 96.38760386)
        self.assertEqual(feasible(351, 149, 457, "0.618"), [])
        self.assertEqual(feasible(467, 33, 457, "2.621"), [])
        self.assertIn(132, feasible(149, 351, 457, "0.621"))
        self.assertIn(132, feasible(149, 351, 457, "1.610"))

    def test_match(self):
        a = effects([["test", "0.618 (0.23-1.664)"]], 1)
        b = effects([["other", ".341", "0.618 (0.230–1.664)"]], 2)
        self.assertEqual(a.keys(), b.keys())
        self.assertEqual(len(stats([["A", "", "", "", "", "0.234", "<0.001"]] * 2)), 1)

    def test_weights(self):
        self.assertAlmostEqual(remove(1.41, 1.2, 0.009), 1.41206659)
        self.assertTrue(1.406 < bounds()[0] < bounds()[1] < 1.418)
        rows = [
            [],
            ["Garcia"] + [""] * 7 + ["OR 1.2 (0.73–1.999)"],
            ["B"] + [""] * 7 + ["OR 1.2 (0.72–2.02)"],
            ["C"] + [""] * 7 + ["OR 1.2 (0.80–1.80)"],
        ]
        self.assertEqual(reconstruct(rows, "Garcia")[0], 2)
        self.assertAlmostEqual(reconstruct(rows)[3][0], 1.2)

    def test_shared(self):
        from evaluation.shared_reviews import join

        pairs = [("b", "a", [1, 2, 3]), ("b", "c", [4, 5, 6, 7])]
        refs = [("r", ["a", "b", "a", "c"], ["b", "a"]), ("s", ["a"], ["a"])]
        self.assertEqual(
            list(join(pairs, refs)), [("r", "a", "b", 3, 2), ("r", "b", "c", 4, 1)]
        )

    def test_admissions(self):
        from findings.checks.admission_precision import report

        rows = report()
        self.assertEqual([x[-1] for x in rows], [805, 545, 485, 562])
        self.assertEqual([x[-2] for x in rows], [259, 259, 346, 346])
        self.assertTrue(all(v[-1] > v[-2] for v in rows))

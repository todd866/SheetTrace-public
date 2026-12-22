import unittest
from findings.checks.metabolites import nearest, summary


class ProfileTests(unittest.TestCase):
    def test_conflicts(self):
        rows = [("A", (0,)), ("A", (0,)), ("B", (0,)), ("B", (1,))]
        r = summary(rows)
        self.assertEqual((r["profiles"], r["mixed"], r["maximum_correct"]), (2, 1, 3))
        self.assertAlmostEqual(r["expected_twin"], 3 * 0.99 / 4)

    def test_holdout(self):
        rows = [("A", (0,))] * 2 + [("B", (1,))] * 2
        self.assertEqual(nearest(rows, False)["accuracy"], 1)
        self.assertEqual(nearest(rows, True)["accuracy"], 0)

    def test_tied_vote(self):
        rows = [("A", (0,)), ("A", (1,)), ("B", (2,))]
        self.assertEqual(nearest(rows, True)["accuracy"], 0.5)

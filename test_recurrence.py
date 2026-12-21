import unittest
from evaluation.recurrence import compute, valid, histories, assign


class Recurrence(unittest.TestCase):
    def test_year_and_duplicates(self):
        a = "0000-0002-1825-0097"
        self.assertTrue(valid(a))
        self.assertFalse(valid(a[:-1] + "8"))
        meta = {i: (y, "J", "other", 4, 0) for i, y in enumerate([2020, 2020, 2021])}
        prior, _ = histories(meta, [(0, a), (0, a), (1, a), (2, a)])
        self.assertEqual(prior, {2: {0, 1}})

    def test_pairs(self):
        meta = {i: (2020 + i // 2, "J", "other", 4, int(i % 2 == 0)) for i in range(6)}
        ids = ["0000-0002-1825-0097", "0000-0001-5109-3700"]
        result, review, pairs = compute(meta, [(i, ids[i % 2]) for i in meta])
        self.assertEqual(pairs, [(2, 3), (4, 5)])
        self.assertEqual(review, {2: [0], 4: [0, 2]})
        self.assertEqual(result["assigned"]["two_sided"], 0.5)
        self.assertEqual(result["disjoint"]["n"], 1)
        # Earlier papers share an author even though focal identifiers differ.
        people = {0: {"x", "z"}, 1: {"y", "z"}, 2: {"x"}, 3: {"y"}}
        self.assertEqual(assign(meta, {2: {0}, 3: {1}}, people)[2], [])

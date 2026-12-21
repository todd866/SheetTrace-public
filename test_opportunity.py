import unittest
from itertools import combinations
from evaluation.opportunity import balanced, hit


class Opportunity(unittest.TestCase):
    def test_sampling(self):
        for n in range(1, 9):
            for m in range(n + 1):
                for k in range(1, n + 1):
                    outcomes = [min(s) < m for s in combinations(range(n), k)]
                    self.assertAlmostEqual(hit(n, m, k), sum(outcomes) / len(outcomes))
        self.assertEqual(balanced([(1, 2)], {1: (4, 1), 2: (2, 1)})["difference"], -0.5)
        self.assertEqual(balanced([], {}), {"pairs": 0})

    def test_messages(self):
        rows = [[(16 + x) * 77 < (26 + y) * 75 for y in range(14)] for x in range(15)]
        self.assertEqual(len(set(map(tuple, rows))), 6)
        self.assertEqual(len(set(zip(*rows))), 6)
        for x, row in enumerate(rows):
            for y, lower in enumerate(row):
                self.assertEqual(max(0, x - 9) <= min(5, y), lower)
        self.assertNotEqual(rows[10][0], rows[9][1])
        ambiguous = {
            t
            for t in range(28)
            if len({rows[x][t - x] for x in range(15) if 0 <= t - x < 14}) == 2
        }
        self.assertEqual(ambiguous, set(range(10, 19)))

    def test_log_wald(self):
        from findings.checks.liver_tables import CIRRHOSIS, CARCINOMA, assess

        for rows, n in [(CIRRHOSIS, 1), (CARCINOMA, 0)]:
            self.assertEqual(sum(assess(row)["outside"] for row in rows), 1)
            self.assertEqual(sum(assess(row)["log_symmetric"] for row in rows), n)

    def test_table_pairs(self):
        from evaluation.table_pairs import size, close
        from findings.checks.liver_tables import CIRRHOSIS, CARCINOMA
        from decimal import Decimal

        a, b = (
            [[Decimal(x) * 1000 for x in row] for row in data]
            for data in [CIRRHOSIS, CARCINOMA]
        )
        self.assertTrue(close(a[5], b[2], 50))
        self.assertEqual(size(a, b, 5, 2, 100), 5)
        self.assertEqual(size(a, b[:3], 5, 2, 100), 3)
        self.assertEqual(size([(1,)] * 5, [(1,)] * 2, 0, 0, 1), 2)

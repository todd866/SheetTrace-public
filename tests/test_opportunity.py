import unittest


class Opportunity(unittest.TestCase):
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

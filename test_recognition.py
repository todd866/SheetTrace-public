from fractions import Fraction
from unittest import TestCase
from findings.checks.recognition import contrasts, results


class Recognition(TestCase):
    def test_totals(self):
        r = results()
        self.assertEqual(r["printed"]["totals"], [7577, 20897, 4575, 15784])
        self.assertEqual(r["full_only"]["totals"], [7558, 20841, 4568, 15755])
        self.assertEqual(round(r["printed"]["q"], 2), 57.92)
        self.assertEqual(
            [round(w, 1) for w in r["printed"]["weights"][-2:]], [1.1, 0.7]
        )
        for label, exp in [
            ("printed", (1.365595, 1.253096, 1.488195)),
            ("full_only", (1.366029, 1.252174, 1.490236)),
        ]:
            self.assertEqual(
                tuple(round(r[label][x], 6) for x in ("odds", "low", "high")), exp
            )

    def test_targets(self):
        full, selected, conditional = contrasts((37, 22), (19, 7), (13, 9))
        self.assertEqual(
            (full, selected, conditional),
            ((32, 69, 16, 38), (19, 56, 7, 29), (19, 32, 7, 16)),
        )

        def odds(row):
            a, n, b, m = row
            return Fraction(a * (m - b), b * (n - a))

        self.assertEqual(
            odds(selected), odds(full) * Fraction(19, 32) / Fraction(7, 16)
        )
        self.assertNotEqual(odds(selected), odds(conditional))
        for n in range(1, 17):
            all_row, sub_row, _ = contrasts((37, 22), (2 * n, n), (32 - 2 * n, 16 - n))
            self.assertEqual(odds(all_row), odds(sub_row))

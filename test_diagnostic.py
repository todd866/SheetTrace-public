from unittest import TestCase
from fractions import Fraction
from findings.checks.icu import ROWS, candidates, fits, reconstruct


class Diagnostic(TestCase):
    def test_search_matches_exhaustive(self):
        for s in ("0.5", "10", "79", "67.16", "56.92", "99.9"):
            brute = [
                (n, x) for n in range(1, 258) for x in range(n + 1) if fits(s, x, n)
            ]
            self.assertEqual(list(candidates(s, 257)), brute)

    def test_observed_rows(self):
        deaths, discharges = set(range(1, 152)), set(range(1, 107))
        for row in ROWS[:5]:
            se, sp, p, n, acc = row.split()[-5:]
            ((a, b, c, d),) = list(reconstruct(p, n, acc, 257))
            self.assertEqual((a + b, c + d), (150, 103))
            self.assertFalse(fits(se, a, a + b) and fits(sp, d, c + d))
            self.assertEqual(
                (round(Fraction(se) * 150 / 100), round(Fraction(sp) * 103 / 100)),
                (a, d),
            )
            deaths.intersection_update(i for i, _ in candidates(se, 151))
            discharges.intersection_update(i for i, _ in candidates(sp, 106))
        self.assertEqual((deaths, discharges), ({142}, {99}))

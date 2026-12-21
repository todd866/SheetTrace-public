from unittest import TestCase
from fractions import Fraction
from findings.checks.rapid import FIGURE, BASELINE, contrasts


class Rapid(TestCase):
    def test_labels(self):
        base = [BASELINE[0], tuple(map(sum, zip(*BASELINE[1:])))]
        self.assertEqual(base, [(r[1], r[3]) for r in FIGURE[::-1]])
        self.assertEqual(tuple(map(sum, zip(*FIGURE))), (37, 228, 52, 237))

    def test_ranges(self):
        a, b = [list(contrasts(r)) for r in FIGURE]
        for rows in (a, b):
            self.assertEqual(
                {(x, y) for x, y, *_ in rows},
                {(x, y) for x in range(7) for y in range(6)},
            )
            self.assertTrue(all(d < 0 for *_, d in rows))
        self.assertEqual(max(v[3] for v in a), Fraction(14, 107) - Fraction(21, 120))
        self.assertEqual(max(v[3] for v in b), Fraction(23, 109) - Fraction(21, 107))
        self.assertLess(min(v[3] for v in b), 0)

import unittest
from fractions import Fraction
from findings.checks.nested_counts import alloc, matches, loss_grid, common_subsets


# Independent inversion. Choose positive exposed cells and all deaths.
# Bound the total surviving count by solving the OR inequalities.
def inverted(n, d, m, t):
    v = Fraction(t)
    out = set()
    for a in range(1, min(m, d)):
        for b in range(1, min(m - a, n - d) + 1):
            for D in range(a + 1, d + 1):
                if D - a > n - m:
                    break
                # a(S-b)/(b(D-a)) or its inverse, ties admitted.
                lower, upper = v - Fraction(1, 200), v + Fraction(1, 200)
                for l, h in [(lower, upper), (1 / upper, 1 / lower)]:
                    lo = b + (l.numerator * b * (D - a) + l.denominator * a - 1) // (
                        l.denominator * a
                    )
                    hi = b + h.numerator * b * (D - a) // (h.denominator * a)
                    for S in range(
                        max(lo, b + 1), min(hi, n - d, n - m + a + b - D) + 1
                    ):
                        out.add((n - D - S, d - D))
    return out


class Cohorts(unittest.TestCase):
    def test_hand(self):
        self.assertEqual(list(alloc(4, 2, 2)), [(1, Fraction(1))])
        self.assertTrue(matches(12, 5, 6, "2.00"))
        self.assertFalse(matches(12, 5, 6, "2.01"))
        with self.assertRaises(ValueError):
            list(alloc(4, 5, 2))

    def test_inverse(self):
        for m in range(2, 16):
            for t in ["1.20", "2.00", "0.50", "1.45"]:
                self.assertEqual(
                    loss_grid(17, 9, [("g", m, t)], 16)["g"], inverted(17, 9, m, t)
                )

    def test_subset(self):
        rare = [("TB", 9, "1.45"), ("cancer", 11, "1.20"), ("asthma", 21, "1.51")]
        extra = [("liver", 39, "1.34"), ("kidney", 40, "1.39")]
        trace = common_subsets(966, 101, rare + extra)
        self.assertEqual(trace[0][1:], (255, (357, 0)))
        self.assertEqual(trace[-1][1:], (179, (444, 0)))
        candidates = set.intersection(
            *(inverted(966, 101, m, t) for _, m, t in rare + extra)
        )
        self.assertEqual((len(candidates), min(candidates)), (179, (444, 0)))

from itertools import combinations_with_replacement, permutations
import unittest
from evaluation.count_capacity import capacity, assignments


class Capacity(unittest.TestCase):
    def test_brute(self):
        for n in range(1, 5):
            rows = list(combinations_with_replacement(range(3), n))
            for p in rows:
                for c in rows:
                    bound = capacity(p, c, 1)
                    brute = min(sum(y > x for x, y in zip(order, c))
                                for order in permutations(p))
                    self.assertEqual(bound["minimum_excess"], brute)
                    valid = sum(all(y <= x for x,y in zip(order,c))
                                for order in permutations(p))
                    self.assertEqual(assignments(p,c),valid)
                    self.assertEqual(bound["child_high"], n - c.count(0))

    def test_invalid(self):
        for p, c in [([], []), ([1], [1, 2]), ([-1], [1]), ([1], [float("inf")])]:
            with self.assertRaises(ValueError):
                capacity(p, c, 1)

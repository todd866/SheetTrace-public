from fractions import Fraction as F
from unittest import TestCase
from findings.checks.partitions import variance_floor, gender_or


class Margins(TestCase):
    def test_bounds(self):
        self.assertEqual(variance_floor([(2, None, 0), (1, 3, None)]), (F(1), F(2)))
        self.assertEqual(variance_floor([(2, None, 5), (1, 3, None)])[1], 0)
        self.assertEqual(
            variance_floor([(1, 0, 2), (10, 2, 3), (1, 4, 6)]), (3, F(1, 6))
        )
        with self.assertRaises(ValueError):
            variance_floor([(1, 3, 1)])

    def test_source(self):
        counts = [12, 307, 708, 282, 262, 85, 34]
        edges = [0, 10, 20, 30, 40, 50, 60, None]
        x, v = variance_floor(zip(counts, edges, edges[1:]))
        self.assertEqual((x, v), (F(22135, 704), F(8685475, 118976)))
        self.assertEqual(gender_or(924, 195), [133])
        self.assertEqual(gender_or(924, 202), [])


class Precision(TestCase):
    def test_coinfection(self):
        from findings.checks.coinfection import minimum

        endpoints = [
            (3.25, 4.01),
            (4.05, 4.86),
            (3.98, 4.65),
            (3.29, 3.94),
            (4.11, 4.67),
        ]
        self.assertEqual(
            [minimum(*e) for e in endpoints], [5423, 7216, 9859, 7335, 14543]
        )
        with self.assertRaises(ValueError):
            minimum(2, 1)

from fractions import Fraction as F
from unittest import TestCase, skipUnless
from importlib.util import find_spec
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


@skipUnless(find_spec("numpy"), "optional graph analysis")
class Graph(TestCase):
    def test_triangle(self):
        from evaluation.award_components import test_graph

        g = test_graph(
            {i: (2021, "t", 2, int(i < 4)) for i in range(5)},
            [(0, 1), (1, 2), (2, 0), (2, 1), (3, 4)],
            draws=101,
        )
        self.assertEqual(
            [g[k] for k in ("edges", "paired", "observed", "components")], [4, 3, 1, 2]
        )
        self.assertEqual(g["histogram"], {1: 101})

    def test_chain(self):
        from evaluation.award_components import test_graph

        nodes = {i: (2021, "t", 1, int(i != 1)) for i in range(3)}
        g = test_graph(nodes, [(0, 1), (1, 2)], draws=17)
        self.assertEqual((g["paired"], g["observed"], g["movable"]), (0, 0, 0))
        with self.assertRaises(ValueError):
            test_graph(nodes, [(0, 0)])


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

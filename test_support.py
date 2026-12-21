import unittest
from itertools import combinations
from statistics import mean
from findings.checks.support import calibration, support, index, homogeneous, filters


class SupportTests(unittest.TestCase):
    def test_reference(self):
        for n in range(1, 8):
            for treated in range(n + 1):
                for m in range(1, n + 1):
                    observed = mean(
                        int(len({x < treated for x in subset}) == 1)
                        for subset in combinations(range(n), m)
                    )
                    self.assertAlmostEqual(homogeneous(n, treated, m), observed)

    def test_refinement(self):
        rows = [(81, "A", 100, False), (82, "A", 100, True), (82, "A", 101, True)]
        self.assertEqual(support(rows, 10, True), [1, 3])
        self.assertEqual(calibration(rows, 10, 100), [1, 1])
        self.assertEqual(calibration(rows, 1, 100), [3, 3])
        self.assertEqual(
            support([(90, "B", 200, True), (96, "B", 200, False)], 1, True), [0, 2]
        )

    def test_key_and_blanks(self):
        with self.assertRaises(ValueError):
            index([(3, 2), (3, 1)], (0,))
        with self.assertRaises(ValueError):
            index([(None, 2)], (0,))
        rows = {1: (0, 1), 2: (None, 0), 3: (0, None)}
        self.assertEqual(filters(rows, {1}, ["a", "b"])["required"], {"a": 1, "b": 1})

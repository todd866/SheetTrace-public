from unittest import TestCase
from findings.checks.paired_surveys import bounds, t_range


class Support(TestCase):
    def test_extremes(self):
        self.assertEqual(bounds([(3, 2, 3, 1)]),
                         dict(shared=6, lower=1/3, upper=1/3))
        self.assertEqual(bounds([(205, 162, 0, 0), (0, 0, 220, 4)]),
                         dict(shared=0, lower=-47/425, upper=378/425))

    def test_unequal_shared_strata(self):
        cells = [(3, 2, 1, 1), (1, 0, 0, 0), (0, 0, 2, 1)]
        r = bounds(cells)
        self.assertAlmostEqual(r['lower'], (-4/3-2)/7)
        self.assertAlmostEqual(r['upper']-r['lower'], 3/7)

    def test_reject_inconsistent(self):
        for cells in ([], [(0, 0, 0, 0)], [(2, 3, 0, 0)], [(0, 0, 1, -1)]):
            with self.assertRaises(ValueError):
                bounds(cells)

    def test_summary(self):
        a, b = t_range()
        self.assertTrue(4.116 < a < 5.734 < b)

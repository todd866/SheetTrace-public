import unittest
from findings.checks import denominators as d


class Denominators(unittest.TestCase):
    def test_exact_intervals(self):
        self.assertEqual(d.candidates(d.DEATH,26), {13:[[11],[13],[12],[13],[12]]})
        self.assertEqual(d.candidates(d.SURVIVAL,94), {47:[[40],[42],[33],[35],[47]]})
        self.assertEqual(d.compatible(39,(9231,791,984)),[36])
        self.assertEqual(d.compatible(141,(7021,619,776)),[99])

    def test_dispersion(self):
        self.assertTrue(all(x<.837 for x in d.ratios()))
        self.assertEqual([v['compatible'] for v in d.same_second_moment()], [False]*3+[True]*3)

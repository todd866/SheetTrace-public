import unittest

from findings.checks.target import summarize


class Target(unittest.TestCase):
    def test_guideline(self):
        d = summarize(dict(Alhazzani=5, Canada=2.4, France=2, Ireland=3.1,
                           Mexico=8.6, Spain=1.6, USA=2.5, Fezzi=3,
                           Gopalakrishnan=4.3, Kharat=4.9, Qian=4.2, Rosén=9))
        self.assertEqual(d["totals"], [326, 1538, 376, 1470])
        self.assertEqual([round(x, 2) for x in d["rr"]], [.84, .74, .94])
        self.assertEqual(d["ranges"][0], [.82887, .839])
        self.assertEqual(d["fixed_window"], [2., 2.8, 4.95])
        self.assertEqual(d["adjusted"], [2.2, 2.8, 4.95])
        self.assertEqual((d["median"], d["plotted_median"]), (3.65, 3.05))

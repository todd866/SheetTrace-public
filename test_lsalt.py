import unittest
from collections import Counter
from findings.checks.lsalt import analysis, subset


class Lsalt(unittest.TestCase):
    def test_margins_and_sign(self):
        d = analysis()
        self.assertEqual(d["full"], [[31,20.9,9.94],[30,22.8,7.34]])
        self.assertEqual(d["example_A"], [17.9,24.6,6.7])
        self.assertEqual(d["example_B"], [28.,16.8,-11.2])
        self.assertEqual(d["placebo_percent"], [87.1,90.3])
        with self.assertRaises(ValueError):
            subset(Counter({0:18}), Counter({28:10}))

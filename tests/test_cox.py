import unittest
from decimal import Decimal as D
from fractions import Fraction as F
from itertools import product
from findings.checks.cox_events import check, information


class CoxBounds(unittest.TestCase):
    def test_paper(self):
        out = check()
        self.assertEqual(
            [v["minimum_events"] for v in out.values()],
            [143, 157, 45, 83, 130, 166, 139, 38, 52, 146, 175, 19, 159],
        )
        self.assertEqual(sum(v["exceeds_total"] for v in out.values()), 8)
        self.assertTrue(all(v["exceeds_split"] for v in out.values()))

    def test_width(self):
        self.assertLess(information("0.5", "2.0"), information("0.50", "2.00"))
        self.assertLess(information("0.10", "10.00"), D(1))
        with self.assertRaises(ValueError):
            information("0.00", "2.00")

    def test_score_cap(self):
        # All four-event grids in quarter steps with integer exposed event count.
        tight = slack = 0
        for v in product(range(5), repeat=4):
            a = F(sum(v), 4)
            if a.denominator != 1:
                continue
            i = sum(F(x * (4 - x), 16) for x in v)
            cap = a * (4 - a) / 4
            self.assertLessEqual(i, cap)
            self.assertLessEqual(cap, 1)
            if i == cap:
                tight += 1
            else:
                slack += 1
        self.assertEqual(tight, 5)
        self.assertGreater(slack, 0)


class Followup(unittest.TestCase):
    def test_figures(self):
        from findings.checks.followup_events import check

        v = check()
        self.assertEqual(
            v,
            dict(
                excess_events=992,
                static_min=315,
                dynamic_min=996,
                prose_min=987,
                cough_share=28.8,
                breathlessness_share=27.4,
            ),
        )
        self.assertLessEqual(v["static_min"], 401)
        self.assertTrue(557 < v["dynamic_min"] <= 1549)

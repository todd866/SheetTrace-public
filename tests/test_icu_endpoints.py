import unittest
from findings.checks.icu_endpoints import FIG9, ICU, analyse, report


class Endpoints(unittest.TestCase):
    def test_impossible(self):
        with self.assertRaises(ValueError):
            analyse(FIG9)
        self.assertEqual(FIG9["DeNiet"], (22, 2, 21, 5))
        self.assertEqual(ICU["DeNiet"], (2, 21, 5, 22))

    def test_full_block(self):
        r = report()
        self.assertEqual(len(r["lower_rows"]), 6)
        for row in r["lower_rows"].values():
            self.assertTrue(row["matches_mortality"])
            self.assertFalse(row["matches_icu"])
        self.assertEqual(r["printed_totals"], [168, 1441, 235, 1334])
        self.assertEqual(r["published_estimable"]["low"]["totals"], [28, 669, 83, 586])
        self.assertEqual(r["figure7"]["low"]["totals"], [38, 669, 124, 586])
        for label, q, p in [
            ("published_estimable", 31.45, 0.000305),
            ("figure7", 46.65, 0.025129),
        ]:
            self.assertEqual(round(r[label]["full"]["q"], 2), q)
            self.assertAlmostEqual(r[label]["p"], p, places=6)
        self.assertAlmostEqual(r["swap_low"]["p"], 0.021361, places=6)
        self.assertAlmostEqual(r["figure7_trials"]["p"], 0.213639, places=6)

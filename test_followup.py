import unittest
from findings.checks.mortality_pairs import contrast, followup, widths, p_max


class FollowupChecks(unittest.TestCase):
    def test_reconstruction(self):
        v = followup()
        self.assertEqual(
            (v["increase"], v["unmatched_increase"], v["scenarios"]), (4, 2, 1026)
        )
        self.assertEqual(contrast(0, 1), 0)
        self.assertLess(contrast(0, 2), 0)
        self.assertEqual(round(v["min_pp"], 2), -10.26)
        self.assertEqual(round(v["max_pp"], 2), 31.75)
        self.assertEqual(round(v["loss_component_pp"], 2), 20.21)
        self.assertEqual(
            round(v["confirmed_component_pp"] + v["loss_component_pp"], 2), 20.85
        )

    def test_precision(self):
        self.assertEqual(widths(), [107, 296, 24, 18, 533, 514])
        for x, l, h, cap in [
            ("1.53", "1.29", "1.80", 1.13e-6),
            ("1.41", "1.19", "1.67", 0.000118),
            ("2.19", "1.53", "3.15", 0.0000251),
        ]:
            self.assertTrue(0 < p_max(x, l, h) < cap)

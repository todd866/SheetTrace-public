import unittest

from findings.checks.target import summarize


class Target(unittest.TestCase):
    def test_guideline(self):
        d = summarize()
        self.assertEqual((d["middle"], d["middle_half"], d["weighted_by_patients"]), (2.8, [2.2, 4.95], 4.2))
        self.assertEqual(d["intubation_totals"], [326, 1538, 376, 1470])
        self.assertEqual(d["intubation_ratio"], [0.84, 0.74, 0.94])
        self.assertEqual(d["longer_against_shorter"], {"intubated": [0.62, 0.43, 0.91], "died": [0.69, 0.48, 0.99]})

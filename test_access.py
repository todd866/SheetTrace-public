import unittest
from evaluation.repeated_blocks import blocks
from findings.checks.access import compare, denominators


class Access(unittest.TestCase):
    def test_group(self):
        t = [
            ["Poor", "other", "231 (17.2)", "124 (13.4)"],
            ["Moderate", "other", "678 (50.6)", "287 (31.1)"],
            ["Good", "other", "432 (32.2)", "512 (55.5)"],
        ]
        a = [["", "", "N = 1341", "N = 923"]] + t
        b = [["", "", "N = 1278", "N = 763"]] + t
        d = compare(a, b)
        self.assertEqual(d["bounds"], [(1340, 1341), (922, 923)])
        self.assertEqual(d["sums"], d["headers"][0])
        self.assertNotEqual(d["sums"], d["headers"][1])
        self.assertFalse(list(blocks(t[:2] + t[:1])))
        self.assertFalse(list(blocks([row[:-1] for row in t])))

    def test_bounds(self):
        for p in ("0.1", "12.5", "76.9", "99.9"):
            lo, hi = denominators([(12, p)])
            for d in (lo - 1, lo, hi, hi + 1):
                expected = abs(12000 - int(p.replace(".", "")) * d) * 2 <= d
                self.assertEqual(lo <= d <= hi, expected)

import unittest
from findings.checks.scan_followup import report


class ScanFollowup(unittest.TestCase):
    def test_margins(self):
        self.assertEqual(report()["unresolved"], [33, 76])
        self.assertEqual(report()["max_shared"], 79)
        self.assertEqual(report()["full_range"], ["123/325", "292/325"])
        self.assertTrue(report()["mutually_exclusive_if_both_in_200"])

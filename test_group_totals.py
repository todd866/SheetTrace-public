import unittest
from findings.checks.group_totals import partition


class GroupTotals(unittest.TestCase):
    def test_local_and_joint(self):
        z = partition(["80/94 (85%)","19/32 (59%)","36/62 (58%)"])
        self.assertTrue(all(z["individual_fits"]))
        self.assertEqual(z["difference"],25)
        self.assertFalse(z["pooled_fits_printed"])

    def test_consistent(self):
        z = partition(["15.7% (640/4071)","16.9% (21/124)","15.7% (619/3947)"])
        self.assertTrue(z["pooled_fits_printed"])
        self.assertEqual(z["difference"],0)

    def test_mismatched_denominators(self):
        with self.assertRaises(ValueError):
            partition(["2/4 (50%)","1/2 (50%)","1/3 (33%)"])

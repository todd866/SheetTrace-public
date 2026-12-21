from findings.checks.partition_witnesses import compare
import unittest


class Witnesses(unittest.TestCase):
    def test_ventilation(self):
        z=compare(["IMV","31/75 (41.3)","25/31 (75.8)","29/44 (65.9)"])
        self.assertEqual((z["total"],z["pooled"]),(31,54))
        self.assertAlmostEqual(z["pearson"],0.1616244023372767)

    def test_complement(self):
        a=compare(["M","25/86 (29.1)","57/76 (75)","4/10 (40)"])
        b=compare(["M","25/86 (29.1)","19/76 (25)","6/10 (60)"])
        self.assertEqual(a["complement"],a["total"])
        self.assertEqual(a["fisher"],b["fisher"])
        self.assertAlmostEqual(a["fisher"],0.05704921463231869)

    def test_reject_mismatched_samples(self):
        with self.assertRaises(ValueError):
            compare(["row","25/86 (29.1)","57/75 (76)","4/10 (40)"])

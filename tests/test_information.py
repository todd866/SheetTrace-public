from unittest import TestCase
from findings.checks.cardiac_plots import pool, ROWS


class Information(TestCase):
    def test_printed_rows(self):
        r = pool(ROWS)
        self.assertEqual(r['interval'],[1.85,2.99,4.83])
        self.assertEqual(r['i2'],92.7)
        self.assertEqual(r['percent'],[14.21,8.11,13.76,16.69,15.36,14.93,16.93])
        self.assertEqual(r['ratios'],[2.53,17.83,13.49,1.41,1.05,3.66,1.94])

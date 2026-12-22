import unittest

from findings.checks.worker_precision import N, minimum, report


class WorkerPrecision(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(minimum("1.7-1.9"), 8810)
        self.assertLess(minimum("1.0-2.0"), N)
        self.assertEqual(
            [(len(v), min(v), max(v)) for v in report()],
            [(17, 4576, 21376), (17, 2172, 19874)],
        )


class PediatricTables(unittest.TestCase):
    def test_overlap(self):
        from findings.checks.pediatric_overlap import report as compare

        self.assertEqual(compare(), [
            "both papers: 7 univariate odds ratios with identical limits",
            "2025 paper, IL-6: odds ratio 1.034, its own upper limit 1.022",
            "2025 paper, kidney injury: 8 of 119 is 6.72%",
        ])

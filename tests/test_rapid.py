from unittest import TestCase
from findings.checks.rapid import FIGURE, BASELINE, DEATHS


class Rapid(TestCase):
    def test_labels(self):
        base = [BASELINE[0], tuple(map(sum, zip(*BASELINE[1:])))]
        self.assertEqual(base, [(r[1], r[3]) for r in FIGURE[::-1]])
        self.assertEqual(tuple(map(sum, zip(*FIGURE))), (37, 228, 52, 237))
        self.assertEqual([r[1::2] for r in DEATHS], [r[1::2] for r in FIGURE])
        self.assertEqual(tuple(map(sum, zip(*DEATHS))), (4, 228, 18, 237))

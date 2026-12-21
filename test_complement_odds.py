import unittest
from evaluation.complement_odds import candidates, crude


class Odds(unittest.TestCase):
    def test_rows(self):
        for a, cents, b in [(128,156,106),(175,91,187),(198,98,207)]:
            self.assertEqual(candidates(239,249,a,cents),[b])

    def test_tie_and_ambiguity(self):
        for cents in (12,13):
            self.assertIn(8,candidates(2,9,1,cents))
        self.assertGreater(len(candidates(2000,2000,1000,100)),1)
        self.assertEqual(crude(10,20,3,6),(1,1))
        with self.assertRaises(ValueError):
            candidates(10,20,10,100)

from unittest import TestCase
from findings.checks.eq_variance import PLOT, reconstruct


class OrderedProfiles(TestCase):
    def test_forest(self):
        rows,stats=reconstruct()
        self.assertEqual(rows,list(PLOT))
        self.assertEqual(stats,[.8930,.6566,1.1295,7.4024,.3149])

    def test_speech(self):
        from findings.checks.speech_files import YES, feasible
        self.assertEqual(len(YES),17)
        self.assertTrue(all(feasible(x) for x in YES))
        self.assertFalse(any(n==30 for x in YES for _,n in feasible(x)))
        self.assertEqual(feasible(739),[(17,23)])
        self.assertEqual(feasible(792),[(19,24)])
        self.assertEqual(feasible(182),[(2,11),(4,22)])

from itertools import permutations
from unittest import TestCase
from evaluation.ordered_profiles import profile_order
from findings.checks.eq_variance import PLOT, reconstruct


class OrderedProfiles(TestCase):
    def test_exact_expectation(self):
        for labels,w in [([1,2,1,2,None],2),([1,1,1,2,2,3,3],3)]:
            cases=set(permutations(labels))
            avg=sum(profile_order(p,w)['pairs'] for p in cases)/len(cases)
            self.assertAlmostEqual(avg,profile_order(labels,w)['expected'])

    def test_nonoverlap(self):
        self.assertEqual(profile_order([1,2]*8)['pairs'],0)
        self.assertEqual(profile_order([None,1,2,3]*2)['pairs'],0)
        out=profile_order(list(range(160))*2)
        self.assertEqual((out['lag'],out['run_lower_bound'],out['pairs']),(160,160,157))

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

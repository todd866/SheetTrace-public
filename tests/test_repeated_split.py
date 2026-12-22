from unittest import TestCase
from scipy.stats import chi2_contingency
from evaluation.repeated_split import candidates,pearson


class Inversion(TestCase):
    def test_reference(self):
        for m,n,t,p in [(170,309,38,218),(1160,429,1115,84),(20,20,8,70)]:
            for correct in (False,True):
                reference=[]
                for a in range(max(0,t-n),min(m,t)+1):
                    b=t-a
                    v=chi2_contingency([[a,m-a],[b,n-b]],correction=correct).pvalue
                    self.assertAlmostEqual(v,pearson(m,n,a,b,correct))
                    if round(v*1000)==p:reference.append((a,b))
                self.assertEqual(candidates(m,n,t,p,correct),reference)

    def test_invalid(self):
        with self.assertRaises(ValueError):pearson(4,5,5,0)
        with self.assertRaises(ValueError):candidates(4,5,9,500)

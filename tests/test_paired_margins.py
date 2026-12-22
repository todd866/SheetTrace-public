from evaluation.paired_margins import possibilities
from fractions import Fraction
from itertools import product
import unittest


class Paired(unittest.TestCase):
    def test_enumeration(self):
        for a,b,c,d in product(range(4),repeat=4):
            if a+b>c+d:
                continue
            brute={(pp,pn,np,nn) for pp,pn,np,nn in product(range(4),repeat=4)
                   if pp+pn==a and np+nn==b and pp+np<=c and pn+nn<=d}
            results=list(possibilities(a,b,c,d))
            self.assertEqual(len(results),len(brute))
            self.assertEqual(brute,{tuple(r[k] for k in ("pp","pn","np","nn")) for r in results})

    def test_case(self):
        rows=list(possibilities(13,11,8,17))
        self.assertEqual(len(rows),17)
        self.assertEqual(min(r["exact"] for r in rows),Fraction(1,32))
        self.assertEqual(max(r["chi"] for r in rows),6)
        self.assertEqual({r["pn"] for r in rows},set(range(5,14)))
        self.assertEqual(next(possibilities(0,0,0,0))["exact"],1)
        with self.assertRaises(ValueError):
            list(possibilities(3,1,0,3))


class Envelope(unittest.TestCase):
    def test_independent(self):
        from evaluation.paired_margins import envelope
        from scipy.stats import binomtest
        for a,b in ((8,3),(7,13),(2,6),(1,8),(0,0),(4,4),(51,52)):
            got = envelope(a,b,56)
            tests = []
            for overlap in range(max(0,a+b-56),min(a,b)+1):
                n = a+b-2*overlap
                tests.append(binomtest(a-overlap,n).pvalue if n else 1.)
            self.assertAlmostEqual(got["exact"][0],min(tests))
            self.assertAlmostEqual(got["exact"][1],max(tests))

    def test_missing(self):
        from evaluation.paired_margins import envelope
        for a,b in product(range(6),range(4)):
            all_tables={(pp,pn,np,nn) for pp,pn,np,nn in product(range(4),repeat=4)
                        if pp+pn+np+nn==3 and pp+np==b and a-2<=pp+pn<=a}
            self.assertEqual(envelope(a,b,5,2)["tables"],len(all_tables))
        with self.assertRaises(ValueError):
            envelope(3,4,5,2)

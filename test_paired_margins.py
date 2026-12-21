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

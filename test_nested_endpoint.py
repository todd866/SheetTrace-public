from unittest import TestCase
from itertools import product
from evaluation.nested_endpoint import feasible,ratios


class Composite(TestCase):
    def test_grid(self):
        self.assertEqual(feasible(564,10017,34,34,4,2,69),[(34,35),(35,34)])
        self.assertTrue(all(r>18 for a,b,r in ratios(564,10017,34,34,4,2,69)))
        self.assertEqual(feasible(564,10017,34,34,4,2,75),[])
        with self.assertRaises(ValueError):
            feasible(1,1,1,1,2,1,2)

    def test_all_small_cohorts(self):
        for m,n in product(range(1,4),repeat=2):
            def unions(size,base,extra):
                return {(z|((1<<base)-1)).bit_count() for z in range(1<<size)
                        if z.bit_count()==extra}
            for x,u,y,v in product(range(m+1),range(m+1),range(n+1),range(n+1)):
                for t in range(m+n+1):
                    expected=sorted((a,b) for a in unions(m,x,u) for b in unions(n,y,v) if a+b==t)
                    self.assertEqual(feasible(m,n,x,y,u,v,t),expected)

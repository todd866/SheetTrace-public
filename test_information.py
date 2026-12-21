from collections import Counter
from itertools import combinations, product
from unittest import TestCase
from findings.checks.cardiac_plots import pool, ROWS
from findings.checks.collection_ranks import conditional, reference, u2
from findings.checks.support_information import distribution, benchmark, entropy


class Information(TestCase):
    def test_assignments(self):
        for sizes in ((1,1,1),(2,3,1),(3,2,4),(5,5)):
            n = sum(sizes)
            indices = [i for i,m in enumerate(sizes) for _ in range(m)]
            for t in range(n+1):
                hist = Counter()
                info = []
                for assignment in combinations(range(n),t):
                    z = Counter(indices[i] for i in assignment)
                    hist[sum(m for i,m in enumerate(sizes) if 0<z[i]<m)] += 1
                    info.append(entropy(t,n)-sum(m*entropy(z[i],m) for i,m in enumerate(sizes))/n)
                for cap in (0,3,n):
                    self.assertEqual(distribution(sizes,t,cap),{k:v for k,v in hist.items() if k<=cap})
                check = benchmark([[(z[i],m) for i,m in enumerate(sizes)]])
                self.assertAlmostEqual(check['reference_bits'],sum(info)/len(info))
                self.assertAlmostEqual(check['expected'],sum(k*v for k,v in hist.items())/len(info))

    def test_conditioning(self):
        r = benchmark([[(2,2),(0,2)],[(1,1),(0,1)]])
        self.assertAlmostEqual(r['fraction'],1/3)
        self.assertAlmostEqual(r['expected'],8/3)

    def test_tied_ranks(self):
        groups = [[(0,True),(0,False),(2,False)],[(2,True),(4,True),(4,False),(1,False)]]
        choices = []
        for g in groups:
            options = [u2([(v,i in ids) for i,(v,_) in enumerate(g)])
                       for ids in combinations(range(len(g)),sum(p for _,p in g))]
            self.assertEqual(reference(g),Counter(options))
            choices.append(options)
        actual = conditional(groups)
        n = sum(abs(x+y-6)>=abs(sum(map(u2,groups))-6) for x,y in product(*choices))
        self.assertEqual(actual['extreme'],n)
        self.assertEqual(actual['assignments'],18)

    def test_printed_rows(self):
        r = pool(ROWS)
        self.assertEqual(r['interval'],[1.85,2.99,4.83])
        self.assertEqual(r['i2'],92.7)
        self.assertEqual(r['percent'],[14.21,8.11,13.76,16.69,15.36,14.93,16.93])
        self.assertEqual(r['ratios'],[2.53,17.83,13.49,1.41,1.05,3.66,1.94])

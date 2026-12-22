from unittest import TestCase
from evaluation.anchor_links import match, layers, independent, report
from findings.checks.prone_endpoint import sensitivity, omissions, feasible_icu
from findings.checks.score_space import analyse


class AnchorChecks(TestCase):
    def test_shortest(self):
        ids = {1:{'a'},2:{'a','b'},3:{'b','c'},4:{'c'}}
        index = {k:{i for i in ids if k in ids[i]} for k in 'abc'}
        self.assertEqual(list(layers({1},ids,index)),[{2},{3},{4}])

    def test_blind(self):
        meta = {i:(2022,'journal','trial',4) for i in range(6)}
        ids = {i:{str(i)} for i in meta}
        ids[3].add('1')
        n = {i:(10,0) for i in meta}
        result = list(match(meta,n,{1,2},{0,1,2},ids))
        self.assertEqual(result,[(1,4),(2,3)])
        n[3]=(10,2)
        self.assertEqual(result,list(match(meta,n,{1,2},{0,1,2},ids)))
        self.assertEqual(list(independent(result,ids)),[(1,4)])
        self.assertEqual(report(result,n)['right'],1)

    def test_endpoints(self):
        results = dict(sensitivity())
        self.assertEqual(results[27]['totals'],[607,2350,986,3019])
        self.assertAlmostEqual(results[27]['Q'],165.96,places=2)
        self.assertEqual(feasible_icu(),[(i,60-i) for i in range(16,39)])
        for k in ('OR','Q'):
            self.assertEqual(min((x[k],i) for i,x in enumerate(omissions()))[1],18)

    def test_score(self):
        r = analyse()
        self.assertEqual(round(r['auc'],3),.798)
        self.assertEqual((r['highError']['errors'],r['lowError']['errors']),(125,9))
        self.assertLess(r['score_bits'],r['highError']['bits'])
        self.assertLess(r['highError']['bits'],r['lowError']['bits'])

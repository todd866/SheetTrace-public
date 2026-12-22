from unittest import TestCase
from findings.checks.prone_endpoint import sensitivity, omissions, feasible_icu
from findings.checks.score_space import analyse


class AnchorChecks(TestCase):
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

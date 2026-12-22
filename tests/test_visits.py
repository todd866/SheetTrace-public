import unittest
from evaluation.visits import visits,describe,select
from findings.checks.diary import cell,witness


def example():
    def day(t,x,y):
        return {"title":t,"categories":[{"measurements":[
            {"groupId":g,"value":v,"spread":"1"} for g,v in [("b",y),("a",x)]]}]}
    return dict(groups=[{"id":"a"},{"id":"b"}],type="PRIMARY",paramType="MEAN",
                dispersionType="Standard Error",classes=[day("Day 4",0,1),day("Day 0",1,2),day("Day 2",1,0)])


class VisitTests(unittest.TestCase):
    def test_order_and_covariance(self):
        o=example()
        d=describe(o,visits(o))
        self.assertEqual(d["n"],2)
        self.assertEqual(d["order"],"opposite")
        self.assertFalse(d["excludes_0"])
        self.assertTrue(d["excludes_0.8"])
        o['groups'].reverse()
        self.assertEqual(describe(o,visits(o)),d)

    def test_reject_mixed_duplicate_and_missing(self):
        for title in ('Week 7','Days 3-4','Day 2','Baseline'):
            o=example()
            o['classes'][0]['title']=title
            self.assertIsNone(visits(o))
        for key,value in [('groupId','a'),('value','NaN'),('value','NA')]:
            o=example()
            o['classes'][0]['categories'][0]['measurements'][0][key]=value
            self.assertIsNone(visits(o))

    def test_prefer_primary(self):
        o=example()
        measures=[dict(o,type="SECONDARY"),o]
        self.assertEqual(select(dict(resultsSection=dict(outcomeMeasuresModule=dict(outcomeMeasures=measures))))[0],1)

    def test_possible_scores(self):
        self.assertFalse(list(cell(10,'190','1.52')))
        corrected=list(cell(10,'1.90','1.52'))
        self.assertEqual(len(corrected),1)
        self.assertEqual(sum(corrected[0]),19)
        self.assertFalse(list(cell(9,'3.90','2.69')))
        self.assertIsNone(witness(3,3,4))
        self.assertEqual(witness(3,3,5),(0,1,2))

    def test_aggregate(self):
        import json
        from pathlib import Path
        from evaluation.visits import counts
        records=json.loads((Path(__file__).parents[1]/'evaluation/visit_counts.json').read_text())
        self.assertEqual(counts(records.values()),dict(all=40,same=26,opposite=10,tie=4,any_flip=17,
                          with_sd=27,margin_flip=1,with_se=4,changed=1))
        self.assertEqual(records['NCT04824365']['result_number'],1)

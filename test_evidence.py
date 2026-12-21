from hashlib import sha256
import unittest
from evaluation.score import CASES, packet, score, HERE
from findings.checks.archive import audit, LINKS, BASE


class EvidenceTests(unittest.TestCase):
    def test_keys_and_prompts(self):
        for arm in ("short", "expanded", "guard"):
            order, p = packet(arm, 0)
            self.assertEqual(set(order), set(CASES))
            self.assertEqual(len(order), 8)
            for path, brief, extra, claims, a, b in CASES.values():
                self.assertTrue((HERE.parent / path).is_file())
                self.assertIn(brief, p)
                self.assertNotIn(path, p)
                self.assertEqual(extra in p, arm != "short")
                self.assertEqual(len(claims), 2)
            r = dict(arm=arm, repeat=0, sha256=sha256(p.encode()).hexdigest(),
                     answers={k:v[-2 if arm=="short" else -1] for k,v in CASES.items()})
            result = score(r)
            self.assertEqual(result["visible_agreement"], 16)
            self.assertEqual(result["unsupported_acceptances"], 3 if arm == "short" else 0)
            r["answers"].pop(order[0])
            with self.assertRaises(ValueError):
                score(r)

    def test_attachment_identity(self):
        xml = '<article xmlns:xlink="http://www.w3.org/1999/xlink">' + ''.join(
            f'<fig><label>{l}</label><graphic xlink:href="{n}"/></fig>' for l,n in LINKS.items()) + '</article>'
        for same in (True, False):
            def fetch(n, digest):
                if n == BASE + ".xml":
                    return xml.encode()
                return b"x" if same else n.encode()
            self.assertEqual(audit(fetch)["same_bytes"], same)


class DecisionTests(unittest.TestCase):
    def test_time_origin(self):
        from fractions import Fraction as F
        from findings.checks.discharge import early_bounds, net, post, threshold
        self.assertEqual(early_bounds(), (8,11))
        self.assertEqual([post(d) for d in (5,10)], [9,3])
        self.assertLess(net(F(1,100),F(post(5),1827)),0)
        self.assertGreater(net(F(1,100),F(post(10),1827)),0)
        self.assertEqual(net(threshold(F(12,1827)),F(12,1827)),0)

    def test_frame(self):
        from evaluation.sample import draw,sample
        self.assertEqual(len(sample()),84)
        self.assertIn((2022,4,'34727173'),sample())
        with self.assertRaises(ValueError):
            list(draw([(2022,'1'),(2021,'1')]))
        rows = [(2024,str(i)) for i in range(20)]
        self.assertEqual(list(draw(rows)),list(draw(reversed(rows))))

    def test_explicit_times(self):
        from evaluation.priority import classify
        self.assertEqual(classify('Score','Day 7'),'fixed')
        self.assertEqual(classify('Change in score','Day 7'),'other')
        self.assertEqual(classify('Score','through day 7'),'other')
        self.assertEqual(classify('Trajectory of scores','Day 7'),'profile')
        self.assertEqual(classify('Score','Days 7 and 10',True),'profile')
        self.assertEqual(classify('Score','Days 7 and 10'),'other')

    def test_schedules(self):
        from evaluation.schedules import contrasts, schedule
        self.assertEqual(schedule("SOFA","Days 3, 7, 10 and 14"),"profile")
        self.assertIsNone(schedule("SOFA","Days 3 and 3"))
        rows = [(True,"SOFA","Day 8"),(False,"sofa","Days 3, 7, 10 and 14")]
        self.assertEqual(dict(contrasts(rows)), {"symmetric":1,"same_name":1})
        self.assertNotIn("same_name",dict(contrasts([rows[0],(False,"Other","Days 1 and 2")])))

    def test_published_contrasts(self):
        from fractions import Fraction
        import json
        for name,row in json.loads((HERE/"contrasts.json").read_text()).items():
            counts = [sum(n for k,n in row.items() if (Fraction(k)>0)-(Fraction(k)<0)==s)
                      for s in (1,0,-1)]
            self.assertEqual(counts, {"strict":[1,1,5],"broad":[203,127,45],
                                      "symmetric":[158,93,14],"same_name":[20,5,0]}[name])

    def test_label_integrity(self):
        from evaluation.score import results
        runs = results(HERE/"labels.json")
        self.assertEqual(len(runs),6)
        for r in runs.values():
            self.assertLessEqual(r["retained"],6)
            self.assertLessEqual(r["unsupported_acceptances"],10)

    def test_trace_scope(self):
        import json
        from evaluation.sample import sample
        trace = json.loads((HERE/"discharge.json").read_text())
        s = trace["sample"]
        self.assertIn((s["year"],s["rank"],s["pmid"]), sample())
        self.assertFalse(trace["score_main_recommendation"])
        self.assertNotEqual(trace["target"]["origin"],trace["measurement"]["origin"])
        self.assertTrue((HERE.parent/"findings"/(trace["record"]+".md")).is_file())

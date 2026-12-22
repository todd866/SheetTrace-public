import unittest, json
from fractions import Fraction
from pathlib import Path
from evaluation.coverage import compare, outcome, summarize
from findings import build


class Coverage(unittest.TestCase):
    def test_two_arms(self):
        m = [dict(groupId="a", value="0"), dict(groupId="b", value="1")]
        a = dict(groupIds=["a"], pValue="0.02")
        o = dict(
            groups=[dict(id="a"), dict(id="b")],
            classes=[dict(categories=[dict(measurements=m)])],
            analyses=[a],
        )
        self.assertFalse(outcome(o)["strict"])
        a.update(groupIds=["a", "b"])
        self.assertTrue(outcome(o)["strict"])
        m[1]["value"] = "NA"
        self.assertIsNone(outcome(o))

    def test_equal_strata(self):
        rows = [
            dict(name=name, kind="PRIMARY", param="MEAN", tag=tag, any=flag)
            for name, tag, flag in [
                ("a", "fixed", 1),
                ("a", "fixed", 1),
                ("a", "profile", 0),
                ("b", "fixed", 0),
                ("b", "profile", 1),
            ]
        ]
        self.assertEqual(compare(rows, "any", ("name",)), [Fraction(1, 2)] * 2)
        self.assertEqual(compare(rows, "any", ()), [Fraction(2, 3), Fraction(1, 2)])

    def test_ledger(self):
        d = json.loads(
            Path(__file__)
            .parents[1]
            .joinpath("evaluation", "coverage_counts.json")
            .read_text()
        )
        for label, expected in d["results"].items():
            pairs = [
                list(map(Fraction, row[label]))
                for row in d["ledger"].values()
                if label in row
            ]
            self.assertEqual(summarize(pairs), expected)

    def test_registry_target(self):
        rows = build.load()
        entries = json.loads(build.feeds(rows)["annotations.jsonld"])["items"]
        self.assertTrue(all(r["target"] for r in entries))
        targets = {r["id"].split("/")[-1].split(".")[0]: r["target"] for r in entries}
        for r in rows:
            if r["trials"] and not r["papers"]:
                expected = ["https://clinicaltrials.gov/study/" + t for t in r["trials"]]
                self.assertEqual(targets.get(r["id"]), expected if build.holds(r) else None)

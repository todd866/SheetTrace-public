from collections import defaultdict
from xml.etree.ElementTree import fromstring
import unittest
from evaluation.uptake import match, links, compare


class Uptake(unittest.TestCase):
    def test_disjoint_scarce(self):
        ids = defaultdict(set, {"b": {"1"}, "d": {"1"}})
        rows = {k: ("J", 2022, True, 1, 4, k in "ab") for k in "abcd"}
        rows["e"] = ("J", 2022, True, 1, 9, False)
        self.assertEqual(match(rows, ids), [("b", "c"), ("a", "d")])

    def test_conflicting(self):
        t = fromstring("""<x><ref id="a"><pub-id pub-id-type="doi">AA</pub-id></ref>
        <ref id="b"><pub-id pub-id-type="doi">bb</pub-id><pub-id pub-id-type="pmid">3</pub-id></ref>
        <table-wrap><xref ref-type="bibr" rid="a b"/></table-wrap></x>""")
        self.assertEqual(
            links(t, {"aa": "1", "bb": "2"}, {"1", "2", "3"}), ({"1"}, {"1"})
        )

    def test_sensitivity(self):
        events = {"a": {"k", "i"}, "b": {"k"}}
        ids = defaultdict(set, {"k": {"1"}, "b": {"1"}})
        for mode in ["external", "unshared"]:
            self.assertEqual(
                compare([("a", "b")], events, ids, mode)["positive_only"], 1
            )
        self.assertEqual(compare([("a", "b")], events, ids, "full")["both"], 1)

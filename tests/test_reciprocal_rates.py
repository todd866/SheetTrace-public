from xml.etree.ElementTree import fromstring
from evaluation.reciprocal_rates import hits
import unittest


class ReciprocalRates(unittest.TestCase):
    def scan(self, *cells):
        return list(hits(fromstring("<table>"+"".join(
            f"<tr><td>{v}</td></tr>" for v in cells)+"</table>")))

    def test_repeated(self):
        self.assertEqual(len(self.scan("4/9 (55.6%)","5/9 (44.4%)","4/9 (55.6%)")),2)

    def test_exclusions(self):
        for cells in [("4/9 (44.4%)","5/9 (55.6%)"),
                      ("4/9 (55.6%)","10/18 (44.4%)"),
                      ("4/9 (55.6%)","","","","","5/9 (44.4%)"),
                      ("4/9 (55.6)","5/9 (44.4)")]:
            self.assertFalse(self.scan(*cells))

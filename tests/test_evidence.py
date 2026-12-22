import unittest
from findings.checks.archive import audit, LINKS, BASE


class EvidenceTests(unittest.TestCase):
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
        from findings.checks.discharge import RATES, early_bounds, threshold
        self.assertEqual(early_bounds(), (8,11))
        self.assertEqual([round(float(100*threshold(r)),1) for r in RATES.values()], [1.9,1.8,.4,.8])

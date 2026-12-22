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
        from fractions import Fraction as F
        from findings.checks.discharge import early_bounds, net, post, threshold
        self.assertEqual(early_bounds(), (8,11))
        self.assertEqual([post(d) for d in (5,10)], [9,3])
        self.assertLess(net(F(1,100),F(post(5),1827)),0)
        self.assertGreater(net(F(1,100),F(post(10),1827)),0)
        self.assertEqual(net(threshold(F(12,1827)),F(12,1827)),0)

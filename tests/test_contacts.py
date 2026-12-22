from unittest import TestCase
from evaluation.contacts import histories, analyse, orders
from findings.checks.periods import check
from fractions import Fraction


class Contacts(TestCase):
    def setUp(self):
        self.m = {
            i: (2022 if i < 2 else 2023, "j", "other", 10, int(i % 2 == 0))
            for i in range(4)
        }
        self.links = {i: {str(i % 2)} for i in self.m}
        self.c = {i: (10, x[4]) for i, x in self.m.items()}

    def test_block(self):
        self.assertEqual(
            histories(self.m, self.links, {0: {"x"}, 2: {"x"}})[0], {3: {1}}
        )
        self.assertEqual(histories(self.m, self.links, {}, True)[0], {})

    def test_later_outcome_cannot_change_matching(self):
        r, p = analyse(self.m, self.links, {}, self.c, {})
        self.assertEqual(p, [[2, 3, [0], [1]]])
        self.assertEqual(r["disjoint"]["difference"], 1)
        self.assertEqual(orders(self.m, self.links, {}, self.c, 5)["pairs"], [1, 1, 1])
        self.m[2] = (*self.m[2][:4], 0)
        self.assertEqual(analyse(self.m, self.links, {}, self.c, {})[1], p)

    def test_suppression(self):
        m = {i: (2022 if i < 100 else 2023, "j", "other", 10, 0) for i in range(101)}
        self.assertFalse(histories(m, {i: {"common"} for i in m}, {})[0])

    def test_direction(self):
        self.assertEqual(check(), (Fraction(268, 387), Fraction(893, 368)))

from unittest import TestCase
from findings.checks.profile_overlap import audit, COLS


class Overlap(TestCase):
    def test_membership(self):
        def row(i, death):
            return [str(i)] * 11 + [
                "death" if death else "survival",
                str(int(death)),
                str(int(not death)),
                "death" if death else "survival",
            ]

        raw = [
            [str(i)] * 17 + [label]
            for i, label in [(1, "death"), (2, "survival"), (3, "survival")]
        ]
        raw[1][COLS[3]] = "NA"
        a = [row(1, True), row(2, False)]
        b = [row(1, True), row(1, True), row(3, False)]
        r = audit(raw, a, b)
        self.assertEqual(r["membership_correct"], 3)
        self.assertEqual(r["death"]["test_unique"], 1)
        self.assertEqual(r["survival"]["seen"], 0)
        self.assertEqual(r["stored_auc"], 1)
        with self.assertRaises(ValueError):
            audit(raw, a, b + [row(4, True)])
        with self.assertRaises(ValueError):
            audit(raw, a, b + [row(3, True)])

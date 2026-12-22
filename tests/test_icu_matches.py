import unittest
from findings.checks import icu_matches as m, barcelona as b


class MatchChecks(unittest.TestCase):
    def test_primary(self):
        r = m.summary()
        self.assertEqual(r["controls"]["primary_reviews"], 8)
        self.assertEqual(
            r["controls"]["counts"],
            dict(
                primary_icu=19,
                secondary_icu=5,
                secondary_neither=1,
                secondary_different_denominators=1,
            ),
        )
        self.assertEqual(list(r["index"].values()), ["mortality"] * 4)
        self.assertEqual(
            m.classify("Maghbooli", (6, 53, 10, 63)), "different_denominators"
        )

    def test_icu(self):
        r = m.summary()
        self.assertEqual(r["added_events"], [True] * 4)
        self.assertEqual(
            [sum(x[3] for x in a) for a in [m.PRINTED, m.SOURCE]], [206, 177]
        )
        self.assertEqual([round(x, 2) for x in r["printed"]], [0.88, 0.51, 1.52])
        self.assertEqual([round(x, 2) for x in r["source"]], [0.75, 0.43, 1.30])

    def test_icu_omission(self):
        r = b.analyse(b.ICU)
        for key, expected in [
            ("published", [0.36, 0.14, 0.89]),
            ("omit_preprint", [0.37, 0.09, 1.58]),
            ("omit_both", [0.20, 0.01, 4.26]),
        ]:
            self.assertEqual(
                [round(v, 2) for v in r[key]["labelled_rct"]["rr_ci"]], expected
            )
        self.assertEqual(r["published"]["all"]["totals"], [83, 1267, 274, 1208])
        self.assertEqual(r["omit_preprint"]["all"]["totals"], [53, 716, 194, 829])

    def test_mortality(self):
        r = b.analyse(b.DEATH)
        self.assertEqual(r["published"]["all"]["totals"], [115, 1571, 295, 1820])
        self.assertEqual(
            [round(v, 2) for v in r["published"]["all"]["rr_ci"]], [0.52, 0.36, 0.75]
        )
        self.assertAlmostEqual(
            r["omit_preprint"]["labelled_rct"]["rr_ci"][0], 0.6143, places=4
        )

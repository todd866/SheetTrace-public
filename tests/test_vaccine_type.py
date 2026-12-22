from unittest import TestCase
from findings.checks.vaccine_type import results, combine, FLU, LABELLED_COVID


class VaccineType(TestCase):
    def test_subgroup(self):
        a, n, c, m = LABELLED_COVID[0]
        self.assertEqual((round(100 * a / n, 1), round(100 * c / m, 1)), (53.1, 53.2))
        r = results()
        self.assertEqual(round(r["z"], 2), 0.13)
        self.assertEqual(
            [round(r["labelled"][k], 2) for k in ("risk_ratio", "low", "high", "p")],
            [1, 0.97, 1.03, 0.90],
        )

    def test_pooled(self):
        r = results()
        self.assertEqual(r["printed"]["totals"], [300410, 384047, 298669, 387396])
        self.assertEqual(r["flu"]["totals"], [295380, 372855, 293396, 373895])
        for name, value in [
            ("printed", 1.009758),
            ("without_labelled", 1.009920),
            ("flu", 1.009471),
            ("flu_combined", 1.009536),
            ("both_changes", 1.009991),
        ]:
            self.assertEqual(round(r[name]["risk_ratio"], 6), value)
        self.assertEqual(combine(FLU)[6], (12666, 20763, 6240, 10281))
        with self.assertRaises(ValueError):
            combine(FLU[:7] + [(6265, 10321, 6239, 10281)])

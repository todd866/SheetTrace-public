import unittest
from findings.checks.mortality_rows import FULL, ROWS, WITNESS, report


class MortalityRows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = report()

    def test_figure(self):
        self.assertEqual(
            list(map(sum, zip(*(ROWS[i] for i in FULL)))), [136, 1498, 219, 540]
        )
        self.assertEqual(
            [round(x, 1) for x in self.r["weights"]],
            [4.5, 9.8, 7.7, 27.4, 18.6, 4.5, 1.3, 1.3, 4.4, 20.6],
        )
        for k in ["published", "combine_he"]:
            self.assertEqual([round(x, 2) for x in self.r[k]], [0.45, 0.37, 0.55])
        self.assertAlmostEqual(self.r["combine_he"][0], 0.45091006)

    def test_closed_search(self):
        for k in ["MH", "MH_196"]:
            self.assertEqual(
                self.r["searches"][k], dict(rct=[(2, 10, 10)], granule=[(5, 9, 10, 10)])
            )
        self.assertEqual(len(self.r["searches"]["inverse_variance"]["rct"]), 2)
        self.assertEqual(self.r["searches"]["inverse_variance"]["granule"], [])

    def test_non_identification(self):
        self.assertNotIn(WITNESS, ROWS.values())
        for scenario in ["eleven", "synthetic"]:
            d = self.r["partitions"][scenario]
            self.assertEqual([round(x["q"], 2) for x in d.values()], [2.29, 3.84, 7.27])
            for k, idx, expected in [
                ("design", 0, [0.53, 0.42, 0.67]),
                ("formulation", 3, [0.51, 0.41, 0.63]),
                ("male_share_candidate", 1, [0.54, 0.45, 0.65]),
            ]:
                self.assertEqual(
                    [round(x, 2) for x in d[k]["subgroups"][idx]], expected
                )
        self.assertAlmostEqual(self.r["p_for_reported_q"], 0.00701158)

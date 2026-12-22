from unittest import TestCase
from findings.checks.cova import bounds, minimum, witness


class Imputation(TestCase):
    def test_counts(self):
        self.assertEqual(
            bounds(),
            dict(primary=[3, 2], version=[2, 2, 2, 1], discharge=[8, 5], joint=[11, 7]),
        )
        self.assertEqual(witness(), 18)

    def test_precision(self):
        self.assertEqual(minimum(5, ["5.00"]), 0)
        self.assertEqual(minimum(5, ["5.01"]), 1)
        self.assertEqual(minimum(5, ["3.00", "3.01"]), 1)
        self.assertEqual(minimum(5, ["3.00", "3.02"]), 2)
        with self.assertRaises(ValueError):
            minimum(10, ["9.99"])

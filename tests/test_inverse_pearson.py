import unittest, importlib.util
from evaluation.inverse_pearson import invert


@unittest.skipUnless(importlib.util.find_spec("scipy"), "requires SciPy")
class Inverse(unittest.TestCase):
    def test_unique(self):
        n, z = invert([93, 69, 26, 10], [48, 42, 22, 8], 74, "0.6155", missing=1)
        self.assertEqual(n, 13400)
        self.assertEqual([(x["row"], x["missing"]) for x in z], [([28, 28, 12, 5], 1)])
        n, z = invert([64, 138], [58, 63], 74, "0.0007")
        self.assertEqual(n, 48)
        self.assertEqual([x["row"] for x in z], [[40, 34]])

    def test_many(self):
        n, z = invert([10, 10], [10, 10], 10, "0.0")
        self.assertEqual(n, 11)
        self.assertGreater(len(z), 1)
        with self.assertRaises(ValueError):
            invert([5, 5], [4, 4], 9, "0.5")
        with self.assertRaises(ValueError):
            invert([5, 5], [4, 4], 7, "0.5", limit=2)

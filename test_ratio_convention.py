import unittest
from evaluation.ratio_convention import modes, pearson3


class Convention(unittest.TestCase):
    def test_choices(self):
        self.assertEqual(modes((58,377,133,10)), [1])
        self.assertEqual(modes((24,229,1048,100)), [0])
        self.assertEqual(modes((0,12,0,1)), [0,1])
        self.assertEqual(modes((3,5,45,1)), [])

    def test_pearson(self):
        self.assertAlmostEqual(pearson3([(24,229),(38,352),(58,435)]),.42620776139533)
        self.assertEqual(pearson3([(1,2),(2,4),(4,8)]),1)
        with self.assertRaises(ValueError):
            pearson3([(1,2),(2,4),(9,8)])

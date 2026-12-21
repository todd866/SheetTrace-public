from unittest import TestCase
from evaluation.arm_partition import violations


class Partition(TestCase):
    def test_independent_margins(self):
        self.assertEqual(violations([8,5,6,19],[0]*4,[8,6,6,20]),
                         dict(totals=[],partition=[1,3]))
        self.assertEqual(violations([2,1,2,5],[0,0,1,1],[2,1,1,4]),
                         dict(totals=[],partition=[]))
        self.assertEqual(violations([1,1,1],[1,1,1],[0]*3),
                         dict(totals=[0,1],partition=[]))
        with self.assertRaises(ValueError):
            violations([1,2],[0],[1,2])

import unittest
from findings.checks.diary import cell,witness


class VisitTests(unittest.TestCase):
    def test_possible_scores(self):
        self.assertFalse(list(cell(10,'190','1.52')))
        corrected=list(cell(10,'1.90','1.52'))
        self.assertEqual(len(corrected),1)
        self.assertEqual(sum(corrected[0]),19)
        self.assertFalse(list(cell(9,'3.90','2.69')))
        self.assertIsNone(witness(3,3,4))
        self.assertEqual(witness(3,3,5),(0,1,2))

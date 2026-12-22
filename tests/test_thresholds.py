from fractions import Fraction as F
from unittest import TestCase
from findings.checks.integer_score import TABLE, matrices, area_range
from findings.checks.score_space import analyse
from findings.checks.threshold_counts import area, count, rates


class Thresholds(TestCase):
    def test_thresholds(self):
        for i,expected in [('5.5',{145,146}),('6',{129,130})]:
            self.assertEqual({r[-1] for r in matrices(TABLE[i],accuracy=False)},expected)
        self.assertEqual(area_range(),(F('0.794'),F('0.80175'),F('0.8095')))
        self.assertFalse(any(219==tp+tn for _,tp,tn,_ in matrices(TABLE['5.5'],accuracy=False)))

    def test_half_a_point_below(self):
        patients = [(5, 0), (5.5, 1), (5.5, 0), (6, 1), (7, 0)]
        self.assertEqual(count(patients, 6, 6), (1, 1, 1, 2))
        self.assertEqual(count(patients, 5.5, 6), (2, 2, 1, 2))  # the two patients with 5.5 are on both sides
        self.assertEqual(rates(1, 1, 1, 3), [50, 75, 50, 75, 100 / 3])
        self.assertEqual(area(patients), 3.5 / 6)

    def test_cube(self):
        data = analyse(certificate=True)
        cells,moves = data['certificate']
        self.assertEqual(data['profile_11100'],((17,16),(0,33)))
        self.assertEqual(len(moves),22)
        for i,(a,b) in enumerate(cells):
            self.assertLessEqual(sum(max(0,-v[i]) for v in moves),a)
            self.assertLessEqual(sum(max(0,v[i]) for v in moves),b)
        rows = []
        for v in moves:
            for k in range(6):
                self.assertEqual(sum(x for i,x in enumerate(v) if i.bit_count()==k),0)
            for j in range(5):
                self.assertEqual(sum(x for i,x in enumerate(v) if i & (1<<j)),0)
            rows.append(list(map(F,v)))
        rank = 0
        for j in range(32):
            pivot = next((i for i in range(rank,len(rows)) if rows[i][j]),None)
            if pivot is None:
                continue
            rows[rank],rows[pivot] = rows[pivot],rows[rank]
            r = rows[rank]
            for i in range(rank+1,len(rows)):
                rows[i] = [a-b*rows[i][j]/r[j] for a,b in zip(rows[i],r)]
            rank += 1
        self.assertEqual(rank,22)

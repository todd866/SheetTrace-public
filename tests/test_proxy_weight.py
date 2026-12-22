from unittest import TestCase
from evaluation.proxy_weight import pool


class Weights(TestCase):
    def test_reverse(self):
        rows=[(3,17,1,85),(4,113,1,161)]
        p=pool(rows)
        rev=pool([(b,n,a,m) for a,m,b,n in rows])
        self.assertEqual(sum(p['shares']),1)
        self.assertEqual(p['shares'],rev['shares'])
        self.assertAlmostEqual(p['estimate'][0]*rev['estimate'][0],1)
        self.assertAlmostEqual(p['estimate'][1]*rev['estimate'][2],1)

    def test_empty_or_zero(self):
        for rows in [[],[(0,54,1,137)],[(3,3,1,7)]]:
            with self.assertRaises(ValueError):pool(rows)

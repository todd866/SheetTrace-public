from evaluation.translated_windows import detect
import unittest


class Translations(unittest.TestCase):
    def test_shift(self):
        a=[1.1,4.8,3.2,2.1,4.7,8.1,7.3,8.5,2.4,3.1]
        self.assertEqual(detect([[x,x+.2] for x in a]),
                         [dict(columns=[0,1],starts=[0,0],length=10,aligned=True)])
        self.assertFalse(detect([[x,x] for x in a]))
        self.assertFalse(detect([[x,x+.2+(i==4)] for i,x in enumerate(a)]))
        self.assertFalse(detect([[x,x+.2] for x in sorted(a)]))
        self.assertFalse(detect([["id","v"]]+[[x,x+.2] for x in a]))
        self.assertEqual(detect([[x] for x in a]+
                                [[x-.3] for x in a])[0]['starts'],[0,10])

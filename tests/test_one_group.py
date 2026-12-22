from unittest import TestCase
from evaluation.one_group import matches, wald, odds


class Exchange(TestCase):
    def test_order(self):
        self.assertEqual(matches(33,1100,22,767,461),["second"])
        self.assertEqual(matches(34,136,16,111,395),["second"])
        self.assertEqual(matches(34,136,18,29,415),["printed"])
        self.assertEqual(matches(10,10,5,5,100),["printed","first","second","both"])
        with self.assertRaises(ValueError):
            odds(34,136,0,88)

    def test_interval(self):
        self.assertEqual(tuple(round(x,2) for x in wald(35,135,26,63)),(3.30,1.44,7.57))
        for a in range(1,11):
            for b in range(1,16):
                self.assertEqual(odds(11,16,a,b)*odds(11,16,11-a,16-b),1)

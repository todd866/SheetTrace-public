from fractions import Fraction
from itertools import product
import unittest

from evaluation.registration_pairs import screen
from findings.checks.ventilation import bounds


class CohortTests(unittest.TestCase):
    def test_registration(self):
        mentions = [('a','x'), ('a','x'), ('b','x'), ('c','x'), ('c','y')]
        reviews = [('one','aac'), ('two','abca')]
        self.assertEqual(list(screen(mentions, reviews)), [('two','x',['a','b'])])

    def test_ventilation(self):
        self.assertEqual(bounds((227,598), (214,520), 1102),
                         ((Fraction(227,1102),214,243), (Fraction(441,1039),0,520)))

    def test_small_margins(self):
        for a,b,c,d in product(range(4), repeat=4):
            n = a+b+c+d
            for cap in range(max(a+b,c+d), n+1):
                options = [(Fraction(a+c-i,n-i-j),i,j)
                           for i in range(min(a,c)+1) for j in range(min(b,d)+1)
                           if 0 < n-i-j <= cap]
                if options:
                    self.assertEqual(bounds((a,b),(c,d),cap), (min(options),max(options)))
                else:
                    with self.assertRaises(ValueError):
                        bounds((a,b),(c,d),cap)

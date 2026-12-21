from itertools import combinations, product
import unittest
from evaluation.rank_reversal import envelope
from evaluation.observation_bits import bits, predictive_gain


class Observation(unittest.TestCase):
    def test_information(self):
        self.assertAlmostEqual(bits([[1,0],[0,1]]),1)
        self.assertAlmostEqual(bits([[0,0],[4,1],[8,2]]),0)
        self.assertAlmostEqual(bits([[264,1],[263,46]]),0.065477661)
        self.assertAlmostEqual(predictive_gain([[23,1],[263,46]]),0.000765669)
        self.assertAlmostEqual(bits([[3319,4],[44,2]]),0.002083129789)

    def test_sharp_with_ties(self):
        def concordance(scores, positives):
            return sum(int(scores[i]>x)*2+int(scores[i]==x)
                       for i in positives for j,x in enumerate(scores)
                       if j not in positives)
        for a in product(range(3), repeat=5):
            b = (1,2,1,0,2)
            for k,lo,hi,den in envelope(a,b,[1,0,0,0,0],[0,1,1,0,1]):
                gaps = []
                for changed in combinations((1,2,4),k):
                    pos = (0,*changed)
                    gaps.append(concordance(a,pos)-concordance(b,pos))
                self.assertEqual((lo,hi,den),(min(gaps),max(gaps),2*(1+k)*(4-k)))

    def test_guard(self):
        with self.assertRaises(ValueError):
            list(envelope([2,1],[1,2],[1,0],[1,0]))
        with self.assertRaises(ValueError):
            list(envelope([1],[1,2],[1,0],[0,1]))

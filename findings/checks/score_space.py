"""ST-071. Recover threshold and component counts. Check the two synthetic Lean witnesses."""
from fractions import Fraction
from math import log2
from pathlib import Path
import re

# Sensitivity, specificity, PPV, NPV. Preserve the precision of the printed values.
SCORE = [('99','20.1','48.6','96.4'),('91.7','45.9','56.3','87.9'),
         ('77.9','70.1','66.5','80.7'),('51','87.7','75.9','70.1'),('14.7','97.4','81.1','60')]
COMPONENT = [('0.706','0.664','0.615','0.748'),('0.848','0.504','0.565','0.813'),
             ('0.520','0.739','0.602','0.669'),('0.515','0.817','0.682','0.689'),
             ('0.755','0.489','0.529','0.724')]


def compatible(n,d,s,scale):
    return d>0 and abs(Fraction(scale*n,d)-Fraction(s))*2*10**len(s.partition('.')[2]) <= 1


def possibilities(row,scale):
    sens,spec,ppv,npv = row
    return [(x,y) for x in range(205) if compatible(x,204,sens,scale)
            for y in range(269) if compatible(268-y,268,spec,scale)
            and compatible(x,x+y,ppv,scale) and compatible(268-y,472-x-y,npv,scale)]


def info(cells):
    def h(a,b):
        return sum(-n*log2(n/(a+b)) for n in (a,b) if n)
    return (h(204,268)-sum(h(*cell) for cell in cells))/472


def analyse():
    def single(row,scale):
        only, = possibilities(row,scale)
        return only
    tails = [(204,268)]+[single(row,100) for row in SCORE]+[(0,0)]
    hist = [(a-c,b-d) for (a,b),(c,d) in zip(tails,tails[1:])]
    margins = [single(row,1) for row in COMPONENT]
    twice = sum(a*(b+2*sum(t for _,t in hist[:i])) for i,(a,b) in enumerate(hist))
    out = dict(hist=hist,margins=margins,auc=twice/(2*204*268),score_bits=info(hist))
    lean = (Path(__file__).resolve().parents[2]/'Score.lean').read_text()
    for name in ('highError','lowError'):
        block = lean.split('def '+name+' : List Cell := [')[1].split(']')[0]
        cells = [(int(a),int(b)) for a,b in re.findall(r'\((\d+), *(\d+)\)',block)]
        def totals(test):
            return tuple(map(sum,zip(*(x for i,x in enumerate(cells) if test(i)))))
        if len(cells)!=32 or [totals(lambda i:i.bit_count()==k) for k in range(6)]!=hist:
            raise ValueError('score mismatch')
        if [totals(lambda i:i & 2**k) for k in reversed(range(5))]!=margins:
            raise ValueError('component mismatch')
        out[name] = dict(errors=sum(min(x) for x in cells),bits=info(cells))
    return out


if __name__ == '__main__':
    print(analyse())

"""ST-072. Match the printed numerals, then test the indicated arithmetic."""
from fractions import Fraction
from hashlib import sha256
from urllib.request import urlopen
import re

# PDF page, point, lower, upper
RATIOS = [
    (9227474,7,'1.115','1.088','1.1142'),
    (9273938,8,'2.57','0.53','1.78'),
    (8953154,9,'0.986','1.007','1.021'),
    (8953154,9,'0.968','1.019','1.045'),
    (9686740,7,'0.39','0.64','2.37'),
    (7996832,8,'0.81','0.83','1.32'),
    (8432083,6,'4.22','5.4','16.2'),
    (9349423,11,'1.93','0.52','0.89'),
    (9654161,8,'2.4','0.7','1.9'),
]
# PDF page, 3 counts in print order, index of total
PARTS = [
    (13141935,5,(17,9,2),0), (10140778,5,(334,86,174),0),
    (11592550,4,(87,75,165),2), (11592550,4,(59,179,472),2),
    (11592550,4,(65,204,348),2), (11592550,4,(9,79,98),2),
    (8149291,4,(52,9,44),0), (8149291,4,(64,12,51),0),
    (9607194,3,(139,72,66),0), (10253326,4,(32,984,984),2),
    (10253326,4,(75,4009,83),2), (8430900,6,(1650,1910,3536),2),
]


def outside(point, lower, upper):
    def half(s):
        return Fraction(1,2*10**len(s.partition('.')[2]))
    return (Fraction(point)+half(point)<Fraction(lower)-half(lower) or
            Fraction(point)-half(point)>Fraction(upper)+half(upper))


def verify(k,b):
    import pymupdf
    if sha256(b).hexdigest()!=HASHES[k]:
        raise ValueError('changed PDF')
    with pymupdf.open(stream=b,filetype='pdf') as doc:
        for i,p,x,l,u in RATIOS:
            if i!=k:
                continue
            s=' '.join(doc[p-1].get_text().split())
            if not outside(x,l,u) or not re.search(r'(?<![\d.])'+re.escape(x)+r'[^0-9]{1,12}'+re.escape(l)+r'[^0-9]{1,8}'+re.escape(u)+r'(?![\d.])',s):
                raise ValueError((k,p,x))
        for i,p,cells,t in PARTS:
            if i!=k:
                continue
            s=' '.join(doc[p-1].get_text().split())
            pattern=r'(?<![\d.])'+r'\s*\([\d.%]+\)\s*'.join(map(str,cells))+r'\s*\('
            if sum(cells)==2*cells[t] or not re.search(pattern,s):
                raise ValueError((k,p,cells))


HASHES = {
    9273938: '064f91335e26bdbd228e13701f7babc380105fbdadbd90c7e6bcce9a7af431f0',
    9227474: 'e1de547bf9332e0f2a7ba13293d29c6252f992aeca25f932a13886139bd955fd',
    9349423: '26152acbc7edf31ee51953ecb9cdbaef2a127ba2588cce4c6147df9d47bde703',
    8953154: '0ef763003a6368d998c763841fcb040b7f2b64da67546db673f2a44165306053',
    9686740: '2c723ce296edf3b70d5c21a1d3ccef4c55b36fe75eb83e03ff814d1524a2e46a',
    7996832: '5857b548c490519c28b0e37a96e0794dc39ca99813d62a0e401af6acaa5de1b1',
    8432083: '91ac956394d90ce640309217f7ee4ab35a54aae819eaae692cfc909586cfb7b2',
    9654161: '11e018ca4d5194d1a4f8aeab5720fa476eac8205a40c78f8dccf49aa2e47549e',
    13141935: 'e424808688e01dbf9db5f861c4b630b0104dbaf14f618b2dd526a5b46b2d8391',
    10140778: 'bb9327e416d79d939fcbb45e2c1c426504f8e0f4a00c43a99c8fa8e3d013c596',
    11592550: '2de1c7d58b56347d9d299815acc3a8da53a320df65f56105461bff66e38aff94',
    8149291: '47b5c117d6c1d64b3b00d4373629145cc5043ed54ab79e9f76637be6123138ac',
    9607194: 'e4d3857bb2344c031fb9f9c6a04106e2e72b3e1d8d993b6f552ccde13caa2fc9',
    10253326: '65596eeeb13662039e4e957dd124eb5f0ddec10a2be3f4494654ba975f4b97f3',
    8430900: 'e1a9c9ef66e988ad8765827fad3085186e3811c23618c3d61b1a862323f1ecd9',
}


if __name__ == '__main__':
    for k in HASHES:
        with urlopen(f'https://pmc-oa-opendata.s3.amazonaws.com/PMC{k}.1/PMC{k}.1.pdf',timeout=35) as f:
            verify(k,f.read(16000000))
        print(k,'checked')

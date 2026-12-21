"""ST-141. Compare fixed interior coordinates. No patient data or image output."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

import numpy as np
from PIL import Image
from scipy.signal import correlate
from scipy.ndimage import gaussian_filter, map_coordinates


def asset(pmc, name, digest):
    data = subprocess.check_output(["curl", "-fsSL", "--max-time", "90",
        "--max-filesize", "20000000", f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{name}"])
    if sha256(data).hexdigest() != digest:
        raise ValueError("Source version changed")
    return data


def gray(f):
    with Image.open(f) as im:
        return np.asarray(im.convert("L"), dtype=float)


def corr(a, b):
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def best_translation(im, left):
    # Every integer translation of the fixed C patch inside a 420 by 310 window.
    assert im.shape == (1171, 2559)
    patch = im[110:380, 1100:1420]
    target = im[80:390, left:left+420]
    centered = patch - patch.mean()
    def sums(x):
        a = np.pad(x, ((1,0),(1,0))).cumsum(0).cumsum(1)
        return a[270:,320:] - a[:-270,320:] - a[270:,:-320] + a[:-270,:-320]
    variance = sums(target**2) - sums(target)**2 / patch.size
    scores = correlate(target, centered, mode="valid", method="fft") / np.sqrt(
        variance * np.sum(centered**2))
    y, x = map(int, np.unravel_index(scores.argmax(), scores.shape))
    score = corr(patch, target[y:y+270,x:x+320])
    assert scores.shape == (41,101) and abs(score-scores[y,x]) < 1e-8
    return x+left, y+80, score


def rotated(a, b, x0, x1, u, v, dx, dy):
    # Earlier crop to later crop, invert the measured similarity transform.
    y, x = np.mgrid[10:100, 15:136]
    xx = (u*(x-dx)-v*(y-dy))/(u*u+v*v)
    yy = (v*(x-dx)+u*(y-dy))/(u*u+v*v)
    keep = (xx>8)&(xx<242)&(yy>8)&(yy<146)
    if a.shape == (612, 719):
        # The first paper's Figure 1 has narrower panels than Figure 2.
        keep &= (xx+x0 < (246 if x0==25 else 470)) & (yy+24 < 160)
    sample = map_coordinates(a, [yy[keep]+24, xx[keep]+x0], order=1)
    return int(keep.sum()), corr(sample, b[y[keep]+12,x[keep]+x1])


def check():
    pdf = asset("PMC9638159", "PMC9638159.1.pdf",
        "1bdd09f5b95901379e23f103cb6d73eadc14262b4801eb106d426df48d0536a5")
    publisher = subprocess.check_output(["curl","-fsSL","--max-time","90",
        "--max-filesize","20000000",
        "https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2022.1025500/pdf"])
    if publisher != pdf:
        raise ValueError("Publisher and archived PDFs differ, recheck versions")
    for figure in (1, 2):
        page = str(figure+3)
        with TemporaryDirectory() as folder:
            root = Path(folder)/"panel"
            subprocess.run(["pdfimages","-png","-f",page,"-l",page,"-",str(root)],
                           input=pdf, check=True)
            im = gray(str(root)+"-000.png")
        for layer in (im, im-gaussian_filter(im, 4)):
            matches = [best_translation(layer, x) for x in (100,605,1616,2121)]
            print(matches)
            assert matches[-1][:2] == {1:(2215,88), 2:(2209,80)}[figure]
            scores = [m[2] for m in matches]
            print(figure, "C against A B D E", scores)
            assert scores[-1] > .85 and max(map(abs,scores[:-1])) < .4
    a = gray(BytesIO(asset("PMC8951568", "vaccines-10-00435-g001.jpg",
        "f2d56085622593df8fa1d2d203ef4695264c63244759f7062d5d589060d8c504")))
    b = gray(BytesIO(asset("PMC9638159", "fimmu-13-1025500-g001.jpg",
        "cab9404185b7ac961f4d69e4e97f15abda5ae4808174b6aad2c53606e60362fa")))
    for key, args in [
        ("A to C", (25,316,-.093446,.854517,4.689,121.205)),
        ("A to E", (25,620,-.091825,.855111,34.834,114.401)),
        ("E to B", (279,165,.414518,.752902,-23.267,103.853))]:
        n, r = rotated(a,b,*args)
        print(1,key,n,r)
        assert n > 4000 and r > .8
    a = gray(BytesIO(asset("PMC8951568", "vaccines-10-00435-g002.jpg",
        "525c999e33a0550e628046fea2430957b126fe2b19678f0c97afddfb74becafa")))
    b = gray(BytesIO(asset("PMC9638159", "fimmu-13-1025500-g002.jpg",
        "e6b43b3a426742a9a8ad532b1741296ead2fcfcf66d0d095aba935415cf98982")))
    for key, args in [
        ("A to C", (25,316,-.086007,.769824,22.998,133.365)),
        ("A to E", (25,620,-.085376,.770163,51.573,124.496)),
        ("E to B", (279,165,.342434,.694432,-29.045,131.715))]:
        n, r = rotated(a,b,*args)
        print(2,key,n,r)
        assert n > 4000 and r > .8


if __name__ == "__main__":
    check()

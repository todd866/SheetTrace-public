"""ST-141. Compare fixed interior coordinates. No patient data or image output."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

import numpy as np
from PIL import Image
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


def translated(im):
    # Top left origin, x right and y down. Compare every other top-row
    # panel at the same local offset as E, without fitting any transform.
    assert im.shape == (1171, 2559)
    return [corr(im[110:380, 1100:1420], im[80:350, x:x+320])
            for x in (188, 693, 1704, 2209)]


def rotated(a, b, x0, x1, u, v, dx, dy):
    # Earlier crop to later crop, invert the measured similarity transform.
    y, x = np.mgrid[10:100, 15:136]
    xx = (u*(x-dx)-v*(y-dy))/(u*u+v*v)
    yy = (v*(x-dx)+u*(y-dy))/(u*u+v*v)
    keep = (xx>8)&(xx<242)&(yy>8)&(yy<146)
    sample = map_coordinates(a, [yy[keep]+24, xx[keep]+x0], order=1)
    return int(keep.sum()), corr(sample, b[y[keep]+12,x[keep]+x1])


def check():
    pdf = asset("PMC9638159", "PMC9638159.1.pdf",
        "1bdd09f5b95901379e23f103cb6d73eadc14262b4801eb106d426df48d0536a5")
    with TemporaryDirectory() as folder:
        root = Path(folder)/"panel"
        subprocess.run(["pdfimages","-png","-f","5","-l","5","-",str(root)],
                       input=pdf, check=True)
        im = gray(str(root)+"-000.png")
    for layer in (im, im-gaussian_filter(im, 4)):
        scores = translated(layer)
        print("C against A B D E", scores)
        assert scores[-1] > .85 and max(map(abs,scores[:-1])) < .4
    a = gray(BytesIO(asset("PMC8951568", "vaccines-10-00435-g002.jpg",
        "525c999e33a0550e628046fea2430957b126fe2b19678f0c97afddfb74becafa")))
    b = gray(BytesIO(asset("PMC9638159", "fimmu-13-1025500-g002.jpg",
        "e6b43b3a426742a9a8ad532b1741296ead2fcfcf66d0d095aba935415cf98982")))
    for key, args in [
        ("A to C", (25,316,-.086007,.769824,22.998,133.365)),
        ("A to E", (25,620,-.085376,.770163,51.573,124.496)),
        ("E to B", (279,165,.342434,.694432,-29.045,131.715))]:
        n, r = rotated(a,b,*args)
        print(key,n,r)
        assert n > 4000 and r > .8


if __name__ == "__main__":
    check()

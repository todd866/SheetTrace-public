"""ST-145. Compare six panel interiors at a common grid spacing."""

from hashlib import sha256
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO
import subprocess
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from defusedxml import ElementTree as ET

if __package__:
    from .cell_grid import archive, read, words
else:
    from cell_grid import archive, read, words

PMC = "PMC10675063"
PUBLISHER = "https://mdpi-res.com/d_attachment/vaccines/vaccines-11-01727/article_deploy/vaccines-11-01727.pdf"


def original(pdf):
    with TemporaryDirectory() as d:
        p = Path(d) / "paper.pdf"
        p.write_bytes(pdf)
        subprocess.run(
            ["pdfimages", "-f", "9", "-l", "9", "-j", str(p), str(Path(d) / "field")],
            check=True,
        )
        image = (Path(d) / "field-000.jpg").read_bytes()
        assert (
            sha256(image).hexdigest()
            == "a93ec180b54e84e03b5134fdd14196031e88c20b2deb09362da59a37d77feea9"
        )
        return image


def corr(a, b):
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def compare(blob, coords):
    xs, y, w, h, pitch = coords
    pixels = np.asarray(Image.open(BytesIO(blob)).convert("RGB"), dtype=float)
    fields = [pixels[r : r + h, x : x + w] for r in (y, y + pitch) for x in xs]
    assert all(a.shape == (h, w, 3) for a in fields)
    high = [a - gaussian_filter(a, (2, 2, 0)) for a in fields]
    scores = {
        i + j: corr(a, b) for (i, a), (j, b) in combinations(zip("abcdef", high), 2)
    }
    other = max(abs(v) for k, v in scores.items() if k != "cf")
    displaced = []
    for dx, dy in ((0, 10), (0, -10), (10, 0), (-10, 0)):
        r = y + pitch + dy
        x = xs[2] + dx
        a = pixels[r : r + h, x : x + w]
        displaced.append(corr(high[2], a - gaussian_filter(a, (2, 2, 0))))
    print("displaced", displaced, "ad", scores["ad"], "be", scores["be"])
    assert max(map(abs, displaced)) < 0.30
    assert scores["cf"] > 0.85 and other < 0.20
    channels = [corr(fields[2][:, :, k], fields[5][:, :, k]) for k in range(3)]
    tiles = [
        corr(a, b)
        for s, t in zip(np.array_split(high[2], 3), np.array_split(high[5], 3))
        for a, b in zip(np.array_split(s, 4, axis=1), np.array_split(t, 4, axis=1))
    ]
    print(
        "RGB channels",
        channels,
        "high-pass",
        scores["cf"],
        "max other",
        other,
        "minimum tile",
        min(tiles),
    )
    assert min(channels) > 0.94 and min(tiles) > 0.85


def main():
    root = ET.fromstring(
        archive(
            PMC,
            "xml",
            "504726398162e3433324acc97a68348a31af69d7cf461817c5e041df1a4d9ad5",
        )
    )
    assert (
        root.findtext('.//article-id[@pub-id-type="doi"]') == "10.3390/vaccines11111727"
    )
    fig = next(f for f in root.iter("fig") if f.findtext("label") == "Figure 4")
    caption = words(fig.find("caption"))
    assert (
        "pseudostratified ciliated epithelium and olfactory epithelium" in caption
        and "c,f,i" in caption.replace(" ", "")
    )
    image = original(
        archive(
            PMC,
            "pdf",
            "0aa74aca2d3c4781f00832a54206432dfc85e61709c03a8d2f521a9abf76e226",
        )
    )
    assert (
        original(
            read(
                PUBLISHER,
                "62183e57a239657403fce2feb94709ffc98249275d3df9ed5f085a842d8db74e",
            )
        )
        == image
    )
    small = read(
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC10675063.1/vaccines-11-01727-g004.jpg",
        "65f2262aa303a38dbf45b774ff291b3b7df9faf2181d92c9ee6b6bd634ebe25e",
    )
    compare(image, ([420, 970, 1510], 270, 350, 195, 371))
    compare(small, ([160, 369, 575], 102, 133, 74, 141))


if __name__ == "__main__":
    main()

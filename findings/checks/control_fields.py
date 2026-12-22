"""ST-141, table rows 1 to 4. Lines up the control pictures of Figures 1 and 2, within the later paper and between both papers.

Downloads both PDFs and needs the program pdfimages. No picture is kept."""
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import minimize
from scipy.signal import correlate


def figures(pmc, digest, page):
    """Figures 1 and 2 in grey, from the page that holds Figure 1 and the next page."""
    pdf = subprocess.check_output(["curl", "-fsSL", "--max-time", "90", "--max-filesize", "20000000",
        f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.pdf"])
    if sha256(pdf).hexdigest() != digest:
        raise ValueError("Source version changed")
    with TemporaryDirectory() as folder:
        subprocess.run(["pdfimages", "-png", "-f", str(page), "-l", str(page+1), "-", folder+"/f"], input=pdf, check=True)
        return [np.asarray(Image.open(f).convert("L"), dtype=float) for f in sorted(Path(folder).iterdir())]


def best_move(a, b):
    """The middle of panel a at every whole-pixel place in panel b: highest correlation, steps right and steps down."""
    patch = a[108:258,145:345] - a[108:258,145:345].mean()
    def sums(x):
        s = np.pad(x, ((1,0),(1,0))).cumsum(0).cumsum(1)
        return s[150:,200:] - s[:-150,200:] - s[150:,:-200] + s[:-150,:-200]
    scores = correlate(b, patch, mode="valid", method="fft") / np.sqrt((sums(b**2) - sums(b)**2/patch.size) * np.sum(patch**2))
    y, x = np.unravel_index(scores.argmax(), scores.shape)
    return scores[y,x], x-145, y-108


def line_up(a, b, *start):
    """Panel a on panel b, from a rough start (steps right, steps down, turn in degrees, size) to the best fit in fractions of a pixel.
    Adds the correlation over the whole shared area, less 4 pixels at the rim of a, and the share of b that it covers."""
    y, x = np.mgrid[:b.shape[0],:b.shape[1]]
    step = np.array([1, 1, .5, .005])
    def lay(p):
        z = (x-p[0] + 1j*(y-p[1])) * p[3]*np.exp(1j*np.radians(p[2]))
        on = (z.real > 4) & (z.real < a.shape[1]-5) & (z.imag > 4) & (z.imag < a.shape[0]-5)
        return np.corrcoef(map_coordinates(a, [z.imag[on], z.real[on]]), b[on])[0,1], on.mean()
    best = minimize(lambda d: -lay(start+d*step)[0], np.zeros(4), method="Nelder-Mead",
                    options=dict(xatol=1e-3, fatol=1e-6, initial_simplex=np.vstack([np.zeros(4), np.eye(4)])))
    return *(start+best.x*step), *lay(start+best.x*step)


# Panel of the later paper, panel of the earlier paper, its rough place there, the turn and the size.
EARLIER = [[("C", "A", 21, 406, 96, .53), ("E", "A", 125, 384, 96, .53), ("B", "E", -107, 418, 61, .53)],
           [("C", "A", 74, 448, 96, .53), ("E", "A", 173, 418, 96, .53), ("B", "E", -98, 443, 64, .53)]]


def check():
    later = figures("PMC9638159", "1bdd09f5b95901379e23f103cb6d73eadc14262b4801eb106d426df48d0536a5", 4)
    earlier = figures("PMC8951568", "e157dc541333de4f6c92f7ceac922095250e370fdee446ca545a8fd50268dbc9", 5)
    corners = dict(zip("ABCDEFGHIJKLMNO", product((38,418,800), (46,552,1058,1564,2068))))
    for n, (new, old, rough) in enumerate(zip(later, earlier, EARLIER), 1):
        print(f"Later paper, Figure {n}")
        def panel(name, image=new):
            y, x = corners[name]
            return image[y:y+366,x:x+488]
        fine = new - gaussian_filter(new, 4)
        moves = {pair: best_move(*(panel(k, fine) for k in pair)) for pair in combinations(corners, 2)}
        _, right, down = moves.pop(("C","E"))
        right, down, turn, size, r, share = line_up(panel("C"), panel("E"), right, down, 0, 1)
        print(f"  panel E is panel C moved {right:.0f} pixels right and {-down:.0f} up, turned {abs(turn):.2f} degrees, size {size:.2f}:"
              f" correlation {r:.2f} over {share:.0%} of the panel")
        print(f"  the {len(moves)} other pairs of panels, fine detail only, not turned: correlation at most {max(moves.values())[0]:.2f}")
        for name, source, *start in rough:
            _, _, turn, size, r, _ = line_up(old[24:236,{"A": slice(55,396), "E": slice(404,746)}[source]], panel(name), *start)
            print(f"  panel {name} shows panel {source} of the earlier paper turned {turn:.0f} degrees, there at size {size:.2f}: correlation {r:.2f}")


if __name__ == "__main__":
    check()

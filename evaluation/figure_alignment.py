"""Local image overlap for two 8-bit grayscale arrays. Geometry is triage only."""

import cv2 as cv
import numpy as np


def describe(a):
    k, d = cv.SIFT_create(nfeatures=850, contrastThreshold=0.035).detectAndCompute(
        a, None
    )
    return np.array([p.pt for p in k], np.float32), d


def texture(a, b, M):
    h, w = b.shape
    if min(h, w) < 48:
        return (0, [])
    z = cv.warpAffine(a, M, (w, h), flags=cv.INTER_LINEAR, borderValue=0)
    good = cv.warpAffine(np.ones_like(a), M, (w, h), flags=cv.INTER_NEAREST)
    good = cv.erode(good, np.ones((9, 9), np.uint8))
    size = 24

    def grid(im):
        return (
            im[: h // size * size, : w // size * size]
            .reshape(h // size, size, w // size, size)
            .transpose(0, 2, 1, 3)
        )

    def details(im):
        f = im.astype("f")
        g = grid(f - cv.blur(f, (7, 7)))
        g = g - g.mean(axis=(2, 3), keepdims=True)
        local = (
            g.reshape(h // size, w // size, 2, 12, 2, 12)
            .std(axis=(3, 5))
            .min(axis=(2, 3))
        )
        return g / np.maximum(g.std(axis=(2, 3), keepdims=True), 1), local

    x, u = details(z)
    y, v = details(b)
    mask = (
        ((x * y).mean(axis=(2, 3)) >= 0.80)
        & (u > 4)
        & (v > 4)
        & (grid(good).min(axis=(2, 3)) > 0)
    )
    n, labels, stats, _ = cv.connectedComponentsWithStats(
        mask.astype("uint8"), connectivity=4
    )
    if n <= 1:
        return (0, [])
    j = 1 + np.argmax(stats[1:, 4])
    return int(stats[j, 4]), (stats[j, :4] * size).tolist()


def match(a, b, fa, fb):
    x, dx = fa
    y, dy = fb
    if min(len(x), len(y)) < 10:
        return None
    pairs = cv.BFMatcher().knnMatch(dx, dy, k=2)
    chosen = {}
    used = set()
    for p, q in sorted(pairs, key=lambda z: z[0].distance):
        point = tuple(np.round(x[p.queryIdx]))
        target = tuple(np.round(y[p.trainIdx]))
        if (
            p.distance < 0.71 * q.distance
            and point not in used
            and target not in chosen
        ):
            chosen[target] = (p.queryIdx, p.trainIdx)
            used.add(point)
    if len(chosen) < 10:
        return None
    i, j = np.asarray(list(chosen.values())).T
    M, mask = cv.estimateAffinePartial2D(x[i], y[j], ransacReprojThreshold=2.5)
    if M is None or int(mask.sum()) < 10 or not 0.4 <= np.linalg.norm(M[0, :2]) <= 2.5:
        return None
    score, box = texture(a, b, M)
    return dict(support=score, box=box, inliers=int(mask.sum()), matrix=M.tolist())


def compare(a, b):
    """Map source to target, optionally reflecting the source before alignment.

    Each box is [left, top, width, height] in target pixels. Support counts
    edge-connected textured cells, not independent samples or a probability.
    """
    if any(x.ndim != 2 or x.dtype != np.uint8 for x in (a, b)):
        raise ValueError("Expected two 8-bit grayscale arrays")
    if min(*a.shape, *b.shape) < 48:
        return []
    fb = describe(b)
    return [
        dict(z, mirror=mirror)
        for mirror in (False, True)
        if (
            z := match(
                a[:, ::-1] if mirror else a,
                b,
                describe(a[:, ::-1] if mirror else a),
                fb,
            )
        )
    ]

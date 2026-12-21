"""Compare complete numeric columns up to additive shifts, with no row output."""

from itertools import combinations


def compare(matrix, tolerance=1e-10):
    import numpy as np

    x = np.asarray(matrix, dtype=float)
    if x.ndim != 2 or min(x.shape) < 2 or not np.isfinite(x).all():
        raise ValueError("Expected a complete finite observations-by-columns matrix")
    if not np.isfinite(tolerance) or tolerance < 0:
        raise ValueError("Invalid tolerance")
    if (np.ptp(x, axis=0) <= tolerance).any():
        raise ValueError("Remove constant columns first")
    edges = []
    other = []
    for i, j in combinations(range(x.shape[1]), 2):
        delta = x[:, j] - x[:, i]
        span = float(np.ptp(delta))
        if span <= tolerance:
            edges.append([i, j])
        else:
            other.append(span)
    return dict(pairs=edges, min_other_span=min(other, default=None))


def chain(matrix, first, stride, step):
    import numpy as np

    x = np.asarray(matrix, dtype=float)
    if (
        x.ndim != 2
        or first < 0
        or stride < 1
        or first + stride >= x.shape[1]
        or not np.isfinite(x).all()
        or not np.isfinite(step)
    ):
        raise ValueError("Expected a complete matrix and a valid shift")
    residual = x[:, first + stride :] - x[:, first:-stride] - step
    return dict(
        comparisons=int(residual.size), max_error=float(np.max(np.abs(residual)))
    )

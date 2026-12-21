"""Descriptive sensitivity to retaining different rows of a proportions forest."""

from math import sqrt
import numpy as np
from scipy.optimize import minimize_scalar


def fit(rows, *, boundary=False):
    """Raw proportions, binomial within-row variance, REML, normal 95% limits.
    With boundary=True only, use a half-count per cell for the variance of
    zero or all-event rows, retaining raw proportions. Assume independent rows.
    """
    if len(rows) < 2 or any(
        type(x) is not int
        or type(n) is not int
        or n <= 0
        or not 0 <= x <= n
        or (not boundary and x in (0, n))
        for x, n in rows
    ):
        raise ValueError(
            "Need valid integer counts and explicit handling of boundary rows"
        )
    a, n = np.asarray(rows, dtype=float).T
    y = a / n
    extreme = (a == 0) | (a == n)
    z = np.where(extreme, (a + 0.5) / (n + 1), y)
    v = z * (1 - z) / (n + extreme)

    def stats(t):
        w = 1 / (v + t)
        mu = w @ y / w.sum()
        return w, mu, w @ ((y - mu) ** 2)

    def objective(t):
        w, _, q = stats(t)
        return np.log(v + t).sum() + np.log(w.sum()) + q

    opt = minimize_scalar(
        objective, method="bounded", bounds=(0.0, 1.0), options={"xatol": 1e-12}
    )
    if not opt.success:
        raise ArithmeticError("REML failed")
    t = min([0.0, opt.x, 1.0], key=objective)
    w, mu, _ = stats(t)
    delta = 1.959963984540054 / sqrt(w.sum())
    return tuple(map(float, (mu, mu - delta, mu + delta, t)))

"""ST-121. Grouped proportional odds fit for the four outcome categories."""

from hashlib import sha256
import json
import re
import subprocess
from xml.etree import ElementTree as ET

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import norm, chi2_contingency


def fit(ns, counts):
    obs = np.array([np.subtract(ns, counts), counts])

    def evaluate(t):
        z = t[:3] - np.array([[0.0], [1.0]]) * t[3]
        cum = expit(z)
        prob = np.diff(np.column_stack((np.zeros(2), cum, np.ones(2))), axis=1)
        if prob.min() <= 0:
            return np.inf, np.zeros(4)
        v = obs / prob
        d = (v[:, :-1] - v[:, 1:]) * cum * (1 - cum)
        return -np.sum(obs * np.log(prob)), -np.r_[d.sum(axis=0), -d[1].sum()]

    result = minimize(evaluate, [-0.2, 0.4, 1.7, 0], jac=True, method="BFGS", tol=1e-9)
    t = result.x
    eye = np.eye(4) * 1e-5
    h = np.array([(evaluate(t + d)[1] - evaluate(t - d)[1]) / 2e-5 for d in eye])
    se = np.sqrt(np.linalg.inv(h)[-1, -1])
    if np.max(np.abs(result.jac)) > 1e-5 or np.linalg.eigvalsh(h).min() <= 0:
        raise ArithmeticError("Check convergence and curvature")
    return (
        np.exp(t[3] + se * np.array([0, -1.95996398454, 1.95996398454])),
        2 * norm.sf(abs(t[3]) / se),
        np.max(np.abs(result.jac)),
        chi2_contingency(obs).pvalue,
    )


def fetch(ext, digest):
    url = f"https://pmc-oa-opendata.s3.amazonaws.com/PMC10772336.1/PMC10772336.1.{ext}"
    data = subprocess.check_output(["curl", "-fsSL", "--max-time", "40", url])
    if sha256(data).hexdigest() != digest:
        raise ValueError("Recheck source revision")
    return data


def audit():
    fetch("pdf", "261c8b4b77db97d9267e300ef380b97216490cbb8b7a4d746eea99b5f5764463")
    root = ET.fromstring(
        fetch("xml", "194e8a88701c59ba55d3b3612c9646667f55e653abc57a0f5fd98af55f130106")
    )
    tables = list(root.iter("table"))
    rows = [
        [["".join(c.itertext()).strip() for c in row] for row in t.iter("tr")]
        for t in tables
    ]
    (header,) = [r for r in rows[0] if r and r[0].startswith("No limitation")]
    ns = [int(re.search(r"n=(\d+)", v)[1]) for v in header]
    result = {"groups": ns}
    for label in ["Diabetes", "Solid cancer", "ICU requirement"]:
        (r,) = [r for r in rows[0] if r and r[0] == label]
        vals = [int(v.split()[0]) for v in r[1:-1]]
        counts = vals[1:]
        other = np.subtract(ns, counts).tolist()
        est, p, score, chi = fit(ns, counts)
        item = dict(
            total=vals[0],
            group_sum=sum(counts),
            complement=sum(other),
            printed_p=r[-1],
            pearson_p=chi,
        )
        if label != "Solid cancer":
            name = "Intensive care admission" if label == "ICU requirement" else label
            (row,) = [r for r in rows[1] if r and r[0] == name]
            item.update(
                printed=row[1:3],
                fit=est.tolist(),
                wald_p=p,
                reversed_fit=fit(ns, other)[0].tolist(),
            )
        result[label] = item
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

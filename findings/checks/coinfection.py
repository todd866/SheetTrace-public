"""ST-095. Participant counts, identification and model-dependent precision."""

from hashlib import sha256
from math import log, ceil
from statistics import NormalDist
from urllib.request import urlopen
import re
from xml.etree import ElementTree as ET

if __package__:
    from .partitions import rows
else:
    from partitions import rows


def minimum(lo, hi):
    if not 0.005 < lo < hi:
        raise ValueError("invalid endpoints")
    return ceil(
        (8 * NormalDist().inv_cdf(0.975) / log((hi + 0.005) / (lo - 0.005))) ** 2
    )


def check(root):
    t = rows(root, 1)
    counts = [int(re.search(r"N\s*=\s*(\d+)", cell)[1]) for cell in t[0][1:]]
    covid, dengue, both = counts
    age = [int(row[3].split()[0]) for row in t[5:12]]
    result = []
    for i in [3, 4]:
        for term, estimate, p in rows(root, i)[1:]:
            if "positive vs negative" not in term and term != "Coinfection":
                continue
            a, b, c = map(float, re.findall(r"\d+\.\d+", estimate))
            result.append([i, term, a, b, c, minimum(b, c)])
    return dict(
        counts=counts,
        required_union=covid + dengue - both,
        age=age,
        age_total=sum(age),
        residual=both - sum(age) + age[1],
        limits=result,
    )


if __name__ == "__main__":
    for ext, digest in [
        ("pdf", "34ea450b526af13d516d27e912fc73b58093c457d9d80fa8079d4a3531b8e91a"),
        ("xml", "f89ac5274657a9df8361ce0f311f93792f8bb31d54ee173ba14aca8309edfe47"),
    ]:
        with urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/PMC11839405.1/PMC11839405.1.{ext}",
            timeout=45,
        ) as r:
            data = r.read(18000001)
        if sha256(data).hexdigest() != digest:
            raise ValueError(ext)
    print(check(ET.fromstring(data)))

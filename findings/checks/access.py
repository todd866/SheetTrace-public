"""Read both published XML tables, pin their PDFs and bound the implied denominators."""

from hashlib import sha256
import re
from urllib.request import urlopen
from xml.etree import ElementTree
from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.repeated_blocks import blocks, totals
from findings.checks.partitions import rows

FILES = {
    "PMC11470050": (
        "406fbb3a0851dddb5041df2a4ee9af094a43334c9de6fa3f84d041c7509edbfb",
        "88198fab6ca252a186bb89d069f7ecd186ff893e96142a867ccbab7ea8c7b4c0",
    ),
    "PMC11839405": (
        "34ea450b526af13d516d27e912fc73b58093c457d9d80fa8079d4a3531b8e91a",
        "f89ac5274657a9df8361ce0f311f93792f8bb31d54ee173ba14aca8309edfe47",
    ),
}


def source(k):
    for ext, digest in zip(["pdf", "xml"], FILES[k]):
        with urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=45
        ) as r:
            data = r.read(18000001)
        if sha256(data).hexdigest() != digest:
            raise ValueError(k)
    return rows(ElementTree.fromstring(data), 1)


def denominators(col):
    # For p in tenths, (2p-1)d <= 2000n <= (2p+1)d.
    lo, hi = 1, None
    for n, s in col:
        if not re.fullmatch(r"\d+\.\d", s):
            raise ValueError(s)
        p = int(s.replace(".", ""))
        if p <= 0:
            raise ValueError(p)
        lo = max(lo, n, (2000 * n + 2 * p) // (2 * p + 1))
        upper = 2000 * n // (2 * p - 1)
        hi = upper if hi is None else min(hi, upper)
    if hi is None:
        raise ValueError("empty column")
    return lo, hi


def compare(a, b):
    def profile(t):
        return {
            block
            for i, j, block in blocks(t)
            if j == 2 and [r[0] for r in t[i : i + 3]] == ["Poor", "Moderate", "Good"]
        }

    (block,) = profile(a) & profile(b)
    ns = [[int(re.search(r"N\s*=\s*(\d+)", s)[1]) for s in t[0][2:4]] for t in (a, b)]
    return dict(
        block=block,
        headers=ns,
        sums=totals(block),
        bounds=[denominators(block[i::2]) for i in (0, 1)],
    )


if __name__ == "__main__":
    print(compare(*(source(k) for k in FILES)))

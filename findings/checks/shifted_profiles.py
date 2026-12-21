"""ST-124. Verify both hosts and check all stored columns without exporting rows."""

import io, sys, subprocess, json, zipfile
from hashlib import sha256
from pathlib import Path
from decimal import Decimal, localcontext
from xml.etree import ElementTree as ET

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.column_shifts import compare, chain

DIGEST = "218be3ffd0d4f883eae362a35cfb4ca33eb3762f8b74c2d4e5f74a41dfc0c897"
URLS = (
    "https://pmc-oa-opendata.s3.amazonaws.com/PMC8714803.1/Table_2.xlsx",
    "https://ndownloader.figshare.com/files/31794092",
)


def fetch(url):
    b = subprocess.check_output(
        ["curl", "-fsSL", "--max-time", "90", "--max-filesize", "12000000", url]
    )
    if sha256(b).hexdigest() != DIGEST:
        raise ValueError("Recheck source version")
    return b


def raw_check(blob):
    worst = Decimal(0)
    count = 0
    with (
        zipfile.ZipFile(io.BytesIO(blob)) as z,
        z.open("xl/worksheets/sheet1.xml") as src,
        localcontext() as ctx,
    ):
        ctx.prec = 60
        for _, row in ET.iterparse(src):
            if not row.tag.endswith("}row") or int(row.get("r")) < 3:
                continue
            if len(row) != 72 or row.findall(".//{*}f"):
                raise ValueError("Check row width or formulas")
            vals = [Decimal(c.find("{*}v").text) for c in list(row)[15:72]]
            for a, b in zip(vals, vals[3:]):
                worst = max(worst, abs(b - a - Decimal("0.00009")))
                count += 1
            row.clear()
    return dict(decimal_max=str(worst), comparisons=count)


def audit():
    import openpyxl, numpy as np

    b = fetch(URLS[0])
    if b != fetch(URLS[1]):
        raise ValueError("Different versions")
    out = dict(digest=DIGEST, raw=raw_check(b))
    book = openpyxl.load_workbook(
        io.BytesIO(b), read_only=True, keep_links=False, data_only=False
    )
    try:
        for i, s in enumerate(book):
            rows = s.iter_rows(min_row=2, values_only=True)
            labels = next(rows)[2:]
            prefix, n = ("Healthy", 17) if i else ("COVID_19", 70)
            if tuple(f"{prefix}_{j:02d}" for j in range(1, n + 1)) != labels:
                raise ValueError("Recheck header")
            x = np.array([r[2:] for r in rows], dtype=float)
            z = compare(x)
            expected = (
                [[a, b] for a in range(13, n) for b in range(a + 3, n, 3)]
                if not i
                else []
            )
            if z["pairs"] != expected:
                raise ValueError("Recheck matching sets")
            out[prefix] = dict(
                shape=x.shape,
                pairs=len(expected),
                min_other_span=z["min_other_span"],
                centered_rank=int(np.linalg.matrix_rank(x - x.mean(axis=0), tol=1e-8)),
            )
            if not i:
                out["float_check"] = chain(x, 13, 3, 0.00009)
    finally:
        book.close()
    return out


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

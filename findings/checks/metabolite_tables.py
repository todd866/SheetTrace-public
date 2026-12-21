"""Exploratory table reconciliation. No subject records or pairing keys are exported."""

from hashlib import sha256
from io import BytesIO
from urllib.request import urlopen
from statistics import mean, stdev, median
import json
import openpyxl
from scipy.stats import pearsonr, spearmanr
from metabolites import SHA, SOURCES


def read(url, digest):
    with urlopen(url, timeout=40) as response:
        b = response.read(8000000)
    if sha256(b).hexdigest() != digest:
        raise ValueError("Archive changed")
    book = openpyxl.load_workbook(BytesIO(b), read_only=True, data_only=True)
    try:
        return list(book.worksheets[0].values)
    finally:
        book.close()


def norm(x):
    return "".join(c for c in x.casefold() if c.isalnum())


if __name__ == "__main__":
    s = read(SOURCES[0], SHA)
    t = read(
        SOURCES[0].replace("s015", "s020"),
        "9e322fda4bcbdb21f217a93ae80038e78f6cd90cbb626b4ef331b300417f828f",
    )
    cols = list(zip(*(r[2:] for r in s[3:])))
    print(
        json.dumps(
            dict(
                max_abs_mean=max(abs(mean(v)) for v in cols),
                max_sd_error=max(abs(stdev(v) - 1) for v in cols),
            )
        )
    )
    idx = {norm(x): i for i, x in enumerate(s[2])}
    assert len(idx) == 69
    for offset, group in zip(
        range(0, 25, 5), ["All", "Non-severe", "Severe", "Critical", "Control"]
    ):
        rows = [r for r in s[3:] if group == "All" or r[1] == group]
        errors = []
        for line in t[3:]:
            x, y, r, p = line[offset : offset + 4]
            if any(norm(q) not in idx for q in (x, y)):
                continue
            a, b = zip(*[(z[idx[norm(x)]], z[idx[norm(y)]]) for z in rows])
            errors.append(
                [float(abs(f(a, b).statistic - r)) for f in (pearsonr, spearmanr)]
            )
        print(
            json.dumps(
                dict(
                    group=group,
                    matched=len(errors),
                    within_001=sum(min(e) < 0.01 for e in errors),
                    within_1e_10=sum(min(e) < 1e-10 for e in errors),
                    median_absolute_errors=list(map(median, zip(*errors))),
                )
            )
        )

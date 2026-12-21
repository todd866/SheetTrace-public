"""Read the archived published PDF in memory. Check Tables 3 and 4."""

import hashlib
import json
import re
import subprocess
from urllib.request import urlopen

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC9389402.1/PMC9389402.1.pdf"


def audit():
    data = urlopen(URL, timeout=50).read()
    if (
        hashlib.sha256(data).hexdigest()
        != "636ada29a68c750ae53a702ad7901921f0c37c9adc0674364b5d661dfb5934ae"
    ):
        raise ValueError("Source changed")
    pages = (
        subprocess.run(
            ["pdftotext", "-layout", "-", "-"],
            input=data,
            capture_output=True,
            check=True,
        )
        .stdout.decode()
        .split("\f")
    )
    bad = []
    outside = []
    n = 0
    for pg in [6, 7, 8]:
        lines = [" ".join(s.split()) for s in pages[pg - 1].splitlines()]
        for i, line in enumerate(lines):
            m = re.fullmatch(r"(.+?)" + r" (\d+\.\d{2})" * 6, line)
            if not m:
                continue
            intervals = re.findall(r"\((\d+\.\d+)\s*[−–-]\s*(\d+\.\d+)\)", lines[i + 1])
            if len(intervals) != 4:
                raise ValueError("Check row layout")
            n += 1
            for k, model in enumerate(["unadjusted", "adjusted"]):
                p = float(m[4 + 3 * k])
                if p > 1:
                    bad.append([pg, m[1], model, p])
                for j, col in enumerate(["non-ICU", "ICU"]):
                    x = float(m[2 + 3 * k + j])
                    lo, hi = map(float, intervals[2 * k + j])
                    if x + 0.010000001 < lo or x - 0.010000001 > hi:
                        outside.append([pg, m[1], model, col, x, lo, hi])
    if (n, len(bad), len(outside)) != (37, 5, 11):
        raise ValueError("Review extraction")
    return dict(rows=n, p_above_one=bad, estimates_outside=outside)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

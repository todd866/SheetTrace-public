"""Verify two published control series from the deposited PDFs (requires pdftotext)."""

import hashlib
import json
import re
import subprocess
from urllib.request import urlopen

FILES = [
    "PMC9576522.1/PMC9576522.1.pdf",
    "PMC9576522.1/ijbsv18p5641s1.pdf",
    "PMC10121152.1/PMC10121152.1.pdf",
    "PMC10121152.1/mmc1.pdf",
]


HASHES = {
    "PMC9576522.1/PMC9576522.1.pdf": "8622db4becad0aefe1dd0c927d4a74e515887bbb3718c20443f2cf3051c49912",
    "PMC9576522.1/ijbsv18p5641s1.pdf": "3cdc55c8aa17d6f443f5aa67be4f09bda013bfac1934ae5673b4761a0625baac",
    "PMC10121152.1/PMC10121152.1.pdf": "ed8b7e3c28acafc86a83d66e3b9849478e8020d776d58003696aba90d44cfaa8",
    "PMC10121152.1/mmc1.pdf": "2d06f041ca8c7a554e4e302df52d29e05d8494d48b6e5b61520d4a2577b0dd54",
}


def source(key):
    data = urlopen("https://pmc-oa-opendata.s3.amazonaws.com/" + key, timeout=50).read()
    if hashlib.sha256(data).hexdigest() != HASHES[key]:
        raise ValueError("Source changed")
    return hashlib.sha256(data).hexdigest(), subprocess.run(
        ["pdftotext", "-layout", "-", "-"],
        input=data,
        stdout=subprocess.PIPE,
        check=True,
    ).stdout.decode()


def symptoms(s):
    rows = []
    for line in s.splitlines():
        pairs = re.findall(r"(\d+)\s*/\s*(\d+)\s*\(", line)
        if len(pairs) >= 2:
            rows.append(
                [
                    line.split(pairs[0][0] + "/")[0].strip(),
                    *[list(map(int, p)) for p in pairs],
                ]
            )
    if len(rows) != 13 or rows[0][0] != "Fever" or not rows[-1][0].startswith("Diarr"):
        raise ValueError(rows)
    return rows


def daily(s):
    out = {}
    for line in s.splitlines():
        day = re.search(r"Day([2-7])\b", line)
        if day and "/368" in line:
            if day[1] in out:
                raise ValueError(line)
            out[day[1]] = {
                d: int(n) for n, d in re.findall(r"(\d+)\s*/(368|490|728|360)\b", line)
            }
    if sorted(out) != list("234567"):
        raise ValueError(out)
    return out


def audit():
    hashes, data = zip(*(source(k) for k in FILES))
    a, sa, b, sb = data
    x = symptoms(sa.split("Table S3 The improvement")[1].split("Table S4")[0])
    y = symptoms(
        b.split("\n                                  Table 2\n")[1].split(
            "\n                                   Total "
        )[0]
    )
    d, e = daily(a), daily(sb)
    if not all(i[2] == j[2] for i, j in zip(x, y)):
        raise ValueError("different fractions")
    if not all([u + v for u, v in zip(i[1], i[2])] == i[3] for i in x):
        raise ValueError("A totals")
    if not all(
        d[k]["368"] == e[k]["368"] and e[k]["728"] == e[k]["360"] + e[k]["368"]
        for k in d
    ):
        raise ValueError("PCR series")
    return dict(
        sha256=dict(zip(FILES, hashes)),
        symptoms_JYGB=x,
        symptoms_HSBD=y,
        days_JYGB=d,
        days_HSBD=e,
    )


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, ensure_ascii=False))

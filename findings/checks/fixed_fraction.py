"""ST-126. Compare aggregate reporting patterns in two public workbooks."""
import io
import json
import subprocess
import sys
import zipfile
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.rounding_window import summary

FILES = [
    ("PMC8559434.1/Table1.xlsx", "31114555", 43, 43,
     "230e5e71ae7df4b7306393effa98067c316871c016a71a9c1f1708ea3db72f83"),
    ("PMC8714803.1/Table_1.xlsx", "31794077", 87, 33,
     "c1daaa83a6cfbc3b437551da617c104ab49df9b9f5070034f3a0aeeb73d739a6"),
]


def load(path, file_id, n, take, digest):
    import openpyxl
    blobs = []
    for url in ("https://pmc-oa-opendata.s3.amazonaws.com/"+path,
                "https://ndownloader.figshare.com/files/"+file_id):
        blob = subprocess.check_output(["curl", "-fsSL", "--max-time", "60",
                                        "--max-filesize", "100000", url])
        if sha256(blob).hexdigest() != digest:
            raise ValueError("Source changed")
        blobs.append(blob)
    if blobs[0] != blobs[1]:
        raise ValueError("Different copies")
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        if ET.fromstring(z.read("xl/worksheets/sheet1.xml")).findall(".//{*}f"):
            raise ValueError("Formula cells present")
    book = openpyxl.load_workbook(io.BytesIO(blob), read_only=True, keep_links=False)
    try:
        lines = list(book.worksheets[0].values)
    finally:
        book.close()
    if lines[1][2:6] != ("Raw Reads", "Clean Reads", "Uniquely Mapped Reads",
                          "Uniquely Mapped Reads (%)"):
        raise ValueError("Unexpected columns")
    data = [tuple(D(str(x)) for x in r[2:6]) for r in lines[2:] if any(r)]
    if len(data) != n:
        raise ValueError("Wrong row count")
    rows = data[:take]
    if any(x != int(x) for r in rows for x in r[:3]):
        raise ValueError("Unexpected fractional count")
    stats = summary((int(a),int(b)) for a,b,_,_ in rows)
    stats.update(n=take, total_rows=n,
                 whole_rates=sum(100*p == int(100*p) for a,b,c,p in rows),
                 product_fit=sum(abs(c-b*p)<=D(".5") for a,b,c,p in rows),
                 rounded_rate_fit=sum(abs(c/b-p)<=D(".005") for a,b,c,p in rows),
                 clean_total=int(sum(b for a,b,c,p in rows)),
                 mean_mapped_percent=float(sum(100*c/b for a,b,c,p in rows)/take))
    return stats, [set(x[j] for x in data) for j in range(3)]


def audit():
    (a,x),(b,y) = [load(*args) for args in FILES]
    return dict(full=a, earlier_check_prefix=b,
                matching_counts_by_column=[len(s&t) for s,t in zip(x,y)])


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

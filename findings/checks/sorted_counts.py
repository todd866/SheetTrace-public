"""ST-127. Count compatible assignments without disclosing any row."""
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import io
import json
import subprocess
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.count_capacity import assignments

DIGEST = "b2286b9a409d6ccb8c6fbebe87faca98fe19b02cd848e486b327e64b987e8b86"


def audit():
    import openpyxl
    blobs = []
    for url in ("https://pmc-oa-opendata.s3.amazonaws.com/PMC8476912.1/Data_Sheet_1.xlsx",
                "https://ndownloader.figshare.com/files/30748966"):
        blob = subprocess.check_output(["curl","-fsSL","--max-time","60",
                                        "--max-filesize","12000000",url])
        if sha256(blob).hexdigest() != DIGEST:
            raise ValueError("Recheck version")
        blobs.append(blob)
    if blobs[0] != blobs[1]:
        raise ValueError("Different files")
    book = openpyxl.load_workbook(io.BytesIO(blob),read_only=True,keep_links=False)
    try:
        rows = list(book.worksheets[0].rows)
    finally:
        book.close()
    if [c.value for c in rows[1][5:9]] != ["Raw reads","Clean reads","mapped reads","mapping rate"]:
        raise ValueError("Unexpected labels")
    data = rows[2:212]
    if len({r[0].value for r in data}) != 210 or rows[213][0].value != "Total":
        raise ValueError("Recheck row boundaries")
    if any(r[8].number_format != "0.00%" for r in data):
        raise ValueError("Recheck precision")
    a,b,c,p = [[r[j].value for r in data] for j in range(5,9)]
    if not all(type(x) is int and x>0 for x in a+b+c):
        raise ValueError("Expected counts")
    return dict(n=len(a), raw_increasing=all(i<j for i,j in zip(a,a[1:])),
                clean_exceeds=sum(y>x for x,y in zip(a,b)),
                mapped_exceeds_raw=sum(z>x for x,z in zip(a,c)),
                mapped_exceeds_clean=sum(z>y for y,z in zip(b,c)),
                rates_fit=sum(abs(Decimal(z)/y-Decimal(str(t))) <= Decimal(".00005")
                              for y,z,t in zip(b,c,p)),
                totals_match=[sum(v)==rows[213][j].value for j,v in enumerate((a,b,c),5)],
                distinct_raw=len(set(a)), distinct_clean=len(set(b)),
                valid_assignments=str(assignments(a,b)))


if __name__ == "__main__":
    print(json.dumps(audit(),indent=2))

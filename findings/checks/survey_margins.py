"""ST-102. Compare counts in the two published demographic tables."""
from hashlib import sha256
from urllib.request import urlopen
from xml.etree import ElementTree as ET
from pathlib import Path
import sys
import json

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.partitions import rows

SOURCES = {
    "PMC8754188": (
        "0321b3939a2912d05a7dbf4dd79f3d595c2cce1259e7186c0943a63f7425c032",
        "e24599943026f9896d9ef48357955d519106cf7178824c72bd2c572bccf3b324",
    ),
    "PMC13515086": (
        "23b5e7a6b4c772f49a5c9c1890c0ea52b7ef0cf449e7e669208cdb7604bff331",
        "d48a4ca40d5344a1bf437ef9eb6d9a62b19b5f02d2801556521cf6e431b6a720",
    ),
}


def fetch(k, ext):
    with urlopen(f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=45) as r:
        return r.read(20000001)


def compare(get=fetch):
    out = {}
    for k, (table, start) in zip(SOURCES, [(1, 21), (3, 15)]):
        for ext, digest in zip(("pdf", "xml"), SOURCES[k]):
            data = get(k, ext)
            if sha256(data).hexdigest() != digest:
                raise ValueError(k)
        g = rows(ET.fromstring(data), table)
        result = {"headers": g[0][2:5]}
        for name, lo, hi in [("sex",1,4), ("age",4,10), ("residence",10,15),
                             ("marital",start,start+4)]:
            values = [[int(x.split("(")[0].replace(",","")) for x in (r[1:4] if len(r) == 4 else r[2:5])]
                      for r in g[lo:hi]]
            result[name] = dict(sums=list(map(sum,zip(*values))),
                                residuals=[a-b-c for a,b,c in values])
        out[k] = result
    return out


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))

"""Compare two published Table 2 blocks and check each printed group."""
from hashlib import sha256
from urllib.request import urlopen
from xml.etree import ElementTree
import re
import json
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.partitions import rows

HASHES = {
    "PMC9697185": (
        "fab5825b0d88375f34b728939491b01a2e448079f0b00a870e500fe2984bc9a1",
        "029932a989eb6caa0298991cab55863936f433aeb0529cfc19bd51d3ac5b59a5",
    ),
    "PMC9967597": (
        "5caaffc5124265ae715e22b6bfe4b74aaaa8d6325433bd4f716fe80b248c25d2",
        "e76383726a77f648eb8a23d41285689f3a27c32c0c0e50a044c1de7999e4e134",
    ),
}


def fetch(k, ext):
    with urlopen(f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=45) as r:
        return r.read(18000001)


def compare(get=fetch):
    result = {}
    previous = None
    for k, hashes in HASHES.items():
        for ext, digest in zip(("xml", "pdf"), hashes):
            data = get(k, ext)
            if sha256(data).hexdigest() != digest:
                raise ValueError(k)
            if ext == "xml":
                table = rows(ElementTree.fromstring(data), 2)
        sizes = [int(re.search(r"n\s*=\s*(\d+)", h)[1]) for h in table[0][1:3]]
        block = table[2:11] + table[12:17]
        if len(block) != 14 or (previous is not None and previous != block):
            raise ValueError("Unexpected rows")
        previous = block
        bad, excess = [], []
        for label, a, b, p in block:
            for cell, size in zip((a, b), sizes):
                match = re.fullmatch(r"(\d+) \((\d+\.\d)%\)", cell)
                n, tenths = int(match[1]), int(match[2].replace(".", ""))
                if abs(2000*n - 2*tenths*size) > size:
                    bad.append([label, size])
                if n > size:
                    excess.append([label, n, size])
        result[k] = dict(groups=sizes, incompatible=len(bad), excess=excess, cells=bad)
    return result


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))

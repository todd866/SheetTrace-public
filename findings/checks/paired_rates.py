"""Compare published count/percentage pairs within prespecified category rows."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET
import sys
import json

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.reciprocal_rates import hits

FILES = {
    "PMC7833668": (
        "af689014a357acbefc641179e55faf6b458068ea2de4af44d6b7b2a1616ead3e",
        "5f86ec06ae35f6720926df56d422994a68deaac25e5fbd24eb253b3e697a695c",
        [[0, 2, 28, 32]] ,
    ),
    "PMC8801209": (
        "bbee207888faa0b177c3023ae36d232f51692dd56ede9f8d1925dcd4cf5a7117",
        "69bd62439976009792d15522b9e3cd91a5727a3343be9aa318f1e01310ccf851",
        [[4, 1, 4, 5]] ,
    ),
    "PMC8881228": (
        "8ab9aaa22b30b08a467297c893dbcc646f7c2da27f08f1b907c81ebd2d584a17",
        "8687a3a2c0af96ca4ba9b123458a84781d62d592be285cf4c5c4e8c2f6510eef",
        [[2, 2, 10, 11]] ,
    ),
    "PMC9388926": (
        "f3e1b36a6a6a83e8760b8f155e117dfa96b0badc137e1a79792f6cc2e747175e",
        "ac662eb2299c3e2ce23fb8b3d80ea9d9c2b505bd7bb5647036afde2e945463b1",
        [[0, 3, 30, 31], [0, 3, 33, 34]] ,
    ),
    "PMC9477611": (
        "a988dd2f766bacbe83ce5eb232b52ae5ef55c3961fa064bf5b1124cb589c3f90",
        "827ac726e374a3f8b03bccaf2f41efc608c72517a3761ae00008024532d08db1",
        [[2, 4, 18, 19]] ,
    ),
    "PMC9586439": (
        "7dac7f4479586a994660c501d23b64eee62cebc90432cf3b727bc3c0fa60aa08",
        "a98fcd70fc1475aa06260892fa97f1e17b9142a9aa318477d367c0a737e419db",
        [[0, 1, 11, 12]] ,
    ),
}


def fetch(k, ext):
    with urlopen(f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=45) as r:
        return r.read(30000001)


def audit(get=fetch):
    result = {}
    for k, (pdf, xml, selected) in FILES.items():
        for ext, digest in [("pdf",pdf), ("xml",xml)]:
            data = get(k,ext)
            if sha256(data).hexdigest() != digest:
                raise ValueError(k)
        pairs = [h for h in hits(ET.fromstring(data)) if h[:4] in selected]
        if len(pairs) != len(selected):
            raise ValueError(k)
        result[k] = pairs
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

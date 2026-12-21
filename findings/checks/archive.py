"""Pin an OA package. Test attachment identity separately from visual PDF review."""
from hashlib import sha256
import json
import subprocess
from defusedxml import ElementTree as ET

ROOT = "https://pmc-oa-opendata.s3.amazonaws.com/PMC11387833.1/"
BASE = "PMC11387833.1"
XML = "ec121507cd9aa9d529b7e57b06556f061f8cb4487e1408fa31acfedff7041e3f"
PDF = "9856673b783227c0d8caa3dd4d14ddd154d209aa0c8dccbfdae1f07cd3888f98"
JPEG = "42ff5176a3d9aaacf5230cb2b1a0dc4f97719ffe231769b66d7af1d7610ac1fc"
LINKS = {"Figure EV1": "44319_2024_216_Fig3_HTML.jpg",
         "Figure 3": "44319_2024_216_Fig4_HTML.jpg"}


def read(name, digest):
    data = subprocess.check_output(["curl", "-fsSL", "--max-time", "60", "--retry", "2", ROOT + name])
    if sha256(data).hexdigest() != digest:
        raise ValueError("Recheck source version for " + name)
    return data


def audit(fetch=read):
    root = ET.fromstring(fetch(BASE + ".xml", XML))
    links = [(fig.findtext("label"), g.get("{http://www.w3.org/1999/xlink}href"))
             for fig in root.iter("fig") for g in fig.iter("graphic")
             if fig.findtext("label") in LINKS]
    if sorted(links) != sorted(LINKS.items()):
        raise ValueError("Figure mapping changed")
    a, b = [fetch(name, JPEG) for name in LINKS.values()]
    fetch(BASE + ".pdf", PDF)
    return dict(mapping=LINKS, same_bytes=a == b, pdf_pages_for_visual_review=[5, 12])


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

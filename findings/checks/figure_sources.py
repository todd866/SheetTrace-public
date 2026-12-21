"""ST-075 to ST-079. Compare published figure files and independently held copies."""

from hashlib import sha256
from subprocess import check_output
import json
import re

CDN = {
    "S0010482521005473": (
        4,
        5,
        "7415afd4da9111dce5facf8a8a69246926889ef8d798478b70b7875ef79449a5",
    ),
    "S2212440321006684": (
        2,
        3,
        "15f3f3cbd9f017ef434dce79fab216b6df04f4bba0b12bdd714d33e4d64c0f81",
    ),
    "S2468067221000523": (
        2,
        21,
        "61785310d2626e5d4f843b9ef22dc2d8fee4689c65ea5a38a62a1e7e6b30148d",
    ),
    "S1319562X21008743": (
        3,
        10,
        "95bf1a54b42d35ee31f831f31ef09d273e506c849edd92c50d8559041b4e78dd",
    ),
}
UFMG = "https://repositorio.ufmg.br/bitstreams/d48b3578-7b6c-4a6b-8108-e300e30d6774/download"
REV = "c230a8200abdef04162d0d1ea477345fa6c1905d"


def fetch(url, digest):
    data = check_output(
        ["curl", "-fsSL", "--max-time", "35", "--max-filesize", "12000000", url]
    )
    if sha256(data).hexdigest() != digest:
        raise ValueError("source changed " + url)
    return data


def publisher(pii):
    a, b, digest = CDN[pii]
    files = [
        fetch(
            f"https://ars.els-cdn.com/content/image/1-s2.0-{pii}-gr{i}_lrg.jpg", digest
        )
        for i in (a, b)
    ]
    if files[0] != files[1] or not files[0].startswith(b"\xff\xd8"):
        raise ValueError("expected identical JPEGs")
    return [a, b, len(files[0])]


def protocol():
    import pymupdf

    data = fetch(
        UFMG, "3f63908e402cbcf86a242d5d0cd7e2171ce3a9e3010aa2cfe6bcea031881e785"
    )
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        sizes = []
        for page, ref in [(3, 102), (4, 108)]:
            if not doc[page - 1].get_image_rects(ref):
                raise ValueError("missing figure")
            pix = pymupdf.Pixmap(doc, ref)
            sizes.append((pix.width, pix.height))
    if sizes != [(1506, 1595), (624, 464)]:
        raise ValueError("unexpected figures")
    return sizes


def profiles():
    out = {}
    for group, digest in [
        (
            "Negative",
            "d0d182dd74ec33336ca90b31b0e46f11920a11461600027077f4747df7938e55",
        ),
        (
            "Positive",
            "d4dc2a1db565f2663dbced9439ba224815bb0c6e0c175ccf6dce67ad1b292b59",
        ),
    ]:
        data = fetch(
            "https://raw.githubusercontent.com/FahimehN/COVID-19-Risk-Profiles-Discovering/"
            + REV
            + "/Codes/COVID19Mexico_"
            + group
            + "HospitalizedSubtypes.R",
            digest,
        )
        (k,) = re.findall(
            rb"^mod1 <- pamCluster\(pcatrainCOVID19Medata\$x,k=(\d+)\)", data, re.M
        )
        out[group] = int(k)
    return out


def denominators():
    result = []
    for counts, tenths in [
        ([16, 21, 13, 9, 5, 8, 4], [210, 276, 171, 118, 65, 105, 52]),
        ([24, 26, 20, 16, 15, 1], [235, 254, 196, 156, 147, 9]),
    ]:
        n = sum(counts)
        result.append((n, [1000 * x // n for x in counts] == tenths))
    return result


if __name__ == "__main__":
    print(
        json.dumps(
            dict(
                files={p: publisher(p) for p in CDN},
                protocol=protocol(),
                profiles=profiles(),
                responses=denominators(),
            )
        )
    )

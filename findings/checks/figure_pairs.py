"""ST-031, ST-068, ST-069 and ST-075 to ST-079. Verify displayed raster pairs in versioned PDFs. No image output."""

from hashlib import sha256
from urllib.request import urlopen
import json

# Page, PDF image object. 8-bit RGB except the grayscale survey chart.
CASES = {
    "PMC8351276": (
        ((7, 728), (8, 730)),
        (1658, 1352),
        "b54c723c73b6395fda94bd9aa6001217ea72b9276d704828332a75688894cf44",
        "dcb5c833c53d1c957f8020fb715f42bfcbefadff91c5f65a52d4e1f636436b84",
    ),
    "PMC8502457": (
        ((5, 202), (7, 208)),
        (1901, 1328),
        "8edcbc22d608256c9e923319599445beb1fd645e0167cfb3ebd4b4674311c62c",
        "a549033fc8bf6d72f155dd91d0f97750a71796b4cc80fb1dbd28f7833db23c5d",
    ),
    "PMC8361044": (
        ((4, 650), (17, 650)),
        (898, 872),
        "413259508fe97fb910ac5d11a50df893dabedc8135e7a498fe1c08279a0ed8d2",
        "8d495983980d728927c9a2c34ddeb389473000bcc348f378be88caff89dd627f",
    ),
    "PMC8685531": (
        ((3, 236), (4, 236)),
        (1506, 1595),
        "e1fb90c5385aaf0e77adc610247a46a3464fe00f4eab7df18f3d8ad88e5c033c",
        "fd489de30f84e53913570463088fe46391b8af352b12ffba762266eeef3ac0b9",
    ),
    "PMC9239744": (
        ((4, 78), (5, 78)),
        (2000, 1121),
        "fce373d2602abe7f5652e9ac35a91de61dc30bc85dca291cf310d357424f4081",
        "eb47752d9d61a0b7bfc34a550b282044827d2d35efc07dbf20c2e6a23b59c917",
    ),
    "PMC8415618": (
        ((6, 70), (8, 97)),
        (1200, 911),
        "d85b7472bda1f1216517fdd84618fba19ad87cf04f5f07cbdbeee33667ba42df",
        "18321c4858e37d917d891b0c97b3ede37978093bfe860795c54fbf1c69c04085",
    ),
    "PMC8482651": (
        ((5, 254), (7, 254)),
        (1654, 731),
        "e972e2332f739a6fc13b60c3753a973010e51ae90d1f97b10dfb196101a3a722",
        "98ae6a1d616d5be5db777f6b77562c66226706b2e9119f80adf2bfc1817fbfe1",
    ),
    "PMC9110092": (
        ((7, 86), (8, 101)),
        (986, 314),
        "d8cf3f830419bd11c1046d4540a0ddd317546492068ecbcb6590c5d7370476f1",
        "dcb2b1ea37029ce71b17c671ff5e526744d7d46f3328afe3dcd97d4249530f05",
    ),
    "PMC9980769": (
        ((5, 69), (7, 94)),
        (1525, 1586),
        "f93de538597c553b61fe21ec9e11aa82223764c7d72bcc7191d86b717fc87028",
        "e323d40cfd3dbf8cd160b8e1d03c1307804df5811ebdfd8e52fc89424553546d",
    ),
    "PMC7307326": (
        ((5, 77), (6, 87)),
        (1120, 478),
        "f4a715848210e7756700da22d0a2bae11b7824683ba539acd7bb5bbb8578c721",
        "bbf8b83a50c9d7e2feec060011d57b959760ff7ca7eead07bf82f5ce3e785751",
    ),
}


def verify_data(data, case):
    locations, size, digest, expected = case
    if sha256(data).hexdigest() != digest:
        raise ValueError("PDF hash mismatch")
    import pymupdf

    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        images = []
        for page, ref in locations:
            p = pdf[page - 1]
            if not p.get_image_rects(ref):
                raise ValueError("missing displayed image")
            pix = pymupdf.Pixmap(pdf, ref)
            if (pix.width, pix.height) != size or pix.n not in (1, 3) or pix.alpha:
                raise ValueError("unexpected raster")
            images.append((pix.n, pix.samples))
        if len(images) != 2 or images[0] != images[1]:
            raise ValueError("unequal raster pair")
        decoded = sha256(images[0][1]).hexdigest()
        return dict(
            pages=[page for page, _ in locations],
            dimensions=size,
            identical=True,
            decoded_sha256=decoded,
            reference_decoder_match=decoded == expected,
        )


def verify(k):
    with urlopen(
        f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.pdf", timeout=35
    ) as r:
        return verify_data(r.read(12000000), CASES[k])


if __name__ == "__main__":
    print(json.dumps({k: verify(k) for k in CASES}, indent=2))

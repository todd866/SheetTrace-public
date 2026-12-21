"""ST-123. Read the figure markers and the published cohort sizes separately."""

from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
import subprocess, json, sys, io, re

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.prevalence_bound import bounds


def fetch(file, digest):
    raw = subprocess.check_output(
        [
            "curl",
            "-fsSL",
            "--max-time",
            "45",
            "https://pmc-oa-opendata.s3.amazonaws.com/PMC12730990.1/" + file,
        ]
    )
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Source changed")
    return raw


def markers(raw):
    from PIL import Image

    img = Image.open(io.BytesIO(raw)).convert("RGB")
    if img.size != (756, 579):
        raise ValueError("Recalibrate axes")
    points = []
    for y in range(31, 474, 34):
        # Thicker orange markers occupy more vertical pixels than the CI lines.
        xs = []
        for x in range(135, 739):
            if abs(x - 287) <= 4:
                continue  # pooled vertical line
            rgb = [img.getpixel((x, i)) for i in range(y - 5, y + 6)]
            if sum(r > 210 and g < 215 and b < 155 for r, g, b in rgb) >= 4:
                xs.append(x)
        if not 3 <= len(xs) <= 9 or max(xs) - min(xs) > 9:
            raise ValueError("Ambiguous marker")
        points.append((sum(xs) / len(xs) - 131) * 0.70 / (740 - 131))
    return points


def audit():
    fetch(
        "PMC12730990.1.pdf",
        "0c9c28acf14e6dc9c1a0dfba045f2076f08a28815b74c8d3da2e9591c4daa50d",
    )
    xml = fetch(
        "PMC12730990.1.xml",
        "b35f3655c9e08fc2d65ae1a5f02175aa36618780abce936cdc6ebfcf8fe038cf",
    )
    fig = fetch(
        "biomedicines-13-02859-g002.jpg",
        "5ca412a47fd8949523175dc77f316a3b1a4f49378548de4e4c09aff669cd9c4e",
    )
    fetch(
        "biomedicines-13-02859-g003.jpg",
        "51f203528b15b5f8ce05b1ea18f6b346b7917699278ce1c9996fc50990416bf7",
    )
    ref = {}
    for tr in next(ET.fromstring(xml).iter("table")).iter("tr"):
        row = [" ".join("".join(z.itertext()).split()) for z in tr]
        if not row[0].isdigit():
            continue
        ref[int(re.search(r"\[(\d+)\]", row[1])[1])] = int(row[4].replace(",", ""))
    order = [
        21,
        26,
        23,
        28,
        19,
        20,
        15,
        25,
        27,
        16,
        22,
        24,
        17,
        14,
    ]  # labels transcribed top to bottom
    ns = [ref[i] for i in order]
    pts = markers(fig)
    rounded = [round(p, 2) for p in pts]
    if rounded != [
        0.34,
        0.38,
        0.25,
        0.48,
        0.55,
        0.38,
        0.42,
        0.45,
        0.35,
        0.22,
        0.40,
        0.36,
        0.30,
        0.10,
    ]:
        raise ValueError("Recheck coordinates")
    return dict(
        refs=order,
        ns=ns,
        total=sum(ns),
        pixels_as_percent=[round(p * 100, 2) for p in pts],
        one_point=bounds(ns, rounded),
        two_points=bounds(ns, rounded, 0.02),
    )


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

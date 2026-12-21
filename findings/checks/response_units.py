"""ST-148. Aggregate checks of longitudinal denominators and shared profiles."""

import subprocess, sys
from pathlib import Path
from collections import Counter, defaultdict
from io import BytesIO
from hashlib import sha256
from tempfile import TemporaryDirectory
from defusedxml import ElementTree as ET
from openpyxl import load_workbook
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.forest_dependence import fit
from findings.checks.henan import fetch

WU = "PMC7985370"
XIANG = "PMC8242354"
REVIEW = "PMC11264703"
XML = {
    WU: "073eb0497f8b25f2773859b60a1e15720233adcda8f324b9f17f05f5b8ff4324",
    XIANG: "6b71ac02e3e10f8466c01ccb19b4416642349558bdbbd26209369bdb1669d462",
    REVIEW: "1f282fee3a59f2fc284b5df02ede2309c70fe075a1d642de75e4b8d19d348eee",
}
# Visually transcribed infection-group rows, in printed order.
S4 = [
    (52, 55),
    (45, 45),
    (45, 45),
    (45, 45),
    (162, 166),
    (46, 52),
    (23, 45),
    (55, 61),
    (349, 350),
    (1787, 1838),
    (182, 185),
    (179, 185),
    (98, 105),
    (2307, 2331),
    (30, 31),
    (31, 31),
    (14, 20),
    (111, 135),
    (64, 70),
]
S6 = [
    (21, 22),
    (12, 13),
    (183, 187),
    (165, 187),
    (37, 37),
    (37, 37),
    (3, 18),
    (61, 82),
    (163, 241),
    (29, 32),
    (23, 34),
    (65, 98),
    (568, 648),
]

S7 = [
    (11, 13),
    (12, 13),
    (84, 94),
    (85, 94),
    (4, 52),
    (203, 211),
    (204, 211),
    (245, 351),
    (44, 58),
    (32, 41),
    (345, 387),
]
# First two entries are the weeks in Wu. Last three are denominator and
# positive counts (N and S) transcribed from Fig 2 and Figs S1-S7.
BINS = [
    (1, 1, 9, 3, 1),
    (2, 2, 58, 51, 38),
    (3, 3, 43, 42, 42),
    (4, 4, 69, 66, 65),
    (5, 8, 185, 182, 179),
    (9, 12, 21, 21, 18),
    (13, 24, 187, 183, 165),
    (25, 26, 13, 11, 12),
]


def sources():
    docs = {p: ET.fromstring(fetch(p, p + ".1.xml", h)) for p, h in XML.items()}
    text = {p: " ".join("".join(r.itertext()).split()) for p, r in docs.items()}
    assert "population overlap of study subjects" in text[REVIEW]
    assert (
        "number of seropositive participants divided by the total number of people tested"
        in text[REVIEW]
    )
    assert all("Wuhan Union Hospital" in text[p] for p in (WU, XIANG))
    assert (
        "31 (1-2 month), 11 (3-4 month), 26 (5-6 month), 9 (7-8 month), 9 (9-10 month), and 76 (11-12 month)"
        in text[XIANG]
    )
    for ref, p in [("CR55", WU), ("CR61", XIANG)]:
        doi = docs[p].findtext('.//article-id[@pub-id-type="doi"]')
        assert doi in "".join(docs[REVIEW].find(f".//ref[@id='{ref}']").itertext())
    pdf = fetch(
        REVIEW,
        "13643_2024_2597_MOESM1_ESM.pdf",
        "917277a2bfd735ed91c6225d081d733ca31f7d7f6246be61cc4225c263724924",
    )
    # Pin the reviewed source images. These checks do not automate transcription.
    hashes = {
        22: "2958f7adaa8dd97e5d5745eb4da6c1c7fa02a29cf2263516c8406fbb59b56b87",
        24: "a3cf1ead21e2b5317a2df2e57c0911b0eb8742024dbdc984987e1d9be94bf3e8",
        25: "4b9c644b46b1b3a4b84cad7397a65b75e88b8b11560b24c2dff1592116c524a2",
    }
    with TemporaryDirectory() as folder:
        src = Path(folder) / "appendix.pdf"
        src.write_bytes(pdf)
        for page, digest in hashes.items():
            base = Path(folder) / str(page)
            subprocess.run(
                [
                    "pdfimages",
                    "-png",
                    "-f",
                    str(page),
                    "-l",
                    str(page),
                    str(src),
                    str(base),
                ],
                check=True,
            )
            with Image.open(str(base) + "-000.png") as image:
                assert sha256(image.convert("RGB").tobytes()).hexdigest() == digest


def read(p, f, h, tab, start):
    book = load_workbook(
        BytesIO(fetch(p, f, h)), read_only=True, data_only=True, keep_links=False
    )
    try:
        rows = book.worksheets[tab].iter_rows(values_only=True)
        header = next(rows)
        assert all(
            marker in header[start + j] and target in header[start + j]
            for j, (marker, target) in enumerate(
                [("IgG", "N"), ("IgM", "N"), ("IgG", "S"), ("IgM", "S")]
            )
        )
        out = {}
        for r in rows:
            key = r[start : start + 4]
            if all(x is None for x in key):
                continue
            assert all(type(x) in (int, float) for x in key)
            assert r[0] is not None and key not in out
            out[key] = (r[0], r[1] if p == WU else None)
        return out
    finally:
        book.close()


def audit():
    a = read(
        WU,
        "41467_2021_22034_MOESM4_ESM.xlsx",
        "3dd278205f4c046d3c956b019cb0b50e0ecfed85eee8c4b0af50670ba0392abc",
        1,
        2,
    )
    b = read(
        XIANG,
        "DataSheet_2.xlsx",
        "c26c8ecdea01689a6d6cc932d5923e88f3a64121f499fadefc94f2edb8e9aea3",
        0,
        4,
    )

    def groups(data, keys):
        g = defaultdict(set)
        for k in keys:
            g[data[k][0]].add(k)
        return {frozenset(v) for v in g.values()}

    assert (len(a), len(b), len(groups(a, a)), len(groups(b, b))) == (585, 162, 349, 76)
    same = a.keys() & b.keys()
    assert len(same) == 64 and len(set(a) | set(b)) == 683
    ga = groups(a, same)
    assert ga == groups(b, same) and Counter(map(len, ga)) == {1: 40, 2: 9, 3: 2}
    assert (
        len(
            {tuple(round(v, 2) for v in k) for k in a}
            & {tuple(round(v, 2) for v in k) for k in b}
        )
        == 64
    )
    assert sum(0 not in k for k in same) == 60
    assert [sum(k[j] > 1 for k in b) for j in (0, 2)] == [31 + 37 + 85, 30 + 37 + 84]
    for lo, hi, n, npos, spos in BINS:
        keys = {k for k, (_, week) in a.items() if lo <= week <= hi}
        assert (
            len(keys),
            sum(k[0] > 1 for k in keys),
            sum(k[2] > 1 for k in keys),
        ) == (n, npos, spos)
        g = groups(a, keys)
        bounds = [
            (
                sum(all(k[j] > 1 for k in group) for group in g),
                sum(any(k[j] > 1 for k in group) for group in g),
            )
            for j in (0, 2)
        ]
        if lo == 5:
            assert len(g) == 125 and bounds == [(123, 123), (121, 122)]
        if lo == 13:
            assert len(g) == 150 and bounds == [(146, 146), (130, 132)]
        print(
            "Weeks, records, labels, matched profiles, bounds:",
            lo,
            hi,
            n,
            len(g),
            len(keys & same),
            bounds,
        )


def sensitivity():
    for tag, rows, w, x, n, base, means in [
        (
            "S4",
            S4,
            10,
            14,
            5795,
            (0.94, 0.90, 0.98, 0.0062),
            (0.939, 0.931, 0.931, 0.921),
        ),
        (
            "S6",
            S6,
            2,
            4,
            1636,
            (0.81, 0.69, 0.93, 0.0438),
            (0.811, 0.788, 0.775, 0.738),
        ),
        (
            "S7",
            S7,
            0,
            2,
            1525,
            (0.79, 0.64, 0.94, 0.0630),
            (0.791, 0.771, 0.766, 0.734),
        ),
    ]:
        assert sum(d for _, d in rows) == n
        for omitted, expected in zip(
            [(), (w, w + 1), (x, x + 1), (w, w + 1, x, x + 1)], means
        ):
            m, l, h, t = fit(
                [r for i, r in enumerate(rows) if i not in omitted], boundary=True
            )
            assert round(m, 3) == expected
            if not omitted:
                assert (round(m, 2), round(l, 2), round(h, 2), round(t, 4)) == base
            print(
                tag,
                "Omitted indices, estimate, limits, tau squared:",
                omitted,
                m,
                l,
                h,
                t,
            )


if __name__ == "__main__":
    sources()
    audit()
    sensitivity()

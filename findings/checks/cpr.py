"""Aggregate-only audit of the publisher supplement. The workbook stays in RAM."""

import hashlib
import io
import json
import subprocess
import zipfile
from collections import Counter
from xml.etree import ElementTree as ET

import numpy as np
from openpyxl import load_workbook
from scipy import stats

SOURCE = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0251277.s001"
ARCHIVE = "https://pmc-oa-opendata.s3.amazonaws.com/PMC8101908.1/pone.0251277.s001.xlsx"
SHA = "8aa5cc3f5e622898816b0204d223c89134c3507241a68011fe8f7065eb56700a"
# zero-based raw pre, saved pre-rank, saved post-rank, residual, published F, published p
MODELS = {
    "rate": (6, 52, 54, 56, 0.343, 0.560),
    "depth": (11, 53, 55, 57, 6.334, 0.015),
    "correct_rate": (4, 43, 46, 49, 0.018, 0.894),
    "correct_depth": (9, 45, 48, 51, 0.241, 0.625),
    "release": (7, 44, 47, 50, 2.204, 0.143),
}


def read(url):
    b = subprocess.check_output(
        ["curl", "-fsSL", "--max-time", "50", "--max-filesize", "2000000", url]
    )
    if hashlib.sha256(b).hexdigest() != SHA:
        raise ValueError("Source changed")
    return b


def pairs(rows):
    return [
        (i, j) for j, r in enumerate(rows) for i in range(j) if r[1:] == rows[i][1:]
    ]


def raw_check(b):
    with zipfile.ZipFile(io.BytesIO(b)) as archive:
        tree = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        out = []
        for row in tree.findall(".//{*}sheetData/{*}row")[1:]:
            cells = []
            for cell in row.findall("{*}c"):
                assert cell.find("{*}f") is None
                cells.append(
                    (
                        cell.attrib["r"].rstrip("0123456789"),
                        cell.get("t"),
                        cell.findtext("{*}v"),
                    )
                )
            out.append(cells)
        assert all(r[0][0] == "A" for r in out)
        return pairs(out)


# Table 3 medians by training group (pre, post), and signed-rank p-values.
PUBLISHED = {
    "rate": ((116, 117, 115, 116), 0.638, 0.511),
    "depth": ((47, 51, 46, 49), 0.308, 0.001),
    "correct_rate": ((34, 42, 55, 71), 0.198, 0.084),
    "correct_depth": ((43, 60, 34, 47), 0.785, 0.258),
    "release": ((83, 74, 87, 84), 0.126, 0.045),
}
OTHER = {"correct_depth": "release", "release": "correct_depth"}


def model(rows, verify):
    arms = np.asarray([r[2] for r in rows])
    results = {}
    for name, (j, rx, ry, rz, ref_f, ref_p) in MODELS.items():
        x, y = [np.asarray([r[k] for r in rows], float) for k in (j, j + 9)]
        a, b = stats.rankdata(-x), stats.rankdata(-y)
        if verify:
            assert np.array_equal(a, [r[rx] for r in rows])
            assert np.array_equal(b, [r[ry] for r in rows])
        raw = j in (6, 11)
        u, v = (x, y) if raw else (a, b)
        residual = v - np.polyval(np.polyfit(u, v, 1), u)
        f, p = stats.f_oneway(*(residual[arms == t] for t in (1, 2)))
        if verify:
            assert np.max(abs(residual - [r[rz] for r in rows])) < 0.00000051
            printed_as = OTHER.get(name, name)
            expected_f, expected_p = MODELS[printed_as][-2:]
            assert abs(f - expected_f) < 0.0005 and abs(p - expected_p) < 0.0005
            medians = tuple(
                round(
                    float(np.median(v[arms == t])) / (100 if name == "depth" else 1),
                    1 if name == "correct_rate" else 0,
                )
                for t in (1, 2)
                for v in (x, y)
            )
            assert medians == PUBLISHED[name][0], (name, medians)
        r = dict(scale="raw" if raw else "rank", F=float(f), p=float(p))
        for t, h in [(1, "classroom"), (2, "distance")]:
            r[h] = float(stats.wilcoxon((y - x)[arms == t], method="asymptotic").pvalue)
        if verify:
            assert abs(r["classroom"] - PUBLISHED[name][1]) < 0.0005
            assert (
                r["distance"] < 0.001
                if name == "depth"
                else abs(r["distance"] - PUBLISHED[printed_as][2]) < 0.0005
            )
            r["F_and_distance_p_printed_as"] = printed_as
            r["printed_F"] = ref_f
            r["printed_p"] = ref_p
        results[name] = r
    return results


def audit(b):
    book = load_workbook(
        io.BytesIO(b), read_only=True, data_only=True, keep_links=False
    )
    try:
        assert not any(
            val is not None
            for sh in book.worksheets[1:]
            for r in sh.values
            for val in r
        )
        header, *rows = list(book.worksheets[0].values)
    finally:
        book.close()
    assert len(header) == 58 and header[:4] == ("no", "age", "type", "sex")
    assert len(rows) == len(set(r[0] for r in rows)) == 62
    match = pairs(rows)
    assert match == raw_check(b)
    assert len(set(i for i, j in match)) == 15 and [j for i, j in match] == list(
        range(47, 62)
    )
    assert all(i < 47 for i, j in match)
    assert all(
        len(set(r[a:b] for r in rows)) == 47 for a, b in [(4, 13), (13, 22), (23, 43)]
    )
    assert max(Counter(j - i for i, j in match).values()) == 5
    assert any(all((i + k, j + k) in match for k in range(5)) for i, j in match)
    # Distinct record sensitivity. No assumption about which individuals are real.
    unique = list({r[1:]: r for r in rows}.values())
    return dict(
        sha256=SHA,
        serials=len(rows),
        nonserial_fields=len(header) - 1,
        distinct=len(unique),
        duplicate_pairs=len(match),
        consecutive_copy_length=5,
        duplicate_suffix=len(match),
        arms_all=dict(Counter(int(r[2]) for r in rows)),
        arms_distinct=dict(Counter(int(r[2]) for r in unique)),
        all_records=model(rows, True),
        distinct_patterns=model(unique, False),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    data = read(SOURCE)
    assert data == read(ARCHIVE)
    result = audit(data)
    print(json.dumps(result, indent=2))

"""Exact comparison of an explicit fraction and a percentage in one table cell."""

import re

NUMBER = r"(?:[1-9]\d{0,2}(?:,\d{3})+|\d{1,10})"
RATIO = rf"({NUMBER})\s*/\s*({NUMBER})"
RATE = r"(\d{1,3}(?:\.\d{1,6})?)\s*(%?)"
FORWARD = re.compile(rf"{RATIO}\s*\(\s*{RATE}\s*\)")
BACK = re.compile(rf"{RATE}\s*\(\s*{RATIO}\s*\)")


def parse_cell(cell, heading=False):
    s = " ".join(cell.split())
    if len(s) > 96 or "/" not in s:
        return None
    if m := FORWARD.fullmatch(s):
        a, b, p, unit = m.groups()
    elif m := BACK.fullmatch(s):
        p, unit, a, b = m.groups()
    else:
        return None
    if not unit and not heading:
        return None
    x, y = int(a.replace(",", "")), int(b.replace(",", ""))
    scale = 10 ** len(p.partition(".")[2])
    q = int(p.replace(".", ""))
    if y == 0 or q > 100 * scale:
        return None
    return x, y, q, scale


def grade(triple):
    """0 compatible, 1 outside rounding, 2 at least one point beyond rounding."""
    x, y, q, scale = triple
    if x < 0 or y <= 0 or scale <= 0 or not 0 <= q <= 100 * scale:
        raise ValueError("bad counts")
    gap = 2 * abs(100 * scale * x - y * q) - y
    return 0 if gap <= 0 else 2 if gap >= 2 * y * scale else 1

"""Adjacent 3-by-2 blocks of counts with percentages. Keep only distinct, positive cells."""

import re
from decimal import Decimal

CELL = re.compile(r"([1-9]\d{0,6})\s*\(\s*(\d{1,2}(?:\.\d+)?)\s*%?\s*\)")


def parse(s):
    m = CELL.fullmatch(s.replace(",", "").strip())
    if m is None or not 0 < Decimal(m[2]) < 100:
        return None
    return int(m[1]), str(Decimal(m[2]).normalize())


def blocks(grid):
    previous = []
    for i, row in enumerate(grid):
        cells = [parse(v) for v in row]
        previous = (previous + [cells])[-3:]
        if len(previous) < 3:
            continue
        for j in range(1, min(map(len, previous)) - 1):
            block = tuple(v for r in previous for v in r[j : j + 2])
            if None in block or len(set(block)) < 6:
                continue
            if min(c[0] for c in block) < 5:
                continue
            yield i - 2, j, block


def totals(block):
    return [sum(n for n, p in block[i::2]) for i in (0, 1)]

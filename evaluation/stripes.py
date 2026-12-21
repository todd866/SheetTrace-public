"""Find long aligned repetitions in a subset of numeric columns."""

from collections import defaultdict
import re


def number(value):
    if isinstance(value, str):
        value = value.strip()
        if not re.fullmatch(r"[+-]?\d+(?:[.,]\d+)?(?:[Ee][+-]?\d+)?", value):
            return None
        value = float(value.replace(",", "."))
    if type(value) in (int, float) and abs(value) < 1e6:
        return value


def detect(cols, width=12, distinct=False):
    """Map column indices to {row index: numeric value}. Supply nonnegative
    integer indices, filter identifiers upstream and retain physical row numbers.
    Only the strongest candidate is returned. Repeats against the earliest copy
    can mask longer later matches. Verify original cells before interpreting.
    """
    candidates = defaultdict(dict)
    for j, col in sorted(cols.items()):
        first = {}
        if len(set(col.values())) < 6:
            continue
        for i in sorted(col):
            if i - width + 1 not in col:
                continue
            v = tuple(col.get(k) for k in range(i - width + 1, i + 1))
            if None in v or len(set(v)) < 6:
                continue
            d = i - first.setdefault(v, i)
            if d >= width:
                group = candidates[d]
                group[i] = group.get(i, 0) | (1 << j)
    best = (0, 0, 0, 0)
    for d, windows in candidates.items():
        active = {}
        last = None
        for i, bits in sorted(windows.items()):
            if last != i - 1:
                active = {}
            last = i
            if distinct:
                # One subject axis can occur next to many analytes.
                unique = {}
                for j in range(bits.bit_length()):
                    if bits >> j & 1:
                        window = tuple(cols[j][k] for k in range(i - width + 1, i + 1))
                        unique.setdefault(window, j)
                bits = sum(1 << j for j in unique.values())
            nxt = {}
            for mask, start in [*active.items(), (bits, i)]:
                common = mask & bits
                if common.bit_count() < 4:
                    continue
                nxt[common] = min(start, nxt.get(common, start))
                length = min(d, i - start + width)
                best = max(best, (length, common.bit_count(), d, common))
            active = nxt
    n, count, lag, mask = best
    if n:
        return dict(
            length=n,
            ncols=count,
            lag=lag,
            cols=[i for i in range(mask.bit_length()) if mask >> i & 1],
        )

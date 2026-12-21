"""Conditional on at least one outside-interval triple in each table.
Input JSON lines contain [paper, table, [[row, column, [ratio, low, high], flagged], ...]].
Count disjoint pairs of estimates, with the flagged pair reserved first.
"""

from decimal import Decimal
from itertools import combinations
import json, sys


def close(a, b, d):
    return all(abs(x - y) <= d for x, y in zip(a, b))


def size(a, b, i, j, d):
    graph = {
        k: [l for l, y in enumerate(b) if l != j and close(x, y, d)]
        for k, x in enumerate(a)
        if k != i
    }
    owner = {}

    def augment(k, used):
        for l in graph[k]:
            if l in used:
                continue
            used.add(l)
            if l not in owner or augment(owner[l], used):
                owner[l] = k
                return True
        return False

    return 1 + sum(augment(k, set()) for k in graph)


def compare(rows):
    tables = []
    for p, t, values in rows:
        v = [tuple(Decimal(x) * 1000 for x in z) for _, _, z, _ in values]
        tables.append((p, t, v, [i for i, r in enumerate(values) if r[-1]]))
    total = 0
    for (p, t, a, f), (q, u, b, g) in combinations(tables, 2):
        if p == q:
            continue
        total += 1
        hits = [(i, j) for i in f for j in g if close(a[i], b[j], 50)]
        if hits:
            print(
                json.dumps(
                    [
                        p,
                        t,
                        q,
                        u,
                        len(a),
                        len(b),
                        max(size(a, b, i, j, 100) for i, j in hits),
                    ]
                )
            )
    print(
        json.dumps(
            dict(pairs=total, tables=len(tables), papers=len({t[0] for t in tables}))
        )
    )


if __name__ == "__main__":
    compare(map(json.loads, sys.stdin))

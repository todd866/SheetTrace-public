"""Conditional permutations of screen labels over an undirected paper graph."""

from collections import Counter, defaultdict
import numpy as np


def components(edges):
    adjacent = defaultdict(set)
    for a, b in edges:
        if a == b:
            raise ValueError("self link")
        adjacent[a].add(b)
        adjacent[b].add(a)
    result = {}
    for k in sorted(adjacent):
        if k in result:
            continue
        todo = [k]
        while todo:
            x = todo.pop()
            if x not in result:
                result[x] = k
                todo.extend(adjacent[x] - result.keys())
    return result


def test_graph(papers, edges, degree=True, draws=9999, seed=21122026):
    """papers maps ID to (year, class, positive ratio count, binary label)."""
    edges = sorted({tuple(sorted(e)) for e in edges})
    group = components(edges)
    if not group:
        return {"nodes": 0}
    nodes = sorted(group)
    index = {k: i for i, k in enumerate(nodes)}
    sizes = Counter(group.values())
    degrees = Counter(k for e in edges for k in e)
    cells = defaultdict(list)
    flags = []
    for k in nodes:
        year, kind, count, flag = papers[k]
        if count < 1 or flag not in (0, 1):
            raise ValueError("bad paper")
        cells[
            year, kind, count.bit_length(), degrees[k].bit_length() if degree else 0
        ].append(index[k])
        flags.append(flag)
    f = np.array(flags, dtype=np.int8)
    movable = [g for g in cells.values() if 0 < int(f[g].sum()) < len(g)]
    ordered = sorted(edges, key=lambda e: group[e[0]])
    x, y = np.array([(index[a], index[b]) for a, b in ordered]).T
    starts = [
        i
        for i, (a, b) in enumerate(ordered)
        if i == 0 or group[a] != group[ordered[i - 1][0]]
    ]

    def score(A):
        hits = A[..., x] * A[..., y]
        return np.maximum.reduceat(hits, starts, axis=-1).sum(axis=-1)

    observed = int(score(f))
    rng = np.random.default_rng(seed)
    null = []
    for i in range(0, draws, 64):
        A = np.broadcast_to(f, (min(64, draws - i), len(f))).copy()
        for g in movable:
            A[:, g] = rng.permuted(A[:, g], axis=1)
        null.extend(score(A).tolist())
    return dict(
        nodes=len(nodes),
        flagged=sum(flags),
        edges=len(edges),
        components=len(sizes),
        largest=max(sizes.values()),
        paired=int((f[x] * f[y]).sum()),
        observed=observed,
        movable=sum(map(len, movable)),
        mean=sum(null) / draws,
        upper=(1 + sum(v >= observed for v in null)) / (draws + 1),
        histogram=dict(Counter(null)),
    )

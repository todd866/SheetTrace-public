"""Intersect a candidate-pair graph with each review's source and table links."""

from collections import defaultdict


def join(pairs, reviews):
    neighbours = defaultdict(set)
    sizes = {}
    for a, b, values in pairs:
        p, q = sorted((a, b))
        if p == q:
            continue
        neighbours[p].add(q)
        sizes[p, q] = len(values)
    for review, cited, tabulated in reviews:
        refs = set(cited)
        tables = set(tabulated)
        for p in sorted(refs):
            for q in sorted(neighbours.get(p, set()) & refs):
                yield review, p, q, sizes[p, q], int(p in tables) + int(q in tables)

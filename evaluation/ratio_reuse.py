"""Join rare effect triples across publications regardless of heading or predictor."""

from collections import defaultdict
from itertools import combinations
from decimal import Decimal


def key(values):
    return tuple(Decimal(x) for x in values)


def scan(records, limit=10, minimum=3):
    papers = defaultdict(set)
    for paper, values in records:
        for row in values:
            z = key(row)
            if 0 < z[1] < z[2] and z[0] > 0:
                papers[z].add(paper)
    pairs = defaultdict(list)
    for z, group in papers.items():
        if 2 <= len(group) <= limit:
            for pair in combinations(sorted(group), 2):
                pairs[pair].append(z)
    for pair, trips in sorted(pairs.items()):
        if len(trips) >= minimum:
            yield [*pair, [list(map(str, z)) for z in sorted(trips)]]

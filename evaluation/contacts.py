"""Compare split-period histories using one kind of publication link at a time."""

from collections import defaultdict
from evaluation.recurrence import assign
from evaluation.opportunity import balanced


def histories(meta, links, block, other_journals=False):
    pubs = defaultdict(set)
    for paper in meta:
        for key in links.get(paper, ()):
            pubs[key].add(paper)
    ids = {
        p: {key for key in links.get(p, ()) if 2 <= len(pubs[key]) <= 100} for p in meta
    }
    prior = {}
    for p in sorted(meta):
        if not 2023 <= meta[p][0] <= 2026:
            continue
        old = {
            q
            for key in ids[p]
            for q in pubs[key]
            if 2019 <= meta[q][0] <= 2022
            and not block.get(p, set()).intersection(block.get(q, ()))
            and (not other_journals or meta[p][1] != meta[q][1])
        }
        if old:
            prior[p] = old
    return prior, ids


def detail(pairs, counts):
    usable = [(a, b) for a, b in pairs if a in counts and b in counts]
    result = balanced(usable, counts)
    if usable:
        flags = [(int(counts[a][1] > 0), int(counts[b][1] > 0)) for a, b in usable]
        result.update(
            left=sum(a for a, b in flags),
            right=sum(b for a, b in flags),
            both=sum(a * b for a, b in flags),
        )
    return result


def analyse(meta, links, block, counts, secondary, other_journals=False):
    prior, ids = histories(meta, links, block, other_journals)
    exposed, _, pairs, thin = assign(meta, prior, ids)
    return dict(
        histories=len(prior),
        exposed=len(exposed),
        all=detail(pairs, counts),
        disjoint=detail(thin, counts),
        secondary=detail(thin, secondary),
    ), [[p, q, sorted(prior[p]), sorted(prior[q])] for p, q in thin]


def orders(meta, links, block, counts, reps=2000, seed=80):
    """Post hoc sensitivity to order of thinning. Keep the original pairs fixed."""
    from random import Random
    from statistics import median

    prior, ids = histories(meta, links, block)
    _, _, pairs, _ = assign(meta, prior, ids)
    if not pairs:
        return {}
    bundles = {}
    for a, b in pairs:
        papers = {a, b} | prior[a] | prior[b]
        keys = set().union(*(ids[k] for k in papers))
        bundles[a, b] = papers, keys
    rng = Random(seed)
    rows = []
    for _ in range(reps):
        rng.shuffle(pairs)
        seen = set()
        used = set()
        keep = []
        for pair in pairs:
            papers, keys = bundles[pair]
            if not seen.isdisjoint(papers) or not used.isdisjoint(keys):
                continue
            seen.update(papers)
            used.update(keys)
            keep.append(pair)
        r = detail(keep, counts)
        rows.append((len(keep), r["difference"]))

    def describe(v):
        return [min(v), median(v), max(v)]

    return dict(
        reps=reps,
        pairs=describe([k for k, d in rows]),
        difference=describe([d for k, d in rows]),
        below=sum(d < 0 for k, d in rows),
        above=sum(d > 0 for k, d in rows),
    )

"""Temporal recurrence on publication histories. No investigator-level ratings."""

from collections import defaultdict, Counter
from math import log2, comb
from statistics import mean
import re


def valid(raw):
    if not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[0-9X]", raw):
        return False
    t = 0
    for x in raw.replace("-", "")[:-1]:
        t = 2 * (t + int(x)) % 11
    return raw[-1] == "0123456789X"[(12 - t) % 11]


def histories(meta, people):
    members = defaultdict(set)
    for k, name in people:
        if k in meta and valid(name):
            members[name].add(k)
    ids = defaultdict(set)
    for name, papers in members.items():
        if len(papers) <= 100:
            for k in papers:
                ids[k].add(name)
    prior = {}
    for k in sorted(ids):
        p = {j for name in ids[k] for j in members[name] if meta[j][0] < meta[k][0]}
        if p:
            prior[k] = p
    return prior, ids


def assign(meta, prior, ids):
    controls = defaultdict(list)
    treated = []
    bundles = {}
    counts = {}
    for k, p in prior.items():
        papers = p | {k}
        bundles[k] = papers, set().union(*(ids[j] for j in papers))
        counts[k] = [meta[k][3], sum(meta[j][3] for j in p), len(p), len(ids[k])]
        if any(meta[j][4] for j in p):
            treated.append(k)
        else:
            controls[meta[k][1:3]].append(k)
    options = {}
    for k in treated:
        opts = []
        for j in controls[meta[k][1:3]]:
            dy = abs(meta[k][0] - meta[j][0])
            if dy > 1 or any(a & b for a, b in zip(bundles[k], bundles[j])):
                continue
            delta = [abs(log2(x / y)) for x, y in zip(counts[k], counts[j])]
            if max(delta[:3]) <= 1:
                opts.append((dy + sum(delta), j))
        options[k] = sorted(opts)
    assigned = []
    used = set()
    for k in sorted(options, key=lambda x: (len(options[x]), x)):
        for _, j in options[k]:
            if j not in used:
                assigned.append((k, j))
                used.add(j)
                break
    thin = []
    seen = set(), set()
    for pair in assigned:
        if any(seen[t] & bundles[k][t] for t in (0, 1) for k in pair):
            continue
        thin.append(pair)
        for t in (0, 1):
            for k in pair:
                seen[t].update(bundles[k][t])
    return treated, counts, assigned, thin


def describe(pairs, meta, counts):
    if not pairs:
        return {"n": 0}
    totals = Counter((int(meta[a][4]), int(meta[b][4])) for a, b in pairs)
    x, y = totals[1, 0], totals[0, 1]
    p = min(1.0, 2 * sum(comb(x + y, j) for j in range(min(x, y) + 1)) / 2 ** (x + y))
    return dict(
        n=len(pairs),
        both=totals[1, 1],
        exposed_only=x,
        control_only=y,
        neither=totals[0, 0],
        difference=(x - y) / len(pairs),
        two_sided=p,
        gaps=[mean(counts[a][i] - counts[b][i] for a, b in pairs) for i in range(4)],
    )


def compute(meta, people):
    """meta maps paper IDs to (year, journal, study class, positive number
    of extracted ratios, binary screen result). people contains (paper ID,
    ORCID) pairs. Only the first return value is suitable for public reporting.
    """
    prior, ids = histories(meta, people)
    exposed, counts, pairs, thin = assign(meta, prior, ids)
    treated = set(exposed)
    clean = [
        pair
        for pair in pairs
        if all(meta[k][1] != meta[j][1] for k in pair for j in prior[k])
    ]
    equal = [(a, b) for a, b in pairs if meta[a][3] == meta[b][3]]
    result = dict(
        eligible=len(meta),
        with_ids=len(ids),
        with_history=len(prior),
        exposed=len(exposed),
        exposed_positive=sum(meta[k][4] for k in treated),
        controls_positive=sum(meta[k][4] for k in prior.keys() - treated),
    )
    for group, ps in [
        ("assigned", pairs),
        ("disjoint", thin),
        ("exact", equal),
        ("different_journal", clean),
    ]:
        result[group] = describe(ps, meta, counts)
    review = {
        k: sorted(j for j in prior[k] if meta[j][4]) for k in exposed if meta[k][4]
    }
    return result, review, pairs

"""Match papers before looking at citations. Supply sets of identifiers keyed by paper.
Metadata values are (journal, year, trial indicator, ratio count, team size, flag).
Counts must be positive. Table references are retrieval leads only.
"""

from collections import defaultdict, Counter
from math import log2, comb


def match(meta, ids):
    groups = defaultdict(list)
    for k, (j, y, t, n, b, flag) in meta.items():
        if not flag:
            groups[j, y, t].append(k)
    choices = {}
    for k, (j, y, t, n, b, flag) in meta.items():
        if not flag:
            continue
        opts = []
        for z in groups[j, y, t]:
            if ids[k] & ids[z]:
                continue
            ratios = [abs(log2(u / v)) for u, v in zip((n, b), meta[z][3:5])]
            if max(ratios) <= 1:
                opts.append((sum(ratios), abs(len(ids[k]) - len(ids[z])), z))
        choices[k] = sorted(opts)
    used = set()
    pairs = []
    for k in sorted(choices, key=lambda x: (len(choices[x]), x)):
        for _, _, z in choices[k]:
            if z not in used:
                pairs.append((k, z))
                used.add(z)
                break
    return pairs


def links(t, doi, eligible):
    refs = {}
    for r in t.iter("ref"):
        keys = set()
        for x in r.iter("pub-id"):
            key = (x.text or "").strip().lower()
            if x.get("pub-id-type") == "pmid" and key:
                keys.add(key)
            if x.get("pub-id-type") == "doi" and key in doi:
                keys.add(doi[key])
        if len(keys) == 1 and r.get("id"):
            k = keys.pop()
            if k in eligible:
                refs[r.get("id")] = k
    tables = {
        refs[i]
        for tab in t.iter("table-wrap")
        for x in tab.iter("xref")
        if x.get("ref-type") == "bibr"
        for i in x.get("rid", "").split()
        if i in refs
    }
    return set(refs.values()), tables


def compare(pairs, events, ids, mode):
    counts = Counter()
    for k, z in pairs:
        a, b = events[k], events[z]
        if mode == "external":
            a = {x for x in a if not ids[x] & ids[k]}
            b = {x for x in b if not ids[x] & ids[z]}
        if mode == "unshared":
            a, b = a - b, b - a
        counts[bool(a), bool(b)] += 1
    x, y = counts[True, False], counts[False, True]
    p = min(1, 2 * sum(comb(x + y, i) for i in range(min(x, y) + 1)) / 2 ** (x + y))
    return dict(
        n=len(pairs),
        both=counts[True, True],
        positive_only=x,
        control_only=y,
        neither=counts[False, False],
        diff=(x - y) / len(pairs) if pairs else None,
        p=p,
    )

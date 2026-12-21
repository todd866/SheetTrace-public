"""Links from DOI anchors with outcome-blind allocation of comparators."""
from collections import defaultdict, Counter
from math import log2
from .opportunity import balanced


def layers(starts, members, index, steps=3):
    seen = set(starts)
    front = seen.copy()
    for _ in range(steps):
        front = {j for i in front for x in members.get(i, ()) for j in index[x]} - seen
        yield front
        seen.update(front)


def match(meta, counts, focus, excluded, keys):
    pool = defaultdict(list)
    for i in counts.keys() - excluded:
        year, journal, kind, size = meta[i]
        pool[journal,kind].append(i)
    possible = {}
    for i in focus & counts.keys():
        year, journal, kind, size = meta[i]
        n = counts[i][0]
        allowed = []
        for j in pool[journal,kind]:
            distance = abs(meta[j][0]-year)
            m = counts[j][0]
            if distance > 1 or max(n,m)>2*min(n,m) or keys[i] & keys[j]:
                continue
            allowed.append((distance,abs(log2(n/m)),abs(meta[j][3]-size),j))
        possible[i] = sorted(allowed)
    used = set()
    for i in sorted(possible,key=lambda x:(len(possible[x]),x)):
        for *_,j in possible[i]:
            if j not in used:
                used.add(j)
                yield i,j
                break


def independent(pairs, keys):
    used = set()
    for a,b in pairs:
        ids = keys[a] | keys[b]
        if not used & ids:
            used.update(ids)
            yield a,b


def report(pairs, counts):
    ctr = Counter((int(counts[a][1]>0),int(counts[b][1]>0)) for a,b in pairs)
    info = dict(n=len(pairs), both=ctr[1,1], left=ctr[1,0], right=ctr[0,1])
    if pairs and all(m<=n for i in pairs for n,m in (counts[j] for j in i)):
        info['equal_depth'] = balanced(pairs,counts)
    return info

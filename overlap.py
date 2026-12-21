"""Generate document links by exact byline string overlap, without resolving people."""
from collections import Counter, defaultdict
from itertools import combinations
import json,sys
from catalog import normalize

def links(records, minimum=2):
    index=defaultdict(set)
    for row in records:
        doi=normalize(row.get('doi'))
        if not doi:
            continue
        authors=row.get('authors') or []
        if isinstance(authors,str):
            authors=authors.split(';')
        for token in authors:
            if token.strip():
                index[token.strip()].add(doi)
    pairs=Counter()
    for group in index.values():
        pairs.update(combinations(sorted(group),2))
    return [(a,b,count) for (a,b),count in sorted(pairs.items()) if count>=minimum]

if __name__=='__main__':
    for a,b,n in links(json.loads(line) for line in sys.stdin):
        print(json.dumps(dict(left=a,right=b,shared_strings=n,stage='context')))

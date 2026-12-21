"""Stream a PaperLibrary or plain JSONL manifest. No paths, names or IDs on stdout."""
import collections,json,re,sys
from urllib.parse import unquote

def normalize(value):
    doi=re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)','',
               (value or '').strip(),flags=re.I)
    doi=unquote(doi).casefold()
    return doi if re.fullmatch(r'10\.\d{4,9}/[^\s]+',doi) else ''

def inventory(stream):
    counts=collections.Counter()
    seen=set()
    review=set()
    for raw in stream:
        row=json.loads(raw)
        counts['rows']+=1
        doi=normalize(row.get('doi'))
        if doi:
            seen.add(doi)
        state=(row.get('rng_review') or {}).get('state')
        if state=='review' and doi:
            review.add(doi)
        if state=='unavailable':
            counts['unavailable_rows']+=1
    return dict(counts,unique_dois=len(seen),external_review_dois=len(review))

if __name__=='__main__':
    print(json.dumps(inventory(sys.stdin),sort_keys=True))

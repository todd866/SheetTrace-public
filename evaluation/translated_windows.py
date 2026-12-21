"""Search a sheet for nonconstant numeric sequences translated by an offset."""
from collections import defaultdict
from itertools import islice
import re
from .stripes import number


def detect(rows, width=8):
    """Report geometry only. A derived variable is a common benign match."""
    if width<6:
        raise ValueError("short window")
    values=defaultdict(dict)
    skip=set()
    n=0
    for i,row in enumerate(islice(rows,10000)):
        for j,v in enumerate(row[:80]):
            if i<6 and re.search(r"(?i)\b(id|identifier|dob|date|name|phone|code|serial)\b|_id$",str(v)[:100]):
                skip.add(j)
            if j not in skip and (x:=number(v)) is not None:
                values[j][i]=round(x*1000000)
                n+=1
        if n>=150000:
            break
    index={}
    found={}
    for j,col in values.items():
        if j in skip or len(col)<width:
            continue
        for i in col:
            if i+width-1 not in col:
                continue
            try:
                seq=[col[i+r] for r in range(width)]
            except KeyError:
                continue
            if len(set(seq))<width-1 or sum(x%1000000!=0 for x in seq)<width//2:
                continue
            diffs=tuple(x-y for x,y in zip(seq[1:],seq))
            if min(diffs)>=0 or max(diffs)<=0 or len(set(diffs))<width-2:
                continue
            first=index.setdefault(diffs,(j,i))
            a,b=first
            if a==j and i-b<width:
                continue
            delta=col[i]-values[a][b]
            if not delta:
                continue
            key=(a,j,i-b,delta)
            end=found.get(key)
            if end is not None and end[1]+end[2]==i+width-1:
                if a!=j or end[2]<i-b:
                    end[2]+=1
            elif end is None:
                found[key]=[b,i,width]
    return [dict(columns=[a,j],starts=[b,i],length=w,aligned=i==b)
            for (a,j,_,_),(b,i,w) in sorted(found.items(),key=lambda z:-z[1][2])[:30]]

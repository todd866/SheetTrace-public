"""Ordered duplicate runs. Conditional baseline keeps every row intact."""
from collections import Counter, defaultdict
from math import prod
import re


def profile_order(labels, width=4):
    """None marks an unusable slot. Count equal windows of distinct profiles."""
    if width < 2:
        raise ValueError("width must exceed one")
    n = len(labels)
    counts = Counter(x for x in labels if x is not None)
    # Ordered choices of w different labels with two copies apiece.
    sums = [1]+[0]*width
    for f in counts.values():
        if f > 1:
            for w in range(width, 0, -1):
                sums[w] += w * f * (f-1) * sums[w-1]
    # Overlapping windows cannot match when all labels within one are distinct.
    choices = max(n-2*width+1,0)
    expected = (choices*(choices+1)//2 * sums[width] /
                prod(range(n-2*width+1,n+1)) if choices else 0.)
    groups = defaultdict(list)
    for i in range(n-width+1):
        window = tuple(labels[i:i+width])
        if None not in window and len(set(window)) == width:
            groups[window].append(i)
    pairs = sum(len(g)*(len(g)-1)//2 for g in groups.values())
    # Extend only the first pair in each group, with a cap for periodic data.
    longest = 0
    lag = None
    for g in groups.values():
        if len(g)<2:
            continue
        i,j = g[:2]
        length = width
        if i and labels[i-1] is not None and labels[i-1]==labels[j-1] and longest:
            continue
        while (j+length<n and length<j-i and labels[i+length] is not None
               and labels[i+length]==labels[j+length]):
            length += 1
        if length>longest:
            longest,lag = length,j-i
    return dict(rows=n, usable=sum(counts.values()), distinct=len(counts),
                excess=sum(counts.values())-len(counts), pairs=pairs,
                expected=expected, run_lower_bound=longest, lag=lag)


def numeric_profiles(frame):
    """Ignore text, explicit identifiers and sequential counters."""
    import numpy as np
    x = frame.select_dtypes(include="number")
    cols = []
    for name in x:
        if re.search(r"(?i)^(id|no|nr|serial|index|record|case|participant|patient|subject|respondent|sno|number)([_. ]?(id|no|num|number|code))?\d*$",name):
            continue
        col = x[name]
        if col.nunique() < 2 or col.count() < len(x)/2:
            continue
        dif = col.diff().dropna()
        if len(dif)>10 and dif.nunique()==1:
            continue
        cols.append(name)
    if len(cols)<6:
        return [],len(cols)
    raw = x[cols].to_numpy(dtype=float)
    labels = []
    codes = {}
    for row in raw:
        present = np.isfinite(row)
        if present.sum()<max(6,len(cols)*0.7):
            labels.append(None)
        else:
            key = np.where(present,row+0.,np.nan).tobytes()
            labels.append(codes.setdefault(key,len(codes)))
    return labels,len(cols)

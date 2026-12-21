"""Within-trial outcome priority, using two deliberately narrow text definitions."""
import re
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from random import Random

PROFILE = re.compile(r"\b(?:trajector(?:y|ies)|time[ -]?course|longitudinal(?:ly)?|repeated[ -]measures?|serial (?:measurements?|assessments?|readings?|samples?))\b", re.I)
UNIT = r"(?:day|week|month|hour)s?"
POINT = re.compile(rf"(?:(?:at|on|post)\s+)?(?:{UNIT}\s*\d+|\d+[ -]*{UNIT})(?:\s+(?:after|post|from|following) (?:randomi[sz]ation|enrol+l?ment|vaccination|treatment|dose|discharge|admission|inclusion|intervention))?[.]?", re.I)
REPEATS = re.compile(rf"\b(?:{UNIT}\s*)?\d+(?:\s*{UNIT})?\s*(?:,|and|&)\s*\d+\b",re.I)
INTERVAL = re.compile(r"\b(?:change|changes|baseline|difference|delta|from|between|over|until|within|through|by|during|daily|weekly|monthly|duration|cumulative|incidence|rate|rates|serial|repeated|auc|area under|time to|time until|survival time|number of days|free days|length of stay|maximum|minimum|peak|average|total)\b", re.I)


def classify(name, frame, broad=False):
    frame = " ".join(frame.split())
    if PROFILE.search(name+" "+frame):
        return "profile"
    if broad and REPEATS.search(frame) and re.search(rf"\b{UNIT}\b",frame,re.I):
        return "profile"
    if POINT.fullmatch(frame) and not INTERVAL.search(name.replace("-", " ")):
        return "fixed"
    return "other"


def analyse(records, broad=False):
    from scipy.stats import binomtest
    counts = Counter()
    differences = []
    audit = []
    for nct, outcomes in records:
        cells = Counter()
        counts["trials"] += 1
        for i,(primary, name, frame) in enumerate(outcomes):
            kind = classify(name,frame,broad)
            cells[kind,primary] += 1
            counts[kind] += 1
        if not all(cells[k,True]+cells[k,False] for k in ("profile","fixed")):
            continue
        def fraction(k):
            return Fraction(cells[k,True],cells[k,True]+cells[k,False])
        d = fraction("fixed")-fraction("profile")
        differences.append(float(d))
        counts["positive" if d>0 else "negative" if d<0 else "tie"] += 1
        for i,(_,name,frame) in enumerate(outcomes):
            kind = classify(name,frame,broad)
            if kind != "other":
                audit.append([sha256(f"{nct}/{i}".encode()).hexdigest(),kind,name[:150],frame[:100]])
    n = len(differences)
    m = counts["positive"]+counts["negative"]
    rng = Random(1400)
    boot = sorted(sum(rng.choices(differences,k=n))/n for _ in range(10000)) if n else []
    return dict(counts=dict(counts),paired=n,mean=sum(differences)/n if n else None,
                interval=[boot[249],boot[9749]] if n else None,
                p=binomtest(counts["positive"],m).pvalue if m else None,
                examples={k:[a for a in sorted(audit) if a[1]==k][:10] for k in ("profile","fixed")})

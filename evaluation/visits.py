"""Extract simple repeated group summaries. No subject linkage."""
from math import hypot, isfinite, sqrt
import re

TIME = re.compile(r"(?:at |on )?(?:(day|week|month|hour)s?\s*([0-9]+)|([0-9]+)[ -]*(day|week|month|hour)s?)",re.I)


def number(x):
    try:
        value = float(x)
        return value if isfinite(value) else None
    except (TypeError,ValueError,OverflowError):
        return None


def visits(outcome):
    groups = [g.get("id") for g in outcome.get("groups", [])]
    if outcome.get("paramType") != "MEAN" or len(groups)!=2 or not all(groups) or groups[0]==groups[1]:
        return None
    units, points, seen = set(), [], set()
    for c in outcome.get("classes",[]):
        match = TIME.fullmatch(c.get("title","").strip())
        cats = c.get("categories",[])
        if not match or len(cats)!=1 or cats[0].get("title","").strip():
            return None
        u,n,m,v = match.groups()
        units.add((u or v).lower())
        t = int(n or m)
        if t in seen:
            return None
        seen.add(t)
        row = cats[0].get("measurements",[])
        by = {r.get("groupId"):r for r in row}
        if len(row)!=2 or set(by)!=set(groups):
            return None
        vals = [number(by[g].get("value")) for g in groups]
        if None in vals or not isfinite(vals[0]-vals[1]):
            return None
        spreads = [number(by[g].get("spread")) for g in groups]
        if t:
            points.append((t,vals[0]-vals[1],spreads))
    if len(units)!=1 or len(points)<2:
        return None
    return sorted(points)


def describe(o,points):
    a,b = points[0],points[-1]
    vals = [p[1] for p in points]
    order = "opposite" if min(a[1],b[1])<0<max(a[1],b[1]) else (
        "tie" if 0 in (a[1],b[1]) else "same")
    result = dict(order=order,any_flip=min(vals)<0<max(vals),n=len(points),kind=o.get("type"))
    paired = list(zip(a[2],b[2]))
    if not all(x is not None and x>0 for pair in paired for x in pair):
        return result
    if o.get("dispersionType")=="Standard Deviation":
        result["margin_flip"] = order=="opposite" and all(
            abs(p[1])>0.1*hypot(*p[2])/sqrt(2) for p in (a,b))
    if o.get("dispersionType")=="Standard Error":
        for rho in (0,0.8):
            se = sqrt(sum((x-y)**2+2*(1-rho)*x*y for x,y in paired))
            result[f"excludes_{rho}"] = abs(a[1]-b[1])>1.96*se
    return result


def select(study):
    measures = study.get("resultsSection",{}).get("outcomeMeasuresModule",{}).get("outcomeMeasures",[])
    for i,o in sorted(enumerate(measures),key=lambda pair:{"PRIMARY":0,"SECONDARY":1}.get(pair[1].get("type"),2)):
        points = visits(o)
        if points:
            return i,o,describe(o,points)


def eligible(study):
    design = study.get("protocolSection",{}).get("designModule",{})
    info = design.get("designInfo",{})
    return (design.get("studyType")=="INTERVENTIONAL" and info.get("allocation")=="RANDOMIZED"
            and info.get("interventionModel")=="PARALLEL" and "resultsSection" in study)


def counts(rows):
    from collections import Counter
    breakdown=Counter()
    for s in rows:
        breakdown['all']+=1
        breakdown[s['order']]+=1
        breakdown['any_flip']+=s['any_flip']
        if "margin_flip" in s:
            breakdown["with_sd"]+=1
            breakdown["margin_flip"]+=s["margin_flip"]
        if "excludes_0" in s:
            breakdown["with_se"]+=1
            breakdown["changed"]+=s["excludes_0"]!=s["excludes_0.8"]
    return dict(breakdown)


if __name__=="__main__":
    import json
    from pathlib import Path
    records=json.loads(Path(__file__).with_name("visit_counts.json").read_text())
    for kind in ("all","PRIMARY","SECONDARY","OTHER_PRE_SPECIFIED"):
        print(kind,counts(r for r in records.values() if kind=="all" or r["kind"]==kind))

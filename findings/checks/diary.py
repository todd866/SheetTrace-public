"""NCT04824365. Constrained integer witnesses, never individual observations."""
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
from math import sqrt
from statistics import variance
import subprocess

SOURCE = "https://clinicaltrials.gov/api/v2/studies/NCT04824365"
DIGEST = "676b908bbf49de38ddbb5ed36ae18efab6da8c28a98b6e180b3a1e26abfe0a0d"


@lru_cache(None)
def witness(n, total, squares, low=0):
    """Lexicographically first sorted synthetic multiset, if one exists."""
    if n == 0:
        return () if total == squares == 0 else None
    if not low*n <= total <= 10*n or total*total > n*squares or squares > 10*total:
        return None
    if (squares-total)%2:
        return None
    for v in range(low, min(10,total//n)+1):
        tail = witness(n-1,total-v,squares-v*v,v)
        if tail is not None:
            return (v,)+tail
    return None


def cell(n, mean, sd):
    # Assume trimmed trailing zeros for sibling outcomes. Allow 2.0 to one decimal.
    eps = F(1,200)
    mu,s = F(mean),F(sd)
    eps_sd = F(1,20) if sd=="2.0" else eps
    lo,hi = max(0,s-eps_sd)**2,(s+eps_sd)**2
    for total in range(10*n+1):
        if abs(F(total,n)-mu)>eps:
            continue
        for q in range(total,10*total+1,2):
            if lo <= F(n*q-total*total,n*(n-1)) <= hi:
                entry = witness(n,total,q)
                if entry is not None:
                    yield entry


def read():
    data=json.loads(subprocess.check_output(["curl","-fsSL","--retry","2","--max-time","60",SOURCE]))
    o=data["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"][3:]
    if sha256(json.dumps(o,sort_keys=True,separators=(",",":")).encode()).hexdigest()!=DIGEST:
        raise ValueError("Registry outcome changed, review source")
    return o


def construct(o):
    sizes={r["groupId"]:int(r["value"]) for r in o["denoms"][0]["counts"]}
    if set(sizes)!={"OG000","OG001"} or len(o["classes"])!=14:
        raise ValueError("Unexpected groups")
    arms=[[],[]]
    for day,c in enumerate(o["classes"],1):
        if c["title"]!=f"Day {day}":
            raise ValueError("Visit labels")
        ms={m["groupId"]:m for m in c["categories"][0]["measurements"]}
        for a,g in enumerate(("OG000","OG001")):
            m=ms[g]
            mean=m["value"]
            if "Coughing and Sneezing" in o["title"] and a==0 and day==10:
                if mean!="190":
                    raise ValueError("Recheck decimal hypothesis")
                mean="1.90"
            options=list(cell(sizes[g],mean,m["spread"]))
            if len(options)!=1:
                raise ValueError(f"No unique feasible moment pair on day {day}, arm {a}")
            arms[a].append(options[0])
    return arms


def inference(diff,se,df):
    from scipy.stats import t
    h=t.ppf(.975,df)*se
    return dict(difference=diff,se=se,df=df,ci=[diff-h,diff+h],p=2*t.sf(abs(diff/se),df))


def implied_tenth_day(o, arms):
    # Conditional on the registry contrast being the equal-day average.
    # The hypothesised day-10 scores are deliberately excluded.
    a,b=arms
    other=sum(sum(row) for j,row in enumerate(a,1) if j!=10)
    control=F(sum(map(sum,b)),154)
    contrast=F(o["analyses"][0]["paramValue"])
    return [str(F(total,10)) for total in range(101)
            if abs(F(other+total,140)-control-contrast)<=F(1,20000)]


def independent(arms):
    a,b=arms
    n,m=len(a[0]),len(b[0])
    k=len(a)
    diff=(sum(map(sum,a))/n-sum(map(sum,b))/m)/k
    residual=sum((len(row)-1)*variance(row) for rows in arms for row in rows)
    df=k*(n+m-2)
    return inference(diff,sqrt(residual/df*(1/n+1/m)/k),df)


def paired_days(arms,step):
    # Within each arm, assign sorted scores to the same or rotating synthetic ranks.
    parts=[]
    for rows in arms:
        n=len(rows[0])
        averages=[sum(day[(i+j*step)%n] for j,day in enumerate(rows))/len(rows)
                  for i in range(n)]
        parts.append((sum(averages)/n,variance(averages)/n,n))
    v=sum(p[1] for p in parts)
    df=v*v/sum(x*x/(n-1) for _,x,n in parts)
    return inference(parts[0][0]-parts[1][0],sqrt(v),df)


def covariance_bound(arms):
    # If within each arm the sum of all cross-day sample covariances
    # is nonnegative, dropping those terms bounds variance from below.
    v=sum(sum(variance(row) for row in arm)/len(arm[0])/len(arm)**2 for arm in arms)
    return inference(independent(arms)["difference"],sqrt(v),sum(len(a[0])-1 for a in arms))


def validate(o,arms):
    result=independent(arms)
    a=o["analyses"][0]
    fields=[("paramValue",result["difference"]),("dispersionValue",result["se"]),
            ("ciLowerLimit",result["ci"][0]),("ciUpperLimit",result["ci"][1]),("pValue",result["p"])]
    for field,x in fields:
        if field=="pValue" and a[field].startswith("<") and x<float(a[field][1:]):
            continue
        digits=len(a[field].split(".")[1])
        if f"{x:.{digits}f}"!=a[field]:
            raise ValueError("Mismatch in "+field)


if __name__=="__main__":
    outcomes=read()
    for outcome in outcomes:
        try:
            validate(outcome,construct(outcome))
            status="reproduced"
        except ValueError as error:
            status=str(error)
        print(outcome["title"][63:88],status)
    o=outcomes[3]
    arms=construct(o)
    validate(o,arms)
    print(json.dumps(dict(implied_day_10=implied_tenth_day(o,arms),bound=covariance_bound(arms),posted=o["analyses"][0],independent=independent(arms),
                          stable=paired_days(arms,0),rotating=paired_days(arms,1)),indent=2))

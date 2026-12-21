"""Check the published LSALT summaries and two synthetic subset contrasts."""
from collections import Counter
import hashlib
import json
from math import sqrt
import subprocess

PDF = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10946381.1/PMC10946381.1.pdf"
REG = "https://clinicaltrials.gov/api/v2/studies/NCT04402957"
# Day frequencies constructed for the example, never observed records.
PLACEBO = Counter({0:2, 9:8, 22:2, 28:19})
TREATED = Counter({0:1, 3:1, 4:1, 23:16, 28:11})


def sources():
    def get(url):
        return subprocess.check_output(["curl","-fsSL","--max-time","35","--retry","2",url])
    pdf = get(PDF)
    if hashlib.sha256(pdf).hexdigest() != "1eb4ccffffe475fd3c5284f05dcda22d603f41c077b9e550558427809a652f15":
        raise ValueError("PDF changed")
    body = subprocess.check_output(["pdftotext","-layout","-","-"], input=pdf).decode()
    body = " ".join(body.replace("\xad","").split())
    for fragment in ("At 28 days, 27 (90.3%)", "At day 28, 27 (90.3%)",
                     "Ventilation (mean) 22.8 20.9 1.9 (−2.6 to 6.4)",
                     "203.6 192.1 −11.5 (203.5 to 180.5)",
                     "Unadjusted 20.9 (n=31) 22.8 (n=30)",
                     "17.9 (n=18) 24.6 (n=10) 6.7 (−2.2 to 15.6)"):
        if fragment not in body:
            raise ValueError(fragment)
    data = json.loads(get(REG))
    status = data["protocolSection"]["statusModule"]
    if status["lastUpdatePostDateStruct"]["date"] != "2025-07-09":
        raise ValueError("Recheck updated registry data")
    measures = data["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
    for field, expected in [("To Evaluate the Proportion of Subjects Alive", {"Placebo":(31,28,None),"LSALT":(30,28,None)}),
                            ("The Number of Ventilation-free Days", {"Placebo":(31,20.9,"9.94"),"LSALT":(30,22.8,"7.34")})]:
        o, = [m for m in measures if m["title"].startswith(field)]
        names = {g["id"]:g["title"] for g in o["groups"]}
        n = {r["groupId"]:int(r["value"]) for r in o["denoms"][0]["counts"]}
        got = {names[x["groupId"]]:(n[x["groupId"]],float(x["value"]),x.get("spread"))
               for x in o["classes"][0]["categories"][0]["measurements"]}
        if got != expected or o["timeFrame"] != "28 days":
            raise ValueError(field)


def moments(h):
    n = sum(h.values())
    s = sum(x*f for x,f in h.items())
    q = sum(x*x*f for x,f in h.items())
    return n, s/n, sqrt((q-s*s/n)/(n-1))


def subset(p,t):
    if not p <= PLACEBO or not t <= TREATED or sum(p.values()) != 18 or sum(t.values()) != 10:
        raise ValueError("incompatible subset")
    a, b = moments(p)[1], moments(t)[1]
    return [round(x, 1) for x in (a,b,b-a)]


def analysis():
    return dict(full=[[n,round(m,1),round(s,2)] for n,m,s in map(moments,(PLACEBO,TREATED))],
                example_A=subset(Counter({0:2,9:6,22:2,28:8}), Counter({4:1,23:2,28:7})),
                example_B=subset(Counter({28:18}), Counter({0:1,3:1,4:1,23:7})),
                placebo_percent=[round(100*x/31,1) for x in (27,28)])


if __name__ == "__main__":
    sources()
    print(json.dumps(analysis()))

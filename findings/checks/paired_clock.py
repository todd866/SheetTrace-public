"""ST-128. Verify aggregate margins, contrast labels and registry dates."""
import json
import re
import subprocess
import sys
from datetime import date
from hashlib import sha256
from pathlib import Path
from defusedxml import ElementTree as ET

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluation.paired_margins import possibilities


def fetch(url):
    return subprocess.check_output(["curl","-fsSL","--max-time","60","--max-filesize","6000000",url])


def text(e):
    return " ".join("".join(e.itertext()).split())


def audit():
    b=fetch("https://pmc-oa-opendata.s3.amazonaws.com/PMC13574574.1/PMC13574574.1.xml")
    if sha256(b).hexdigest()!="b020fd69a9bc83732892df71eb26fabb65af1bb29f866947040ea0e7ffbb8efe":
        raise ValueError("Check updated version")
    doc=ET.fromstring(b)
    abstract=text(doc.find("./front/article-meta/abstract"))
    if not all(s in abstract for s in ("17/25","RAT-positive to RAT-negative","0.0016")):
        raise ValueError("Check abstract")
    body=text(doc.find("body"))
    if "prospectively registered at ClinicalTrials.gov" not in body or "NCT07068282" not in body:
        raise ValueError("Check registration wording")
    def table(name):
        return [[text(x) for x in row] for row in doc.find(".//table-wrap[@id='"+name+"']").iter("tr")]
    if not any("RT-PCR and RAT" in r[0] and "saliva only" in r[0] and
               r[1:]==["10.00","1","0.0016"] for r in table("T1")):
        raise ValueError("Check test label")
    t=table("T2")
    margins=[]
    for label in ("Pre-rinse","Post-rinse"):
        i,=[j for j,r in enumerate(t) if r[0].startswith("RAT:") and label in r[0]]
        for j,sign in enumerate(["Positive","Negative"],1):
            if t[i+j][0]!=sign:
                raise ValueError("Check row order")
            margins.append(int(t[i+j][1].split()[0]))
    rows=list(possibilities(*margins))
    record=json.loads(fetch("https://clinicaltrials.gov/api/v2/studies/NCT07068282"))
    p=record["protocolSection"]
    s=p["statusModule"]
    dates={}
    for key in ["start","primaryCompletion","completion","studyFirstPost","lastUpdatePost"]:
        v=s[key+"DateStruct"]
        if v["type"]!="ACTUAL":
            raise ValueError("Recheck dates")
        dates[key]=v["date"]
    dates["firstSubmit"]=s["studyFirstSubmitDate"]
    return dict(margins=margins,tables=len(rows),
                converted=[min(x["pn"] for x in rows),max(x["pn"] for x in rows)],
                min_exact=str(min(x["exact"] for x in rows)),
                min_asymptotic=min(x["asymptotic"] for x in rows),
                max_chi=str(max(x["chi"] for x in rows)),dates=dates,
                delay=(date.fromisoformat(dates["firstSubmit"])-date.fromisoformat(dates["completion"])).days,
                outcome_contains_result=any("dropped by 68%" in r.get("description","")
                                  for r in p["outcomesModule"]["primaryOutcomes"]))


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))

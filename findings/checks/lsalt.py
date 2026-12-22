"""ST-015. Checks the printed rows in the paper's PDF and in the registry, then redoes the sums. Needs the program pdftotext."""
import hashlib
import json
from math import sqrt
import subprocess

PDF = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10946381.1/PMC10946381.1.pdf"
REG = "https://clinicaltrials.gov/api/v2/studies/NCT04402957"
# Ventilation-free days in the registry: patients, mean and standard deviation.
DAYS = {"Placebo":(31,20.9,9.94), "LSALT":(30,22.8,7.34)}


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
                     "Unadjusted 20.9 (n=31) 22.8 (n=30)"):
        if fragment not in body:
            raise ValueError(fragment)
    data = json.loads(get(REG))
    status = data["protocolSection"]["statusModule"]
    if status["lastUpdatePostDateStruct"]["date"] != "2025-07-09":
        raise ValueError("Recheck updated registry data")
    measures = data["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
    for field, expected in [("To Evaluate the Proportion of Subjects Alive", {"Placebo":(31,28,None),"LSALT":(30,28,None)}),
                            ("The Number of Ventilation-free Days", DAYS)]:
        o, = [m for m in measures if m["title"].startswith(field)]
        names = {g["id"]:g["title"] for g in o["groups"]}
        n = {r["groupId"]:int(r["value"]) for r in o["denoms"][0]["counts"]}
        got = {names[x["groupId"]]:(n[x["groupId"]],float(x["value"]),x.get("spread") and float(x["spread"]))
               for x in o["classes"][0]["categories"][0]["measurements"]}
        if got != expected or o["timeFrame"] != "28 days":
            raise ValueError(field)


def analysis():
    (n,placebo,s), (m,lsalt,t) = DAYS["Placebo"], DAYS["LSALT"]
    gap, half = lsalt-placebo, 2.001*sqrt(s*s/n + t*t/m)  # 2.001: 97.5% point of t with 59 degrees of freedom
    return [f"ventilation-free days, LSALT {lsalt} minus placebo {placebo}: {gap:.1f} ({gap-half:.1f} to {gap+half:.1f}), as both tables print",
            f"with the arms as Table 2 prints them, {placebo} minus {lsalt}: {-gap:.1f}",
            f"placebo, primary outcome at day 28: 27 of 31 is {100*27/31:.1f}%, 28 of 31 is {100*28/31:.1f}%"]


if __name__ == "__main__":
    sources()
    print(*analysis(), sep="\n")

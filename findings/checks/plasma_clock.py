"""Read the mortality fields in a pinned ClinicalTrials.gov results section."""
import hashlib
import json
import subprocess

URL = "https://clinicaltrials.gov/api/v2/studies/NCT04340050"
DIGEST = "47c538d67118111131377afaf5ec99b0dd4ae0173035e0581106ddb875ac7e2a"


def extract(section):
    outcomes = section["outcomeMeasuresModule"]["outcomeMeasures"]
    safety = section["adverseEventsModule"]
    event, = safety["eventGroups"]
    out = {}
    for name in ("Overall Survival (28-day Mortality)", "Hospital Mortality", "ICU Mortality"):
        measure, = (o for o in outcomes if o["title"] == name)
        arm, = measure["groups"]
        denom, = measure["denoms"]
        count, = denom["counts"]
        if (arm["title"] != event["title"] or count["groupId"] != arm["id"]
                or denom["units"].lower() != "participants"
                or int(count["value"]) != event["deathsNumAtRisk"]):
            raise ValueError("Recheck arm or denominator")
        categories = {}
        for group in measure["classes"]:
            for item in group["categories"]:
                value, = item["measurements"]
                if value["groupId"] != arm["id"] or item["title"] in categories:
                    raise ValueError("Recheck outcome categories")
                categories[item["title"]] = int(value["value"])
        out[name] = [measure["timeFrame"], categories]
    out["All-cause mortality"] = [safety["timeFrame"], event["deathsNumAffected"], event["deathsNumAtRisk"]]
    return out


def verify(record):
    section = record["resultsSection"]
    data = json.dumps(section, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Registry results have changed. Recheck the source.")
    return extract(section)


if __name__ == "__main__":
    raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "30", URL])
    print(json.dumps(verify(json.loads(raw)), indent=2))

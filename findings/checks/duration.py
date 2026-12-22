"""ST-023. Reads the posted results of NCT04870606 from ClinicalTrials.gov: counts and group means only."""

from math import erfc, sqrt
from urllib.request import urlopen
import json

API = "https://clinicaltrials.gov/api/v2/studies/NCT04870606"


def verify(s):
    assert (
        s["protocolSection"]["statusModule"]["primaryCompletionDateStruct"]["date"]
        == "2022-01-24"
    )
    results = s["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
    assert len(results) == 4
    for o in results:
        assert [g["title"] for g in o["groups"]] == [
            "GT0918+ Standard of Care",
            "Placebo+ Standard of Care",
        ]

    def values(rows):
        assert [x["groupId"] for x in rows] == ["OG000", "OG001"]
        return [x["value"] for x in rows]

    for o, ns, vs in zip(
        results[:3],
        [[365, 365], [348, 345], [365, 365]],
        [[361, 357], [348, 339], [4, 8]],
    ):
        assert values(o["denoms"][0]["counts"]) == list(map(str, ns))
        assert values(o["classes"][0]["categories"][0]["measurements"]) == list(
            map(str, vs)
        )
    assert "longer than 7 days" in results[1]["populationDescription"]
    for o, p in zip(results[1:], ["0.0181", "0.1223", "0.0038"]):
        (a,) = o["analyses"]
        assert (a["paramType"], a["paramValue"], a["pValue"]) == (
            "Mean Difference (Final Values)",
            "0.025",
            p,
        )
    viral = results[3]
    assert viral["dispersionType"] == "Standard Error"
    assert values(viral["denoms"][0]["counts"]) == ["277", "272"]
    assert viral["analyses"][0]["statisticalMethod"] == "t-test, 2 sided"
    for cl in viral["classes"]:
        m = cl["categories"][0]["measurements"]
        x, y = map(float, values(m))
        assert abs(x - y) - 0.1 > 0.025
    return viral


def report(viral):
    # Chi-square test on 4 of 365 against 8 of 365: 12 events in 730 people, 718 without one.
    p = erfc(sqrt(730 * (4 * 365 - 8 * 365) ** 2 / (2 * 365 * 365 * 12 * 718))) / 2
    days = [c["categories"][0]["measurements"] for c in viral["classes"]]
    gaps = [abs(float(x["value"]) - float(y["value"])) for x, y in days]
    return [
        f"all treated: 4 of 365 on the drug and 8 of 365 on placebo had an event, one-sided p = {p:.2f}",
        "treated for more than seven days: 348 of 348 and 339 of 345 had none",
        f"left out of that group: {730 - 348 - 345} of 730 people, with {4 + 8 - (345 - 339)} of the 12 events",
        f"differences: {100 * (348 / 348 - 339 / 345):.1f} and {100 * (8 - 4) / 365:.1f} percentage points,"
        f" {min(gaps):.1f} to {max(gaps):.1f} log10 for viral load. The registry prints 0.025 for all three",
    ]


if __name__ == "__main__":
    with urlopen(API, timeout=30) as response:
        print(*report(verify(json.load(response))), sep="\n")

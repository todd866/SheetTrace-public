"""Check registry marginals and construct compatible examples, without patient data."""

from hashlib import sha256
from urllib.request import urlopen
import json
from math import hypot

API = "https://clinicaltrials.gov/api/v2/studies/NCT04870606"
PLAN = "https://cdn.clinicaltrials.gov/large-docs/06/NCT04870606/SAP_001.pdf"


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


def compatible_days(viral):
    from scipy.stats import t

    df = 4 / (1 / 276 + 1 / 271)
    for cl in viral["classes"]:
        m = cl["categories"][0]["measurements"]
        se = float(m[0]["spread"])
        if se != float(m[1]["spread"]):
            continue
        gap = t.isf(0.0038 / 2, df) * hypot(se, se)
        mid = sum(float(x["value"]) for x in m) / 2
        proposed = [mid - gap / 2, mid + gap / 2]
        if all(
            round(y, 1) == float(x["value"])
            and round(se, len(x["spread"].split(".")[1])) == float(x["spread"])
            for x, y in zip(m, proposed)
        ):
            yield (
                cl["title"],
                proposed,
                2 * t.sf(abs(proposed[0] - proposed[1]) / hypot(se, se), df),
            )


if __name__ == "__main__":
    with urlopen(PLAN, timeout=30) as response:
        assert (
            sha256(response.read()).hexdigest()
            == "acf99fbb5c2314baed43b1b02a6dc986863601eee5bc5dddf3645919db86ff63"
        )
    with urlopen(API, timeout=30) as response:
        examples = list(compatible_days(verify(json.load(response))))
    assert {x[0] for x in examples} == {"Days28", "Days 3"}
    print(examples)

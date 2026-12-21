"""ST-039. Check every paired comparison in the archived Table 3."""

import re, json
from hashlib import sha256
from urllib.request import urlopen
from math import sqrt
from defusedxml.ElementTree import fromstring

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC9477167.1/PMC9477167.1.xml"
DIGEST = "242bcbda96ed6f69526b24f5bb844e056363e1e4e46cccef3fdc8801c28f75cf"


def bounds(x):
    eps = 0.5 * 10 ** (-len(x.split(".")[1]))
    return float(x) - eps, float(x) + eps


def parse(cell):
    a, b = re.fullmatch(r"(\d+\.\d+)\((\d+\.\d+)\)", cell).groups()
    return bounds(a), bounds(b)


def test_range(intervention, control):
    (a, b), (s, t) = parse(intervention)
    (c, d), (u, v) = parse(control)
    options = [
        x / sqrt(var / 30)
        for x in (c - b, d - a)
        for var in (s * s + u * u, t * t + v * v)
    ]
    return min(options), max(options)


def check(data):
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Source changed")
    root = fromstring(data)
    table = root.findall(".//table-wrap")[2]
    rows = [
        ["".join("".join(y.itertext()).replace("−", "-").split()) for y in r]
        for r in table.iter("tr")
    ]
    periods = ["before", "post", "week", "month"]
    issues = []
    excess = []
    count = 0
    sd = {}
    for i, r in enumerate(rows):
        if len(r) < 2 or r[1] != "Intervention":
            continue
        name = r[0][:-1]
        control, reported = rows[i + 1 : i + 3]
        sd[name] = parse(control[4])[1]
        for j, period in enumerate(periods, 2):
            count += 1
            lo, hi = test_range(r[j], control[j])
            printed = reported[j].strip("*")
            x, y = bounds(printed)
            if x > hi or y < lo:
                issues.append([name, period, printed, lo, hi])
            if name in ("Positiveresponse", "Negativeresponse"):
                limit = 36 if name == "Positiveresponse" else 24
                for group in (r, control):
                    if parse(group[j])[0][0] > limit:
                        excess.append([name, period, group[1], group[j], limit])
    a = sd["Personalresourcefulness"][1]
    b = sd["Socialresourcefulness"][1]
    s = sd["Totalscores"][0]
    return dict(
        comparisons=count,
        incompatible=issues,
        above_maximum=excess,
        sd_sum_max=a + b,
        total_sd_min=s,
        variance_upper=2 * (a * a + b * b),
        variance_lower=s * s,
    )


if __name__ == "__main__":
    with urlopen(URL, timeout=40) as response:
        print(json.dumps(check(response.read()), indent=2))

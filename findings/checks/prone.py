"""Qin Fig 3, visually transcribed. Verify archived sources and vary one trial."""
import hashlib
import json
import math
import subprocess
import tempfile
from pathlib import Path

# Prone events, prone total, usual care events, usual care total.
ROWS = {
    "Alhazzani": (70, 205, 79, 195), "Ehrmann": (185, 564, 223, 557),
    "Gad": (3, 15, 3, 15), "Jayakumar": (0, 30, 1, 30),
    "Fralick": (18, 126, 17, 122), "Johnson": (2, 15, 1, 15),
    "Kharat": (0, 10, 0, 17), "Rampon": (2, 159, 4, 134),
    "Rosén": (12, 36, 13, 39), "Taylor": (0, 27, 0, 13),
}
GROUPS = {
    "ICU vs ward": ("Alhazzani Ehrmann Gad Jayakumar", "Fralick Johnson Kharat Rampon Rosén Taylor"),
    "long vs short": ("Alhazzani Ehrmann Fralick Kharat Rosén", "Johnson Taylor"),
    "higher vs lower S/F": ("Fralick Jayakumar Kharat Rampon", "Alhazzani Ehrmann Gad Rosén"),
}
SOURCES = {
    "PMC10827908.1": ("809afc48e70737a83ec263cc3484f5f9ee7a9a091cb9aaeb078db9a2ce5666de",
                      ["Fralick M., 2022 [26] 1/126 (0.80) 1/122 (0.81) 5/126 (3.9) 6/122 (4.9)"]),
    "PMC10131466.1": ("35ad217d37a136df4fa30fa391455f9628285ac5d58b13618dc9d6c202ec0e95",
                      ["Fralick 2022 Non-ICU 250 303.9 ± 18.4 4.4 6 (1.5 to 12.8)"]),
    "PMC8941343.1": ("8076b818e8a98832ae85b5a918b1689e07d49413bec7183e46434089c5c77a16",
                     ["18 (14) 17 (14)", "Mechanical ventilation 6 (5) 5 (4)",
                      "Median (IQR) in first 72 hours 6 (1.5-12.8)", "approximately 2.5 hours per day"]),
}


def verify(key, path):
    digest, fragments = SOURCES[key]
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(key)
    body = subprocess.check_output(["pdftotext", "-layout", str(path), "-"]).decode()
    for fragment in fragments:
        if fragment not in " ".join(body.split()):
            raise ValueError(fragment)


def pool(rows, names):
    weight = score = 0.
    for name in names:
        a, n, c, m = rows[name]
        if a == c == 0:
            continue
        cells = (a, n-a, c, m-c)
        if 0 in cells:
            cells = tuple(x+.5 for x in cells)
        a, b, c, d = cells
        w = 1 / sum(1/x for x in cells)
        weight += w
        score += w * math.log(a*d/(b*c))
    return score/weight, 1/weight


def interval(pair):
    est, var = pair
    return [round(math.exp(est + z*math.sqrt(var)), 4) for z in (0, -1.96, 1.96)]


def analyze(proxy=False, move=False, omit=False, invasive=None):
    rows = ROWS.copy()
    if proxy:
        rows["Fralick"] = (6, 126, 5, 122)
    if invasive is not None:
        a, c = invasive
        if not (0 <= a <= 6 and 0 <= c <= 5):
            raise ValueError(invasive)
        rows["Fralick"] = (a, 126, c, 122)
    if omit:
        rows.pop("Fralick")
    out = {"overall": interval(pool(rows, rows))}
    for key, groups in GROUPS.items():
        left, right = [g.split() for g in groups]
        if move and key == "long vs short":
            left.remove("Fralick")
            right.append("Fralick")
        x, v = pool(rows, [i for i in left if i in rows])
        y, u = pool(rows, [i for i in right if i in rows])
        out[key] = [interval((x, v)), interval((y, u)),
                    round(math.erfc(abs(x-y)/math.sqrt(2*(v+u))), 4)]
    return out


def bounds():
    # All possible invasive counts subject only to the published ventilation limits.
    values = []
    for a in range(7):
        for c in range(6):
            d = analyze(move=True, invasive=(a, c))
            values.append(d["overall"] + [d["long vs short"][1][0]] +
                          [d[k][2] for k in GROUPS])
    labels = ["overall", "lower95", "upper95", "shorter_OR", "setting_p",
              "duration_p", "oxygenation_p"]
    return {k: [min(col), max(col)] for k, col in zip(labels, zip(*values))}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        for key in SOURCES:
            path = Path(tmp) / (key + ".pdf")
            subprocess.run(["curl", "-fsSL", "--retry", "2", "--max-time", "35",
                            f"https://pmc-oa-opendata.s3.amazonaws.com/{key}/{key}.pdf",
                            "-o", str(path)], check=True)
            verify(key, path)
    print(json.dumps(dict(ranges=bounds(), printed=analyze(), ventilation=analyze(True),
                          shorter=analyze(move=True), both=analyze(True, True),
                          excluded=analyze(omit=True)), indent=2))

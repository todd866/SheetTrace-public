"""Where the WHO figure of 2.8 hours a day of awake proning comes from. See PRONING.md."""
import hashlib
import json
import math
import subprocess
from statistics import median

GUIDE = "https://iris.who.int/server/api/core/bitstreams/d1021eff-f570-4c22-b630-a44bf4267a6c/content"
SHA = "cd793ac3712fa5bcab573ed804aa629a305a2906a936e8010b4a4bbee20a78c3"

# 2022 review (10.1136/bmj-2022-071966), Table 1: hours prone a day, patients in the prone arm.
# Two trials report a total over 72 hours. One of them gives its own daily figure (2.5).
# The other is divided by three. A trial that reports only its longest session is left out.
TRIALS = [
    (5.0, 205), (2.4, 7), (2.0, 200), (3.1, 12), (8.6, 216), (1.6, 17), (2.5, 112),
    (4.9, 10), (4.2, 258), (9.0, 36), (2.5, 126), (1.6 / 3, 15),
]
# Review update for WHO (search to 30 January 2023), intubation plot: events and patients, prone then control.
PLOT = [
    (70, 205, 79, 195), (1, 7, 1, 6), (76, 200, 82, 202), (0, 12, 2, 12), (65, 216, 92, 214), (5, 17, 7, 13),
    (38, 112, 39, 110), (4, 29, 0, 32), (6, 126, 5, 122), (26, 257, 25, 245), (2, 31, 2, 30), (10, 45, 12, 30),
    (4, 30, 4, 30), (2, 15, 1, 15), (2, 159, 4, 134), (12, 36, 13, 39), (3, 41, 8, 41),
]
# Trial of longer against shorter proning (10.1007/s00134-024-07545-x), Table 3.
LONGER = {"intubated": (35, 205, 56, 204), "died": (38, 205, 55, 204)}


def ratio(rows):
    """Pooled risk ratio with 95% limits, inverse variance, no between-trial variance."""
    weight = score = 0
    for a, n, c, m in rows:
        if not a or not c:
            a, n, c, m = a + 0.5, n + 1, c + 0.5, m + 1
        w = 1 / (1 / a - 1 / n + 1 / c - 1 / m)
        weight += w
        score += w * math.log(a * m / (c * n))
    return [round(math.exp(score / weight + z / math.sqrt(weight)), 2) for z in (0, -1.96, 1.96)]


def by_patient(trials):
    """Middle value when every patient in a prone arm counts once."""
    half, seen = sum(n for _, n in trials) / 2, 0
    for hours, n in sorted(trials):
        seen += n
        if seen >= half:
            return hours


def summarize():
    hours = sorted(h for h, _ in TRIALS)
    return dict(
        middle=round(median(hours), 2),
        middle_half=[round(median(hours[:6]), 2), round(median(hours[6:]), 2)],
        weighted_by_patients=by_patient(TRIALS),
        intubation_totals=[sum(x) for x in zip(*PLOT)],
        intubation_ratio=ratio(PLOT),
        longer_against_shorter={k: ratio([v]) for k, v in LONGER.items()},
    )


if __name__ == "__main__":
    pdf = subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "90", GUIDE])
    if hashlib.sha256(pdf).hexdigest() != SHA:
        raise ValueError("The WHO file has changed")
    text = b" ".join(subprocess.check_output(["pdftotext", "-f", "30", "-l", "32", "-", "-"], input=pdf).split())
    for words in (b"2.8 hours per day", b"reasonable target", b"optimal duration of prone positioning", b"3,008", b"0.84"):
        if words not in text:
            raise ValueError(words)
    print(json.dumps(summarize(), indent=2))

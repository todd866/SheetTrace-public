"""Validate prompt fingerprints and score each pass separately."""
from hashlib import sha256
import json
from pathlib import Path
import re
if __package__:
    from .packets import CASES, packet
else:
    from packets import CASES, packet

HERE = Path(__file__).parent


def score(record):
    arm = record["arm"]
    order, prompt = packet(arm, record["repeat"])
    if record["sha256"] != sha256(prompt.encode()).hexdigest():
        raise ValueError("Wrong prompt")
    answers = record["answers"]
    if set(answers) != set(order) or not all(re.fullmatch("[SCU]{2}", v) for v in answers.values()):
        raise ValueError("Missing, extra or malformed answer")
    rows = [(a, b, c) for k in order for a, b, c in zip(*CASES[k][-2:], answers[k])]
    return {
        "unsupported_acceptances": sum(b != "S" and c == "S" for a,b,c in rows),
        "of_which_short_supported": sum(a == "S" and b != "S" and c == "S" for a,b,c in rows),
        "retained": sum(b == c == "S" for a,b,c in rows),
        "visible_agreement": sum((a if arm == "short" else b) == c for a,b,c in rows),
        "expanded_agreement": sum(b == c for a,b,c in rows),
    }


def results(file):
    records = json.loads(file.read_text())
    runs = {(r["repeat"], r["arm"]): score(r) for r in records}
    if len(records) != 6 or set(runs) != {(i,a) for i in (0,1) for a in ("short","expanded","guard")}:
        raise ValueError("Expected six distinct batches")
    return runs


if __name__ == "__main__":
    for key, values in results(HERE / "labels.json").items():
        print(*key, values)

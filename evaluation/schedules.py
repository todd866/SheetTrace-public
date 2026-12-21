"""Post hoc sensitivity. Compare schedules with symmetric outcome-name filters."""
from collections import defaultdict
import re
from fractions import Fraction
from .priority import POINT, INTERVAL

MULTI = re.compile(r"(?:(?:at|on)\s+)?(?:(?:days?|weeks?|hours?|months?)\s*)?\d+(?:\s*(?:days?|weeks?|hours?|months?))?(?:(?:\s*,\s*(?:and\s+)?|\s+(?:and|&)\s+)(?:(?:days?|weeks?|hours?|months?)\s*)?\d+(?:\s*(?:days?|weeks?|hours?|months?))?)+[.]?",re.I)


def schedule(name, frame):
    if INTERVAL.search(name.replace("-", " ")):
        return None
    frame = " ".join(frame.split())
    if POINT.fullmatch(frame):
        return "fixed"
    if MULTI.fullmatch(frame) and re.search(r"(?:day|week|month|hour)",frame,re.I):
        if len(set(re.findall(r"\d+",frame))) > 1:
            return "profile"


def contrasts(outcomes):
    groups = defaultdict(lambda: defaultdict(list))
    all_groups = defaultdict(list)
    for primary,name,frame in outcomes:
        tag = schedule(name,frame)
        if not tag or not name.strip():
            continue
        key = " ".join(name.casefold().split())
        groups[key][tag].append(int(primary))
        all_groups[tag].append(int(primary))
    def diff(g):
        return Fraction(sum(g["fixed"]),len(g["fixed"]))-Fraction(sum(g["profile"]),len(g["profile"]))
    if len(all_groups)==2:
        yield "symmetric", diff(all_groups)
    same = [diff(g) for g in groups.values() if len(g)==2]
    if same:
        yield "same_name",sum(same)/len(same)

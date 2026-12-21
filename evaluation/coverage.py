"""Compare the availability of structured analyses within trials."""

from collections import defaultdict, Counter
from fractions import Fraction
from statistics import mean
from .schedules import schedule
from .visits import eligible, number


def outcome(o):
    groups = [g.get("id") for g in o.get("groups", [])]
    if len(groups) != 2 or not all(groups) or len(set(groups)) != 2:
        return
    if not any(
        set(groups)
        <= {
            m.get("groupId")
            for m in cat.get("measurements", [])
            if number(m.get("value")) is not None
        }
        for cl in o.get("classes", [])
        for cat in cl.get("categories", [])
    ):
        return
    name = " ".join(o.get("title", "").casefold().split())
    entries = [a for a in o.get("analyses", []) if a]
    strict = any(
        set(a.get("groupIds", [])) == set(groups)
        and (
            str(a.get("pValue", "")).strip()
            or all(
                number(a.get(k)) is not None for k in ("ciLowerLimit", "ciUpperLimit")
            )
        )
        for a in entries
    )
    return dict(
        name=name,
        kind=o.get("type"),
        param=o.get("paramType"),
        tag=schedule(name, o.get("timeFrame", "")),
        any=bool(entries),
        strict=strict,
    )


def compare(rows, field, keys):
    strata = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if (
            not row
            or not row["tag"]
            or not row["name"]
            or row["kind"] not in ("PRIMARY", "SECONDARY")
        ):
            continue
        if not all(row[k] for k in keys):
            continue
        strata[tuple(row[k] for k in keys)][row["tag"]].append(int(row[field]))

    def frac(xs):
        return Fraction(sum(xs), len(xs))

    pairs = [
        (frac(g["fixed"]), frac(g["profile"])) for g in strata.values() if len(g) == 2
    ]
    if pairs:
        return [mean(x) for x in zip(*pairs)]


def summarize(pairs):
    if not pairs:
        return dict(n=0)
    d = [x - y for x, y in pairs]
    return dict(
        n=len(d),
        fixed=float(mean(x for x, y in pairs)),
        profile=float(mean(y for x, y in pairs)),
        difference=float(mean(d)),
        higher=sum(x > 0 for x in d),
        lower=sum(x < 0 for x in d),
        ties=d.count(0),
    )


def evaluate(records, selected):
    flow = Counter()
    results = defaultdict(list)
    audit = {}
    ledger = {}
    for k, s in records:
        flow["loaded"] += 1
        if not eligible(s):
            continue
        flow["parallel"] += 1
        outcomes = (
            s["resultsSection"]
            .get("outcomeMeasuresModule", {})
            .get("outcomeMeasures", [])
        )
        rows = [outcome(o) for o in outcomes]
        if k in selected:
            i = selected[k]["result_number"] - 1
            audit[k] = [rows[i], outcomes[i].get("analyses", [])]
        for r in rows:
            if r and r["name"] and r["kind"] in ("PRIMARY", "SECONDARY"):
                flow[r["tag"] or "other"] += 1
        for field in ["any", "strict"]:
            for group, keys in [
                ("all", ()),
                ("priority_param", ("kind", "param")),
                ("name", ("name",)),
            ]:
                label = field + "_" + group
                pair = compare(rows, field, keys)
                results.setdefault(label, [])
                if pair:
                    results[label].append(pair)
                    ledger.setdefault(k, {})[label] = list(map(str, pair))
    return dict(
        flow=dict(flow),
        results={k: summarize(v) for k, v in results.items()},
        audit=audit,
        ledger=ledger,
    )

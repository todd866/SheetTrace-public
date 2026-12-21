"""Check overlap, variable definitions and comparator availability. Aggregate output only."""

from collections import Counter, defaultdict
import json
from math import comb, ceil, hypot
from statistics import mean, median, stdev

if __package__:
    from .bogota import FILES, read, align
else:
    from bogota import FILES, read, align

OLDER = (
    "PMC11515189.1/12877_2024_5411_MOESM2_ESM.xlsx",
    "45869e14271c3f1603144703ffcfac93be2f7a3811dd042448582bb4be16f948",
)
PARENT = (3, 4, 68, 69, 70)
CHILD = (4, 5, 20, 21, 22)


def index(rows, fields):
    result = {}
    for r in rows:
        k = tuple(r[i] for i in fields)
        if None in k or k in result:
            raise ValueError("Incomplete or ambiguous join")
        result[k] = r
    return result


def support(rows, width, capped):
    cells = defaultdict(Counter)
    for age, sex, pf, treated in rows:
        if capped:
            age = min(age, 90)
        cells[(age // width, sex, (pf > 100) + (pf > 200))][treated] += 1

    def unavailable(limit):
        return sum(n for g in cells.values() for t, n in g.items() if g[not t] < limit)

    return [unavailable(1), unavailable(5)]


def homogeneous(n, treated, m):
    return (comb(treated, m) + comb(n - treated, m)) / comb(n, m)


def calibration(rows, width, step):
    base = defaultdict(Counter)
    fine = defaultdict(Counter)
    for age, sex, pf, treated in rows:
        age = min(age, 90)
        coarse = (age // 10, sex, (pf > 100) + (pf > 200))
        base[coarse][treated] += 1
        fine[coarse, age // width, ceil(pf / step) if pf <= 200 else 999][treated] += 1
    observed = expected = 0
    for (coarse, _, _), g in fine.items():
        m = sum(g.values())
        b = base[coarse]
        observed += m * (len(g) == 1)
        expected += m * homogeneous(sum(b.values()), b[True], m)
    return [observed, round(expected, 2)]


def filters(rows, selected, names):
    allowed = {
        i for i in range(len(names)) if all(rows[k][i] is not None for k in selected)
    }
    missing = Counter(
        frozenset(i for i in allowed if r[i] is None)
        for k, r in rows.items()
        if k not in selected
    )
    required = {next(iter(s)) for s in missing if len(s) == 1}
    residual = [
        sorted(names[i] for i in subset) for subset in missing if not subset & required
    ]
    return dict(
        residual=residual,
        required={names[j]: missing[frozenset([j])] for j in sorted(required)},
        remaining=sum(n for s, n in missing.items() if not s & required),
        unexplained=sum(n for s, n in missing.items() if not s),
    )


def audit():
    (h, a), (hc, c), (hb, b) = [read(*f) for f in [*FILES, OLDER]]
    assert (len(a), len(b), len(c)) == (2210, 1563, 1724)
    assert hb[10] == "Diabetes" and hc[62] == "AnyD"
    assert [h[i] for i in (57, 58, 61, 67)] == [
        "Diabetes_without_chronic_complication",
        "Diabetes_with_chronic_complication",
        "Any_malignancy",
        "mechanical_ventilation",
    ]
    p = index(a, PARENT)
    o = index(b, CHILD)
    v = index([r[1:72] for r in c], PARENT)
    assert set(o) == {k for k, r in p.items() if r[1] >= 60}
    matched = align(a, list(v.values()))
    assert all(
        p[k] == r and r[:1] + r[2:] == v[k][:1] + v[k][2:] and min(r[1], 90) == v[k][1]
        for k, r in zip(v, matched)
    )
    checks = [
        (1, 2),
        (0, 0),
        (2, 1),
        (5, 12),
        (17, 14),
        (18, 15),
        (24, 13),
        (26, 17),
        (27, 16),
        (28, 19),
        (30, 18),
        (49, 8),
        (53, 9),
        (65, 11),
        (67, 24),
        (66, 23),
    ]
    assert all(p[k][i] == r[j] for k, r in o.items() for i, j in checks)
    assert all(r[10] == p[k][57] for k, r in o.items())
    assert all(r[j] in ("yes", "No") for r in a for j in (57, 58, 61, 67))
    overlap = o.keys() & v.keys()
    late = index([r[1:] for r in c], PARENT)
    assert all(int(o[k][i]) == late[k][i + 45] for k in overlap for i in range(26, 30))
    both = Counter((o[k][10], v[k][61]) for k in overlap)
    result = dict(
        overlap=len(overlap),
        diabetes_older=sum(r[10] == "yes" for r in b),
        diabetes_either_older=sum("yes" in p[k][57:59] for k in o),
        diabetes_either_shared=sum("yes" in p[k][57:59] for k in overlap),
        diabetes_comparison={str(pair): n for pair, n in sorted(both.items())},
        missing=filters(p, v, h),
    )
    # Figure 1, excluding the propensity score itself and steroid use
    # (absent from the parent). PCR denotes C-reactive protein in this mapping.
    fig = [
        1,
        2,
        5,
        17,
        23,
        24,
        25,
        26,
        27,
        29,
        31,
        32,
        41,
        42,
        43,
        44,
        45,
        46,
        47,
        65,
        66,
        68,
    ]
    assert {k for k, r in p.items() if all(r[i] is not None for i in fig)} == set(v)
    result["complete"] = dict(
        parent_columns=[h[i] for i in fig],
        missing_steroid=sum(r[75] is None for r in c),
        missing_ferritin=sum(r[29] is None for r in c),
        missing_liver={hc[i]: sum(r[i] is None for r in c) for i in range(37, 42)},
    )
    for name, records in [("released_age", v), ("original_age", {k: p[k] for k in v})]:
        ages = [[r[1] for r in records.values() if r[67] == z] for z in ("yes", "No")]
        result[name] = dict(
            n=list(map(len, ages)),
            means=list(map(mean, ages)),
            medians=list(map(median, ages)),
            smd=(mean(ages[0]) - mean(ages[1])) * 2**0.5 / hypot(*map(stdev, ages)),
        )
    result["severity_mismatch"] = {
        h[i]: sum(
            r[66]
            != (
                "SDRA_severo"
                if r[i] <= 100
                else "SDRA_moderado"
                if r[i] <= 200
                else "SDRA_leve"
            )
            for r in v.values()
        )
        for i in (68, 69)
    }
    for label, keys in [
        ("parent", p),
        ("selected", v),
        ("older", o),
        ("younger", p.keys() - o.keys()),
    ]:
        rows = [(p[k][1], p[k][2], p[k][68], p[k][67] == "yes") for k in keys]
        assert all(int(a) == a and pf > 0 for a, sex, pf, t in rows)
        result[label] = dict(
            calibration={
                f"{w}_{step}": calibration(rows, w, step)
                for w, step in [(10, 100), (5, 100), (1, 100), (1, 50), (1, 25)]
            },
            n=len(rows),
            age90=sum(a >= 90 for a, s, x, t in rows),
            age90vent=sum(a >= 90 and t for a, s, x, t in rows),
            comparators={
                str(cap): {w: support(rows, w, cap) for w in [1, 5, 10]}
                for cap in [False, True]
            },
        )
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

"""Check PLOS ONE 0344866 Table 1 against both public deposits. Aggregate output only."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from statistics import mean, median
import subprocess

FILES = [
    ("PMC10602283.1/pone.0293476.s002.xlsx", "e332fc070ef1667ea74bb23def8460325f27e3cc8a2522d9c88c190accfc1802"),
    ("PMC13042666.1/pone.0344866.s001.xlsx", "f1fc3d8bcd0201a04af9c14f85c5ae5759c81dddd17eb620bcd77405a54e9773"),
]


def read(path, digest):
    import openpyxl
    data = subprocess.check_output(["curl", "-fsSL", "--retry", "3", "--max-time", "60",
                                    "https://pmc-oa-opendata.s3.amazonaws.com/" + path])
    if sha256(data).hexdigest() != digest:
        raise ValueError("Source version changed")
    book = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True)
    try:
        it = book.worksheets[0].values
        header = next(it)
        return header, [r for r in it if any(x is not None for x in r)]
    finally:
        book.close()


def key(row):
    # Both files in the 71-column parent order. Use only weight through BMI.
    return tuple(row[3:48])


def align(parent, subset):
    index = {key(r): r for r in parent}
    if len(index) != len(parent) or len(set(map(key, subset))) != len(subset):
        raise ValueError("Ambiguous match")
    if any(key(r) not in index for r in subset):
        raise ValueError("Unmatched observation")
    return [index[key(r)] for r in subset]


def audit():
    (h, parent), (s, later) = [read(*f) for f in FILES]
    assert (len(parent), len(later)) == (2210, 1724)
    assert [h[i] for i in (57, 58, 61)] == [
        "Diabetes_without_chronic_complication", "Diabetes_with_chronic_complication", "Any_malignancy"]
    assert [s[i] for i in (58, 59, 62)] == ["DCC", "DWCC", "AnyD"]
    subset = [r[1:72] for r in later]
    matched = align(parent, subset)
    assert all(a[:1] + a[2:] == b[:1] + b[2:] and min(a[1], 90) == b[1]
               for a, b in zip(matched, subset))
    assert all(r[i] in ("No", "yes") for r in matched for i in (57, 58, 61, 67))
    result = {}
    for group in ("alive", "dead"):
        rows = [r for r in matched if r[0] == group]
        result[group] = {
            "n": len(rows), "ventilated": sum(r[67] == "yes" for r in rows),
            "parent_ventilated": sum(r[0] == group and r[67] == "yes" for r in parent),
            "parent_n": sum(r[0] == group for r in parent),
            "diabetes_without": sum(r[57] == "yes" for r in rows),
            "diabetes_with": sum(r[58] == "yes" for r in rows),
            "diabetes_either": sum("yes" in r[57:59] for r in rows),
            "malignancy": sum(r[61] == "yes" for r in rows),
            "pf_mean_median": {s[i+1]: [round(f(r[i] for r in rows), 3) for f in (mean, median)]
                               for i in (68, 69, 70)},
        }
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

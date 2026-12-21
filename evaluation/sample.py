"""Deterministic draw from the dated MED frame. No dependence on full-text access."""
import csv
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).parent


def draw(rows):
    rows = list(rows)
    if len({p for y,p in rows}) != len(rows) or any(
        not p.isdigit() or not 2019 <= int(y) <= 2026 for y,p in rows
    ):
        raise ValueError("Check PMID and year")
    for y in range(2019, 2027):
        group = [p for year,p in rows if int(year)==y]
        group.sort(key=lambda p: (sha256(("SheetTrace-guidelines-v1/"+p).encode()).hexdigest(), p))
        for rank,p in enumerate(group[:12],1):
            yield y,rank,p


def sample():
    with (HERE / "frame.csv").open() as f:
        return list(draw((r["year"],r["pmid"]) for r in csv.DictReader(f)))


if __name__ == "__main__":
    for y,rank,p in sample():
        print(y,rank,p,sep=",")

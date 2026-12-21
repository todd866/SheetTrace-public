"""Find local exchanges of percentages in unexpanded XML table columns."""
import re
from .fraction_cells import parse_cell, grade


def hits(root):
    def text(node):
        return " ".join("".join(node.itertext()).split())

    for i, table in enumerate(root.iter("table")):
        rows = list(table.iter("tr"))
        cue = bool(re.search(r"(?i)%|\bpercent(?:age)?\b", " ".join(map(text, rows[:2]))))
        recent = {}
        for j, row in enumerate(rows):
            for k, cell in enumerate(row):
                z = parse_cell(text(cell), cue)
                if z is None or grade(z) != 2:
                    continue
                key = (k, z[1])
                window = [(r, a) for r, a in recent.get(key, []) if j-r <= 4]
                for r, a in window:
                    if grade(a[:2]+z[2:]) == grade(z[:2]+a[2:]) == 0:
                        yield [i, k, r, j, a, z]
                recent[key] = window + [(j, z)]

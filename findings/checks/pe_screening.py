"""ST-057. The areas under the curve in the paper, from its own shared data.

python findings/checks/pe_screening.py

Needs pyreadstat and pandas. Fetches S4 from PubMed Central, checks that it is the file we read, and prints only counts and areas.
"""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

FILE = "PMC10035852.1/pone.0283459.s004.sav"
DIGEST = "74ec71e0650230acfb441f59480ab1d8c54799c63ea5ae5f0797d080cb355cd7"


def fetch():
    import pyreadstat

    with urlopen("https://pmc-oa-opendata.s3.amazonaws.com/" + FILE, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The shared file has changed")
    with TemporaryDirectory() as folder:
        path = Path(folder) / "shared.sav"
        path.write_bytes(data)
        return pyreadstat.read_sav(str(path))[0]


def area(sick, well):
    """How often a sick patient's value is above a well one's. A tie counts half."""
    pairs = [(a > b) + (a == b) / 2 for a in sick for b in well]
    return sum(pairs) / len(pairs)


def main():
    d = fetch()
    d = d[d.F1 == 1]
    sick, scanned = d.RadED_FiED_answer6 == 1, d.Y1 == 1
    print(f"screening cohort {len(d)}, embolism {sick.sum()}, above the cut-off and scanned {scanned.sum()}, below it {(~scanned).sum()}")
    for name, column in (("D-dimer", d.Lab10), ("CRP", d.Lab5)):
        everyone, only = (area(column[sick & g], column[~sick & g]) for g in (scanned | ~scanned, scanned))
        print(f"{name}: area under the curve {everyone:.4f} in all, {only:.4f} in those scanned")


if __name__ == "__main__":
    main()

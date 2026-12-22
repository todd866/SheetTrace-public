"""ST-063. How many different patient records the shared file of 261 deaths holds (table rows 1 to 4).

python findings/checks/icu_profiles.py

Needs pyreadstat and pandas. Fetches S1 data from PubMed Central, checks that it is the file we read, and prints only counts.
"""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

FILE = "PMC9514640.1/pone.0275131.s001.sav"
DIGEST = "3d5226e0354404e6400dd537222bc3baaec3c8eb8f27bbc17ffe7ba9e723cdfa"


def fetch():
    import pyreadstat

    with urlopen("https://pmc-oa-opendata.s3.amazonaws.com/" + FILE, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The shared file has changed")
    with TemporaryDirectory() as folder:
        path = Path(folder) / "shared.sav"
        path.write_bytes(data)
        return pyreadstat.read_sav(str(path), disable_datetime_conversion=True)[0]


def alike(d):
    """One number per row, the same for rows that are equal in every field, blanks included."""
    return d.groupby(list(d.columns), dropna=False, sort=False).ngroup().to_numpy()


def results(d):
    import numpy as np
    import pandas as pd

    yield "rows and fields", f"{len(d)} and {len(d.columns)}"
    yield "rows with an exact copy elsewhere, in all fields", d.duplicated(keep=False).sum()
    whole = alike(d)
    for a, b, n in ((1, 201, 37), (78, 238, 22)):
        same = (whole[a - 1 : a - 1 + n] == whole[b - 1 : b - 1 + n]).sum()
        yield f"rows {b} to {b + n - 1} equal to rows {a} to {a + n - 1}, in the same order", f"{same} of {n}"

    blood = d.iloc[:, 46:56]  # fields 401 to 410, white cells to glucose
    record = alike(blood)
    yield "blood results at admission that are missing", blood.isna().sum().sum()
    yield "different combinations of the ten results", len(set(record))
    yield "rows with the commonest combination", np.bincount(record).max()
    codes = np.column_stack([pd.factorize(d[c])[0] for c in d])
    apart = (codes[:, None] != codes[None, :]).sum(axis=2)
    one = record[:, None] == record[None, :]
    yield "fields that differ between rows with one combination, at most", apart[one].max()
    yield "fields that differ between rows with different combinations, at least", apart[~one].min()

    early, groups = d.early_mortality == "1", d.groupby(record)
    yield "early and late deaths", f"{early.sum()} and {(~early).sum()}"
    for name, field in (("both early and late deaths", "early_mortality"), ("more than one age", "age")):
        yield f"combinations with {name}", (groups[field].nunique() > 1).sum()
    for name, field in (("cardiovascular disease", "cardiovasculardisease"), ("asthma", "asthma")):
        ill = d[field] == "1"
        result = f"{(ill & early).sum()} early and {(ill & ~early).sum()} late deaths, {len(set(record[ill]))} combinations"
        yield name, result


if __name__ == "__main__":
    for what, result in results(fetch()):
        print(f"{what}: {result}")

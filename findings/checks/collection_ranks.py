"""ST-068. S1 Table: which sign means inhibition of ACE2 (table rows 1 and 2), and ACE2 activity by antibody (table row 4).

python findings/checks/collection_ranks.py

Needs openpyxl and SciPy. Fetches S1 Table from PubMed Central, checks that it is the file we read, and prints only counts and
summary numbers.
"""

from hashlib import sha256
from io import BytesIO
from statistics import mean, median, quantiles
from urllib.request import urlopen

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC8415618.1/pone.0257016.s001.xlsx"
DIGEST = "817c9eecc91edbfedb3638b808232af193e37dbfd08be903444b48d0a219c112"


def fetch():
    import openpyxl

    with urlopen(URL, timeout=60) as reply:
        data = reply.read()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("The shared file has changed")
    return list(openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True).active.values)


def results(rows):
    from scipy.stats import mannwhitneyu

    # Four groups side by side, inpatients first, each with sample number, ACE2 protein, 'ACE2 Inhibitor assay (%)',
    # ACE2 activity, ACE2 antibody and RBD antibody.
    samples = [(r[i + 2], r[i + 3], r[i + 4] > 0.1106, i == 0) for i in range(0, 24, 6) for r in rows[2:] if r[i] is not None]
    ward = [s[0] for s in samples if s[3]]

    def split(column, everyone):
        """Values with antibody and without, and the Mann-Whitney P."""
        a, b = ([s[column] for s in samples if s[2] == positive and (everyone or not s[3])] for positive in (True, False))
        return a, b, mannwhitneyu(a, b).pvalue

    a, b, _ = split(0, True)
    yield "inhibitor assay, highest and lowest", f"{max(a):.0f}% with antibody, {max(b):.0f}% without, lowest of all {min(a + b):.0f}%"
    yield "inhibitor assay, inpatients below zero", f"{sum(x < 0 for x in ward)} of {len(ward)}, mean {mean(ward):.0f}%"
    for who, everyone in (("everyone", True), (f"without the {len(ward)} inpatients", False)):
        a, b, p = split(0, everyone)
        yield f"inhibitor assay, medians, {who}", f"{median(a):.1f} with antibody and {median(b):.1f} without, p {p:.2f}"
    a, b, p = split(1, True)
    for what, x in (("with", a), ("without", b)):
        low, middle, high = quantiles(x, n=4)  # at (n + 1)/4, which gives the printed quartiles
        yield f"ACE2 activity {what} antibody, median (IQR)", f"{middle:.0f} ({low:.0f} to {high:.0f}) in {len(x)} patients"
    yield "p of that difference", f"{p:.4f}"
    a, b, p = split(1, False)
    result = f"{median(a):.0f} with antibody and {median(b):.0f} without, p {p:.2f}"
    yield f"ACE2 activity, medians, without the {len(ward)} inpatients", result


if __name__ == "__main__":
    for what, result in results(fetch()):
        print(f"{what}: {result}")

"""ST-147. Count distinct common profiles in memory. Emit aggregates only."""

from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from hashlib import sha256
from io import BytesIO
from random import Random
import re, subprocess
from defusedxml import ElementTree as ET
from openpyxl import load_workbook

SOURCES = {
    "PMC12087163": [
        "10.1186/s12985-025-02771-1",
        "175e4cb6cae2dc986d52d28dcfca42e9ef4c9c6968c50fec6ec1bfd196024e10",
    ],
    "PMC11848794": [
        "10.1016/j.isci.2025.111907",
        "b6f805fc2e2812ee7ef08015e9175e08e3b2f99da6de0f3ad81cedbf5c09e0eb",
    ],
    "PMC12207167": [
        "10.1136/bmjopen-2024-090230",
        "f31a3218e262b2fb6a74195853a7443ccedf3eb8d379727596cba9827e95736b",
    ],
    "PMC13009276": [
        "10.1038/s41598-025-34514-1",
        "ff3cbf6d7957451aa6b1a4d67a955b9f16a792c18c7d285ea560757d2d8a67de",
    ],
    "PMC13067604": [
        "10.1186/s12885-026-15800-1",
        "2f7a37f7fec92ddf5b6a8f7691b47e584896100c8d6b17a49f534f949cd9d5d8",
    ],
    "PMC11863899": [
        "10.1186/s12879-025-10643-w",
        "0c7d2aca708f8d5fec908d1b5def9d9a06d6d3ad9a8ed98b17d7f162096eeecd",
    ],
    "PMC11879813": [
        "10.3389/fendo.2025.1467303",
        "090c9485454e38e82fc0ac55849fa86d013da0bc99b5ee0b0f4f28cb05ea3916",
    ],
    "PMC11739574": [
        "10.1038/s41392-025-02126-w",
        "573b3a3241e5e0a8118400bded95e2fed13ea7a8ec97fb69b8852f155241f4cd",
    ],
    "PMC12069234": [
        "10.1016/j.apsb.2024.12.032",
        "401fcb238b65af8fe97dafe89a62a5f0b05196f8996b8f09d816eae8c09e865f",
    ],
    "PMC11958667": [
        "10.1038/s41598-025-85677-w",
        "d94e3eeb09da3944f3b8cfc05f3999409559be0af078a8963feda8aabd35e790",
    ],
}


def fetch(p, f, h):
    b = subprocess.check_output(
        [
            "curl",
            "-fsSL",
            "--max-time",
            "45",
            "--retry",
            "2",
            "--max-filesize",
            "12000000",
            f"https://pmc-oa-opendata.s3.amazonaws.com/{p}.1/{f}",
        ]
    )
    if sha256(b).hexdigest() != h:
        raise ValueError("Source version changed: " + p)
    return b


def article(p):
    doi, h = SOURCES[p]
    r = ET.fromstring(fetch(p, p + ".1.xml", h))
    assert r.findtext('.//article-id[@pub-id-type="doi"]') == doi
    text = " ".join("".join(r.find("body").itertext()).split())
    assert "2023-KY-0865-001" in " ".join(r.itertext())
    assert re.search(r"Dec(ember)?[. ]+5,? 2022|5 December 2022|2022-12-05", text)
    assert re.search(r"Jan(uary)?[. ]+31,? 2023|31 January 2023|2023-01-31", text)
    abstract = (
        " ".join("".join(r.find(".//abstract").itertext()).split())
        if r.find(".//abstract") is not None
        else ""
    )
    if p == "PMC13009276":
        for ref, other in (("CR28", "PMC11879813"), ("CR30", "PMC11863899")):
            assert SOURCES[other][0] in "".join(
                r.find(f".//ref[@id='{ref}']").itertext()
            )
        assert "associated with better outcomes" in text
    elif p == "PMC11863899":
        assert (
            "no significant differences in all-cause death or composite disease progression"
            in abstract
        )
        assert "patients with moderate disease" in abstract
    elif p == "PMC11879813":
        assert "composite disease progression did not significantly differ" in abstract
    return bool(re.search("32,?864", text))


def read(p, f, h, indices):
    b = fetch(p, f, h)
    book = load_workbook(BytesIO(b), read_only=True, data_only=True, keep_links=False)
    try:
        return [
            list(book.worksheets[i].iter_rows(min_row=2, min_col=2, values_only=True))
            for i in indices
        ]
    finally:
        book.close()


def index(tab, start):
    out = {}
    for r in tab[1:]:
        x = r[start : start + 19]
        assert len(x) == 19 and all(type(v) in (int, float) for v in x)
        assert x not in out
        out[x] = r[:9]
    return out


def compare(k, d, n, expected, bmi):
    assert k[0][17:36] == d[0][16:35]
    assert k[0][1:5] == d[0][1:5]
    assert k[0][17].startswith("Neutrophil") and k[0][35].startswith("Total bilirubin")
    assert "1, Azvudine" in k[0][0] and "1, Azvudine" in d[0][0]
    u = index(k, 17)
    v = index(d, 16)
    assert len(u) == n and len(v) == 2834
    assert Counter(row[0] for row in u.values()) == {1: n - 219, 2: 219}
    assert Counter(row[0] for row in v.values()) == {1: 1417, 0: 1417}
    shared = u.keys() & v.keys()
    assert len(shared) == expected
    assert all(u[t][0] == v[t][0] == 1 for t in shared)
    assert all(u[t][j] == v[t][j] for t in shared for j in (1, 3, 5, 6, 7))
    assert all(u[t][j] == v[t][j] + 1 for t in shared for j in (2, 4))
    assert sum(u[t][8] != v[t][8] for t in shared) == bmi
    sensitivity = [len({t[j::2] for t in u} & {t[j::2] for t in v}) for j in (0, 1)]
    print(
        "Rows, shared, BMI disagreements, alternating column matches:",
        n,
        len(shared),
        bmi,
        sensitivity,
    )
    return shared


def main():
    with ThreadPoolExecutor(3) as pool:
        assert sum(pool.map(article, SOURCES)) == 7
    a, b = read(
        "PMC11863899",
        "12879_2025_10643_MOESM9_ESM.xlsx",
        "10b2f6fd6a14f69b4657026c91347447dcf21d0ae12d0389495b537852a5937e",
        [1, 2],
    )
    (c,) = read(
        "PMC11879813",
        "Table1.xlsx",
        "5a07d97ea19c2c0dcd29de04185b6170e11bb166ad9eaa8e2f2fe5063e5f6a5f",
        [0],
    )
    pre = compare(a, c, 1050, 70, 25)
    post = compare(b, c, 657, 41, 18)
    assert post <= pre
    assert [
        len({t[j::2] for t in index(b, 17)} & {t[j::2] for t in index(c, 16)})
        for j in (0, 1)
    ] == [42, 56]
    # Preserve both blocks of measurements but break their row pairing.
    rng = Random(149)
    target = set(index(b, 17))
    source = list(index(c, 16))
    high = 0
    for _ in range(100):
        order = rng.sample(source, len(source))
        high = max(high, sum(x[:10] + y[10:] in target for x, y in zip(source, order)))
    assert high <= 2
    print("Largest match count across 100 shuffled blocks:", high)


if __name__ == "__main__":
    main()

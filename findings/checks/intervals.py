"""Check published PDF cells and independently recompute candidate denominators."""

import hashlib
import math
import subprocess
from urllib.request import urlopen

HASHES = {
    "PMC10222024": "1364372aca034bd447c15aa677f01ec68672fa74453d19fe457959b70d715d6c",
    "PMC10455879": "b91e900f7fdb0f55276857552cfb6a900531b366f6f288bcd6e877f78a4ce697",
    "PMC12828430": "2da012bee57a70548cb79c1465ae1b2e99f86a524dccf3a0affebed625d90312",
    "PMC8024443": "868ef1516361c543b30a069ea37a6f747b58d3a5d11ed64f06b869873bde35fe",
    "PMC9353963": "2e4b87080aa795fb0ab77cde86a58671707e9a45461360373a628ca9f9155466",
}
ROWS = {
    "PMC12828430": (
        4,
        "BL-BLI use 341 (73.2) 116 (76.3) 223 (71.7)",
        "0.29 (0.79–1.23)",
    ),
    "PMC10455879": (4, "3 doses", "0.369 (0.9–1.5)"),
    "PMC10222024": (12, "Combination therapy (antiviral plus mAb)", "0.13 0.19–1.02"),
    "PMC9353963": (8, "Missing data", "2.31 (1.91–2.29)"),
    "PMC8024443": (12, "Age [years]", "1.09 [0.99–1.07]"),
}


def match(pages, n, *terms):
    rows = [" ".join(line.split()) for line in pages[n - 1].splitlines()]
    hits = [s for s in rows if all(term in s for term in terms)]
    if len(hits) != 1:
        raise ValueError((n, terms, "Check PDF version and layout"))
    print(n, hits[0])


def mortality(pages):
    match(
        pages,
        5,
        "In-hospital all-cause mortality",
        "274 (48.6) 60 (32.8) 274 (56.2) 2.63",
    )
    match(pages, 5, "Mortality from colonization", "0.867")
    for day, a, b, printed in [
        (7, 23, 46, "0.122"),
        (14, 31, 86, "0.003"),
        (28, 44, 139, ""),
    ]:
        match(pages, 5, f"{day} day mortality ", f" {a} (", f" {b} (", printed)
        z = (b * 183 - a * 381) * math.sqrt(564 / (183 * 381 * (a + b) * (564 - a - b)))
        print("Pearson", day, math.erfc(abs(z) / math.sqrt(2)))
    print(
        "Counts consistent with the stated percentage and odds ratio",
        [
            n
            for n in range(381)
            if round(100 * n / 381, 1) == 56.2
            and round((n * 123) / (60 * (381 - n)), 2) == 2.63
        ],
    )
    print("All deaths less first group", 274 - 60)


if __name__ == "__main__":
    for pmc, row in ROWS.items():
        raw = urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.pdf", timeout=50
        ).read()
        if hashlib.sha256(raw).hexdigest() != HASHES[pmc]:
            raise ValueError("Source changed")
        pages = (
            subprocess.run(
                ["pdftotext", "-layout", "-", "-"],
                input=raw,
                stdout=subprocess.PIPE,
                check=True,
            )
            .stdout.decode()
            .split("\f")
        )
        print(pmc)
        match(pages, *row)
        if pmc == "PMC12828430":
            mortality(pages)

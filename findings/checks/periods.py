"""ST-080. Two publication-level checks from the institutional comparison."""

from fractions import Fraction as F
from hashlib import sha256
from urllib.request import urlopen

FILES = {
    "PMC9643984": "cf7386d022bfab010b5789973cc07a90b127bf53d2d78edd655bb6af9b962423",
    "PMC10496301": "e66d0aa2103fce455ff2c263521dc509e9d2de2be53b19814b3c42c3d3b19aca",
}


def check():
    unspecified = F(20 * 268, 45 * 172)
    gravidity = F(19 * 376, 46 * 64)
    assert (20 + 17 + 9 + 19, 172 + 125 + 79 + 64) == (65, 440)
    assert (44 + 1 + 0 + 20, 255 + 13 + 0 + 172) == (65, 440)
    assert round(unspecified, 2) == F("0.69") and round(1 / unspecified, 2) == F("1.44")
    assert round(gravidity, 2) == F("2.43")
    for a, b, c in [("0.99", "1.13", "1.28"), ("5.35", "1.13", "1.29")]:
        x, lo, hi = map(F, (a, b, c))
        assert x + F("0.01") < lo or x - F("0.01") > hi
    return unspecified, gravidity


if __name__ == "__main__":
    from scipy.stats import fisher_exact
    from scipy.stats.contingency import odds_ratio

    for k, d in FILES.items():
        with urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.pdf", timeout=35
        ) as response:
            if sha256(response.read(12000000)).hexdigest() != d:
                raise ValueError("PDF changed")
    print(check())
    for table in ([[20, 45], [172, 268]], [[19, 46], [64, 376]]):
        print(odds_ratio(table).confidence_interval(), fisher_exact(table).pvalue)

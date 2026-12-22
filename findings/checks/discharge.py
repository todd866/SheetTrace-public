"""ST-020, table rows 1, 2 and 4. Downloads six papers, checks the printed bleeding counts and redoes the guideline's sum."""
from fractions import Fraction as F
from hashlib import sha256
import subprocess
from defusedxml import ElementTree as ET

# Source version and short signposts, for drift detection only.
SOURCES = {
    "PMC7019408": ("45c97371971897e59f9ea9e1819de4ad06ab91afcf4e89aeab3e91e04f691c16", ["day 1 to day 10", "day 1 to day 35"]),
    "PMC8566097": ("56902d11c355b011a14c0ecbaa7b2e41d75a8a40d3944b47599ff4d1790ae506", ["1.8%", "35 to 42 days"]),
    "PMC7265858": ("90444c17634a7239ede45f6b70d9db74322733fa47a4e007d4c512be59db0102", ["0.61", "2.04", "0.7% at 35 days", "1.8%"]),
    "PMC6488047": ("6c56e1e85259d122ed4680ab9022f020c2df37089ddda97e555794b7f180dbd7", ["VTE-related death", "major or fatal bleeding (0.6% versus 0.3%; RR: 2.04"]),
    "PMC7069762": ("92a9f8157d757594a3c7aadcf43336b2976b437f01a3832b00630d7dbe1a14b9", ["12 (0.66)", "end of treatment plus 2 days"]),
    "PMC3090572": ("250c9c2e68edadffa06fee65c758573e7977dd7c7a1f33935239c251b525cf4f", ["day 1 is defined as the day of randomization"]),
}


def verify():
    for pmc,(digest, signs) in SOURCES.items():
        url = f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml"
        doc = subprocess.check_output(["curl", "-fsSL", "--max-time", "60", "--retry", "2", url])
        if sha256(doc).hexdigest() != digest:
            raise ValueError("Source version changed " + pmc)
        root = ET.fromstring(doc)
        text = " ".join("".join(root.itertext()).split())
        if not all(s in text for s in signs):
            raise ValueError("Recheck source " + pmc)
        if pmc == "PMC7019408":
            table = next(t for t in root.iter("table-wrap") if t.findtext("label") == "Table 3.")
            major = ["".join(r[5].itertext()).strip() for r in table.iter("tr")
                     if "".join(r[0].itertext()).strip() == "Major bleeding"]
            if major != ["15 (0.5)", "11 (0.3)"] or "3229" not in "".join(table.itertext()):
                raise ValueError("Recheck Table 3")
        if pmc == "PMC7069762":
            table = next(t for t in root.iter("table-wrap") if t.findtext("label") == "Table 4")
            row = next(r for r in table.iter("tr") if "".join(r[0].itertext()).strip() == "Major bleeding")
            if "".join(row[2].itertext()).strip() != "12 (0.66)" or "1,827" not in "".join(table.itertext()):
                raise ValueError("Recheck Table 4")


def threshold(bleed):
    # Extra bleeds, rate x (2.04 - 1), over the share of clots prevented, 1 - 0.61.
    return bleed * F(104, 39)


def early_bounds():
    # 12 high-risk, 3 lower-risk patients among 15 with major bleeding.
    return max(0, 11-3), min(12, 11)


# The MARINER count is from the abstract of 10.1056/nejmoa1805090, which is not among the six papers.
RATES = {
    "with the guideline's 0.7%": F(7, 1000),
    "with 12 of 1,827 (0.66%), reference 53": F(12, 1827),
    "with 9 of 5,980 (0.15%) after discharge, the MARINER trial": F(9, 5980),
    "with the 0.3% standard-care rate in reference 52": F(3, 1000),
}


if __name__ == "__main__":
    verify()
    print("Clot risk above which treatment after discharge has a net benefit (the guideline prints 1.8%)")
    for name, rate in RATES.items():
        print(f"  {name}: {float(100*threshold(rate)):.1f}%")
    print("Major bleeding in the trial behind the 0.7%, counted from the first dose in hospital")
    print(f"  second report: {15-11} of 3,229 ({100*(15-11)/3229:.2f}%) after day 10")
    late = 12 - early_bounds()[0]
    print(f"  high-risk group: at most {late} of the 12 bleeds after day 10 ({100*late/1827:.2f}% of 1,827)")

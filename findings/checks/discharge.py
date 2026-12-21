"""Historical two-event arithmetic with explicitly hypothetical timing scenarios."""
from fractions import Fraction as F
from hashlib import sha256
import json
import subprocess
from defusedxml import ElementTree as ET

# Source version and short signposts, for drift detection only.
SOURCES = {
    "PMC7019408": ("45c97371971897e59f9ea9e1819de4ad06ab91afcf4e89aeab3e91e04f691c16", ["day 1 to day 10", "day 1 to day 35"]),
    "PMC8566097": ("56902d11c355b011a14c0ecbaa7b2e41d75a8a40d3944b47599ff4d1790ae506", ["1.8%", "35 to 42 days"]),
    "PMC7265858": ("90444c17634a7239ede45f6b70d9db74322733fa47a4e007d4c512be59db0102", ["0.61", "2.04", "0.7% at 35 days", "1.8%"]),
    "PMC6488047": ("6c56e1e85259d122ed4680ab9022f020c2df37089ddda97e555794b7f180dbd7", ["VTE-related death", "major or fatal bleeding"]),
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


def threshold(bleed, burden=F(1)):
    return bleed * F(104, 39) * burden


def net(vte, bleed, burden=F(1)):
    return F(39, 100)*vte - F(104, 100)*bleed*burden


def early_bounds():
    # 12 high-risk, 3 lower-risk patients among 15 with major bleeding.
    return max(0, 11-3), min(12, 11)


def post(discharge):
    # Synthetic patient counts by study day. Assume no subsequent events.
    return sum(n for d,n in [(3,3), (8,6), (20,3)] if discharge < d <= discharge+35)


def scenarios():
    return [{"baseline_bleed_pct": float(100*b), "break_even_pct": float(100*threshold(b)),
             "net_per_1000_at_one_pct": float(1000*net(F(1,100), b))}
            for b in (F(7,1000), F(12,1827), F(post(10),1827), F(post(5),1827))]


if __name__ == "__main__":
    verify()
    print(json.dumps(scenarios(), indent=2))

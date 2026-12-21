"""ST-082. Conditional binary Cox information bounds for reported 95% intervals."""

from decimal import Decimal as D, localcontext, ROUND_CEILING
from hashlib import sha256
from urllib.request import urlopen
import json

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC9121111.1/PMC9121111.1.pdf"
SHA = "5869bbd562e6709cb36947b5d15a444b58cb6e11d4333ce866b02e85747915b7"
# Table 3 binary rows with matching Table 1 death margins.
# Label, lower limit, upper limit, exposed deaths. Exclude the numeric symptom count.
ROWS = [
    ("Male", "1.17", "2.24", 75),
    ("Chronic conditions", "1.92", "3.58", 73),
    ("HIV", "0.83", "2.68", 11),
    ("Chronic renal disease", "1.80", "4.25", 10),
    ("Diabetes", "1.44", "2.85", 29),
    ("Ventilation", "9.06", "16.6", 46),
    ("Clinical symptoms", "1.38", "2.67", 79),
    ("Headache", "0.18", "0.62", 5),
    ("Fatigue", "0.31", "0.90", 4),
    ("Fever", "1.39", "2.65", 18),
    ("Cough", "0.93", "1.67", 53),
    ("Chest pains", "0.25", "1.50", 3),
    ("Loss of taste or smell", "2.52", "4.68", 71),
]


def information(low, high):
    # Lower than the usual normal quantile, conservative for this check.
    z = D("1.95996398454")
    l, h = D(low), D(high)
    l -= D(5).scaleb(l.as_tuple().exponent - 1)
    h += D(5).scaleb(h.as_tuple().exponent - 1)
    if not 0 < l < h:
        raise ValueError("positive limits required")
    return (2 * z / (h / l).ln()) ** 2


def check(d=107):
    with localcontext() as ctx:
        ctx.prec = 45
        out = {}
        for label, l, h, a in ROWS:
            i = information(l, h)
            need = int((4 * i).to_integral_value(rounding=ROUND_CEILING))
            out[label] = dict(
                required_information=round(float(i), 3),
                minimum_events=need,
                exceeds_total=need > d,
                exceeds_split=i * d > a * (d - a),
            )
        return out


if __name__ == "__main__":
    with urlopen(URL, timeout=45) as r:
        if sha256(r.read(24000001)).hexdigest() != SHA:
            raise ValueError("source changed")
    print(json.dumps(check(), indent=2))

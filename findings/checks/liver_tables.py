"""ST-046. Both Table 4s in column order. Preserve printed precision."""

from decimal import Decimal as D

CIRRHOSIS = [
    ["1.403", "1.162", "2.389"],
    ["1.603", "1.362", "1.935"],
    ["1.203", "1.002", "2.275"],
    ["1.463", "1.042", "2.015"],
    ["4.903", "2.002", "9.275"],
    ["1.463", "1.672", "2.765"],
    ["7.203", "2.342", "12.272"],
    ["3.303", "1.892", "5.075"],
    ["1.704", "1.442", "2.934"],
    ["1.694", "1.057", "2.134"],
    ["1.294", "1.035", "2.044"],
    ["1.654", "1.027", "2.131"],
    ["1.914", "1.001", "2.387"],
    ["1.134", "1.017", "1.644"],
    ["1.443", "1.184", "1.759"],
]
CARCINOMA = [
    ["1.303", "1.112", "2.289"],
    ["1.601", "1.332", "1.835"],
    ["1.466", "1.679", "2.815"],
    ["1.704", "1.441", "2.924"],
    ["1.663", "1.032", "2.406"],
    ["1.215", "1.002", "2.342"],
    ["2.16", "1.902", "3.974"],
    ["1.983", "1.421", "3.268"],
    ["1.363", "1.032", "2.406"],
    ["1.816", "1.330", "2.724"],
    ["1.623", "1.223", "2.681"],
]


def bounds(s):
    d = D(s)
    e = D(5).scaleb(d.as_tuple().exponent - 1)
    return d - e, d + e


def assess(row):
    (x, X), (l, L), (h, H) = map(bounds, row)
    return dict(outside=X < l or x > H, log_symmetric=x * x <= L * H and X * X >= l * h)


def report():
    for rows in (CIRRHOSIS, CARCINOMA):
        hits = [assess(row) for row in rows]
        print(
            len(rows),
            [row for row, h in zip(rows, hits) if h["outside"]],
            sum(h["log_symmetric"] for h in hits),
        )


if __name__ == "__main__":
    report()

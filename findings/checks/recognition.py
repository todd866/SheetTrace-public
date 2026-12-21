"""ST-091. Positive-weight rows in Figure 2A, review page 5."""

from hashlib import sha256
from urllib.request import urlopen
from xml.etree import ElementTree

if __package__:
    from .trial_windows import pool
else:
    from trial_windows import pool

# Male cases / total, female cases / total. Bowe and Yan have no weight.
OTHER = [
    (45, 163, 10, 48),
    (827, 1868, 579, 1367),
    (1101, 2289, 734, 1704),
    (67, 711, 32, 681),
    (12, 66, 9, 50),
    (67, 123, 34, 78),
    (59, 80, 13, 16),
    (131, 569, 79, 463),
    (73, 159, 42, 124),
    (6, 23, 10, 24),
    (1270, 3317, 723, 2132),
    (59, 70, 22, 30),
    (179, 657, 125, 504),
    (208, 619, 86, 383),
    (20, 66, 10, 64),
    (5, 23, 1, 10),
    (61, 127, 19, 54),
    (40, 44, 11, 13),
    (2381, 5747, 1473, 3910),
    (101, 182, 78, 145),
    (16, 210, 12, 494),
    (60, 115, 50, 108),
    (161, 1912, 124, 2108),
    (46, 55, 11, 16),
    (62, 131, 30, 79),
    (21, 44, 8, 29),
    (26, 198, 14, 219),
    (81, 161, 55, 114),
    (10, 62, 2, 54),
    (30, 54, 11, 27),
    (173, 434, 90, 237),
    (15, 39, 3, 23),
    (89, 268, 39, 201),
    (24, 186, 13, 208),
]


def contrasts(noncase, known, missed):
    def row(events, controls):
        a, b = events
        c, d = controls
        return a, a + c, b, b + d

    all_cases = tuple(a + b for a, b in zip(known, missed))
    return row(all_cases, noncase), row(known, noncase), row(known, missed)


def sources():
    tables = []
    for k, ext, digest, idx in [
        (
            "PMC8685316",
            "pdf",
            "66bbc295aad78a13cb58d23dee260a0ac5d86bc94cd4cf379b9cd09a3b361ba2",
            None,
        ),
        (
            "PMC7666828",
            "xml",
            "7129a5d076a02beadea18da22281e4b6e3a07f757145a61b8d3ce8e1d6d66248",
            0,
        ),
        (
            "PMC7754698",
            "xml",
            "8824f049663c73ccccae2fd0a930ea29eb318ea73af71b0734b1cff062c66143",
            1,
        ),
    ]:
        with urlopen(
            f"https://pmc-oa-opendata.s3.amazonaws.com/{k}.1/{k}.1.{ext}", timeout=45
        ) as response:
            data = response.read(24000001)
        if sha256(data).hexdigest() != digest:
            raise ValueError(k)
        if ext == "xml":
            table = ElementTree.fromstring(data).findall(".//table-wrap")[idx]
            rows = [
                ["".join(cell.itertext()).strip() for cell in tr]
                for tr in table.iter("tr")
            ]
            tables.append(next(row for row in rows if row[0] == "Male sex"))
    full, split = tables
    if [int(x.split()[0]) for x in full[1:3]] != [37, 32] or [
        int(x.split()[0]) for x in split[1:4]
    ] != [37, 19, 13]:
        raise ValueError("primary tables differ")


def results():
    full, selected, recognition = contrasts((37, 22), (19, 7), (13, 9))
    return {
        "printed": pool(OTHER + [full, selected]),
        "full_only": pool(OTHER + [full]),
        "neither": pool(OTHER),
        "local": [pool([row], random=False) for row in (full, selected, recognition)],
    }


if __name__ == "__main__":
    import json

    sources()
    print(json.dumps(results(), indent=2))

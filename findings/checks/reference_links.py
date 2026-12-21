"""ST-155. Verify title and first-author matches against live DOI records."""

import json, subprocess, time, re, unicodedata
from urllib.parse import urlencode

REVIEW = "10.1057/s41599-025-05304-x"
PAIRS = {
    87: ("10.1186/s12877-016-0400-5", "10.1186/s12877-017-0602-5"),
    93: ("10.1016/j.archger.2010.03.001", "10.1016/j.archger.2010.01.017"),
    110: ("10.1186/s12877-019-1374-x", "10.1186/s12877-020-01554-3"),
    133: ("10.1186/s12877-023-03864-8", "10.1186/s12877-023-03755-y"),
    135: ("10.1186/s12889-019-7969-5", "10.1186/s12889-020-8212-0"),
    137: ("10.1186/s12877-019-1374-x", "10.1186/s12877-020-01734-1"),
    143: ("10.1016/j.jagp.2018.01.172", "10.1016/j.jagp.2017.08.006"),
    144: ("10.1186/s12877-024-04778-9", "10.1186/s12877-024-04666-2"),
    156: ("10.1186/s12991-019-0254-2", "10.1186/s12991-019-0256-0"),
    234: ("10.3390/ijerph17072600", "10.3390/ijerph17020600"),
    253: ("10.1186/s12877-023-04520-x", "10.1186/s12877-023-04611-9"),
    256: ("10.1186/s12877-022-02857-3", "10.1186/s12877-021-02742-5"),
    265: ("10.1186/s12877-017-0691-1", "10.1186/s12877-018-0994-x"),
    273: ("10.1186/s12877-019-1374-x", "10.1186/s12877-020-01777-4"),
}


def norm(t):
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", t).casefold())


def get(url):
    data = subprocess.check_output(
        [
            "curl",
            "-fsSL",
            "--max-time",
            "30",
            "--retry",
            "2",
            "--max-filesize",
            "7000000",
            url,
        ]
    )
    time.sleep(0.5)
    return json.loads(data)


def check(meta, oa, graph):
    records = meta(REVIEW)["reference"]
    refs = {r["key"]: r for r in records}
    seen = set()
    for k, (linked, alt) in PAIRS.items():
        r = refs[f"5304_CR{k}"]
        assert r["DOI"].lower() == linked.lower() and r["doi-asserted-by"] == "crossref"
        a, b = meta(linked), meta(alt)
        s = norm(r["unstructured"])
        assert norm(b["title"][0]) in s and norm(a["title"][0]) not in s
        assert len(norm(b["title"][0])) > 30
        first = norm(b["author"][0]["family"])
        assert s.startswith(first) and first != norm(a["author"][0]["family"])
        assert oa[linked.lower()] in graph
        seen.add(oa[linked.lower()])
        if k == 133:
            assert (
                str(a["article-number"]) == "138" and str(b["article-number"]) == "38"
            )
            assert r["first-page"] == "138"
    print(len(records), len(PAIRS), len(seen))
    assert len(seen) == 12


def main():
    from functools import lru_cache

    @lru_cache(None)
    def meta(d):
        return get("https://api.crossref.org/works/" + d)["message"]

    base = "https://api.openalex.org/works"
    graph = set(
        get(base + "/https://doi.org/" + REVIEW + "?select=id,referenced_works")[
            "referenced_works"
        ]
    )
    q = urlencode(
        dict(
            filter="doi:"
            + "|".join(sorted({d.lower() for pair in PAIRS.values() for d in pair})),
            select="id,doi",
            per_page=50,
        )
    )
    oa = {
        x["doi"].lower().split("doi.org/")[-1]: x["id"]
        for x in get(base + "?" + q)["results"]
    }
    assert all(oa[d.lower()] not in graph for _, d in PAIRS.values())
    check(meta, oa, graph)


if __name__ == "__main__":
    main()

"""ST-156. Verify displaced identifiers from PDF, Crossref and OpenAlex."""

from pathlib import Path
import re, sys, subprocess, unicodedata
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from findings.checks.henan import fetch
from findings.checks.reference_links import get, norm


def main():
    paper = "10.3389/fimmu.2023.1045009"
    meta = get("https://api.crossref.org/works/" + paper)["message"]
    refs = {int(x["key"][1:]): x for x in meta["reference"]}
    p = "PMC10387544"
    pdf = fetch(
        p,
        p + ".1.pdf",
        "9d194b36deaae907dfa612d938498bf20399e1b6e22fc70bd8b303f156aaeb5d",
    )
    raw = subprocess.check_output(["pdftotext", "-raw", "-", "-"], input=pdf).decode()
    parts = re.split(r"(?m)^(1[5-7]\d)\. ", raw)
    blocks = {
        int(i): re.sub(r"\s+", "", unicodedata.normalize("NFKC", s)).lower()
        for i, s in zip(parts[1::2], parts[2::2])
    }
    keys = [*range(158, 163), 164, *range(166, 180)]
    query = urlencode(
        dict(
            filter="doi:" + "|".join(sorted({refs[i]["DOI"].lower() for i in keys})),
            per_page=50,
            select="id,doi,title",
        )
    )
    data = get("https://api.openalex.org/works?" + query)
    titles = {
        x["doi"].lower().split("doi.org/")[-1]: x["title"] for x in data["results"]
    }
    for i in keys:
        x = refs[i]
        doi = x["DOI"].lower()
        assert x["doi-asserted-by"] == "publisher"
        assert "doi:" + doi in blocks[i], i
        assert norm(x["article-title"]) in norm(blocks[i]), i
        assert (
            norm(titles[doi])
            == norm(refs[i - 1]["article-title"])
            != norm(x["article-title"])
        ), i
    print("Verified previous-title matches", len(keys), keys)


if __name__ == "__main__":
    main()

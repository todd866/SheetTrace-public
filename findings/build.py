"""Build every public page, list and feed from findings/records.json. No network, no uploads."""

import argparse
import csv
import io
import json
import re
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = "https://github.com/todd866/SheetTrace-public"
BASE = REPO + "/blob/main/findings/"
FIRST = REPO + "/blob/b40bf92707a00fcc693c976ef7af7f4ab97a7c4c/findings/"
FIELDS = (
    "minor,doi,finding_url,authors,title,journal,volume,issue,pages,year,citations,badges,severity,review,"
    "reviewed_by,reviewed_on,ai_model,source,added,pubpeer_date,email_dates,repo_url,finding,card_markdown"
).split(",")
HOLDS = ("confirmed", "confirmed_reworded")
GROUPS = [
    (3, "Changes an answer that care or policy could rest on"),
    (2, "Changes a main result of the paper"),
    (1, "Wrong numbers, but the conclusion stands"),
    (0, "Real, but nothing changes for a reader"),
]
STATUS = {
    "confirmed": "holds",
    "confirmed_reworded": "holds, and this page was corrected",
    "not_an_error": "not an error in the paper",
    "explained": "withdrawn: there is an ordinary explanation",
    "wrong": "withdrawn: our mistake",
    "cannot_check": "not confirmed: the source could not be reached",
}


def load():
    return json.loads((HERE / "records.json").read_text(encoding="utf8"))


def holds(r):
    return r["status"] in HOLDS


def ordered(rows):
    return sorted(rows, key=lambda r: (-r["matters"], r["id"]))


def cited(r):
    return [p for p in r["papers"] if p["role"] == "in question"]


def cell(text):
    return re.sub(r"\s+", " ", str(text)).replace("|", "\\|").strip()


def paper_line(p):
    bits = [f"[{p['title'].rstrip('.')}](https://doi.org/{p['doi']})" if p.get("title") else f"[{p['doi']}](https://doi.org/{p['doi']})"]
    if p.get("journal"):
        bits.append(f"*{p['journal']}*" + (f", {p['year']}" if p.get("year") else ""))
    return ". ".join(bits)


def page(r):
    out = [f"# {r['id']} · {r['title']}", ""]
    level = dict(GROUPS)[r["matters"]]
    out.append(f"**Second check, {r['checked']}: {STATUS[r['status']]}.**" + (f" {level}." if holds(r) else ""))
    out.append("")
    for p in sorted(r["papers"], key=lambda p: p["role"] == "source"):
        out.append("- " + ("Source used for comparison, not in question: " if p["role"] == "source" else "") + paper_line(p))
    for t in r.get("trials", []):
        out.append(f"- Trial record [{t}](https://clinicaltrials.gov/study/{t})")
    out += ["", "## What is wrong" if holds(r) else "## What we found", "", r["plain"], ""]
    if r.get("reader_note"):
        out += [f"**What to do:** {r['reader_note']}", ""]
    if r["proof"]:
        out += ["| Where | Printed | What it conflicts with |", "|---|---|---|"]
        out += [f"| {cell(x['where'])} | {cell(x['prints'])} | {cell(x['conflict'])} |" for x in r["proof"]]
        out.append("")
    if r.get("innocent"):
        out += ["## Could there be an ordinary explanation?", "", r["innocent"], ""]
    if r.get("ask"):
        out += ["## What would settle it", "", r["ask"], ""]
    out += ["## Corrections and use", ""]
    out.append(f"- Already corrected or reported: {r['known_already']}")
    out.append(f"- Used elsewhere: {r['who_relies']}")
    out += ["", "## Check it yourself", "", r["sign_off"], ""]
    out.append(
        f"[Calculation]({'checks/' + r['check']}) · [First write-up, 21 December 2026]({FIRST}{r['id']}.md)"
        " · [Report a mistake in this page](" + REPO + "/issues/new)"
    )
    out += ["", "*Checked twice, by two different AI systems. Not yet by a person. The cause is not known and nothing here implies intent.*", ""]
    return "\n".join(out)


def listing(rows):
    good = [r for r in rows if holds(r)]
    out = [
        "# All findings, in order of consequence",
        "",
        f"{len(good)} hold after a second check. {sum(r['status'] == 'not_an_error' for r in rows)} turned out not to be errors in the"
        f" paper, {sum(r['status'] in ('explained', 'wrong') for r in rows)} were withdrawn and"
        f" {sum(r['status'] == 'cannot_check' for r in rows)} could not be confirmed."
        " Counts say nothing about how common such errors are, because the papers were not a random sample.",
        "",
    ]
    for level, name in GROUPS:
        some = [r for r in ordered(good) if r["matters"] == level]
        if some:
            out += [f"## {name} ({len(some)})", "", "| | What is wrong | What to do |", "|---|---|---|"]
            out += [f"| [{r['id']}]({r['id']}.md) | **{cell(r['title'])}.** {cell(r['plain'])} | {cell(r['reader_note'])} |" for r in some]
            out.append("")
    for name, keep in (
        ("Not errors: limits, sensitivity checks and worked examples", ("not_an_error",)),
        ("Withdrawn", ("explained", "wrong")),
        ("Not confirmed", ("cannot_check",)),
    ):
        some = [r for r in rows if r["status"] in keep]
        if some:
            out += [f"## {name} ({len(some)})", "", "| | |", "|---|---|"]
            out += [f"| [{r['id']}]({r['id']}.md) | **{cell(r['title'])}.** {cell(r['plain'])} |" for r in some]
            out.append("")
    return "\n".join(out)


def top(rows):
    some = [r for r in ordered(rows) if holds(r) and r["matters"] == 3]
    out = ["| | What is wrong | What to do |", "|---|---|---|"]
    out += [f"| [{r['id']}](findings/{r['id']}.md) | **{cell(r['title'])}.** {cell(r['plain'])} | {cell(r['reader_note'])} |" for r in some]
    return "\n".join(out)


def public(r):
    keys = "id title status matters plain reader_note proof ask known_already who_relies checked".split()
    d = {k: r[k] for k in keys}
    d.update(
        dois=[p["doi"] for p in cited(r)],
        sources=[p["doi"] for p in r["papers"] if p["role"] == "source"],
        trials=r.get("trials", []),
        location=r["location"],
        url=BASE + r["id"] + ".md",
        calculation=BASE + "checks/" + r["check"],
        review="two AI systems, no person yet",
        cause="unknown",
    )
    return d


def feeds(rows):
    stream = io.StringIO(newline="")
    table = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
    table.writeheader()
    notes = []
    for r in rows:
        if not holds(r):
            continue
        url = BASE + r["id"] + ".md"
        for p in cited(r):
            table.writerow(
                dict(
                    doi=p["doi"], finding_url=url, title=p.get("title", ""), journal=p.get("journal", ""), year=p.get("year", ""),
                    severity=r["matters"], review="two AI systems, no person yet", reviewed_on=r["checked"], source="SheetTrace",
                    added="2026-12-21", repo_url=REPO, finding=r["plain"], card_markdown=f"[{r['id']}]({url}) · {r['title']}. {r['plain']}",
                )
            )
        notes.append(
            dict(
                id=url + "#annotation", type="Annotation", motivation="commenting",
                body=dict(type="TextualBody", value=r["plain"] + " " + url, format="text/plain", language="en"),
                target=["https://doi.org/" + p["doi"] for p in cited(r)]
                + ["https://clinicaltrials.gov/study/" + t for t in r.get("trials", [])],
            )
        )
    annotations = {"@context": "http://www.w3.org/ns/anno.jsonld", "id": BASE + "annotations.jsonld", "type": "AnnotationPage", "items": notes}
    return {
        "index.json": json.dumps([public(r) for r in rows], indent=1, ensure_ascii=False) + "\n",
        "observatory.csv": stream.getvalue(),
        "annotations.jsonld": json.dumps(annotations, indent=1, ensure_ascii=False) + "\n",
    }


def render():
    rows = load()
    files = {HERE / name: text for name, text in feeds(rows).items()}
    files[HERE / "README.md"] = listing(rows)
    for r in rows:
        files[HERE / (r["id"] + ".md")] = page(r)
    front = (ROOT / "README.md").read_text(encoding="utf8")
    counts = dict(
        total=len(rows), holds=sum(map(holds, rows)), changed=sum(r["status"] == "confirmed_reworded" for r in rows),
        out=sum(not holds(r) for r in rows),
    )
    line = "{total} observations were checked again. {holds} hold ({changed} of those pages needed a correction). {out} were withdrawn, not errors after all, or could not be confirmed.".format(**counts)
    for tag, body in (("top", top(rows)), ("counts", line)):
        front = re.sub(rf"(<!-- {tag} -->\n).*?(<!-- /{tag} -->)", lambda m: m[1] + body + "\n" + m[2], front, flags=re.S)
    files[ROOT / "README.md"] = front
    return files


def normalize(s):
    return re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", unquote(s.strip()).lower())


def compare(path):
    ours = {}
    for r in load():
        if holds(r):
            for p in cited(r):
                ours.setdefault(normalize(p["doi"]), []).append(r["id"])
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        if "doi" not in (rows.fieldnames or []):
            raise ValueError("Expected a doi column")
        ids = {normalize(r["doi"]) for r in rows if r.get("doi")}
    return dict(checked=len(ids), shared={d: ours[d] for d in sorted(ours.keys() & ids)})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true", help="fail if any generated file is out of date")
    p.add_argument("--compare", type=Path, metavar="CSV", help="list findings about the papers in a CSV with a doi column")
    args = p.parse_args()
    if args.compare:
        print(json.dumps(compare(args.compare), indent=2))
    else:
        for path, text in render().items():
            if args.check:
                if not path.exists() or path.read_text(encoding="utf8") != text:
                    raise SystemExit(f"Out of date: {path.name}")
            else:
                path.write_text(text, encoding="utf8", newline="\n")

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
OWN = {0: "a slip that changes nothing", 1: "wrong numbers, but its conclusion stands", 2: "changes a main result of this paper"}
DATA = "Papers their own posted data contradict"
WEIGHT = {2: "The main result falls, or these data cannot carry it", 1: "Some of the data are wrong or counted twice, but the main result stands"}
STATUS = {
    "confirmed": "holds",
    "confirmed_reworded": "holds, and this page was corrected",
    "not_an_error": "not an error in the paper",
    "archive_copy": "the paper is right, but the copy at PubMed Central is not",
    "explained": "withdrawn: there is an ordinary explanation",
    "wrong": "withdrawn: our mistake",
    "cannot_check": "not confirmed: the source could not be reached",
}


def load():
    return json.loads((HERE / "records.json").read_text(encoding="utf8"))


def holds(r):
    return r["status"] in HOLDS


def is_case(r):
    """A paper whose posted data were searched for repeated people, not one of the first 156 findings."""
    return "people" in r


def cases(rows):
    """Worst first: their numbers follow that order."""
    some = [r for r in rows if is_case(r) and holds(r)]
    at = {r["id"]: r for r in some}

    def place(r):
        return (place(at[r["after"]]) if r.get("after") else ()) + (r["id"],)

    return sorted(some, key=place)


def ordered(rows):
    return sorted(rows, key=lambda r: (-r["matters"], r["id"]))


def cited(r):
    return [p for p in r["papers"] if p["role"] == "in question"]


def cell(text):
    return re.sub(r"\s+", " ", str(text)).replace("|", "\\|").strip()


def related(r, rows):
    """Other findings about the same papers."""
    mine = {p["doi"] for p in cited(r)}
    return [x for x in rows if x["id"] != r["id"] and mine & {p["doi"] for p in cited(x)}]


def paper_line(p):
    bits = [f"[{p['title'].rstrip('.')}](https://doi.org/{p['doi']})" if p.get("title") else f"[{p['doi']}](https://doi.org/{p['doi']})"]
    if p.get("journal"):
        bits.append(f"*{p['journal']}*" + (f", {p['year']}" if p.get("year") else ""))
    return ". ".join(bits)


def own(r, p):
    """What a paper's own part in the finding is, when that is less than the whole."""
    if p["role"] == "source" or not holds(r):
        return ""
    return p.get("note") or (OWN[p["matters"]] if p["matters"] < r["matters"] else "")


def about(r, p):
    """The finding as told next to one paper: a paper with a smaller part is not blamed for the whole."""
    return (f"This paper's part: {own(r, p)}. The whole finding: " if own(r, p) else "") + r["plain"]


def who(r):
    if is_case(r) and r.get("outside") == "blind":
        return "Checked by AI systems from two companies, neither shown the other's answer; no person has checked it yet."
    if is_case(r) and "outside" in r:
        return "Checked by two AI systems separately; no person has checked it yet. Both ran on the same company's model, so they can share a blind spot."
    if is_case(r):
        return "Checked by two AI systems separately; no person has checked it yet. Both ran on the same company's model. Another company's model was then given this page and the file and asked to refute it; it could not, and its corrections are in."
    text = "Found by one AI system (OpenAI's Codex) and checked against the source by another (Anthropic's Claude)."
    if r["refuted_check"]:
        text += " A further Claude check then tried to refute it, and it held." if holds(r) else " A further Claude check agreed that the paper is not at fault."
    return text + " No person has checked it yet."


def line(r, name):
    """Where a finding's own function starts, for the file that holds many of them."""
    if name != "main_numbers.py":
        return ""
    code = (HERE / "checks" / name).read_text(encoding="utf8").splitlines()
    return f"#L{code.index('def st' + r['id'][3:] + '():') + 1}"


def proof(x):
    """Link to the theorem itself, with what it proves."""
    code = (ROOT / "lean" / x["file"]).read_text(encoding="utf8").splitlines()
    n = next(i for i, text in enumerate(code, 1) if re.match(rf"theorem {re.escape(x['theorem'])}\b", text))
    return f"[Machine-checked proof](../lean/{x['file']}#L{n}) ({x['covers']})"


def case_page(r, rows):
    out = [f"# {r['id']} · {r['title']}", "", f"**Two separate checks, {r['checked']}: {STATUS[r['status']]}.** {WEIGHT[r['matters']]}.", ""]
    out += ["- " + paper_line(p) for p in r["papers"]]
    out += ["", "## What the paper reports", "", r["reports"], "", "## What is wrong", "", r["plain"], ""]
    out += [f"**People in the paper:** {r['people'][0]}. **People in the file:** {r['people'][1]}.", "", f"**What to do:** {r['reader_note']}", ""]
    out += ["## The rows and columns that show it", "", "| Where | What it is given as | What it is |", "|---|---|---|"]
    out += [f"| {cell(x['where'])} | {cell(x['prints'])} | {cell(x['conflict'])} |" for x in r["proof"]]
    out += ["", "## The results with each person counted once", "", "| Result | As published | Each person once |", "|---|---|---|"]
    out += [f"| {cell(x['what'])} | {cell(x['published'])} | {cell(x['once'])} |" for x in r["results"]]
    out += ["", "## What holds", "", r["holds"], "", "## Could there be an ordinary explanation?", "", r["innocent"], ""]
    out += ["## What is not settled", "", r["not_settled"], "", "## Corrections and use", ""]
    out += [f"- Already corrected or reported: {r['known_already']}", f"- Used elsewhere: {r['who_relies']}"]
    out += [f"- Another finding about the same paper: [{x['id']}]({x['id']}.md), {x['title']}" for x in related(r, rows)]
    out += ["", "## See it in a spreadsheet", "", r["sign_off"], "", f"[Report a mistake in this page]({REPO}/issues/new)", ""]
    out += ["*" + who(r) + " The cause is not known and nothing here implies intent.*", ""]
    return "\n".join(out)


def page(r, rows):
    if is_case(r):
        return case_page(r, rows)
    out = [f"# {r['id']} · {r['title']}", ""]
    level = dict(GROUPS)[r["matters"]]
    out.append(f"**Second check, {r['checked']}: {STATUS[r['status']]}.**" + (f" {level}." if holds(r) else ""))
    out.append("")
    for p in sorted(r["papers"], key=lambda p: (p["role"] == "source", -p.get("matters", 0))):
        out.append(
            "- " + ("Source used for comparison, not in question: " if p["role"] == "source" else "") + paper_line(p)
            + (f" ({own(r, p)})" if own(r, p) else "")
        )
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
    out += [f"- Another finding about the same paper: [{x['id']}]({x['id']}.md), {x['title']}" for x in related(r, rows)]
    out += ["", "## Check it yourself", "", r["sign_off"], ""]
    links = [f"[Calculation](checks/{x['file']}{line(r, x['file'])})" + (f" ({x['covers']})" if x["covers"] else "") for x in r["scripts"]]
    links += [proof(r["lean"])] if r["lean"] else []
    links += [] if r["anonymous"] else [f"[First write-up, 21 December 2026, replaced by this page]({FIRST}{r['id']}.md)"]
    links.append(f"[Report a mistake in this page]({REPO}/issues/new)")
    out.append(" · ".join(links))
    out += ["", "*" + who(r) + " The cause is not known and nothing here implies intent.*", ""]
    return "\n".join(out)


def summary(rows):
    new = cases(rows)
    old = [r for r in rows if not is_case(r)]
    more = [r for r, *_ in raised(rows)]
    text = f"In {len(new) + len(more)} papers the posted data cannot be the patients the paper describes, or do not give the result it reports. Two separate checks agree on each, and in {sum(r['matters'] >= 2 for r in new + more)} of them the main result falls or the data cannot carry it.\n\n" if new else ""
    return text + first_summary(old) + (f" {len(more)} of them are in the first list too." if new and more else "")


def first_summary(rows):
    n = lambda *names: sum(r["status"] in names for r in rows)
    held = n(*HOLDS)
    text = f"{len(rows)} findings about printed numbers were checked again. {held} hold, though {n('confirmed_reworded')} of our own pages needed a correction."
    for count, words in (
        (n("not_an_error"), "turned out not to be errors in the paper"),
        (n("archive_copy"), "concern only the copy at PubMed Central, not the paper"),
        (n("explained", "wrong"), "were withdrawn"),
        (n("cannot_check"), "could not be confirmed"),
    ):
        if count:
            text += f" {count} {words}."
    return text


def listing(rows):
    good = [r for r in rows if holds(r) and not is_case(r)]
    out = [
        "# All findings, in order of consequence",
        "",
        summary(rows) + " These counts say nothing about how common such errors are, because the papers were not a random sample.",
        "",
    ]
    if cases(rows):
        out += [f"## {DATA} ({len(cases(rows))})", "", "Worst first, by how completely the paper falls.", "", "| | What is wrong | What to do |", "|---|---|---|"]
        out += [f"| [{r['id']}]({r['id']}.md) | **{cell(r['title'])}.** {cell(r['plain'])} | {cell(r['reader_note'])} |" for r in cases(rows)]
        out.append("")
    for level, name in GROUPS:
        some = [r for r in ordered(good) if r["matters"] == level]
        if some:
            out += [f"## {name} ({len(some)})", "", "| | What is wrong | What to do |", "|---|---|---|"]
            out += [f"| [{r['id']}]({r['id']}.md) | **{cell(r['title'])}.** {cell(r['plain'])} | {cell(r['reader_note'])} |" for r in some]
            out.append("")
    for name, keep in (
        ("The paper is right, but the copy at PubMed Central is not", ("archive_copy",)),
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


# From the first 156, but the same kind of fault, so they stand in the first list too: id, the case it follows, the sentence.
RAISED = (
    ("ST-063", "ST-160", "A study of 261 COVID deaths holds 45 different patient records, entered up to 11 times with the age changed, and 19 of them are both an early and a late death, which is what the study compares."),
    ("ST-026", "ST-161", "A COVID study of 826 patients holds 206 different patient records, each repeated four or five times."),
    ("ST-124", "ST-166", "A gene study of 70 COVID-19 samples publishes a table where 54 of the 70 columns are copies of three others."),
    ("ST-064", "ST-177", "A vaccine survey of 874 women is one file entered twice over, so they are at most 437, and the direction of its result holds."),
)


def raised(rows):
    held = {r["id"]: r for r in rows if holds(r)}
    return [(held[i], after, line) for i, after, line in RAISED if i in held]


def data_order(rows):
    out = []
    for r in cases(rows):
        out.append((r["id"], r["line"]))
        out += [(x["id"], line) for x, after, line in raised(rows) if after == r["id"]]
    return out


def data_list(rows):
    return "\n".join(f"{n}. {line} [{i}](findings/{i}.md)" for n, (i, line) in enumerate(data_order(rows), 1))


def top(rows):
    some = [r for r in ordered(rows) if holds(r) and r["matters"] == 3 and not is_case(r)]
    out = ["| | What is wrong | What to do |", "|---|---|---|"]
    out += [f"| [{r['id']}](findings/{r['id']}.md) | **{cell(r['title'])}.** {cell(r['plain'])} | {cell(r['reader_note'])} |" for r in some]
    return "\n".join(out)


def public(r):
    keys = "id title status matters plain reader_note proof innocent known_already who_relies sign_off checked".split()
    d = {k: r[k] for k in keys}
    if is_case(r):
        d.update({k: r[k] for k in ("reports", "people", "results", "holds", "not_settled")})
    d.update(
        would_settle=r["ask"],
        dois=[p["doi"] for p in cited(r)],
        matters_by_doi={p["doi"]: p["matters"] for p in cited(r)},
        sources=[p["doi"] for p in r["papers"] if p["role"] == "source"],
        trials=r.get("trials", []),
        url=BASE + r["id"] + ".md",
        calculation=[dict(url=BASE + "checks/" + x["file"], covers=x["covers"] or "the main numbers") for x in r["scripts"]],
        review=who(r),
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
                    severity=p["matters"], review="two AI systems, no person yet", reviewed_on=r["checked"], source="SheetTrace",
                    added="2026-12-22" if is_case(r) else "2026-12-21", repo_url=REPO, finding=about(r, p), card_markdown=f"[{r['id']}]({url}) · {r['title']}. {about(r, p)}",
                )
            )
        targets = {}
        for p in cited(r):
            targets.setdefault(about(r, p), []).append("https://doi.org/" + p["doi"])
        targets.setdefault(r["plain"], []).extend("https://clinicaltrials.gov/study/" + t for t in r.get("trials", []))
        for n, (text, papers) in enumerate((t, x) for t, x in targets.items() if x):
            notes.append(
                dict(
                    id=url + "#annotation" + (f"-{n + 1}" if n else ""), type="Annotation", motivation="commenting",
                    body=dict(type="TextualBody", value=text + " " + url, format="text/plain", language="en"), target=papers,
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
        files[HERE / (r["id"] + ".md")] = page(r, rows)
    front = (ROOT / "README.md").read_text(encoding="utf8")
    for tag, body in (("data", data_list(rows)), ("top", top(rows)), ("counts", summary(rows))):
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

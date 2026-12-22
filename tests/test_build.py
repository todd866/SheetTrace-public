import re
import tempfile
import unittest
from pathlib import Path

from findings import build


class PublicPages(unittest.TestCase):
    rows = build.load()

    def test_generated_files_are_current(self):
        for path, text in build.render().items():
            self.assertEqual(path.read_text(encoding="utf8"), text, path.name)

    def test_every_record_is_complete(self):
        ids = [r["id"] for r in self.rows]
        self.assertEqual(ids, sorted(set(ids)))
        for r in self.rows:
            self.assertIn(r["status"], build.STATUS, r["id"])
            self.assertIn(r["matters"], (0, 1, 2, 3), r["id"])
            self.assertTrue(r["title"] and r["plain"] and r["sign_off"], r["id"])
            self.assertTrue(r["papers"] or r["trials"] or (r["anonymous"] and not build.holds(r)), r["id"])
            for x in r["scripts"]:
                self.assertTrue((build.HERE / "checks" / x["file"]).is_file(), r["id"])
            if r["lean"]:
                self.assertIn(r["lean"]["covers"], build.proof(r["lean"]), r["id"])
            if build.is_case(r):
                self.assertTrue(all(r[k] for k in ("line", "reports", "people", "results", "holds", "not_settled")), r["id"])
            if build.holds(r):
                self.assertTrue(r["proof"] and r["reader_note"], r["id"])

    def test_repeated_people_come_first_and_only_once(self):
        front = build.render()[build.ROOT / "README.md"]
        new = [r["id"] for r in build.cases(self.rows)]
        self.assertTrue(new)
        shown = [i for i, _ in build.data_order(self.rows)]
        self.assertEqual(re.findall(r"\]\(findings/(ST-\d{3})\.md\)", front)[: len(shown)], shown)
        self.assertEqual([i for i in shown if i in new], new)
        self.assertEqual(len(shown), len(new) + len(build.RAISED))
        self.assertFalse(set(new) & set(re.findall(r"ST-\d{3}", build.top(self.rows))))
        for i in new:
            self.assertEqual(build.listing(self.rows).count(f"[{i}]"), 1)

    def test_every_proof_is_used_by_a_page(self):
        used = {r["lean"]["file"] for r in self.rows if r["lean"]}
        self.assertEqual(used, {p.name for p in (build.ROOT / "lean").glob("*.lean")})

    def test_only_what_holds_is_exported(self):
        out = {r["id"] for r in self.rows if not build.holds(r)}
        files = build.feeds(self.rows)
        for name in ("observatory.csv", "annotations.jsonld"):
            self.assertFalse(out & set(re.findall(r"ST-\d{3}", files[name])), name)
        self.assertFalse(out & set(re.findall(r"ST-\d{3}", build.top(self.rows))))

    def test_sources_are_not_exported_as_faulty(self):
        notes = build.json.loads(build.feeds(self.rows)["annotations.jsonld"])["items"]
        for r in self.rows:
            if build.holds(r):
                self.assertTrue(build.cited(r) or r["trials"], r["id"])
                target = [t for n in notes if r["id"] + ".md" in n["id"] for t in n["target"]]
                for p in r["papers"]:
                    self.assertEqual("https://doi.org/" + p["doi"] in target, p["role"] == "in question", r["id"])

    def test_a_paper_with_a_smaller_part_is_not_blamed_for_the_whole(self):
        notes = build.json.loads(build.feeds(self.rows)["annotations.jsonld"])["items"]
        text = {(n["id"].split("/")[-1].split(".")[0], t): n["body"]["value"] for n in notes for t in n["target"]}
        for r in self.rows:
            for p in build.cited(r) if build.holds(r) else []:
                if p["matters"] < r["matters"]:
                    self.assertTrue(text[r["id"], "https://doi.org/" + p["doi"]].startswith("This paper's part: "), r["id"])

    def test_registry_records_target_their_trial(self):
        notes = build.json.loads(build.feeds(self.rows)["annotations.jsonld"])["items"]
        targets = {n["id"].split("/")[-1].split(".")[0]: n["target"] for n in notes}
        for r in self.rows:
            if r["trials"] and not r["papers"]:
                expected = ["https://clinicaltrials.gov/study/" + t for t in r["trials"]]
                self.assertEqual(targets.get(r["id"]), expected if build.holds(r) else None)

    def test_no_page_guesses_at_motive(self):
        bad = re.compile(r"\b(fraud|fabricat|misconduct|manipulat|suspicious|falsif)", re.I)
        for path, text in build.render().items():
            self.assertIsNone(bad.search(text), path.name)

    def test_compare_with_a_reference_list(self):
        r = next(r for r in self.rows if build.holds(r) and build.cited(r))
        doi = build.cited(r)[0]["doi"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "list.csv"
            path.write_text(f"\ufeffdoi\nhttps://doi.org/{doi.upper()}\nDOI:{doi}\n10.1000/not-here\n", encoding="utf8")
            found = build.compare(path)
        self.assertEqual(found["checked"], 2)
        self.assertIn(r["id"], found["shared"][build.normalize(doi)])


if __name__ == "__main__":
    unittest.main()

import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

from findings import feed


class PublicFeed(unittest.TestCase):
    def test_regeneration(self):
        for name, body in feed.render().items():
            self.assertEqual((feed.HERE / name).read_bytes(), body.encode())
        items = list(feed.records())
        self.assertEqual(len({r["id"] for r in items}), len(items))
        for r in items:
            self.assertTrue(
                (feed.HERE / "checks" / r["check"].split("/")[-1]).is_file()
            )
        self.assertEqual(
            len(json.loads(feed.render()["annotations.jsonld"])["items"]), len(items)
        )
        rows = list(csv.DictReader(io.StringIO(feed.render()["observatory.csv"])))
        self.assertEqual(
            [(r["doi"], r["finding_url"]) for r in rows],
            [(d, x["url"]) for x in items for d in x["dois"]],
        )
        self.assertTrue(
            all(
                not r["authors"] and not r["reviewed_by"] and r["review"] == "AI only"
                for r in rows
            )
        )

    def test_import(self):
        with tempfile.TemporaryDirectory() as path:
            p = Path(path) / "sample.csv"
            p.write_text(
                "\ufeffdoi\nhttps://doi.org/10.1371/JOURNAL.PONE.0251277\nDOI:10.1371/journal.pone.0251277\n"
            )
            d = feed.compare(p)
            self.assertEqual(d["external_dois"], 1)
            self.assertEqual(set(d["shared"].values()), {"ST-001"})

    def test_multiple_findings_per_doi(self):
        with tempfile.TemporaryDirectory() as path:
            p = Path(path) / "links.csv"
            doi = "10.1371/journal.pone.0344866"
            p.write_text("doi\n" + doi + "\n")
            d = feed.compare(p)
            self.assertEqual(d["shared"][doi], "ST-025")
            self.assertEqual(d["shared_all"][doi], ["ST-018", "ST-025"])

import unittest, json
from findings import feed


class Coverage(unittest.TestCase):
    def test_registry_target(self):
        entries = json.loads(feed.render()["annotations.jsonld"])["items"]
        self.assertTrue(all(r["target"] for r in entries))
        self.assertIn(
            ["https://clinicaltrials.gov/study/NCT04870606"],
            [r["target"] for r in entries],
        )

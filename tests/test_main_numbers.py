import json
import unittest

from findings import build
from findings.checks.main_numbers import FINDINGS


class MainNumbers(unittest.TestCase):
    def test_pages_say_what_the_calculation_gives(self):
        text = {r["id"]: json.dumps(r, ensure_ascii=False) for r in build.load()}
        for key, finding in FINDINGS.items():
            for what, ours, page in finding():
                with self.subTest(finding=key, number=what):
                    self.assertTrue(ours.startswith(page), (ours, page))
                    self.assertIn(page, text[key])


if __name__ == "__main__":
    unittest.main()

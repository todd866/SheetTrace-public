import unittest
from evaluation.fraction_cells import grade, parse_cell


class Fractions(unittest.TestCase):
    def test_formats(self):
        for s in ["1,091/1,200 (90.9%)", "90.9 % (1091 / 1200)"]:
            self.assertEqual(parse_cell(s), (1091, 1200, 909, 10))
        for s in [
            "1,4/10 (14%)",
            "21/23 (92)",
            "2/0 (3%)",
            "1/2 (101%)",
            "1/2 (50–70%)",
        ]:
            self.assertIsNone(parse_cell(s))
        self.assertEqual(parse_cell("21/23 (92)", True), (21, 23, 92, 1))

    def test_precision(self):
        for text, expected in [
            ("1/8 (12%)", 0),
            ("1/8 (13%)", 0),
            ("1/8 (13.0%)", 1),
            ("1/8 (14%)", 2),
            ("4/11 (36.4%)", 0),
            ("0/3 (0%)", 0),
        ]:
            self.assertEqual(grade(parse_cell(text)), expected)

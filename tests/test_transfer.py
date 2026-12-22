from unittest import TestCase
from decimal import Decimal
from findings.checks.transfer import ET, numbers, verify


class Transfer(TestCase):
    def test_ci_marker(self):
        for marker in ("95% CI", "95%CI", "95%; CI", "95 % confidence interval"):
            self.assertEqual(
                numbers(f"0.65 ({marker} 0.74–3.87)"),
                list(map(Decimal, [".65", ".74", "3.87"])),
            )
        self.assertEqual(numbers("95% vaccinated"), [Decimal(95)])

    def test_row_reference(self):
        doc = """<article><article-id pub-id-type="pmid">88</article-id>
        <table-wrap><label>Table 3</label><tr><td>2.24 (2.41–4.64)</td></tr></table-wrap></article>"""
        review = """<article><ref id="src"><pub-id pub-id-type="pmid">88</pub-id></ref>
        <table-wrap><label>Table 1</label><tr><td><xref ref-type="bibr" rid="src"/></td>
        <td>2.24 (95% CI 2.41–4.64)</td></tr></table-wrap></article>"""
        case = ("a", "b", 1, "2.24", "2.41", "4.64")

        def run(xml):
            return verify(case, lambda k: ET.fromstring(doc if k == "a" else xml))

        self.assertEqual(run(review)["review_row"], 1)
        for a, b in [
            ('rid="src"', 'rid="other"'),
            ("2.24", "2.25"),
            ("4.64", "4.63"),
            (">88<", ">89<"),
        ]:
            with self.assertRaises(ValueError):
                run(review.replace(a, b))

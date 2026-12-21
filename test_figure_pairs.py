from hashlib import sha256
from unittest import TestCase
from unittest.mock import patch
from types import SimpleNamespace
from findings.checks.figure_pairs import verify_data


class Raster(TestCase):
    def test_pair(self):
        class Document:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def __getitem__(self, page):
                return SimpleNamespace(
                    get_image_rects=lambda x: [1] if x == page + 7 else []
                )

        pixels = {7: b"abc", 8: b"abc"}
        mod = SimpleNamespace(
            open=lambda **kw: Document(),
            Pixmap=lambda doc, x: SimpleNamespace(
                samples=pixels[x], width=1, height=1, n=3, alpha=0
            ),
        )
        case = (
            ((1, 7), (2, 8)),
            (1, 1),
            sha256(b"pdf").hexdigest(),
            sha256(b"abc").hexdigest(),
        )
        with patch.dict("sys.modules", {"pymupdf": mod}):
            self.assertTrue(verify_data(b"pdf", case)["reference_decoder_match"])
            with self.assertRaises(ValueError):
                verify_data(b"different", case)
            with self.assertRaises(ValueError):
                verify_data(b"pdf", (((1, 8), (2, 7)), *case[1:]))
            pixels[8] = b"abd"
            with self.assertRaises(ValueError):
                verify_data(b"pdf", case)


class FigureSources(TestCase):
    def test_denominators(self):
        from findings.checks.figure_sources import denominators

        self.assertEqual(denominators(), [(76, True), (102, True)])

    def test_changed_file(self):
        from findings.checks.figure_sources import fetch

        with patch(
            "findings.checks.figure_sources.check_output", return_value=b"changed"
        ):
            with self.assertRaises(ValueError):
                fetch("https://example.org", sha256(b"original").hexdigest())

    def test_pair_identity(self):
        from findings.checks.figure_sources import CDN, publisher

        with patch(
            "findings.checks.figure_sources.fetch",
            side_effect=[b"\xff\xd8x", b"\xff\xd8y"],
        ):
            with self.assertRaises(ValueError):
                publisher(next(iter(CDN)))

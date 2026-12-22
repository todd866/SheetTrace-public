import unittest
import numpy as np

try:
    import cv2 as cv
except ModuleNotFoundError:
    cv = None
else:
    from evaluation.figure_alignment import compare


@unittest.skipIf(cv is None, "optional OpenCV")
class Alignment(unittest.TestCase):
    def test_transform(self):
        rng = np.random.default_rng(137)
        make = lambda: cv.GaussianBlur(
            rng.integers(0, 256, (512, 512), dtype=np.uint8), (3, 3), 0.75
        )
        a = make()
        for mirror in (False, True):
            u = a[:, ::-1] if mirror else a
            mat = cv.getRotationMatrix2D((256, 256), 13, 0.87)
            mat[:, 2] += [31, -27]
            b = make()
            b[110:390, 110:390] = cv.warpAffine(u, mat, (512, 512))[110:390, 110:390]
            hits = compare(a, b)
            self.assertTrue(
                any(v["mirror"] == mirror and v["support"] >= 6 for v in hits), hits
            )
        self.assertEqual(compare(a, np.zeros_like(a)), [])
        b = make()
        for im in (a, b):
            cv.putText(im, "Control 2026", (10, 155), 0, 1.6, 255, 4)
        self.assertFalse(any(v["support"] >= 6 for v in compare(a, b)))

    def test_inputs(self):
        small = np.zeros((47, 48), dtype=np.uint8)
        self.assertEqual(compare(small, small), [])
        with self.assertRaises(ValueError):
            compare(small.astype(float), small)
        with self.assertRaises(ValueError):
            compare(small[:, :, None], small)

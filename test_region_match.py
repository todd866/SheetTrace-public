import unittest
import importlib.util


@unittest.skipUnless(importlib.util.find_spec("cv2"),"optional OpenCV")
class RegionTest(unittest.TestCase):
    def test_controls(self):
        import cv2 as cv
        import numpy as np
        from evaluation.region_match import regions
        cv.setNumThreads(1)
        rng=np.random.default_rng(119)
        def field():
            a=rng.integers(0,256,(220,220),dtype=np.uint8)
            return cv.GaussianBlur(a,(5,5),1)
        def pair(a,b):
            raw=np.hstack((a,np.full((220,20),255,np.uint8),b))
            return cv.imdecode(cv.imencode(".jpg",raw,[cv.IMWRITE_JPEG_QUALITY,82])[1],0)
        a=field()
        self.assertFalse(regions(pair(a,field())))
        self.assertFalse(regions(np.zeros((300,300),np.uint8)))
        for b,mirror in [(a,False),(np.rot90(a),False),(a[:,::-1],True)]:
            r=regions(pair(a,b))
            self.assertTrue(any(z['reflected']==mirror for z in r),r)

"""Synthetic retrieval controls. No scientific photographs or patient material."""
import cv2 as cv
import numpy as np
from collections import Counter
from .region_match import regions


def benchmark(n=24):
    cv.setNumThreads(1)
    rng=np.random.default_rng(119120)
    counts=Counter()
    for i in range(n):
        def field():
            a=rng.integers(0,256,(192,192),dtype=np.uint8)
            return cv.GaussianBlur(a,(5,5),1)
        a,b=field(),field()
        for name,other in [
            ("unrelated",b),("copy",a),("mirror",a[:,::-1]),("rotate",np.rot90(a)),
            ("crop",cv.resize(a[24:168,24:168],(192,192))),
            ("merged",cv.addWeighted(a,.8,b,.2,0)),
            ("contrast",cv.convertScaleAbs(a,alpha=1.15,beta=-20)),
        ]:
            raw=np.hstack((a,np.full((192,17),255,np.uint8),other))
            encoded=cv.imencode(".jpg",raw,[cv.IMWRITE_JPEG_QUALITY,82])[1]
            hits=regions(cv.imdecode(encoded,0))
            # Require a match spanning the two fields in either direction.
            def panel(rect):
                x,_,width,_=rect
                return 0 if x+width<=192 else 1 if x>=209 else -1
            counts[name]+=int(any({panel(h["source"]),panel(h["target"])}=={0,1} for h in hits))
    return dict(trials_per_arm=n,matches=dict(counts),opencv=cv.__version__,numpy=np.__version__)


if __name__=="__main__":
    import json
    print(json.dumps(benchmark()))

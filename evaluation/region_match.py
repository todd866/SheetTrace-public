"""Within-image texture retrieval. Optional OpenCV dependency. No attribution."""
import cv2 as cv
import numpy as np


def features(gray):
    kp,desc = cv.SIFT_create(nfeatures=1800, contrastThreshold=.025).detectAndCompute(gray,None)
    return np.array([p.pt for p in kp],dtype=np.float32),desc


def regions(gray):
    """Input is grayscale uint8. Locations refer to that pixel grid."""
    if gray.ndim!=2 or gray.dtype!=np.uint8:
        raise ValueError("expected uint8 grayscale")
    h,w=gray.shape
    points,desc=features(gray)
    if len(points)<16:
        return []
    results=[]
    for reflected in [False,True]:
        target=gray[:,::-1].copy() if reflected else gray
        pts,dd=features(target) if reflected else (points,desc)
        if len(pts)<8:
            continue
        pairs=[]
        for i,neighbors in enumerate(cv.BFMatcher(cv.NORM_L2).knnMatch(desc,dd,k=6)):
            far=[]
            for m in neighbors:
                x,y=pts[m.trainIdx]
                if reflected:
                    x=w-1-x
                dx=x-points[i,0]
                dy=y-points[i,1]
                if dx*dx+dy*dy>=48**2:
                    far.append(m)
            if len(far)<2 or far[0].distance>=.68*far[1].distance:
                continue
            j=far[0].trainIdx
            x,y=pts[j]
            dx=(w-1-x if reflected else x)-points[i,0]
            dy=y-points[i,1]
            if (dx if abs(dx)>=abs(dy) else dy)>0:
                pairs.append((points[i],pts[j]))
        if len(pairs)<8:
            continue
        a,b=np.array(pairs).transpose(1,0,2).copy()
        for _ in range(4):
            if len(a)<8:
                break
            mat,keep=cv.estimateAffinePartial2D(a,b,method=cv.RANSAC,ransacReprojThreshold=2.0)
            if mat is None:
                break
            sel=keep.ravel().astype(bool)
            p,q=a[sel],b[sel]
            a,b=a[~sel],b[~sel]
            if len(p)<8:
                break
            if not .4<=np.linalg.norm(mat[0,:2])<=2.5:
                continue
            if len(np.unique(np.rint(p/6),axis=0))<8:
                continue
            hull=cv.convexHull(p.astype(np.int32))
            area=cv.contourArea(hull)
            if area<1200:
                continue
            x,y,s,t=cv.boundingRect(hull)
            mask=np.zeros((t,s),np.uint8)
            cv.fillConvexPoly(mask,hull-[x,y],1)
            local=mat.copy()
            local[:,2]+=mat[:,:2]@[x,y]
            aligned=cv.warpAffine(target,local,(s,t),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP)
            orig=gray[y:y+t,x:x+s]
            visible=(mask>0)&(orig>6)&(orig<249)&(aligned>6)&(aligned<249)
            u,v=orig[visible],aligned[visible]
            if len(u)<max(900,.35*area) or min(u.std(),v.std())<9:
                continue
            score=float(np.corrcoef(u,v)[0,1])
            if score<.85:
                continue
            if reflected:
                q[:,0]=w-1-q[:,0]
            results.append(dict(source=[x,y,s,t],target=list(cv.boundingRect(q)),
                                reflected=reflected,inliers=len(p),area=area,
                                pixels=len(u),correlation=round(score,5)))
    return results

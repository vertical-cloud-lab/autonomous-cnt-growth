"""The ER-FLEX spec sheet's dimension arrows (516, 560, 580, 800 and 357 mm), back-projected through the spec render's
calibrated camera (joint fit, jointfit.py) to see what the drawn 516 mm load length spans.

The page render (/tmp/an16/erspec_page300-1.png, 2200 x 1200 crop) is registered to the embedded render (er-004.png,
1680 x 2240) with SIFT and a similarity transform; the blue arrows are segmented by color, and each arrow's tips are
the extreme pixels along its principal direction. Each tip is back-projected onto a plane the arrow plausibly lies in.
Third-party images stay in /tmp (SOURCES.md); writes erspec_arrows.json. Run with /tmp/visvenv/bin/python.
"""
import json, sys
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, '/tmp/wt16/cad/library/mobile-industrial-robots/recon')
import fitlib as F
pg = np.array(Image.open('/tmp/an16/erspec_page300-1.png').convert('RGB'))
im = np.array(Image.open('/tmp/src16/pdf/erimg/er-004.png').convert('RGB'))
al = np.array(Image.open('/tmp/src16/pdf/erimg/er-005.png').convert('L'))
sift = cv2.SIFT_create(8000)
k1, d1 = sift.detectAndCompute(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), (al > 128).astype(np.uint8))
k2, d2 = sift.detectAndCompute(cv2.cvtColor(pg, cv2.COLOR_RGB2GRAY), None)
good = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * b.distance]
P1 = np.float32([k1[a.queryIdx].pt for a in good]); P2 = np.float32([k2[a.trainIdx].pt for a in good])
A, inl = cv2.estimateAffinePartial2D(P1, P2, ransacReprojThreshold=2.0, maxIters=5000); inl = inl.ravel().astype(bool)
s, t = float(np.hypot(*A[:, 0])), A[:, 2]
rms = float(np.sqrt((((P1[inl] @ A[:, :2].T + A[:, 2]) - P2[inl]) ** 2).sum(1).mean()))
hsv = cv2.cvtColor(pg, cv2.COLOR_RGB2HSV)
blue = (hsv[..., 0] > 100) & (hsv[..., 0] < 125) & (hsv[..., 1] > 150) & (hsv[..., 2] > 150)
n, lab, st, cen = cv2.connectedComponentsWithStats(blue.astype(np.uint8), 8)
def comp_near(box):   # the arrow line component whose bounding box best matches the expected one (page px)
    x0, y0, x1, y1 = box
    best = max(range(1, n), key=lambda i: (min(x1, st[i, 0] + st[i, 2]) - max(x0, st[i, 0])) * (min(y1, st[i, 1] + st[i, 3]) - max(y0, st[i, 1]))
               if st[i, 4] > 300 and st[i, 2] * st[i, 3] > 4000 or st[i, 3] > 200 else -1e9)
    return best
cam_p = np.load('/tmp/an16/joint_cams.npy')[0][:8]
cam = F.Cam.from_params(cam_p, 1680, 2240)
ARROWS = {   # label: (expected page bbox, planes)
    516: ((175, 285, 495, 360), {'deck_left_edge y=-275.9': ((0, -275.9, 0), (0, 1, 0)), 'deck_top z=357': ((0, 0, 357), (0, 0, 1))}),
    560: ((520, 285, 832, 355), {'tower_front x=-92.3': ((-92.3, 0, 0), (1, 0, 0)), 'deck_top z=357': ((0, 0, 357), (0, 0, 1))}),
    580: ((185, 668, 505, 765), {'front x=400': ((400, 0, 0), (1, 0, 0)), 'floor z=0': ((0, 0, 0), (0, 0, 1))}),
    800: ((535, 635, 982, 772), {'side y=290': ((0, 290, 0), (0, 1, 0)), 'floor z=0': ((0, 0, 0), (0, 0, 1))}),
    357: ((148, 365, 170, 665), {'front x=400': ((400, 0, 0), (1, 0, 0)), 'side y=-290': ((0, -290, 0), (0, 1, 0))}),
}
out = dict(what=__doc__.strip().split('\n')[0], registration=dict(scale=round(s, 5), offset_px=np.round(t, 2).tolist(), inliers=int(inl.sum()), rms_px=round(rms, 3)),
           camera=dict(source='jointfit.py, view erspec', f_px=round(float(cam_p[7]), 1)), arrows={})
for L, (box, planes) in ARROWS.items():
    i = comp_near(box); ys, xs = np.nonzero(lab == i); P = np.c_[xs, ys].astype(float); c = P.mean(0)
    d = np.linalg.svd(P - c)[2][0]; pr = (P - c) @ d
    a, b = [(p - t) / s for p in (P[pr.argmin()], P[pr.argmax()])]
    r = {'tips_img_px': [np.round(a, 1).tolist(), np.round(b, 1).tolist()]}
    for nm, (p0, nr) in planes.items():
        X, Y = cam.hit_plane(a, p0, nr), cam.hit_plane(b, p0, nr)
        r[nm] = {'tips_mm': [np.round(X, 1).tolist(), np.round(Y, 1).tolist()], 'length_mm': round(float(np.linalg.norm(X - Y)), 1),
                 'ratio_to_label': round(float(np.linalg.norm(X - Y)) / L, 3)}
    out['arrows'][str(L)] = r
    print(L, {k: v['length_mm'] for k, v in r.items() if isinstance(v, dict)})
out['reading'] = ("The control arrows come out 5 to 12 % shorter than their labels (580: 511 to 529, 800: 704 to 711, 357: 337, from 22 mm "
                  "above the floor to the deck top), so the drawn arrows are illustrative, not to scale. The 516 arrow runs from 6 mm in front "
                  "of the tower's front face to 10 mm short of the deck's front edge on the deck-edge plane (478 mm): it spans the same two "
                  "features the joint fit puts 482 +/- 4 apart. The render shows 482 between them; the label's 516 would need the tower's "
                  "front to be recessed by about 34 mm at the deck, which no view shows.")
json.dump(out, open('/tmp/wt16/cad/library/mobile-industrial-robots/recon/erspec_arrows.json', 'w'), indent=1)

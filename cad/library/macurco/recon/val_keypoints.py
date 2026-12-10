"""Keypoint reprojection error per view: window corners (from the SAM window mask, 4-corner polygon) and the cover
screw center (Hough circle in the image) against the model's projected points."""
import sys, json
sys.path.insert(0, "/tmp/val"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
import val_validate as V, val_pose as P
NAMES = ["t000.000.jpg", "t001.567.jpg", "t003.067.jpg", "t004.467.jpg", "t005.933.jpg", "t007.233.jpg", "t008.533.jpg", "t009.600.jpg"]
# model points in the measurement frame (front face, z_ff = 0)
WIN = [(-28.5, 53.45), (28.5, 53.45), (28.5, -3.75), (-28.5, -3.75)]   # sharp-corner equivalents of the R2.5 panel
SCREW = (0.0, 3.1)
rows = []
for nm in NAMES:
    im = V.by_name[nm]; img = cv2.imread(f"{V.IMG}/{nm}", cv2.IMREAD_GRAYSCALE)
    pts = np.array([[x, y, 0.0] for x, y in WIN + [SCREW]])
    uv, _ = V.project(im, P.to_world(pts, z_front=0.0)); uv = uv - 0.5     # colmap pixel centers at +0.5
    sm = np.load(f"/tmp/val/sam_window_{nm}.npy").astype(np.uint8)
    cnt, _ = cv2.findContours(sm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)
    # fit 4 lines to the mask edges: polygon approximation, then refine with the min-area-free quad via approxPolyDP
    pts_c = c[:, 0, :].astype(float); lines = []; errs = []
    for k in range(4):                     # fit each side to the SAM contour near the model's projected side
        p0, p1 = uv[k], uv[(k + 1) % 4]; d = p1 - p0; L = np.linalg.norm(d); t = d / L; nrm = np.array([-t[1], t[0]])
        rel = pts_c - p0; along = rel @ t; off = rel @ nrm
        sel = (along > 0.15 * L) & (along < 0.85 * L) & (np.abs(off) < 25)
        P_ = pts_c[sel]; mu = P_.mean(0); _, _, vt = np.linalg.svd(P_ - mu); lines.append((mu, vt[0]))
    corners = []
    for k in range(4):                     # corner k joins side k-1 (from corner k-1) and side k
        (m1, d1), (m2, d2) = lines[k - 1], lines[k]
        A = np.array([d1, -d2]).T; s_ = np.linalg.solve(A, m2 - m1); corners.append(m1 + s_[0] * d1)
    corners = np.array(corners)
    errs = [float(np.linalg.norm(corners[k] - uv[k])) for k in range(4)]
    # screw: Hough circle near the projected center
    x0, y0 = uv[4]; r = 60
    crop = cv2.medianBlur(img[int(y0) - r:int(y0) + r, int(x0) - r:int(x0) + r], 5)
    circ = cv2.HoughCircles(crop, cv2.HOUGH_GRADIENT, dp=1, minDist=50, param1=80, param2=20, minRadius=20, maxRadius=55)
    screw_err = None
    if circ is not None:
        cx, cy, cr = circ[0][0]; screw_err = float(np.hypot(cx + int(x0) - r - x0, cy + int(y0) - r - y0))
    allp = errs + ([screw_err] if screw_err is not None else [])
    mmpp = float(np.linalg.norm(V.project(im, P.to_world(np.array([[0, 0, 0], [10, 0, 0]], float), z_front=0.0))[0][1] - V.project(im, P.to_world(np.array([[0, 0, 0], [10, 0, 0]], float), z_front=0.0))[0][0]) / 10) ** -1
    row = dict(view=nm, window_corner_err_px=[round(e, 2) for e in errs], screw_err_px=None if screw_err is None else round(screw_err, 2),
               rms_px=round(float(np.sqrt(np.mean(np.square(allp)))), 2), rms_mm=round(float(np.sqrt(np.mean(np.square(allp)))) * mmpp, 2), mm_per_px=round(mmpp, 4))
    rows.append(row); print(row, flush=True)
json.dump(rows, open("/tmp/val/keypoints.json", "w"), indent=1)

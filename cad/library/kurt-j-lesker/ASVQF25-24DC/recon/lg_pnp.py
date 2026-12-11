"""0:14 pose from the 9:42 pose and the DISK+LightGlue matches: 9:42 pixels cast onto the model (fitted 9:42 pose), then
PnP with RANSAC in the 0:14 frame; the result is scored on the 0:14 silhouette like the fit was."""
import sys, json, numpy as np, cv2, trimesh
sys.path.insert(0, "/tmp/r13/tools")
from pfit import model_mesh, rot, project, render, iou, outline_dist
BP = "/home/runner/work/autonomous-cnt-growth/autonomous-cnt-growth/cad/library/kurt-j-lesker/ASVQF25-24DC/build.py"
V, F, _ = model_mesh(BP, dict(part="body"), tol=0.15, ang=0.2)
mesh = trimesh.Trimesh(V, F, process=False)
A_JS, MT, MDIR, EXCL, OUT = sys.argv[1:6]
a, b = json.load(open(A_JS)), json.load(open("/tmp/r13/fit/fit583.json"))
d = np.load(MT); p1, p2 = d["p1"].astype(float), d["p2"].astype(float)
cx, cy = 960.0, 540.0
Rb, tb, fb = rot(b["rvec"]), np.array(b["tvec"]), b["f"]
fa = a["f"]
dc = np.c_[(p2[:, 0] - cx) / fb, (p2[:, 1] - cy) / fb, np.ones(len(p2))]; dc /= np.linalg.norm(dc, axis=1)[:, None]
o = -Rb.T @ tb; dm = dc @ Rb
loc, ir, _ = mesh.ray.intersects_location(np.repeat(o[None], len(dm), 0), dm, multiple_hits=False)
X, x1 = loc, p1[ir]
K = np.array([[fa, 0, cx], [0, fa, cy], [0, 0, 1.0]])
ok, rv, tv, inl = cv2.solvePnPRansac(X.astype(np.float64), x1.astype(np.float64), K, None, iterationsCount=5000, reprojectionError=6.0,
                                     confidence=0.9999, flags=cv2.SOLVEPNP_EPNP)
inl = inl.ravel()
rv, tv = cv2.solvePnPRefineLM(X[inl], x1[inl], K, None, rv, tv)
uv, _ = project(X[inl], fa, rot(rv.ravel()), tv.ravel(), cx, cy); e = np.linalg.norm(uv - x1[inl], axis=1)
ang = lambda R: float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))
Rp, tp = rot(rv.ravel()), tv.ravel()
print(f"3D points {len(X)}, PnP inliers {len(inl)}; reprojection median {np.median(e):.1f} px, rms {np.sqrt((e**2).mean()):.1f}, p90 {np.percentile(e, 90):.1f}")
print(f"PnP pose vs this frame's silhouette fit: rotation {ang(Rp @ rot(a['rvec']).T):.2f} deg, translation {np.linalg.norm(tp - np.array(a['tvec'])):.1f} mm")
print(f"PnP pose vs the 9:42 fit: rotation {ang(Rp @ Rb.T):.2f} deg, translation {np.linalg.norm(tp - tb):.1f} mm")
# silhouette score of the PnP pose on the 0:14 mask (same care mask as the fit: caps and elbow excluded)
H, W, ds = 1080, 1920, 2
def ld(n):
    m = cv2.imread(f"{MDIR}/{n}.png", 0) > 0
    return cv2.resize(m.astype(np.uint8), (W // ds, H // ds), interpolation=cv2.INTER_NEAREST) > 0
valve = ld("valve"); excl = np.zeros_like(valve)
for n in EXCL.split(","):
    excl |= ld(n)
care = ~(cv2.dilate(excl.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)
for name, (R, t, f) in (("silhouette fit", (rot(a["rvec"]), np.array(a["tvec"]), fa)), ("PnP from 9:42", (Rp, tp, fa))):
    m = render(V, F, f, R, t, (H, W), ds)
    od = outline_dist(m & care, valve & care) * ds
    print(f"{name}: IoU {iou(m, valve, care):.4f}, outline mean {od.mean():.1f} px, median {np.median(od):.1f}")
json.dump(dict(rvec=rv.ravel().tolist(), tvec=tp.tolist(), f=fa, n3d=int(len(X)), inliers=int(len(inl)),
               reproj_median_px=float(np.median(e)), reproj_rms_px=float(np.sqrt((e**2).mean())), reproj_p90_px=float(np.percentile(e, 90))),
          open(OUT, "w"), indent=1)

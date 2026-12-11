"""Independent check of the video fit: (1) relative rotation from an essential matrix on DISK+LightGlue matches vs the
two silhouette-fitted poses; (2) transfer error: each 0:14 match is cast onto the model in its fitted pose, projected
through the 9:42 pose, and compared with the matched pixel."""
import sys, json, numpy as np, cv2, trimesh
sys.path.insert(0, "/tmp/r13/tools")
from pfit import model_mesh, rot, project
BP = "/home/runner/work/autonomous-cnt-growth/autonomous-cnt-growth/cad/library/kurt-j-lesker/ASVQF25-24DC/build.py"
fa_js, fb_js, mt = sys.argv[1:4]
V, F, _ = model_mesh(BP, dict(part="body"), tol=0.15, ang=0.2)
mesh = trimesh.Trimesh(V, F, process=False)
a, b = json.load(open(fa_js)), json.load(open(fb_js))
d = np.load(mt); p1, p2 = d["p1"].astype(float), d["p2"].astype(float)
cx, cy = 960.0, 540.0
Ra, ta, fa = rot(a["rvec"]), np.array(a["tvec"]), a["f"]
Rb, tb, fb = rot(b["rvec"]), np.array(b["tvec"]), b["f"]
ang = lambda R: float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))
Rrel = Rb @ Ra.T
n1 = np.c_[(p1[:, 0] - cx) / fa, (p1[:, 1] - cy) / fa]; n2 = np.c_[(p2[:, 0] - cx) / fb, (p2[:, 1] - cy) / fb]
E, inl = cv2.findEssentialMat(n1, n2, np.eye(3), cv2.RANSAC, 0.9999, 1.0 / 2400)
_, RE, tE, inl2 = cv2.recoverPose(E, n1, n2, np.eye(3), mask=inl.copy())
inl = inl.ravel() > 0
tfit = (tb - Rrel @ ta); tfit_dir = tfit / np.linalg.norm(tfit)
print(f"matches {len(p1)}, essential-matrix inliers {int(inl.sum())} (1 px)")
print(f"relative rotation from the fits {ang(Rrel):.2f} deg; from the matches {ang(RE):.2f} deg; difference {ang(RE @ Rrel.T):.2f} deg")
print(f"translation direction difference {np.degrees(np.arccos(np.clip(abs(float(tE.ravel() @ tfit_dir)), -1, 1))):.1f} deg")
# transfer error through the model
dc = np.c_[n1, np.ones(len(n1))]; dc /= np.linalg.norm(dc, axis=1)[:, None]
o = -Ra.T @ ta; dm = dc @ Ra
loc, ir, _ = mesh.ray.intersects_location(np.repeat(o[None], len(dm), 0), dm, multiple_hits=False)
X = np.zeros((len(p1), 3)); hit = np.zeros(len(p1), bool); X[ir] = loc; hit[ir] = True
# visible from the 9:42 camera too: the first hit along the ray from that camera must be X
ob = -Rb.T @ tb; db = X - ob; L = np.linalg.norm(db, axis=1); db /= np.maximum(L, 1e-9)[:, None]
loc2, ir2, _ = mesh.ray.intersects_location(np.repeat(ob[None], len(db), 0), db, multiple_hits=False)
first = np.full(len(p1), np.inf); first[ir2] = np.linalg.norm(loc2 - ob, axis=1)
vis = hit & (np.abs(first - L) < 1.0)
uv, _ = project(X, fb, Rb, tb, cx, cy)
err = np.linalg.norm(uv - p2, axis=1)
for name, s in (("all hits visible in both", vis), ("essential-matrix inliers, visible", vis & inl)):
    e = err[s]
    print(f"transfer {name}: n {s.sum()}, median {np.median(e):.1f} px, mean {e.mean():.1f}, rms {np.sqrt((e**2).mean()):.1f}, p90 {np.percentile(e, 90):.1f}; within 10 px {np.mean(e < 10):.2f}")
mmpx = np.median([np.linalg.norm(tb)]) / fb
print(f"scale at the valve: {mmpx:.3f} mm/px")
json.dump(dict(matches=int(len(p1)), inliers=int(inl.sum()), rot_fit_deg=ang(Rrel), rot_matches_deg=ang(RE), rot_diff_deg=ang(RE @ Rrel.T),
               transfer_median_px=float(np.median(err[vis & inl])), transfer_rms_px=float(np.sqrt((err[vis & inl] ** 2).mean())),
               transfer_p90_px=float(np.percentile(err[vis & inl], 90)), n_transfer=int((vis & inl).sum()), mm_per_px=float(mmpx)),
          open(mt.replace(".npz", "_check.json"), "w"), indent=1)

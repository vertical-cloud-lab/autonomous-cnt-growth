"""Score a clamp mesh through the SuperPoint + LightGlue SfM cameras (independent of Lesker's CAD).

The SfM model (scripts/sfm_lightglue.py) has its own frame and no scale. It is brought into the mesh's frame by one
7-DoF similarity for all 32 views: started from the camera centers of the silhouette-fitted cameras (cameras.json,
Lesker frame), scaled about the object by the focal-length ratio, then either refined by trimmed ICP with scale of the
SfM points onto the mesh (--icp-iters) or fitted to the silhouettes of every other view (--sil-refine; what the
committed scores use, with --icp-iters 0, because the fallback's equal turntable steps make its centers a poor start).
So the cameras' intrinsics and relative poses come from the photos alone; only the global placement and scale use the
mesh being scored. Then, per view: the mesh's silhouette through that camera against the SAM 2.1 mask (IoU, symmetric
contour distance in px and in mm at the part), and the SfM points' distance to the mesh.

    python score_independent.py --pn QF16-075-C --sfm <pn>/sfm/lg4k/sparse/0 --mesh ours_leskerframe.stl \
        --base <pn> --out x.json --icp-iters 0 --sil-refine 250
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
import pycolmap
import trimesh
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "scripts"))
from camlib import contour_dist, iou, render  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--pn", required=True)
ap.add_argument("--sfm", required=True)
ap.add_argument("--mesh", required=True)
ap.add_argument("--base", default=None, help="folder with cameras.json and masks/ (default: ./<pn>)")
ap.add_argument("--out", required=True)
ap.add_argument("--keep", type=float, default=0.8, help="ICP trimming: fraction of points kept")
ap.add_argument("--icp-iters", type=int, default=60, help="0 keeps the camera-center alignment")
ap.add_argument("--overlay", default=None, help="write the front-on view's contours here (keep it in /tmp)")
ap.add_argument("--sil-refine", type=int, default=0, help="Nelder-Mead evaluations per pass for the silhouette placement (0: off)")
ap.add_argument("--opt-stride", type=int, default=2, help="use every n-th view for the silhouette placement")
ap.add_argument("--no-focal-start", dest="focal_start", action="store_false",
                help="start from the fitted cameras' centers without the focal-length correction")
a = ap.parse_args()
base = a.base or os.path.join(HERE, a.pn)
cams = json.load(open(os.path.join(base, "cameras.json")))
rec = pycolmap.Reconstruction(a.sfm)
m = trimesh.load(a.mesh, force="mesh", process=False)
V, F = np.asarray(m.vertices, float), np.asarray(m.faces, int)


def umeyama(src, dst, scale=True):
    mu_s, mu_d = src.mean(0), dst.mean(0)
    xs, xd = src - mu_s, dst - mu_d
    U, S, Vt = np.linalg.svd(xd.T @ xs / len(src))
    D = np.eye(3)
    if np.linalg.det(U @ Vt) < 0:
        D[2, 2] = -1
    R = U @ D @ Vt
    s = np.trace(np.diag(S) @ D) / xs.var(0).sum() if scale else 1.0
    return s, R, mu_d - s * R @ mu_s


# SfM cameras and points
img = {rec.images[i].name: rec.images[i] for i in rec.reg_image_ids()}
cam = list(rec.cameras.values())[0]
f = float(cam.params[0])
C_sfm, C_les, names = [], [], []
for fr in cams["frames"]:
    n = os.path.basename(fr["image"])
    if n not in img:
        continue
    T = img[n].cam_from_world()
    Rm = np.asarray(T.rotation.matrix())
    C_sfm.append(-Rm.T @ np.asarray(T.translation))
    R, t = np.array(fr["R"]), np.array(fr["t"])
    C_les.append(-R.T @ t)
    names.append(n)
C_sfm, C_les = np.array(C_sfm), np.array(C_les)
P = np.array([p.xyz for p in rec.points3D.values()])
s, Rw, tw = umeyama(C_sfm, C_les)                       # start: camera centers onto the fitted cameras' centers
init_res = float(np.sqrt(np.mean(np.sum(((s * (Rw @ C_sfm.T)).T + tw - C_les) ** 2, 1))))
# The fitted cameras' distance belongs to their own focal length: the same image size with the SfM focal length puts
# the cameras k = f_sfm / f_fit times further out, so the start is scaled by k about the object's center (QF16: 4492
# vs 3500 px; without this the start is 28 % too large and ICP on the sparse points does not recover it).
f_fit = float(cams["intrinsics"]["f"]) if isinstance(cams.get("intrinsics"), dict) else f
k_focal = f / f_fit if a.focal_start else 1.0
cen0 = 0.5 * (V.min(0) + V.max(0))
s, tw = k_focal * s, k_focal * tw + (1.0 - k_focal) * cen0
X = (s * (Rw @ P.T)).T + tw
dense, _ = trimesh.sample.sample_surface(trimesh.Trimesh(V, F, process=False), 400000, seed=0)
tree = cKDTree(dense)
for it in range(a.icp_iters):                           # trimmed ICP with scale, SfM points onto the mesh
    X = (s * (Rw @ P.T)).T + tw
    d, j = tree.query(X)
    sel = d <= np.quantile(d, a.keep)
    s, Rw, tw = umeyama(P[sel], dense[j[sel]])

# Global placement fitted to the silhouettes (7 DoF: rotation, translation and scale of the whole SfM model about the
# object's center). The intrinsics and every camera's pose relative to the others stay as SfM found them.
sil_info = None
if a.sil_refine > 0:
    from scipy.optimize import minimize
    from scipy.spatial.transform import Rotation as Rot
    subset = []
    for fr in cams["frames"][::a.opt_stride]:
        n = os.path.basename(fr["image"])
        if n in img:
            mk = cv2.imread(os.path.join(base, fr["mask"]), 0) > 0
            mk = cv2.resize(mk.astype(np.float32), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA) > 0.5
            T = img[n].cam_from_world()
            subset.append((np.asarray(T.rotation.matrix()), np.asarray(T.translation), mk))

    def placed(x, s0, R0, t0):
        Rc = Rot.from_rotvec(np.radians(x[:3])).as_matrix()
        k = float(np.exp(x[6]))
        return k * s0, Rc @ R0, cen0 + k * (Rc @ (t0 - cen0)) + x[3:6]

    def cost(x, s0, R0, t0):
        s1, R1, t1 = placed(x, s0, R0, t0)
        v = []
        for Rm, tm, mk in subset:
            R = Rm @ R1.T
            v.append(1.0 - iou(render(V, F, R, s1 * tm - R @ t1, f, 0.0, scale=0.5) > 0, mk))
        return float(np.mean(v))

    x0 = np.zeros(7)
    c0 = cost(x0, s, Rw, tw)
    best = (c0, s, Rw, tw)
    evals = 0
    for step_deg, step_mm, step_ls in ((6.0, 6.0, 0.08), (2.0, 2.0, 0.03)):
        simplex = [x0.copy()]
        for i, d in enumerate([step_deg] * 3 + [step_mm] * 3 + [step_ls]):
            e = x0.copy(); e[i] += d; simplex.append(e)
        r = minimize(cost, x0, args=best[1:], method="Nelder-Mead",
                     options={"initial_simplex": np.array(simplex), "maxfev": a.sil_refine, "xatol": 0.02, "fatol": 1e-5})
        evals += r.nfev
        if r.fun < best[0]:
            best = (float(r.fun),) + placed(r.x, *best[1:])
    dR = np.degrees(Rot.from_matrix(best[2] @ Rw.T).magnitude())
    sil_info = {"views_used": len(subset), "resolution": "960x540", "evaluations": int(evals),
                "start_mean_iou": round(1 - c0, 4), "fitted_mean_iou": round(1 - best[0], 4),
                "rotation_change_deg": round(float(dR), 2), "scale_change": round(float(best[1] / s), 4)}
    s, Rw, tw = best[1], best[2], best[3]

X = (s * (Rw @ P.T)).T + tw
_, dist, _ = trimesh.proximity.closest_point(trimesh.Trimesh(V, F, process=False), X)

rows = []
cen = V.mean(0)
for fr in cams["frames"]:
    n = os.path.basename(fr["image"])
    if n not in img:
        continue
    T = img[n].cam_from_world()
    Rm, tm = np.asarray(T.rotation.matrix()), np.asarray(T.translation)
    R = Rm @ Rw.T                                        # world (mesh frame) to camera
    t = s * tm - R @ tw
    mask = cv2.imread(os.path.join(base, fr["mask"]), 0) > 0
    sil = render(V, F, R, t, f, 0.0)
    dd = contour_dist(sil, mask)
    mmpp = float((R @ cen + t)[2]) / f
    if a.overlay and fr["view"] == cams.get("reference_views", {}).get("front_on"):
        im = cv2.imread(os.path.join(base, fr["image"]))
        for mm, col in ((mask, (0, 0, 255)), (sil > 0, (255, 80, 0))):
            cs, _ = cv2.findContours(mm.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
            cv2.drawContours(im, cs, -1, col, 2)
        cv2.imwrite(a.overlay, im)
    rows.append({"view": fr["view"], "timestamp_s": fr["timestamp_s"], "iou": round(iou(sil, mask), 4),
                 "contour_mean_px": round(float(dd.mean()), 2), "contour_p95_px": round(float(np.percentile(dd, 95)), 2),
                 "contour_mean_mm": round(float(dd.mean() * mmpp), 3), "mm_per_px": round(mmpp, 5),
                 "R": np.round(R, 7).tolist(), "t_mm": np.round(t, 4).tolist()})   # world (mesh frame, mm) to camera
ious = np.array([r["iou"] for r in rows])
out = {"pn": a.pn, "mesh": os.path.basename(a.mesh), "sfm": {"registered": len(rows), "points": int(len(P)),
       "mean_reproj_px": round(float(rec.compute_mean_reprojection_error()), 3), "f_px": round(f, 1), "cx": 960.0,
       "cy": 540.0, "k1": 0.0, "camera_model": cam.model.name},
       "alignment": {"scale_mm_per_sfm_unit": round(float(s), 5), "start_center_rms_mm": round(init_res, 2), "start_focal_ratio": round(float(k_focal), 4), "icp_iters": a.icp_iters, "silhouette_placement": sil_info,
                     "icp_keep": a.keep},
       "points_to_mesh_mm": {"median": round(float(np.median(dist)), 3), "p90": round(float(np.percentile(dist, 90)), 3)},
       "summary": {"iou_mean": round(float(ious.mean()), 4), "iou_median": round(float(np.median(ious)), 4),
                   "iou_min": round(float(ious.min()), 4),
                   "contour_mean_px": round(float(np.mean([r["contour_mean_px"] for r in rows])), 2),
                   "contour_mean_mm": round(float(np.mean([r["contour_mean_mm"] for r in rows])), 3),
                   "contour_p95_px_mean": round(float(np.mean([r["contour_p95_px"] for r in rows])), 2)},
       "reference_views": {k: next(r for r in rows if r["view"] == v) for k, v in cams.get("reference_views", {}).items()},
       "frames": rows}
json.dump(out, open(a.out, "w"), indent=1)
sm = out["summary"]
print(f"{a.pn} {os.path.basename(a.mesh)}: f {f:.0f} px, SfM reproj {out['sfm']['mean_reproj_px']} px, scale {s:.4f}; "
      f"IoU mean {sm['iou_mean']} median {sm['iou_median']} min {sm['iou_min']}; contour {sm['contour_mean_px']} px "
      f"({sm['contour_mean_mm']} mm), p95 {sm['contour_p95_px_mean']} px; points to mesh median "
      f"{out['points_to_mesh_mm']['median']} p90 {out['points_to_mesh_mm']['p90']} mm")
for k, r in out["reference_views"].items():
    print(f"  {k:9s} v{r['view']:02d} IoU {r['iou']} contour {r['contour_mean_px']} / {r['contour_p95_px']} px "
          f"({r['contour_mean_mm']} mm)")

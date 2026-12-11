"""Signed silhouette residuals along each body edge in the calibrated views: the width/length test.

    python recon/side_residuals.py P1 P2 P3 V2_6.5 V2_6.5_vggt_f      # the default when no view is given

Each view was calibrated with the drawing's body (54.0 x 23.238 x 14.738 mm) and shaft. If the real body
were wider (the product sheet says 0.96 in. = 24.4 mm), the model's contour along both long sides would
sit inside the photo's silhouette, the same sign on both sides. The camera fit absorbs most of that, though:
recon/closed_loop_width.py shows that a 24.4 mm body re-fitted with the drawn model reads 23.48 (P1) and
23.43 (V2), not 24.4 (sensitivity 0.221 and 0.155; the control reads 23.225 and 23.249). Divide a reading's
departure from the control by the sensitivity to get the true width. For the length, V2 (f fixed at VGGT's
value) keeps 65 % of a change and P1 (f free) 6.5 %. Residual > 0: model outside the photo.
Writes recon/side_residuals.json.
"""
import sys, json
from pathlib import Path
import numpy as np, yaml
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import camfit as C, contour as K, fit_views as FV
from mesh import load_build, meshes
from scipy.ndimage import map_coordinates
b = load_build()
rep = json.load(open(HERE / "fit_report.json"))
cfgs = yaml.safe_load(open(HERE / "views.yaml"))["views"]
report = {}
for v in sys.argv[1:] or ["P1", "P2", "P3", "V2_6.5", "V2_6.5_vggt_f"]:      # the json is rewritten from these only
    cfg = cfgs[v]; r = rep[v]; p = np.r_[r["rvec"], r["t"], r["f"]]; cx, cy = r["pp"]
    img, mask, roi = FV.load_view(cfg)
    ms = meshes(barrel=cfg.get("barrel", "standard"), fibers=True, markings=False, stub=1.0, tol=0.04, ang=0.25, build=b)
    if cfg.get("hide"): ms = {k: m for k, m in ms.items() if not any(h in k for h in cfg["hide"])}
    Xs, tags, _ = K.sample_contour(K.Contour(ms), ms, p, cx, cy, mask.shape, roi)
    S = K.sdf(mask)
    u, _ = C.project(Xs, p[:3], p[3:6], p[6], cx, cy)
    res = map_coordinates(S, [u[:, 1], u[:, 0]], order=1)
    # local scale px/mm at each sample: project a 1 mm step in X
    u2, _ = C.project(Xs + np.array([1.0, 0, 0]), p[:3], p[3:6], p[6], cx, cy)
    u3, _ = C.project(Xs + np.array([0, 1.0, 0]), p[:3], p[3:6], p[6], cx, cy)
    out = []
    body = np.isin(tags, ["body_housing", "body_cover"])
    groups = {"straight side (X=+6.76)": body & (np.abs(Xs[:, 0] - b.X_STRAIGHT) < 0.7) & (Xs[:, 2] < b.Z_FRONT - 2) & (Xs[:, 2] > b.Z_REAR + 2),
              "chamfered side (X=-16.48)": body & (np.abs(Xs[:, 0] - b.X_CHAMF) < 0.7) & (Xs[:, 2] < b.Z_FRONT - b.v("chamfer_leg") - 1) & (Xs[:, 2] > b.Z_REAR + 2),
              "top edges (Y=+6.63)": body & (np.abs(Xs[:, 1] - b.Y_TOP) < 0.7) & (Xs[:, 0] > b.X_CHAMF + 1) & (Xs[:, 0] < b.X_STRAIGHT - 1),
              "bottom edges (Y=-8.11)": body & (np.abs(Xs[:, 1] - b.Y_BOT) < 0.7) & (Xs[:, 0] > b.X_CHAMF + 1) & (Xs[:, 0] < b.X_STRAIGHT - 1),
              "rear face (Z=-58.49)": body & (np.abs(Xs[:, 2] - b.Z_REAR) < 0.7),
              "front face (Z=-4.49)": body & (np.abs(Xs[:, 2] - b.Z_FRONT) < 0.7) & (Xs[:, 0] > b.X_CHAMF + b.v("chamfer_leg")),
              "shaft": tags == "shaft", "lwd barrel": tags == "lwd47_barrel"}
    print(v)
    report[v] = {}
    for g, sel in groups.items():
        if sel.sum() < 5: continue
        sc = np.linalg.norm(u2[sel] - u[sel], axis=1).mean()
        report[v][g] = {"n": int(sel.sum()), "mean_px": round(float(res[sel].mean()), 2), "median_px": round(float(np.median(res[sel])), 2),
                        "median_mm": round(float(np.median(res[sel]) / sc), 3), "px_per_mm": round(float(sc), 2)}
        print("   %-28s n %4d  signed residual %+5.2f px (median %+5.2f)  ~%+5.2f mm at %.1f px/mm" % (g, sel.sum(), res[sel].mean(), np.median(res[sel]), np.median(res[sel]) / sc, sc))
    s_ = report[v].get("straight side (X=+6.76)"); c_ = report[v].get("chamfered side (X=-16.48)")
    if s_ and c_:
        report[v]["width_mm"] = round(b.v("body_w") - (s_["median_mm"] + c_["median_mm"]), 3)
    r_ = report[v].get("rear face (Z=-58.49)"); f_ = report[v].get("front face (Z=-4.49)")
    if r_ and f_:
        report[v]["length_mm"] = round(b.v("body_len") - (r_["median_mm"] + f_["median_mm"]), 3)
json.dump(report, open(HERE / "side_residuals.json", "w"), indent=1)

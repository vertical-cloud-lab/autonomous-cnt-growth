"""Closed-loop test of the width test (recon/side_residuals.py).

    python recon/closed_loop_width.py 23.238 P1     # control: the drawn width
    python recon/closed_loop_width.py 24.4 P1       # the product sheet's 0.96 in.
    python recon/closed_loop_width.py --all         # P1 and V2_6.5_vggt_f, both widths and both lengths -> recon/closed_loop_width.json
    python recon/closed_loop_width.py 57.2 P1 body_len   # the same for the body's length (54.00 drawn, 57.2 on the sheet)

A body w_true wide is rasterized through the view's fitted camera (3x supersampled, so the mask has
anti-aliased edges), with keypoints projected from the same model. The camera is then re-fitted from
scratch with the drawn model, exactly as for the photograph, and the signed side residuals give the width
the method reports. Reported minus drawn, divided by true minus drawn, is the test's sensitivity: the part of
a real width change that survives the camera re-fit.
"""
import sys, json, copy, subprocess
from pathlib import Path
import numpy as np, yaml
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import camfit as C, contour as K, fit_views as FV
from mesh import load_build, meshes
from scipy.ndimage import map_coordinates
if sys.argv[1] == "--all":
    out = {"runs": [], "sensitivity": {}, "length": {"runs": [], "sensitivity": {}}}
    for param, (drawn, sheet), key, tgt in (("body_w", (23.238, 24.4), "width_reported_mm", out),
                                            ("body_len", (54.0, 57.2), "length_reported_mm", out["length"])):
        for view in ("P1", "V2_6.5_vggt_f"):
            got = {}
            for w in (drawn, sheet):
                subprocess.run([sys.executable, __file__, str(w), view, param], check=True)
                got[w] = json.load(open(f"/tmp/work-orp/closed/{'width' if param == 'body_w' else param}_{view}_{w}.json"))
                tgt["runs"].append(got[w])
            tgt["sensitivity"][view] = round((got[sheet][key] - got[drawn][key]) / (sheet - drawn), 3)
    json.dump(out, open(HERE / "closed_loop_width.json", "w"), indent=1)
    print(json.dumps({"width": out["sensitivity"], "length": out["length"]["sensitivity"]})); sys.exit(0)
w_true = float(sys.argv[1]); VIEW = sys.argv[2] if len(sys.argv) > 2 else "P1"; PARAM = sys.argv[3] if len(sys.argv) > 3 else "body_w"
rep = json.load(open(HERE / "fit_report.json"))[VIEW]
p0 = np.r_[rep["rvec"], rep["t"], rep["f"]]; cx, cy = rep["pp"]
cfg0 = yaml.safe_load(open(HERE / "views.yaml"))["views"][VIEW]
W, H = rep["size"]
# truth: same parts as the P1 fit sees (plugs hidden, stub 1)
bt = load_build(); bt.set_params(**{PARAM: w_true})
mt = meshes(barrel="standard", fibers=True, markings=False, stub=1.0, tol=0.03, ang=0.25, build=bt)
mt = {k: m for k, m in mt.items() if not any(h in k for h in cfg0.get("hide", []))}
# supersampled raster -> anti-aliased mask
ss = 3
m3 = C.rasterize(mt, p0[:3], p0[3:6], p0[6] * ss, cx * ss + (ss - 1) / 2, cy * ss + (ss - 1) / 2, (H * ss, W * ss))
m = m3.reshape(H, ss, W, ss).mean((1, 3))
Image.fromarray((m * 255).astype(np.uint8)).save(f"/tmp/views/SYN_{VIEW}_{PARAM}{w_true}_mask.png")
P = FV.named_points(bt)
kp = {k: C.project(np.array([P[k]]), p0[:3], p0[3:6], p0[6], cx, cy)[0][0].tolist() for k in cfg0["keypoints"] if k in P}
cfg = copy.deepcopy(cfg0); cfg["mask"] = f"/tmp/views/SYN_{VIEW}_{PARAM}{w_true}_mask.png"; cfg["keypoints"] = kp; cfg.pop("exclude", None)
b = load_build()   # the drawn model
r = FV.fit(f"SYN_{VIEW}_{PARAM}{w_true}", cfg, b, cache={})
p = np.r_[r["rvec"], r["t"], r["f"]]
img, mask, roi = FV.load_view(cfg)
ms = meshes(barrel="standard", fibers=True, markings=False, stub=1.0, tol=0.04, ang=0.25, build=b)
ms = {k: mm for k, mm in ms.items() if not any(h in k for h in cfg.get("hide", []))}
Xs, tags, _ = K.sample_contour(K.Contour(ms), ms, p, cx, cy, mask.shape, roi)
S = K.sdf(mask)
u, _ = C.project(Xs, p[:3], p[3:6], p[6], cx, cy)
res = map_coordinates(S, [u[:, 1], u[:, 0]], order=1)
u2, _ = C.project(Xs + np.array([1.0, 0, 0]), p[:3], p[3:6], p[6], cx, cy)
body = np.isin(tags, ["body_housing", "body_cover"])
gs = {"straight": body & (np.abs(Xs[:, 0] - b.X_STRAIGHT) < 0.7) & (Xs[:, 2] < b.Z_FRONT - 2) & (Xs[:, 2] > b.Z_REAR + 2),
      "chamfered": body & (np.abs(Xs[:, 0] - b.X_CHAMF) < 0.7) & (Xs[:, 2] < b.Z_FRONT - b.v("chamfer_leg") - 1) & (Xs[:, 2] > b.Z_REAR + 2),
      "shaft": tags == "shaft",
      "rear": body & (np.abs(Xs[:, 2] - b.Z_REAR) < 0.7),
      "front": body & (np.abs(Xs[:, 2] - b.Z_FRONT) < 0.7) & (Xs[:, 0] > b.X_CHAMF + b.v("chamfer_leg"))}
out = {"view": VIEW, "param": PARAM, "w_true": w_true, "fit_f": round(r["f"], 1), "fit_iou": r["iou"], "fit_boundary_mean_px": r["boundary_mean_px"], "kp_rms_after_px": r.get("kp_rms_after_px")}
for g, sel in gs.items():
    if sel.sum() < 5:
        continue
    sc = np.linalg.norm(u2[sel] - u[sel], axis=1).mean()
    out[g + "_median_mm"] = round(float(np.median(res[sel]) / sc), 3)
out["width_reported_mm"] = round(b.v("body_w") - (out["straight_median_mm"] + out["chamfered_median_mm"]), 3)
if "rear_median_mm" in out and "front_median_mm" in out:
    out["length_reported_mm"] = round(b.v("body_len") - (out["rear_median_mm"] + out["front_median_mm"]), 3)
print(json.dumps(out))
Path("/tmp/work-orp/closed").mkdir(parents=True, exist_ok=True)
json.dump(out, open(f"/tmp/work-orp/closed/{'width' if PARAM == 'body_w' else PARAM}_{VIEW}_{w_true}.json", "w"))

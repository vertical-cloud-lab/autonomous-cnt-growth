"""Clamp opening (groove lip diameter) from the turntable photos, through the independent cameras.

For each candidate lip radius the clamp is rebuilt (_kf.CLAMP[size]["lip_r"]), meshed (0.02 mm chord), turned into
Lesker's frame (score_vs_cad.py's known turn) and drawn through the 32 SfM cameras placed for the as-built model
(independent_ours.json, per-view R and t). In each view the see-through hole (inside the outer outline, outside the
silhouette) is compared with the photo's hole from the SAM 2.1 mask: area and IoU. QF16-075-C, whose lip Lesker's
detailed CAD pins, is the control for mask bias.

    PN=QF25-100-C python scan_lip.py <pn>/independent_ours.json 15.3,15.6,15.9,16.2,16.5,16.8,17.1 out.json <views dir>
"""
import json, math, os, sys, time
from pathlib import Path
import numpy as np, trimesh, cv2
LIB = str(Path(__file__).resolve().parents[3])
sys.path.insert(0, LIB); sys.path.insert(0, LIB + "/kurt-j-lesker")
sys.path.insert(0, LIB + "/kurt-j-lesker/kf_recon/video/scripts")
import _kf as kf
import _viewfit as vf
from camlib import render
PN = os.environ.get("PN", "QF25-100-C")
SIZE = {"QF25-100-C": "KF25", "QF16-075-C": "KF16"}[PN]
BASE = sys.argv[4]                                   # the clip folder with masks/ (not committed)
J = json.load(open(sys.argv[1]))                    # independent_ours.json with per-view cameras
f = J["sfm"]["f_px"]
cams = json.load(open(f"{LIB}/kurt-j-lesker/kf_recon/video/{PN}/cameras.json"))
mask_of = {fr["view"]: fr["mask"] for fr in cams["frames"]}
R0 = np.eye(3)
for ax, ang in {"KF25": [((0, 0, 1), 90), ((1, 0, 0), 90)], "KF16": [((0, 0, 1), 90)]}[SIZE]:
    R0 = trimesh.transformations.rotation_matrix(math.radians(ang), ax)[:3, :3] @ R0

def holes(m):
    m = (m > 0).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    filled = np.zeros_like(m); cv2.drawContours(filled, cs, -1, 1, -1)
    h = (filled > 0) & (m == 0)
    n, lab, st, _ = cv2.connectedComponentsWithStats(h.astype(np.uint8), 8)
    if n <= 1:
        return np.zeros_like(h)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))  # the largest hole: the clamp's opening
    return lab == k

MASKDIR = os.environ.get("MASKDIR")                 # another mask set (vNN.png) instead of cameras.json's
masks = {r["view"]: cv2.imread(os.path.join(MASKDIR, f"v{r['view']:02d}.png") if MASKDIR else
                               os.path.join(BASE, mask_of[r["view"]]), 0) > 0 for r in J["frames"]}
mh = {v: holes(m) for v, m in masks.items()}
out = {"candidates": []}
lips = [float(x) for x in sys.argv[2].split(",")]
orig = kf.CLAMP[SIZE]["lip_r"]
for lip in lips:
    t0 = time.time()
    kf.CLAMP[SIZE]["lip_r"] = lip
    v, tr = vf.mesh(kf.clamp(SIZE), tol=0.02, ang=0.1)
    V = np.asarray(v) @ R0.T
    F = np.asarray(tr)
    rows = []
    for r in J["frames"]:
        R, t = np.array(r["R"]), np.array(r["t_mm"])
        sil = render(V, F, R, t, f, 0.0) > 0
        h = holes(sil); hm = mh[r["view"]]
        inter, uni = (h & hm).sum(), (h | hm).sum()
        sil_iou = (sil & masks[r["view"]]).sum() / max((sil | masks[r["view"]]).sum(), 1)
        rows.append({"view": r["view"], "hole_px_model": int(h.sum()), "hole_px_photo": int(hm.sum()),
                     "hole_iou": round(float(inter / uni), 4) if uni else None, "iou": round(float(sil_iou), 4)})
    out["candidates"].append({"lip_r": lip, "rows": rows, "s": round(time.time() - t0, 1)})
    ok = [x for x in rows if x["hole_px_photo"] > 2000 and x["hole_px_model"] > 0]
    print(f"lip_r {lip:.2f}: views with a hole {len(ok)}, mean hole IoU {np.mean([x['hole_iou'] for x in ok]):.4f}, "
          f"area model/photo {np.median([x['hole_px_model'] / x['hole_px_photo'] for x in ok]):.4f}, "
          f"mean IoU {np.mean([x['iou'] for x in rows]):.4f} ({time.time() - t0:.0f} s)", flush=True)
kf.CLAMP[SIZE]["lip_r"] = orig
json.dump(out, open(sys.argv[3], "w"))

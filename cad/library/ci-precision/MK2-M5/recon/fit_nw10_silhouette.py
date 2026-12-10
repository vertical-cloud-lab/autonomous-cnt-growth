"""NW10 port depth from its silhouette in P1.

The flange's image position is fixed, but its depth along the camera ray is loose: the back-projection from the
flange's apparent width (measure_p1.py) and the arc fit (scale_from_hangdowns.py) land 33 mm apart on one ray. Here
the port (published 30 mm flange OD) is moved along that ray and its projected silhouette, less the +X fitting in
front of it, is compared with SAM 2.1's mask of the port (sam_masks.py). The depth t, the tube radius and the rim
thickness are chosen by IoU on a grid, subject to the flange clearing the +X fitting's body (the fitting hides the
flange's right side, so it is in front; both are measured in the same camera). Writes results/nw10_silhouette.json.

    python fit_nw10_silhouette.py /tmp/work/mesh /tmp/work/sam"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fitlib import Cam  # noqa: E402

R_FLANGE = 15.0   # published: NW10 / KF10 flange, 30 mm OD
BOX = (1498, 718, 1622, 832)


def revolve(profile, n=72):
    """Triangles of the surface of revolution of an (r, z) polyline about the local Z axis."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V, F = [], []
    for i, (r, z) in enumerate(profile):
        V += [(r * np.cos(t), r * np.sin(t), z) for t in a]
    for i in range(len(profile) - 1):
        for j in range(n):
            p, q = i * n + j, i * n + (j + 1) % n
            F += [(p, q, p + n), (q, q + n, p + n)]
    # caps
    return np.array(V), np.array(F)


def nw10_profile(z_top, r_tube, rim):
    return [(10.0, 0.0), (10.0, -3.0), (r_tube, -3.0), (r_tube, z_top + 4.2), (8.6, z_top + 4.2),
            (R_FLANGE, z_top), (R_FLANGE, z_top - rim), (0.01, z_top - rim)]


def raster(cam, V, F, k, shape):
    m = np.zeros(shape, np.uint8)
    uv = cam.project(np.asarray(V) / k)
    for t in np.round(uv[F] * 8).astype(np.int32):
        cv2.fillConvexPoly(m, t, 1, shift=3)
    return m


def main(mesh_dir: str, sam_dir: str) -> None:
    J = json.loads((HERE / "results/joint_disbal.json").read_text())
    S = json.loads((HERE / "results/scale.json").read_text())
    P = json.loads((HERE / "results/p1_features.json").read_text())
    k, C = S["k"], J["P1_camera"]
    cam = Cam(C["f"], C["cx"], C["cy"], C["rvec"], C["tvec"])
    A = np.array(P["nw10_flange_top_center"])                      # back-projection
    nw = S["nw10"]
    B = np.array([nw["xv"], nw["yv"], nw["zv_top"]])               # arc fit
    H, W = 1127, 1881
    z = np.load(Path(mesh_dir) / "mk2m5_covered.npz")
    occ = np.zeros((H, W), np.uint8)
    for part in ("fittings", "dogs", "orings_black", "oring_green"):
        occ |= raster(cam, z[f"{part}__v"], z[f"{part}__f"], k, (H, W))
    sam = np.load(Path(sam_dir) / "P1_nw10_mask.npy").astype(np.uint8)
    x0, y0, x1, y1 = BOX
    box = np.zeros((H, W), np.uint8)
    box[y0:y1, x0:x1] = 1
    target = sam & box
    best, grid = None, []
    for t in np.arange(-0.6, 1.61, 0.04):
        c = A + t * (B - A)
        for r_tube in (6.0, 6.35, 6.66, 7.0, 7.5):
            for rim in (2.5, 3.28, 4.0, 5.0):
                V, F = revolve(nw10_profile(c[2], r_tube, rim))
                V = V + [c[0], c[1], 0.0]
                m = raster(cam, V, F, k, (H, W)) & (1 - occ) & box
                iou = (m & target).sum() / max(1, (m | target).sum())
                grid.append((float(t), r_tube, rim, float(iou)))
                if best is None or iou > best[3]:
                    best = (float(t), r_tube, rim, float(iou), c.tolist())
    g = np.array([row[:4] for row in grid])
    # clearance from the +X fitting (axis at (xb + 40, yb); body radius R_cyl down to the O-ring, R_or across it)
    f = S["fittings"]
    fx, fy = f["xb"] + 40.0, f["yb"]

    def clears(t, rim):
        c = A + t * (B - A)
        zt, zb = c[2], c[2] - rim
        r_fit = f["R_cyl"] if zb > f["z_ot"] else max(f["R_cyl"], f["R_or"])
        if zt < f["z_ob"] or zb > f["z_j"]:
            return True
        return np.hypot(c[0] - fx, c[1] - fy) > R_FLANGE + r_fit + 0.3
    ok = [row for row in grid if clears(row[0], row[2])]
    cb = max(ok, key=lambda row: row[3])
    c = A + cb[0] * (B - A)
    best_free = best
    best = (cb[0], cb[1], cb[2], cb[3], c.tolist())
    # spread: the range of t within 0.01 IoU of the best
    near = g[g[:, 3] > best[3] - 0.01]
    out = {"ray_from": A.round(2).tolist(), "ray_to": B.round(2).tolist(),
           "unconstrained": {"t": round(best_free[0], 3), "iou": round(best_free[3], 4),
                             "flange_top_center": [round(v, 2) for v in best_free[4]],
                             "note": "this position would put the flange inside the +X fitting's body"},
           "t_best": round(best[0], 3),
           "r_tube": best[1], "rim": best[2], "iou": round(best[3], 4),
           "flange_top_center": [round(v, 2) for v in best[4]],
           "t_range_within_0.01_iou": [round(float(near[:, 0].min()), 3), round(float(near[:, 0].max()), 3)],
           "mm_per_t": round(float(np.linalg.norm(B - A)), 2)}
    print(json.dumps(out, indent=1))
    (HERE / "results/nw10_silhouette.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])

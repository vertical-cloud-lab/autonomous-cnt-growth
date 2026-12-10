#!/usr/bin/env python3
"""Validate the Alicat MC reconstruction against calibrated product photos.

For each view in views.json: fit a pinhole camera (focal length, pose and principal point free, zero
distortion) to the model with its shape fixed, using the view's keypoints (display corners, key centers,
port center, read from the photo) and its silhouette (the photo's alpha channel or white background,
compared by signed distance with the projected model). Then report the per-keypoint reprojection error, the
silhouette rms and the IoU of the full mesh silhouette against the photo's mask.

The photos are third-party: pass the folder holding them; they and the overlays stay outside the repo.

  python _validate.py views.json --images /tmp/src --out /tmp/val --json validation.json [--model other_mc.py]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

import cadquery as cq
import cv2
import numpy as np
import shapely
import trimesh
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from shapely.geometry import MultiPoint
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent


def load_model(path: Path):
    spec = importlib.util.spec_from_file_location("mcmodel", path)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(m)
    return m


def mesh_of(shape, tol=0.03) -> trimesh.Trimesh:
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "m.stl"
        cq.exporters.export(cq.Workplane().add(shape), str(f), tolerance=tol, angularTolerance=0.1)
        return trimesh.load(str(f))


def model_geometry(M, exclude=(), overrides=None):
    """(convex pieces as 3-D point arrays, all triangles as (n, 3, 3)) for the model module M."""
    for k, v in (overrides or {}).items():
        setattr(M, k, v)
    if hasattr(M, "parts"):
        parts = [(n, s) for n, s, _ in M.parts() if n not in exclude and "paint" not in n]
    else:                                   # older single-solid models
        parts = [("body", M.build().val())]
    pieces, tris = [], []
    for name, s in parts:
        m = mesh_of(s)
        tris.append(m.triangles)
        V = m.vertices
        if name.startswith("flow body") and hasattr(M, "Z_SEAM"):
            groups = [V[V[:, 2] <= M.Z_SEAM + 0.3], V[V[:, 2] >= M.Z_SEAM - 0.3]]
        elif name.startswith("housing") and hasattr(M, "DOME"):
            groups = [V[V[:, 0] <= M.W + 1e-3], V[V[:, 0] >= M.W - 0.06]]
        elif name.startswith("DB-9") and hasattr(M, "DB9_X"):
            dx = V[:, 0] - M.DB9_X
            groups = [V[V[:, 2] <= M.H + M.DB9_FLANGE[2] + 1e-3], V[(np.abs(dx) < 9.5) & (V[:, 2] >= M.H + 0.5)],
                      V[(dx > 9.5) & (V[:, 2] >= M.H + 0.5)], V[(dx < -9.5) & (V[:, 2] >= M.H + 0.5)]]
        elif name == "keys":
            groups = [V]
        elif name == "body":                # old model: split by height bands and x
            groups = [V[V[:, 2] <= 15.0], V[(V[:, 2] >= 14.0) & (V[:, 0] >= 30.0) & (V[:, 2] <= M.H + 0.01)],
                      V[(V[:, 0] <= 31.0) & (V[:, 2] >= 14.0)], V[V[:, 2] >= M.H - 0.01]]
        else:
            groups = [V]
        for g in groups:
            if len(g) >= 4:
                try:
                    pieces.append(g[ConvexHull(g).vertices])
                except Exception:
                    pieces.append(g)
    return pieces, np.concatenate(tris)


def project(X, cam):
    f, rv, tv, cx, cy = cam
    R, _ = cv2.Rodrigues(np.asarray(rv, float))
    Xc = X @ R.T + tv
    return np.c_[f * Xc[:, 0] / Xc[:, 2] + cx, f * Xc[:, 1] / Xc[:, 2] + cy]


def keypoints_3d(M) -> dict:
    """Model coordinates of the features read in the photos."""
    P = {}
    if hasattr(M, "DISP"):
        x0, x1, z0, z1, _ = M.DISP
        for kx, ky in (("disp_tl", (x0, z1)), ("disp_tr", (x1, z1)), ("disp_br", (x1, z0)), ("disp_bl", (x0, z0))):
            P[kx] = (ky[0], 0.0, ky[1])
        for r, zb in (("b", M.KEY_Z0[0]), ("t", M.KEY_Z0[1])):
            for i, xl in enumerate(M.KEY_X0):
                P[f"btn_{r}{i + 1}"] = (xl + M.KEY_OUT[0] / 2, -0.1, zb + M.KEY_OUT[1] / 2)
    else:                                   # old model: its display window and key boxes
        for kx, ky in (("disp_tl", (39.1, 87.0)), ("disp_tr", (83.4, 87.0)), ("disp_br", (83.4, 53.1)), ("disp_bl", (39.1, 53.1))):
            P[kx] = (ky[0], 0.0, ky[1])
        for r, z in (("b", 43.6 + 4.0), ("t", 89.3 + 4.0)):
            for i, x in enumerate((40.0, 54.3, 68.6)):
                P[f"btn_{r}{i + 1}"] = (x + 5.75, 0.0, z)
    P["port_in"] = (0.0, M.PORT_Y, M.PORT_Z)
    P["port_out"] = (M.W, M.PORT_Y, M.PORT_Z)
    return {k: np.array(v, float) for k, v in P.items()}


def observed_mask(img, spec: str, images: Path) -> np.ndarray:
    if spec.startswith("alpha:"):
        return (cv2.imread(str(images / spec.split(":", 1)[1]), cv2.IMREAD_GRAYSCALE) > 127).astype(np.uint8)
    thr = int(spec.split(":")[1]) if ":" in spec else 246
    bg = np.all(img >= thr, axis=2).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(bg, 4)
    border = [b for b in np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]) if b != 0 and bg[lab == b].any()]
    obj = (~np.isin(lab, border)).astype(np.uint8)
    obj = cv2.morphologyEx(obj, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(obj, 8)
    return (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)


def fit_view(M, view: dict, images: Path, out: Path | None) -> dict:
    img = cv2.imread(str(images / view["file"]))
    Hh, Ww = img.shape[:2]
    obj = observed_mask(img, view["mask"], images)
    ign = [tuple(map(float, r)) for r in view.get("ignore", [])]

    def in_ign(x, y):
        m = np.zeros(len(x), bool)
        for x0, y0, x1, y1 in ign:
            m |= (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
        return m
    sdf = (cv2.distanceTransform((1 - obj).astype(np.uint8), cv2.DIST_L2, 5)
           - cv2.distanceTransform(obj, cv2.DIST_L2, 5)).astype(np.float64)
    cnts, _ = cv2.findContours(obj, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    oc = max(cnts, key=len).reshape(-1, 2).astype(float)
    oc = oc[~in_ign(oc[:, 0], oc[:, 1])]
    oc = oc[np.linspace(0, len(oc) - 1, min(700, len(oc))).astype(int)]
    pieces, tris = model_geometry(M, view.get("exclude_parts", []), view.get("overrides"))
    P3 = keypoints_3d(M)
    kp = {k: v for k, v in view["kp"].items() if k in P3}
    names = list(kp)
    X = np.array([P3[n] for n in names])
    x = np.array([kp[n] for n in names], float)
    sig = view.get("kp_sigma", 1.5)
    w_sil = view.get("w_sil", 0.4)

    def poly(cam):
        return unary_union([MultiPoint(project(p, cam)).convex_hull for p in pieces])

    def res(z):
        cam = (z[0], z[1:4], z[4:7], z[7], z[8])
        r1 = ((project(X, cam) - x) / sig).ravel()
        pg = poly(cam)
        ext = pg.exterior if pg.geom_type == "Polygon" else max(pg.geoms, key=lambda g: g.area).exterior
        s = np.linspace(0, ext.length, 700, endpoint=False)
        pts = np.array([ext.interpolate(t).coords[0] for t in s])
        keep = ~in_ign(pts[:, 0], pts[:, 1])
        d1 = map_coordinates(sdf, [pts[:, 1], pts[:, 0]], order=1, mode="nearest") * keep
        P2 = shapely.points(oc)
        d2 = shapely.distance(P2, ext)
        d2 = np.where(shapely.contains(pg, P2), -d2, d2)
        pri = [(z[7] - Ww / 2) / (0.35 * Ww), (z[8] - Hh / 2) / (0.35 * Hh)]
        return np.r_[r1, w_sil * d1, w_sil * d2, pri]

    best = None                             # init: PnP over a focal-length scan, principal point at the center
    for f in np.geomspace(0.6 * Ww, 25 * Ww, 60):
        K = np.array([[f, 0, Ww / 2], [0, f, Hh / 2], [0, 0, 1]])
        try:
            ok, rv, tv = cv2.solvePnP(X, x, K, None, flags=cv2.SOLVEPNP_SQPNP)
        except cv2.error:                   # degenerate at very long focal lengths
            continue
        if not ok:
            continue
        rv, tv = cv2.solvePnPRefineLM(X, x, K, None, rv, tv)
        e = np.sqrt(np.mean(np.sum((cv2.projectPoints(X, rv, tv, K, None)[0].reshape(-1, 2) - x) ** 2, 1)))
        if best is None or e < best[0]:
            best = (e, f, rv.ravel(), tv.ravel())
    z0 = np.r_[best[1], best[2], best[3], Ww / 2, Hh / 2]
    sol = least_squares(res, z0, method="trf", x_scale=np.r_[2.0, [5e-4] * 3, [0.05] * 3, 1.0, 1.0],
                        max_nfev=4000, loss="soft_l1", f_scale=2.0)
    z = sol.x
    cam = (z[0], z[1:4], z[4:7], z[7], z[8])
    dof = max(1, len(sol.fun) - len(z))
    try:
        sd = np.sqrt(np.diag(np.linalg.pinv(sol.jac.T @ sol.jac) * np.sum(sol.fun ** 2) / dof))
    except Exception:
        sd = np.full(len(z), np.nan)
    e = np.hypot(*(project(X, cam) - x).T)
    r = res(z)
    sil = r[2 * len(names):-2] / w_sil
    # exact silhouette: every mesh triangle rasterized (1/16 px subpixel)
    m = np.zeros((Hh, Ww), np.uint8)
    T = np.round(project(tris.reshape(-1, 3), cam).reshape(-1, 3, 2) * 16).astype(np.int32)
    for t in T:                             # one by one: fillPoly on many contours is even-odd
        cv2.fillConvexPoly(m, t, 1, shift=4)
    valid = np.ones((Hh, Ww), bool)
    for x0, y0, x1, y1 in ign:
        valid[int(y0):int(y1), int(x0):int(x1)] = False
    mb, o = m.astype(bool), obj.astype(bool)
    iou = float((mb & o & valid).sum() / max(1, ((mb | o) & valid).sum()))
    R, _ = cv2.Rodrigues(np.asarray(cam[1]))
    out_d = {"id": view["id"], "image_px": [Ww, Hh], "f_px": round(float(z[0]), 1), "f_sd_px": round(float(sd[0]), 1),
             "principal_point_px": [round(float(z[7]), 1), round(float(z[8]), 1)],
             "camera_distance_mm": round(float(np.linalg.norm(-R.T @ np.asarray(cam[2]) - np.array([45.5, 13.35, 52]))), 1),
             "kp_rms_px": round(float(np.sqrt(np.mean(e ** 2))), 2), "kp_max_px": round(float(e.max()), 2),
             "kp_px": {n: round(float(v), 2) for n, v in zip(names, e)},
             "sil_rms_px": round(float(np.sqrt(np.mean(sil ** 2))), 2), "sil_median_px": round(float(np.median(np.abs(sil))), 2),
             "iou": round(iou, 4), "n_kp": len(names), "nfev": int(sol.nfev),
             "excluded": view.get("exclude_parts", []), "overrides": view.get("overrides", {}),
             "ignored_px": [list(map(int, r)) for r in ign]}
    if out:
        ov = img.copy()
        edge = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(bool)
        ov[edge] = (0, 0, 255)
        oe = cv2.morphologyEx(obj, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(bool)
        ov[oe & ~edge] = (255, 160, 0)
        for (u, v), (pu, pv) in zip(x, project(X, cam)):
            cv2.circle(ov, (int(round(u)), int(round(v))), 3, (0, 200, 0), 1)
            cv2.drawMarker(ov, (int(round(pu)), int(round(pv))), (0, 0, 255), cv2.MARKER_CROSS, 6, 1)
        for x0, y0, x1, y1 in ign:
            cv2.rectangle(ov, (int(x0), int(y0)), (int(x1), int(y1)), (128, 128, 128), 1)
        cv2.imwrite(str(out / f"val_{view['id']}.png"), ov)
        cv2.imwrite(str(out / f"val_{view['id']}_mask.png"), m * 255)
    out_d["camera"] = {"rvec": [float(v) for v in cam[1]], "tvec_mm": [float(v) for v in cam[2]]}
    return out_d


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("views", type=Path)
    ap.add_argument("--images", type=Path, required=True)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--model", type=Path, default=HERE / "_mc.py")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
    views = json.loads(a.views.read_text())["views"]
    results = []
    for v in views:
        if a.only and v["id"] not in a.only:
            continue
        M = load_model(a.model)          # fresh module per view (views may override parameters)
        r = fit_view(M, v, a.images, a.out)
        results.append(r)
        print(json.dumps({k: r[k] for k in ("id", "f_px", "f_sd_px", "principal_point_px", "camera_distance_mm", "kp_rms_px",
                                            "kp_max_px", "sil_rms_px", "sil_median_px", "iou", "n_kp")}))
    if a.json:
        a.json.write_text(json.dumps({"model": str(a.model.name), "views": results}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Per-view validation of the DMA 850 model against TA's own CAD images: silhouette IoU, chamfer
distance and landmark reprojection error, with the camera each view needs.

Neither image is committed (part.yaml cites both); pass them in:
  front  frame of S4 (youtu.be/egR8QpDcZOg) at 0:33.8, TA's CAD wireframe from the front, any size
         (resized to 1280 x 720). Camera: fidelity.py's orthographic fit to 8 landmarks.
  ghost  S3 DMA850_Left-Ghost_CAD.jpg, 1414 x 1800, TA's 3/4 render. It is perspective and cropped, so
         the camera is a pinhole aimed at the instrument with a free principal point (az, el, distance,
         roll, f, cx, cy), fitted to the silhouette and the six "fit" landmarks only; the knob, gas
         fitting, panel, power button and screen landmarks stay independent tests. Multi-start Powell
         at quarter resolution, then scored at full resolution.

Silhouettes: the wireframe's lines are thresholded against a blurred background, closed and filled;
the render's white background is flood-filled from the corners (threshold 235) and holes are filled
(the screen is see-through in TA's ghosted render). The model is tessellated from build.py (closed,
3-point clamp, no specimen); the perforated rear panel is skipped (hidden in both views).

    python validate_views.py --front /tmp/f_33.8.png --ghost /tmp/ghost.jpg --out /tmp/val
    python validate_views.py ... --depths 360,400,430,470,520,580    # refit the 3/4 camera per body depth

The --depths sweep moves every vertex of the body shell, feet and rear fittings behind y = 345 mm by
D - p.depth, which stretches the body without touching the furnace. The best fitted GHOST_CAMERA goes
into fidelity.py by hand (printed at the end). Writes <out>/validate_views.json and diff images
(gray both, red model only, blue TA only); keep the images out of the repo (they trace TA's image).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build as B  # noqa: E402
import fidelity as F  # noqa: E402

SKIP = {"rear_panel", "rear_heat_sink", "rear_label_plate", "rear_connectors"}
STRETCH = {"body_shell", "feet", "rear_gas_fittings", "rear_gas_collets", "moisture_guard", "furnace_cable_clamp"}
Y0 = 345.0                      # vertices behind this move with the depth sweep
TARGET = np.array([0.0, 235.0, 270.0])
GHOST_SIZE = (1414, 1800)
FRONT_SIZE = (1280, 720)
WORK = 0.25                     # 3/4 fit resolution


# ---------------------------------------------------------------- geometry
def mesh(p: B.P) -> dict:
    parts = B.build_parts(p, state="closed", clamp="3pb", specimen=False)
    out = {}
    for k, v in parts.items():
        if k.startswith("_") or k in SKIP:
            continue
        vs, ts = v.shape.tessellate(0.5, 0.3)
        out[k] = (np.array([[q.x, q.y, q.z] for q in vs]), np.array(ts, int))
    return out


def project(X, rv, t, f, cx, cy):
    R, _ = cv2.Rodrigues(np.asarray(rv, float).reshape(3, 1))
    Xc = np.asarray(X, float) @ R.T + t
    return np.column_stack([f * Xc[:, 0] / Xc[:, 2] + cx, f * Xc[:, 1] / Xc[:, 2] + cy]), Xc[:, 2]


def render(m: dict, cam, W: int, H: int, dy: float = 0.0):
    rv, t, f, cx, cy = cam
    img = np.zeros((H, W), np.uint8)
    for n, (V, T) in m.items():
        V2 = V
        if dy and n in STRETCH:
            V2 = V.copy()
            V2[V2[:, 1] > Y0, 1] += dy
        uv, z = project(V2, rv, t, f, cx, cy)
        if np.any(z <= 0):
            return None
        P = np.round(uv * 16).astype(np.int32)[T]
        for tri in P:
            cv2.fillConvexPoly(img, tri, 1, cv2.LINE_8, 4)
    return img.astype(bool)


def boundary(mk):
    return mk & ~cv2.erode(mk.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)


def contour_pts(mk, n=500):
    cs, _ = cv2.findContours(mk.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=len)[:, 0, :].astype(float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    s = np.linspace(0, d[-1], n, endpoint=False)
    return np.column_stack([np.interp(s, d, c[:, 0]), np.interp(s, d, c[:, 1])])


def fill_holes(mk):
    h, w = mk.shape
    f = mk.astype(np.uint8).copy()
    cv2.floodFill(f, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 2)
    return f != 2


def largest(mk):
    n, lab, st, _ = cv2.connectedComponentsWithStats(mk.astype(np.uint8))
    return lab == (1 + np.argmax(st[1:, cv2.CC_STAT_AREA]))


def iou(a, b):
    return float((a & b).sum()) / max(1.0, float((a | b).sum()))


def chamfer(a, b):
    ea, eb = boundary(a), boundary(b)
    da, db = distance_transform_edt(~ea), distance_transform_edt(~eb)
    return float(np.mean(np.concatenate([db[ea], da[eb]])))


# ---------------------------------------------------------------- silhouettes of TA's images
def front_silhouette(path: Path):
    im = cv2.resize(cv2.imread(str(path)), FRONT_SIZE, interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.int16)
    lines = ((g - cv2.GaussianBlur(g, (0, 0), 25)) > 18).astype(np.uint8)
    lines = cv2.dilate(lines, np.ones((5, 5), np.uint8))
    h, w = lines.shape
    ff = lines.copy()
    cv2.floodFill(ff, np.zeros((h + 2, w + 2), np.uint8), (5, 5), 2)
    obj = cv2.erode((ff != 2).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    return largest(obj)


def ghost_silhouette(path: Path):
    im = cv2.imread(str(path))
    if (im.shape[1], im.shape[0]) != GHOST_SIZE:
        raise SystemExit(f"ghost: expected {GHOST_SIZE}, got {im.shape[1]} x {im.shape[0]}")
    bg = (im.min(axis=2) >= 235).astype(np.uint8)
    h, w = bg.shape
    ff = np.zeros((h + 2, w + 2), np.uint8)
    for seed in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if bg[seed[1], seed[0]] == 1:
            cv2.floodFill(bg, ff, seed, 2)
    obj = cv2.morphologyEx((bg != 2).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return fill_holes(largest(obj))


# ---------------------------------------------------------------- cameras
def lookat_cam(q):
    """q = (az deg, el deg, distance mm, roll deg, f px, cx, cy); camera aimed at TARGET."""
    az, el, d, roll, f, cx, cy = q
    a, e = math.radians(az), math.radians(el)
    C = TARGET + d * np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])
    fwd = (TARGET - C) / d
    r = np.cross(fwd, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    dn = np.cross(fwd, r)
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    R = np.vstack([cr * r + sr * dn, -sr * r + cr * dn, fwd])
    rv, _ = cv2.Rodrigues(R)
    return (rv[:, 0], -R @ C, f, cx, cy), C, R


SCALES = np.array([1.0, 1.0, 100.0, 0.5, 200.0, 10.0, 10.0])


def fit_ghost(m, obs_full, landmarks, D, p, starts=None):
    dy = D - p.depth
    W, H = GHOST_SIZE
    w, h = int(W * WORK), int(H * WORK)
    obs = cv2.resize(obs_full.astype(np.uint8), (w, h), interpolation=cv2.INTER_AREA) > 0
    DO = distance_transform_edt(~boundary(obs))
    PO = contour_pts(obs)
    fitL = [(np.array(X, float), np.array(uv, float) * WORK) for X, uv, role in landmarks.values() if role == "fit"]

    def J(x):
        q = x * SCALES
        if q[2] < 600:
            return 1e6
        (rv, t, f, cx, cy), _, _ = lookat_cam(q)
        mk = render(m, (rv, t, f * WORK, cx * WORK, cy * WORK), w, h, dy)
        if mk is None or mk.sum() < 500:
            return 1e6
        PM = contour_pts(mk)
        r1 = map_coordinates(DO, [PM[:, 1], PM[:, 0]], order=1, mode="nearest")
        DM = distance_transform_edt(~boundary(mk))
        r2 = map_coordinates(DM, [PO[:, 1], PO[:, 0]], order=1, mode="nearest")
        r3 = np.array([project(X[None], rv, t, f * WORK, cx * WORK, cy * WORK)[0][0] - uv for X, uv in fitL])
        return float(np.mean(r1 ** 2) + np.mean(r2 ** 2) + np.mean(np.sum(r3 ** 2, 1)))

    if starts is None:
        starts = [(20.0, el, d, 0.0, 2.907 * d, 707.0, 960.0) for el in (2.0, 12.0) for d in (1300.0, 2600.0, 5000.0)]
    best = None
    for q0 in starts:
        r = minimize(J, np.asarray(q0) / SCALES, method="Powell", options={"maxfev": 1200, "xtol": 1e-3, "ftol": 1e-6})
        if best is None or r.fun < best.fun:
            best = r
    return best.x * SCALES, float(best.fun)


def score(name, mk, obs, landmarks, cam, mm_per_px):
    rv, t, f, cx, cy = cam
    rows = []
    for k, (X, uv, role) in landmarks.items():
        u, z = project(np.array(X, float)[None], rv, t, f, cx, cy)
        d = u[0] - np.array(uv, float)
        s = mm_per_px if mm_per_px else z[0] / f
        rows.append({"landmark": k, "role": role, "dx_px": round(float(d[0]), 1), "dy_px": round(float(d[1]), 1),
                     "dx_mm": round(float(d[0] * s), 1), "dz_mm": round(float(-d[1] * s), 1)})

    def rms(role, unit):
        rr = [r for r in rows if r["role"] == role]
        a, b = ("dx_px", "dy_px") if unit == "px" else ("dx_mm", "dz_mm")
        return round(float(np.sqrt(np.mean([r[a] ** 2 + r[b] ** 2 for r in rr]))), 2) if rr else None

    ch = chamfer(mk, obs)
    return {"view": name, "iou": round(iou(mk, obs), 4), "chamfer_px": round(ch, 2),
            "fit_landmarks": sum(r["role"] == "fit" for r in rows), "test_landmarks": sum(r["role"] == "test" for r in rows),
            "fit_rms_px": rms("fit", "px"), "fit_rms_mm": rms("fit", "mm"),
            "test_rms_px": rms("test", "px"), "test_rms_mm": rms("test", "mm"), "landmarks": rows}


def diff_image(mk, obs, fn: Path):
    vis = np.zeros(mk.shape + (3,), np.uint8)
    vis[obs & ~mk] = (255, 160, 0)
    vis[mk & ~obs] = (0, 0, 230)
    vis[mk & obs] = (110, 110, 110)
    cv2.imwrite(str(fn), vis)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--front", type=Path, help="S4 frame at 0:33.8 (outside the repo)")
    ap.add_argument("--ghost", type=Path, help="TA's DMA850_Left-Ghost_CAD.jpg (outside the repo)")
    ap.add_argument("--out", type=Path, default=Path("/tmp/dma_validate"))
    ap.add_argument("--depths", default="", help="comma list of body depths (mm) for the 3/4 camera sweep")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    p = B.P()
    t0 = time.time()
    m = mesh(p)
    print(f"mesh: {len(m)} parts, {sum(len(T) for _, T in m.values())} triangles, {time.time() - t0:.0f} s")
    views = F.views(p)
    res = {"model": {"depth": p.depth, "knob_y": p.knob_y, "axis_y": p.axis_y}, "views": {}}
    if a.front:
        obs = front_silhouette(a.front)
        v = views["front"]
        cam, rows, keys, (C, R, f) = F.fit_view("front", v)
        rv, _ = cv2.Rodrigues(np.asarray(R, float))
        W, H = FRONT_SIZE
        pin = (rv[:, 0], -np.asarray(R, float) @ np.asarray(C, float), f, W / 2, H / 2)
        mk = render(m, pin, W, H)
        sc = score("front", mk, obs, v["landmarks"], pin, 1.0 / cam["scale_px_per_mm"])
        sc["chamfer_mm"] = round(sc["chamfer_px"] / cam["scale_px_per_mm"], 2)
        sc["camera"] = {k: (float(x) if isinstance(x, (np.floating,)) else x) for k, x in cam.items()}
        res["views"]["front"] = sc
        diff_image(mk, obs, a.out / "diff_front.png")
        print(f"front: IoU {sc['iou']}, chamfer {sc['chamfer_px']} px ({sc['chamfer_mm']} mm), landmarks fit "
              f"{sc['fit_rms_px']} px / {sc['fit_rms_mm']} mm, test {sc['test_rms_px']} px / {sc['test_rms_mm']} mm")
    if a.ghost:
        obs = ghost_silhouette(a.ghost)
        v = views["ghost"]
        W, H = GHOST_SIZE
        depths = [float(d) for d in a.depths.split(",") if d] or [p.depth]
        sweep = []
        for D in depths:
            t1 = time.time()
            q, Jv = fit_ghost(m, obs, v["landmarks"], D, p)
            cam, C, R = lookat_cam(q)
            mk = render(m, cam, W, H, D - p.depth)
            sc = score("ghost", mk, obs, v["landmarks"], cam, None)
            sc["chamfer_mm"] = round(sc["chamfer_px"] * float(np.linalg.norm(C - TARGET)) / q[4], 2)
            sc["camera"] = {"model": "pinhole, aimed at (0, 235, 270), free principal point",
                            "az_deg": round(q[0], 2), "el_deg": round(q[1], 2), "distance_mm": round(q[2], 1),
                            "roll_deg": round(q[3], 2), "f_px": round(q[4], 1), "cx": round(q[5], 1), "cy": round(q[6], 1),
                            "center_mm": [round(float(c), 1) for c in C], "objective": round(Jv, 2)}
            sc["depth_mm"] = D
            sweep.append(sc)
            diff_image(mk, obs, a.out / f"diff_ghost_D{int(D)}.png")
            print(f"ghost D {D:.0f}: objective {Jv:.1f}, IoU {sc['iou']}, chamfer {sc['chamfer_px']} px "
                  f"({sc['chamfer_mm']} mm), fit {sc['fit_rms_px']} px, test {sc['test_rms_px']} px / "
                  f"{sc['test_rms_mm']} mm, camera {sc['camera']} ({time.time() - t1:.0f} s)")
        res["views"]["ghost"] = min(sweep, key=lambda s: abs(s["depth_mm"] - p.depth))
        if len(sweep) > 1:
            res["ghost_depth_sweep"] = [{k: s[k] for k in ("depth_mm", "iou", "chamfer_px", "fit_rms_px", "test_rms_px")}
                                        | {"objective": s["camera"]["objective"], "f_px": s["camera"]["f_px"],
                                           "distance_mm": s["camera"]["distance_mm"]} for s in sweep]
        c = res["views"]["ghost"]["camera"]
        print("GHOST_CAMERA for fidelity.py:", (c["az_deg"], c["el_deg"], c["distance_mm"], c["roll_deg"], c["f_px"],
                                                 c["cx"], c["cy"]))
    (a.out / "validate_views.json").write_text(json.dumps(res, indent=1, default=float))
    print("wrote", a.out / "validate_views.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())

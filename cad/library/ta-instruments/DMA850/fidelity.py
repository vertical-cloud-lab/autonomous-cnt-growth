"""Fidelity check against TA's own CAD images: fit a camera to a few landmarks, then measure every
other landmark and the key lengths in that view.

Two references (neither file is committed; part.yaml cites both):
  front  TA's CAD wireframe, front view, in TA's video S4 (youtu.be/egR8QpDcZOg) at 0:33.8,
         frame 1280 x 720. Near-orthographic, so it fixes widths and heights.
  ghost  TA's ghosted CAD render on the DMA 850 page (S3, DMA850_Left-Ghost_CAD.jpg, 1414 x 1800,
         sha256 12347f7c...), a 3/4 view from the front right. It is a perspective render (the side
         face's top and bottom edges converge) and cropped, so its camera is a pinhole with a free
         principal point, fitted by validate_views.py to the render's silhouette and the six "fit"
         landmarks and fixed here (GHOST_CAMERA). The front view stays orthographic, fitted here.
Cameras use only landmarks on the centerline and the hood ("fit"), so the "test"
landmarks (body sides, panel, bezel, screen, fittings, knobs) are a check, not an input. Pixels were
picked by eye on a 2x or 3x zoom with a 10 px grid (about +/-2 px).

    python fidelity.py              # tables; exit 1 if a key length over 100 mm is off by more than 2 %
    xvfb-run -a python fidelity.py --front /tmp/f_33.8.png --ghost /tmp/ghost.jpg --out /tmp/cmp   # overlays
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build as B  # noqa: E402

LIMIT_PCT = 2.0
MIN_LEN_MM = 100.0
PICK_PX = 2.0          # pixel picks are good to about +/-2 px; a length's 2-sigma band is 2*sqrt(2)*PICK_PX
# TA's 3/4 render camera from validate_views.py: pinhole aimed at (0, 235, 270) with a free principal point,
# fitted to the render's silhouette and the six "fit" landmarks with the model at depth 470, knob_y 175
# (IoU 0.959, chamfer 12 px). (az deg, el deg, distance mm, roll deg, f px, cx, cy). The focal length trades
# against distance (an f 7570 px / 2.8 m camera fits almost as well), so this is one consistent camera, not a
# measurement of TA's lens. Refit with validate_views.py after any change to the body or furnace shape.
GHOST_CAMERA = (19.06, 1.0, 1505.6, 1.18, 3817.2, 751.3, 904.9)
GHOST_TARGET = (0.0, 235.0, 270.0)


def _knob_tip(p: B.P, side: int = 1):
    bb = B.tight_bbox(B.furnace_parts(p)["furnace_knob" if side > 0 else "furnace_knob_left"].shape)
    return (bb[3] if side > 0 else bb[0], p.knob_y, p.knob_zc)


def _gas_tip(p: B.P):
    bb = B.tight_bbox(B.body_parts(p)["gas_port"].shape)
    return (bb[0], p.gasport_y, p.gasport_zc)


def _half_w(p: B.P, z: float) -> float:
    return p.width / 2 - max(0.0, z - p.base_top) * math.tan(math.radians(p.body_taper_deg))


def views(p: B.P) -> dict:
    """view -> dict(size, guess, landmarks: name -> (model xyz, TA pixel, role))."""
    zc0 = p.deck_z + p.seat_gap + 1.5          # visible bottom edge of the furnace plate and collar
    inset = (p.collar_w0 - p.collar_w1) / 2
    top_y = p.box_front_y + 7
    sz = p.hood_depth                           # screen face
    front = {
        "hood top, left corner": ((-p.box_w1 / 2, top_y, p.height_closed), (539, 34), "fit"),
        "hood top, right corner": ((p.box_w1 / 2, top_y, p.height_closed), (730, 34), "fit"),
        "hood top, rear edge (center)": ((0.0, p.box_rear_y1, p.height_closed), (634.5, 28), "fit"),
        "hood box bottom, left": ((-p.box_w0 / 2, p.box_front_y, p.collar_top), (536, 141), "fit"),
        "hood box bottom, right": ((p.box_w0 / 2, p.box_front_y, p.collar_top), (739, 141), "fit"),
        "TA logo": ((0.0, -1.4, p.logo_zc), (636, 468.5), "fit"),
        "model badge": ((0.0, -1.4, p.badge_zc), (636.5, 616), "fit"),
        "base bottom, front center": ((0.0, 6.0, p.foot_h), (635, 665), "fit"),
        "collar top, left": ((-p.collar_w1 / 2, p.furn_front_y + inset * 0.3, p.collar_top), (525, 145), "test"),
        "collar top, right": ((p.collar_w1 / 2, p.furn_front_y + inset * 0.3, p.collar_top), (744, 142.5), "test"),
        "collar bottom, left": ((-p.collar_w0 / 2, p.furn_front_y, zc0), (505, 230), "test"),
        "collar bottom, right": ((p.collar_w0 / 2, p.furn_front_y, zc0), (762.5, 230), "test"),
        "knob, right face": (_knob_tip(p, 1), (767.5, 167.5), "test"),
        "knob, left face": (_knob_tip(p, -1), (502.5, 167.5), "test"),
        "gas fitting, tube end": (_gas_tip(p), (397.5, 240), "test"),
        "shoulder, left": ((-_half_w(p, p.deck_z), 60.0, p.deck_z), (458.5, 230), "test"),
        "shoulder, right": ((_half_w(p, p.deck_z), 60.0, p.deck_z), (811, 230), "test"),
        "base widest, left": ((-p.width / 2, 60.0, 34.0), (447.5, 645), "test"),
        "base widest, right": ((p.width / 2, 60.0, 34.0), (822.5, 645), "test"),
        "panel top, left": ((-p.panel_top_w / 2, 0.0, p.panel_top_z), (504, 236), "test"),
        "panel top, right": ((p.panel_top_w / 2, 0.0, p.panel_top_z), (762.5, 236), "test"),
        "panel bottom, center": ((0.0, 0.0, 22.0), (635, 647.5), "test"),
        "bezel, top left": ((-p.hood_w / 2, 0.0, p.hood_top_z), (536.5, 249), "test"),
        "bezel, top right": ((p.hood_w / 2, 0.0, p.hood_top_z), (736, 249), "test"),
        "bezel, bottom left": ((-p.hood_w_bottom / 2, 0.0, p.hood_bottom_z), (546.5, 411), "test"),
        "bezel, bottom right": ((p.hood_w_bottom / 2, 0.0, p.hood_bottom_z), (728.5, 411), "test"),
        "screen, top left": ((-p.screen_w / 2, sz, p.screen_zc + p.screen_h / 2), (565, 291.5), "test"),
        "screen, top right": ((p.screen_w / 2, sz, p.screen_zc + p.screen_h / 2), (707.5, 291.5), "test"),
        "screen, bottom left": ((-p.screen_w / 2, sz, p.screen_zc - p.screen_h / 2), (565, 396), "test"),
        "screen, bottom right": ((p.screen_w / 2, sz, p.screen_zc - p.screen_h / 2), (707.5, 396), "test"),
    }
    hw = p.width / 2
    ghost = {
        "hood top, left corner": ((-p.box_w1 / 2, top_y, p.height_closed), (370, 170), "fit"),
        "hood top, right corner": ((p.box_w1 / 2, top_y, p.height_closed), (806, 170), "fit"),
        "collar top, left": ((-p.collar_w1 / 2, p.furn_front_y + inset * 0.3, p.collar_top), (323, 433), "fit"),
        "TA logo": ((0.0, -1.4, p.logo_zc), (535, 1220), "fit"),
        "model badge": ((0.0, -1.4, p.badge_zc), (532, 1578), "fit"),
        "panel bottom, center": ((0.0, 0.0, 22.0), (540, 1657), "fit"),
        "knob, right face": (_knob_tip(p, 1), (977, 500), "test"),
        "gas fitting, tube end": (_gas_tip(p), (105, 650), "test"),
        "panel top, left": ((-p.panel_top_w / 2, 0.0, p.panel_top_z), (226, 651), "test"),
        "power button": ((hw + 3.0, p.power_y, p.power_zc), (998, 1308), "test"),
        "screen, top left": ((-p.screen_w / 2, sz, p.screen_zc + p.screen_h / 2), (380, 785), "test"),
        "screen, bottom left": ((-p.screen_w / 2, sz, p.screen_zc - p.screen_h / 2), (380, 1040), "test"),
    }
    return {
        "front": {"size": (1280, 720), "src": "S4 youtu.be/egR8QpDcZOg at 0:33.8 (TA CAD wireframe, front)",
                  "guess": (0.0, 8.0, 1800.0), "landmarks": front},
        "ghost": {"size": (1414, 1800), "src": "S3 DMA850_Left-Ghost_CAD.jpg (TA ghosted CAD render, 3/4 view)",
                  "camera": GHOST_CAMERA, "target": GHOST_TARGET, "landmarks": ghost},
    }


KEY_LENGTHS = {
    "front": [
        ("body width at the base", "base widest, left", "base widest, right"),
        ("body width at the shoulders", "shoulder, left", "shoulder, right"),
        ("panel top width", "panel top, left", "panel top, right"),
        ("collar width at its base", "collar bottom, left", "collar bottom, right"),
        ("collar width at its top", "collar top, left", "collar top, right"),
        ("knob face to knob face", "knob, left face", "knob, right face"),
        ("bezel opening, top width", "bezel, top left", "bezel, top right"),
        ("bezel opening, height", "bezel, top left", "bezel, bottom left"),
        ("screen width", "screen, top left", "screen, top right"),
        ("screen height", "screen, top left", "screen, bottom left"),
        ("gas fitting end to right base edge", "gas fitting, tube end", "base widest, right"),
        ("deck (panel top) to panel bottom", "panel top, left", "panel bottom, center"),
        ("hood top to base (fit)", "hood top, left corner", "base bottom, front center"),
    ],
    "ghost": [
        ("gas fitting end to knob face", "gas fitting, tube end", "knob, right face"),
        ("panel top left to power button", "panel top, left", "power button"),
        ("screen height", "screen, top left", "screen, bottom left"),
    ],
}


def _rot(rv):
    th = np.linalg.norm(rv)
    if th < 1e-12:
        return np.eye(3)
    k = rv / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K


def _look(C, T, up=(0, 0, 1)):
    f = np.asarray(T, float) - C
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    return np.vstack([r, np.cross(f, r), f])     # rows: right, down, forward


def _keys(name, idx, X, U, uv, s):
    keys = []
    for label, a_, b_ in KEY_LENGTHS[name]:
        i, j = idx[a_], idx[b_]
        li, lm = float(np.linalg.norm(U[i] - U[j])), float(np.linalg.norm(uv[i] - uv[j]))
        L3 = float(np.linalg.norm(X[i] - X[j]))
        band = 2 * math.sqrt(2) * PICK_PX / s                    # mm, 2-sigma from the two picks
        tol = max(LIMIT_PCT / 100 * L3, band)
        dmm = L3 * (lm - li) / li
        keys.append({"length": label, "model_mm": round(L3, 1), "ta_mm": round(L3 * li / lm, 1),
                     "diff_pct": round(100 * (lm - li) / li, 2), "diff_mm": round(dmm, 1), "tol_mm": round(tol, 1),
                     "checked": bool(L3 >= MIN_LEN_MM and "(fit)" not in label), "ok": bool(abs(dmm) <= tol)})
    return keys


def ghost_pose(v: dict):
    """Camera center and rotation (rows right, down, forward) of a fixed look-at pinhole view."""
    az, el, d, roll = v["camera"][:4]
    T = np.array(v["target"], float)
    a, e = math.radians(az), math.radians(el)
    C = T + d * np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])
    R = _look(C, T)
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    return C, np.vstack([cr * R[0] + sr * R[1], -sr * R[0] + cr * R[1], R[2]])


def _fixed_pinhole(name, v, names, X, U, use):
    """Pinhole fixed by validate_views.py (pose and intrinsics); nothing is fitted here."""
    f, cx, cy = v["camera"][4:]
    C, R = ghost_pose(v)
    Xc = (X - C) @ R.T
    uv = np.column_stack([f * Xc[:, 0] / Xc[:, 2] + cx, f * Xc[:, 1] / Xc[:, 2] + cy])
    spx = f / Xc[:, 2]                              # px per mm at each landmark's depth
    rows = []
    for i, n in enumerate(names):
        d = uv[i] - U[i]
        rows.append({"landmark": n, "role": v["landmarks"][n][2], "ta_px": U[i].tolist(),
                     "model_px": np.round(uv[i], 1).tolist(),
                     "dx_mm": round(float(d[0] / spx[i]), 1), "dz_mm": round(float(-d[1] / spx[i]), 1)})
    s = float(np.mean(spx))
    keys = _keys(name, {n: i for i, n in enumerate(names)}, X, U, uv, s)
    rms = float(np.sqrt(np.mean(np.sum((uv[use] - U[use]) ** 2, axis=1))))
    fwd = R[2]
    cam = {"model": "pinhole", "f_px": f, "principal_point_px": [cx, cy], "scale_px_per_mm": round(s, 4),
           "fit_rms_px": round(rms, 2), "fit_rms_mm": round(rms / s, 2),
           "azimuth_deg": round(math.degrees(math.atan2(-fwd[0], fwd[1])), 1),
           "elevation_deg": round(math.degrees(math.asin(-fwd[2])), 1),
           "camera_center_mm": [round(float(c), 1) for c in C]}
    return cam, rows, keys, (C, R, f)


def fit_view(name: str, v: dict):
    W, H = v["size"]
    L = v["landmarks"]
    names = list(L)
    X = np.array([L[n][0] for n in names], float)
    U = np.array([L[n][1] for n in names], float)
    use = np.array([L[n][2] == "fit" for n in names])
    if v.get("camera") is not None:
        return _fixed_pinhole(name, v, names, X, U, use)
    az, el, dist = v["guess"]
    T = np.array([0.0, 200.0, 270.0])
    a, e = math.radians(az), math.radians(el)
    C0 = T + dist * np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])
    R0 = _look(C0, T)

    # Orthographic camera for the front wireframe (near-orthographic: a landmark-only pinhole fit runs off
    # to kilometers and trades focal length against elevation): rotation, scale, image offset.
    def proj(x, Xs):
        R, s = _rot(x[:3]) @ R0, x[3]
        Xc = (Xs - T) @ R.T
        return np.column_stack([s * Xc[:, 0] + x[4], s * Xc[:, 1] + x[5]]), s

    def res(x):
        return (proj(x, X[use])[0] - U[use]).ravel()

    x0 = np.array([0.0, 0.0, 0.0, 1.0, W / 2, H / 2])
    sol = least_squares(res, x0, x_scale=np.array([0.01, 0.01, 0.01, 0.01, 10.0, 10.0]))
    uv, s = proj(sol.x, X)
    mmpp = np.full(len(names), 1.0 / s)           # mm per pixel
    rows = []
    for i, n in enumerate(names):
        d = uv[i] - U[i]
        rows.append({"landmark": n, "role": L[n][2], "ta_px": U[i].tolist(), "model_px": np.round(uv[i], 1).tolist(),
                     "dx_mm": round(float(d[0] * mmpp[i]), 1), "dz_mm": round(float(-d[1] * mmpp[i]), 1)})
    keys = _keys(name, {n: i for i, n in enumerate(names)}, X, U, uv, s)
    rms = float(np.sqrt(np.mean(np.sum((uv[use] - U[use]) ** 2, axis=1))))
    R = _rot(sol.x[:3]) @ R0
    fwd = R[2]
    cam = {"model": "orthographic", "scale_px_per_mm": round(float(s), 4), "fit_rms_px": round(rms, 2),
           "fit_rms_mm": round(rms / s, 2),
           "azimuth_deg": round(math.degrees(math.atan2(-fwd[0], fwd[1])), 1),
           "elevation_deg": round(math.degrees(math.asin(-fwd[2])), 1)}
    # equivalent far pinhole for the overlay render: 20 m back along the view direction
    D = 20000.0
    C = T - D * fwd + (W / 2 - sol.x[4]) / s * R[0] + (H / 2 - sol.x[5]) / s * R[1]
    return cam, rows, keys, (C, R, D * s)


def overlay(image: Path, out: Path, name: str, v: dict, p: B.P, C, R, f) -> Path:
    from PIL import Image, ImageDraw
    import render as RD
    W, H = v["size"]
    ta = Image.open(image).convert("RGB")
    if ta.size != (W, H):
        raise SystemExit(f"{name}: expected {W} x {H}, got {ta.size}")
    sc = RD.Scene(p, "3pb", size=(W, H))
    sc.pose(0.0)
    cam = sc.pl.camera
    cam.parallel_projection = False
    cam.position = tuple(C)
    cam.focal_point = tuple(C + 1000 * R[2])
    cam.up = tuple(-R[1])
    cam.view_angle = math.degrees(2 * math.atan(H / 2 / f))
    pp = v["camera"][5:7] if v.get("camera") else (W / 2, H / 2)
    cam.SetWindowCenter(-(pp[0] - W / 2) / (W / 2), (pp[1] - H / 2) / (H / 2))   # off-center principal point
    sc.pl.reset_camera_clipping_range()
    im = sc.shot()
    sc.pl.close()
    mask = Image.fromarray((np.asarray(im.convert("L")) < 250).astype(np.uint8) * 255)
    blend = Image.composite(Image.blend(ta, im, 0.45), ta, mask)
    d = ImageDraw.Draw(blend)
    for n, (Xm, U, role) in v["landmarks"].items():
        uv = _project(np.array([Xm], float), C, R, f, W, H, v["camera"][5:7] if v.get("camera") else None)[0]
        col = (0, 200, 0) if role == "fit" else (255, 200, 0)
        d.ellipse([U[0] - 5, U[1] - 5, U[0] + 5, U[1] + 5], outline=col, width=2)
        d.rectangle([uv[0] - 3, uv[1] - 3, uv[0] + 3, uv[1] + 3], outline=(230, 0, 0), width=2)
        d.line([U[0], U[1], uv[0], uv[1]], fill=(230, 0, 0), width=1)
    both = Image.new("RGB", (2 * W, H), "white")
    both.paste(blend, (0, 0))
    both.paste(im, (W, 0))
    out.mkdir(parents=True, exist_ok=True)
    fn = out / f"fidelity_{name}.png"
    both.save(fn)
    return fn


def _project(X, C, R, f, W, H, pp=None):
    cx, cy = pp if pp is not None else (W / 2, H / 2)
    Xc = (X - C) @ R.T
    return np.column_stack([f * Xc[:, 0] / Xc[:, 2] + cx, f * Xc[:, 1] / Xc[:, 2] + cy])


def run(p: B.P = B.P(), verbose: bool = True):
    out = {}
    worst = 0.0
    for name, v in views(p).items():
        cam, rows, keys, _ = fit_view(name, v)
        out[name] = {"source": v["src"], "camera": cam, "landmarks": rows, "key_lengths": keys}
        for k in keys:
            if k["checked"]:
                worst = max(worst, abs(k["diff_mm"]) / k["tol_mm"])
        if verbose:
            how = "fixed by validate_views.py to its silhouette and" if cam["model"] == "pinhole" else "fit to"
            print(f"\n== {name}: {v['src']}\n   {cam['model']} camera {how} {sum(r['role'] == 'fit' for r in rows)} "
                  f"landmarks, rms {cam['fit_rms_px']} px ({cam['fit_rms_mm']} mm), azimuth {cam['azimuth_deg']} deg, "
                  f"elevation {cam['elevation_deg']} deg")
            print(f"   {'landmark':30s} {'role':4s} {'dx mm':>6s} {'dz mm':>6s}")
            for r in rows:
                print(f"   {r['landmark']:30s} {r['role']:4s} {r['dx_mm']:6.1f} {r['dz_mm']:6.1f}")
            print(f"   {'key length':38s} {'model':>7s} {'TA':>7s} {'diff %':>7s} {'diff mm':>7s} {'tol mm':>6s}")
            for k in keys:
                flag = "" if not k["checked"] else ("  ok" if k["ok"] else "  OUT")
                print(f"   {k['length']:38s} {k['model_mm']:7.1f} {k['ta_mm']:7.1f} {k['diff_pct']:7.2f} "
                      f"{k['diff_mm']:7.1f} {k['tol_mm']:6.1f}{flag}")
    return out, worst


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--front", type=Path, default=None, help="frame of S4 at 0:33.8, 1280 x 720 (outside the repo)")
    ap.add_argument("--ghost", type=Path, default=None, help="TA's DMA850_Left-Ghost_CAD.jpg (outside the repo)")
    ap.add_argument("--out", type=Path, default=Path("/tmp/dma_fidelity"))
    ap.add_argument("--json", type=Path, default=None)
    a = ap.parse_args(argv)
    p = B.P()
    res, worst = run(p)
    print(f"\nworst checked key length (>= {MIN_LEN_MM:g} mm, not fitted): {worst:.2f} of its tolerance "
          f"(max of {LIMIT_PCT:g} % and the 2-sigma pick band)")
    if a.json:
        a.json.write_text(json.dumps({"results": res, "worst_pct": worst, "limit_pct": LIMIT_PCT}, indent=1))
    for name, img in (("front", a.front), ("ghost", a.ghost)):
        if img:
            v = views(p)[name]
            _, _, _, (C, R, f) = fit_view(name, v)
            print("wrote", overlay(img, a.out, name, v, p, C, R, f))
    return 0 if worst <= 1.0 else 1


if __name__ == "__main__":
    sys.exit(main())

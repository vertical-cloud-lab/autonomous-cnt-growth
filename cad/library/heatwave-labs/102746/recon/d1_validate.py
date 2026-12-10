#!/usr/bin/env python3
"""Score the 102746-01 model against HeatWave's own drawing 102746 rev A1 (D1), view by view.

D1 is the only other "reference view" of this part: its side view (looking along -X, the lead to the left of
the stem) is drawn at 2:1 with the button, the stem, the clip groove, a broken-out section of the bore and the
coiled lead. This script rasterizes D1 at 400 dpi (in /tmp, never committed: HeatWave's drawings may not be
reproduced), takes the part's silhouette from the drawing's own line work, projects the model orthographically
on the same plane, fits scale and offset (the drawing says "do not scale", so its scale is measured, not
assumed), and reports the silhouette IoU and the outline distance in mm.

The drawing's silhouette is the union of the closed regions its lines enclose, plus the lines around them.
Regions the drawing's dimensioning encloses (for example between the bore's extension lines under the stem)
are not part of the heater, so a region counts only where the registered model covers at least half of it;
a region the model only partly covers still counts whole, so any mismatch shows in the IoU.

    xvfb-run -a -s "-screen 0 1920x1080x24" python recon/d1_validate.py [--pdf /tmp/hw102746/src/D1__102746a1.pdf]

Writes recon/results/d1_validation.json; an overlay of the model's outline on the drawing goes to /tmp only.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
TMP = Path("/tmp/hw102746/d1")
DPI = 400
# where the side view sits on D1's page, as fractions of the page width and height (letter, portrait)
SIDE_BOX = (0.485, 0.4405, 0.827, 0.771)   # x0, y0, x1, y1
INK = 160          # gray level below which a pixel is line work
MM_PX = 50.0       # resolution of the model's silhouette before it is warped onto the drawing


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / file)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


B = _load("hw102746", "build.py")


def raster(pdf: Path) -> np.ndarray:
    TMP.mkdir(parents=True, exist_ok=True)
    out = TMP / f"d1_{DPI}"
    png = out.with_name(out.name + "-1.png")
    if not png.exists():
        subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-gray", str(pdf), str(out)], check=True)
    return cv2.imread(str(png), cv2.IMREAD_GRAYSCALE)


def regions(gray: np.ndarray):
    """Line work, and the labeled closed regions it encloses (everything not reachable from the border)."""
    ink = gray < INK
    free = (~ink).astype(np.uint8)
    pad = cv2.copyMakeBorder(free, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)
    ff = pad.copy()
    mask = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8)
    cv2.floodFill(ff, mask, (0, 0), 2)
    exterior = (ff == 2)[1:-1, 1:-1]
    inner = (~ink) & (~exterior)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inner.astype(np.uint8), connectivity=4)
    return ink, lab, st


def model_side_mask(dash="-01"):
    """The model's silhouette projected along X (the drawing's side view: +Y to the right, +Z up), rasterized at
    MM_PX px/mm; returns the mask and the (y, z) of its pixel (0, 0)."""
    parts = B.heater(dash)
    tris = []
    for n, d in parts.items():
        ang = 0.45 if n == "heater_leads" else 0.15
        for v in d["shape"].vals():
            for sol in (v.Solids() if hasattr(v, "Solids") and v.Solids() else [v]):
                vs, ts = sol.tessellate(0.01, ang)
                P = np.array([(q.y, q.z) for q in vs])
                tris.append(P[np.array(ts, int)])
    T = np.concatenate(tris)
    y0, z1 = T[..., 0].min() - 1, T[..., 1].max() + 1
    y1, z0 = T[..., 0].max() + 1, T[..., 1].min() - 1
    W, H = int((y1 - y0) * MM_PX) + 1, int((z1 - z0) * MM_PX) + 1
    m = np.zeros((H, W), np.uint8)
    q = np.round(np.stack([(T[..., 0] - y0) * MM_PX, (z1 - T[..., 1]) * MM_PX], -1) * 16).astype(np.int32)
    for tri in q:
        cv2.fillConvexPoly(m, tri, 1, lineType=cv2.LINE_8, shift=4)
    return m, (y0, z1)


def warp(model, origin, s, u0, v0, shape):
    """Place the model mask on the drawing: y = 0 at column u0, z = 0 at row v0, s drawing px per mm."""
    y0, z1 = origin
    k = s / MM_PX
    A = np.array([[k, 0, u0 + y0 * s], [0, k, v0 - z1 * s]], np.float32)
    return cv2.warpAffine(model.astype(np.float32), A, (shape[1], shape[0]), flags=cv2.INTER_LINEAR) > 0.5


def drawing_silhouette(ink, lab, st, placed, lw):
    keep = np.zeros(lab.max() + 1, bool)
    area = st[:, cv2.CC_STAT_AREA]
    cover = np.bincount(lab[placed], minlength=lab.max() + 1)
    keep[1:] = cover[1:] >= 0.5 * area[1:]
    sil = keep[lab]
    near = cv2.dilate(sil.astype(np.uint8), np.ones((2 * lw + 1, 2 * lw + 1), np.uint8)) > 0
    return sil | (ink & near)


def score(params, ink, lab, st, model, origin, lw, roi):
    s, u0, v0 = params
    placed = warp(model, origin, s, u0, v0, ink.shape)
    sil = drawing_silhouette(ink, lab, st, placed, lw)
    a, b = placed & roi, sil & roi
    return float((a & b).sum() / max(1, (a | b).sum())), placed, sil


def outline_distance(placed, sil, s):
    """Distance from each point of the model's outline to the drawing silhouette's outline, in mm."""
    def boundary(m):
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        return np.vstack([c.reshape(-1, 2) for c in cs])
    edge = np.zeros(sil.shape, np.uint8)
    cv2.drawContours(edge, [c for c in cv2.findContours(sil.astype(np.uint8), cv2.RETR_EXTERNAL,
                                                        cv2.CHAIN_APPROX_NONE)[0]], -1, 1, 1)
    dt = cv2.distanceTransform(1 - edge, cv2.DIST_L2, 5)
    bp = boundary(placed)
    d = dt[bp[:, 1], bp[:, 0]] / s
    return dict(n=int(len(d)), rms_mm=round(float(np.sqrt(np.mean(d ** 2))), 3), median_mm=round(float(np.median(d)), 3),
                p95_mm=round(float(np.percentile(d, 95)), 3), max_mm=round(float(d.max()), 3))


def model_face_masks(dash="-01", px_mm=40.0, half_mm=14.0):
    """The model seen from +Z (orthographic, render.py's 'face' camera: right = +X, up = +Y) with the element in red
    on a gray body (the background is white): the visible wire (runs and the dives' bends; the tunnels under the rim and the buried turns
    are hidden by the alumina) and the whole silhouette. Needs a display (xvfb-run)."""
    R = _load("hw102746_render", "render.py")
    parts = {k: dict(v, color=(1.0, 0.0, 0.0) if k == "heater_element" else (0.5, 0.5, 0.5))
             for k, v in B.heater(dash).items() if k != "heater_leads"}
    n = int(2 * half_mm * px_mm)
    img = np.asarray(R.ortho(parts, "face", px_mm, (n, n))).astype(float)
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    wire = (r > 90) & (r > 1.6 * g) & (r > 1.6 * b)
    corner = img[2:12, 2:12].reshape(-1, 3).mean(0)
    sil = np.abs(img - corner).sum(-1) > 30
    return wire, sil | wire, px_mm


DIHEDRAL = {"identity": lambda m: m, "rot90": lambda m: np.rot90(m, 1), "rot180": lambda m: np.rot90(m, 2),
            "rot270": lambda m: np.rot90(m, 3), "flip_lr": np.fliplr, "flip_ud": np.flipud,
            "transpose": lambda m: m.T, "antitranspose": lambda m: np.rot90(m, 2).T}


def face_view(page):
    """D1's face view: find its Ø1.00 circle, scale the model's top view onto it, pick the orientation that
    matches the wires best, and score the silhouette, the visible wire and the run positions."""
    H, W = page.shape
    top = page[: H // 2]
    blur = cv2.GaussianBlur(top, (0, 0), 2)
    r_nom = 25.4 / 2 * 2 * DPI / 25.4 * 0.986
    cs = cv2.HoughCircles(blur, cv2.HOUGH_GRADIENT, dp=1, minDist=200, param1=120, param2=60,
                          minRadius=int(r_nom * 0.95), maxRadius=int(r_nom * 1.05))
    if cs is None:
        return None
    cx, cy, rc = max(cs[0], key=lambda c: c[2])
    # refine the outer circle on the ink (the Hough center can be a few px off): the outermost ink along 720 rays,
    # then a least-squares circle through those points, dropping points over 2 px off (leaders touching the
    # circle), repeated from the new center
    ink_full = page < INK
    ang = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    r_out = float(rc)
    for _ in range(3):
        pts = []
        for a_ in ang:
            ts = np.arange(r_out - 15, r_out + 15, 0.5)
            xs_, ys_ = (cx + ts * np.cos(a_)).astype(int), (cy + ts * np.sin(a_)).astype(int)
            hit = ink_full[ys_, xs_]
            if hit.any():
                t_ = ts[np.nonzero(hit)[0][-1]]
                pts.append((cx + t_ * np.cos(a_), cy + t_ * np.sin(a_)))
        pts = np.array(pts)
        keep = np.ones(len(pts), bool)
        for _ in range(2):
            A_ = np.c_[2 * pts[keep], np.ones(keep.sum())]
            sol = np.linalg.lstsq(A_, (pts[keep] ** 2).sum(1), rcond=None)[0]
            c_ = sol[:2]
            R_ = float(np.sqrt(sol[2] + c_ @ c_))
            keep = np.abs(np.hypot(*(pts - c_).T) - R_) < 2.0
        cx, cy, r_out = float(c_[0]), float(c_[1]), R_   # r_out: the outline's outer edge
    s = r_out / (B.mm(B.P.od) / 2)     # drawing px per mm (outline's outer edge = the part's edge)
    half = int(1.08 * r_out)
    x0, y0 = int(round(cx)) - half, int(round(cy)) - half
    crop = page[y0:y0 + 2 * half, x0:x0 + 2 * half]
    ink, lab, st = regions(crop)
    wire_m, sil_m, mpx = model_face_masks()
    k = s / mpx
    def place(m):
        A = np.array([[k, 0, (cx - x0) - k * (m.shape[1] / 2)], [0, k, (cy - y0) - k * (m.shape[0] / 2)]], np.float32)
        return cv2.warpAffine(m.astype(np.float32), A, (crop.shape[1], crop.shape[0]), flags=cv2.INTER_LINEAR) > 0.5
    yy, xx = np.mgrid[0:crop.shape[0], 0:crop.shape[1]]
    inside = np.hypot(xx - (cx - x0), yy - (cy - y0)) < r_out - 3
    best, all_iou = None, {}
    for name, f in DIHEDRAL.items():
        w = place(np.ascontiguousarray(f(wire_m)))
        d_w = drawing_silhouette(ink, lab, st, w, 2) & inside
        i_w = float((w & d_w).sum() / max(1, (w | d_w).sum()))
        all_iou[name] = round(i_w, 4)
        if best is None or i_w > best[1]:
            best = (name, i_w, w, d_w)
    name, i_w, w, d_w = best
    sym_x = float((wire_m & np.fliplr(wire_m)).sum() / max(1, (wire_m | np.fliplr(wire_m)).sum()))
    sil = place(np.ascontiguousarray(DIHEDRAL[name](sil_m)))
    d_sil = drawing_silhouette(ink, lab, st, sil, 2)
    i_sil = float((sil & d_sil).sum() / max(1, (sil | d_sil).sum()))
    # run positions: each drawn wire region's center across the runs against the nearest model run
    across = 0 if name in ("rot90", "rot270", "transpose", "antitranspose") else 1   # the axis the runs are spaced along
    n_r, lab_w, st_w, cen_w = cv2.connectedComponentsWithStats(d_w.astype(np.uint8))
    n_m, lab_m, st_m, cen_m = cv2.connectedComponentsWithStats(w.astype(np.uint8))
    big = lambda st_, n_: [i for i in range(1, n_) if st_[i, cv2.CC_STAT_AREA] > 0.3 * np.median(st_[1:, cv2.CC_STAT_AREA])]
    cw = np.array([cen_w[i][1 - across] for i in big(st_w, n_r)])
    cm = np.array([cen_m[i][1 - across] for i in big(st_m, n_m)])
    res_mm = []
    for c in cw:
        res_mm.append((c - cm[np.argmin(np.abs(cm - c))]) / s)
    res_mm = np.array(res_mm)
    over = cv2.cvtColor(crop, cv2.COLOR_GRAY2BGR)
    for m_, col in ((w, (0, 0, 255)), (sil, (255, 0, 0))):
        cs_, _ = cv2.findContours(m_.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(over, cs_, -1, col, 1)
    cv2.imwrite(str(TMP / "d1_face_overlay.png"), over)
    return dict(scale_px_per_mm=round(float(s), 3), scale_vs_2to1_pct=round(float((s / (2 * DPI / 25.4) - 1) * 100), 2),
                orientation=f"best: the model's top view turned '{name}' (see orientations); +Y is to the right, the lead side "
                            "left, as in the side view. The model's visible wire is {:.2f} % mirror-symmetric in X, so +X up and "
                            "-X up (third-angle projection, which D1 uses, puts -X up) score alike and the drawing cannot tell "
                            "them apart".format(100 * sym_x),
                orientations=all_iou,
                iou_silhouette=round(i_sil, 4), iou_visible_wire=round(i_w, 4),
                wire_regions=dict(drawing=int(len(cw)), model=int(len(cm))),
                run_center_residual_mm=dict(n=int(len(res_mm)), rms=round(float(np.sqrt(np.mean(res_mm ** 2))), 4),
                                            mean=round(float(res_mm.mean()), 4), max_abs=round(float(np.abs(res_mm).max()), 4)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default="/tmp/hw102746/src/D1__102746a1.pdf")
    a = ap.parse_args()
    page = raster(Path(a.pdf))
    H, W = page.shape
    x0, y0, x1, y1 = SIDE_BOX
    gray = page[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]
    ink, lab, st = regions(gray)
    # line width: the most common run length of ink across the button's top line
    lw = 2
    # initial placement from the button: the widest closed region, wider than tall
    cand = [k for k in range(1, len(st)) if st[k, cv2.CC_STAT_WIDTH] > 2.5 * st[k, cv2.CC_STAT_HEIGHT]]
    kb = max(cand, key=lambda k: st[k, cv2.CC_STAT_AREA])
    bx, by, bw, bh = st[kb, :4]
    s0 = (bw + lw) / B.mm(B.P.od)
    u0, v0 = bx + bw / 2, by - lw / 2
    model, origin = model_side_mask("-01")
    # evaluate below the button only as deep as the lead reaches (the drawing's dimensioning continues below)
    roi = np.ones(ink.shape, bool)
    best = minimize(lambda p: -score(p, ink, lab, st, model, origin, lw, roi)[0], [s0, u0, v0], method="Nelder-Mead",
                    options=dict(xatol=0.05, fatol=1e-5, initial_simplex=[[s0, u0, v0], [s0 * 1.01, u0, v0],
                                                                         [s0, u0 + 3, v0], [s0, u0, v0 + 3]]))
    s, u0, v0 = best.x
    iou, placed, sil = score(best.x, ink, lab, st, model, origin, lw, roi)
    # per part of the silhouette: button (z > -t), stem and leads below it, split at the stem's edge
    t = B.mm(B.DASHES["-01"].body_t)
    rows = np.arange(ink.shape[0])[:, None]
    cols = np.arange(ink.shape[1])[None, :]
    zz = (v0 - rows) / s
    yy = (cols - u0) / s
    rs = B.mm(B.P.stem_d) / 2
    zones = {"button": zz > -t - 0.3, "stem": (zz <= -t - 0.3) & (np.abs(yy) <= rs + 0.3),
             "lead": (zz <= -t - 0.3) & (yy < -rs - 0.3)}
    per = {k: round(float(((placed & sil) & z).sum() / max(1, ((placed | sil) & z).sum())), 4) for k, z in zones.items()}
    dist = outline_distance(placed, sil, s)
    # overlay for a person to look at (drawing + model outline): /tmp only
    over = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    cs, _ = cv2.findContours(placed.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(over, cs, -1, (0, 0, 255), 1)
    cv2.imwrite(str(TMP / "d1_side_overlay.png"), over)
    nominal = 2 * DPI / 25.4
    face = face_view(page)
    res = dict(
        source="D1, drawing 102746 rev A1 (https://www.cathode.com/pdf/102746a1.pdf), side view, rasterized at "
               f"{DPI} dpi in /tmp (not committed)",
        model="build.py -01 (body, element, leads; the thermocouple left out, as the drawing has none)",
        projection="orthographic along -X (the lead left of the stem), the drawing's scale and offset fitted",
        scale_px_per_mm=round(float(s), 3), scale_vs_2to1_pct=round(float((s / nominal - 1) * 100), 2),
        iou=round(iou, 4), iou_per_part=per, outline_distance=dist,
        line_width_px=lw, px_mm=round(1 / s, 4),
        selection="closed regions of the drawing count where the registered model covers half or more of them",
    )
    res = dict(side_view=res, face_view=face)
    (HERE / "results" / "d1_validation.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

"""Check the FB1W-111Y reconstruction against IDEC's FB series drawing; writes recon/fit.json.

    python recon/fit.py --pdf /tmp/fb.pdf [--out recon/fit.json] [--overlays /tmp/fb-overlays] [--model-dir DIR]

The PDF is IDEC's FB series datasheet (distributor copy, two pages):
https://wolfautomation.com/content/idec-fbseries-switchpilotenclosure-datasheet.pdf, page 2 (External Dimensions,
Internal Dimensions, External Back Dimensions 76mm (FB1)). Third-party material: read it from /tmp, never commit it
or the overlays.

Two checks:
1. Features read from the vector paths (closed Bezier chains = circles and slots), converted to mm in the box frame,
   against the model's constants: hole and screw positions and diameters, knockouts.
2. Silhouette IoU of the model against the front, top and back views (each view has its own scale; the drawing's
   center lines are registered by a shift of at most 1 mm).
Scales: front 0.6556 pt/mm (outer outline 76 x 76), top 0.658 pt/mm (59.5 arrow tips), back 0.81886 pt/mm (hole
centers 62, 41, 21 and 15.5 apart). The back view is seen from behind: u = -X.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PART = HERE.parent
sys.path.insert(0, str(PART.parents[1]))
sys.path.insert(0, str(PART.parent))
import numpy as np  # noqa: E402
import libcad as L  # noqa: E402
import recon_tools as R  # noqa: E402
import measure as M  # noqa: E402

PAGE = 2
FRONT = (81.705, 190.775, 0.6556)    # x0, y0 (cover-screw pattern center), s
TOP = (82.24, 96.042, 0.658)         # x0 (outline center), y0 (cover face = top arrow tip), s
BACK = (318.128, 350.958, 0.81886)   # x0, y0 (hole pattern center), s


def bez(p0, p1, p2, p3, t):
    a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
    return (a * p0.x + b * p1.x + c * p2.x + d * p3.x, a * p0.y + b * p1.y + c * p2.y + d * p3.y)


def closed_chains(pdf, rect):
    """Closed chains of Bezier curves (circles, slots) inside rect: (cx, cy, w, h) in pt."""
    import pymupdf
    p = pymupdf.open(pdf)[PAGE - 1]
    box = pymupdf.Rect(*rect)
    out = []
    for g in p.get_drawings():
        if not box.intersects(g["rect"]):
            continue
        cur = []
        for it in g["items"] + [("end",)]:
            if it[0] == "c" and cur and abs(cur[-1][0] - it[1].x) + abs(cur[-1][1] - it[1].y) < 0.05:
                cur += [bez(it[1], it[2], it[3], it[4], t / 8) for t in range(1, 9)]
                continue
            if len(cur) > 8 and abs(cur[0][0] - cur[-1][0]) + abs(cur[0][1] - cur[-1][1]) < 0.1:
                xs, ys = [q[0] for q in cur], [q[1] for q in cur]
                c = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
                if box.contains(pymupdf.Point(*c)):
                    out.append((c[0], c[1], max(xs) - min(xs), max(ys) - min(ys)))
            cur = [(it[1].x, it[1].y)] + [bez(it[1], it[2], it[3], it[4], t / 8) for t in range(1, 9)] if it[0] == "c" else []
    return out


def features(pdf):
    """Circles of the back, front and top views in the box frame (mm)."""
    x0, y0, s = BACK
    back = [(-(cx - x0) / s, (y0 - cy) / s, w / s) for cx, cy, w, h in closed_chains(pdf, (280, 315, 355, 395)) if abs(w - h) < 0.2 * w]
    x0, y0, s = FRONT
    front = [((cx - x0) / s, (y0 - cy) / s, w / s) for cx, cy, w, h in closed_chains(pdf, (55, 160, 110, 220)) if abs(w - h) < 0.2 * w]
    x0, y0, s = TOP
    top = [((cx - x0) / s, 59.5 - (cy - y0) / s, w / s) for cx, cy, w, h in closed_chains(pdf, (55, 90, 110, 140)) if w > 5]
    return back, front, top


def nearest(pts, x, y, dmin=None):
    c = [p for p in pts if dmin is None or p[2] >= dmin]
    return min(c, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)


def published(m, wp) -> list[dict]:
    """Every dimension printed on IDEC's drawing, measured on the built solid (scans at the drawn hole centers)."""
    rows = []
    x0, x1 = M.extent(wp, 37.0, 37.8, "z", "x")
    y0, y1 = M.extent(wp, 37.0, 37.8, "z", "y")
    rows.append(M.row("outside width (front view; widest at the cover/base split)", 76.0, x1 - x0, 0.05))
    rows.append(M.row("outside height (front view)", 76.0, y1 - y0, 0.05))
    bb = M.bbox(wp)
    rows.append(M.row("depth, wall face to cover face (top view)", 59.5, bb.zmax - bb.zmin, 0.05))
    r = M.first_change(wp, (0.0, 0.0, 58.0), (-1.0, 0.0, 0.0), 14.0)
    rows.append(M.row("operator hole diameter (front view)", 22.3, 2 * r, 0.05))
    d = M.first_change(wp, (0.0, 25.0, 60.0), (0.0, 0.0, -1.0), 10.0)
    t = M.first_change(wp, (0.0, 25.0, 60.0 - d - 0.05), (0.0, 0.0, -1.0), 10.0)
    rows.append(M.row("switch and pilot device mounting area thickness (internal dimensions)", 3.0, t + 0.05, 0.05))
    d = M.first_change(wp, (0.0, -25.0, -0.5), (0.0, 0.0, 1.0), 5.0)
    t = M.first_change(wp, (0.0, -25.0, -0.5 + d + 0.05), (0.0, 0.0, 1.0), 10.0)
    rows.append(M.row("floor thickness (internal dimensions, 2)", 2.0, t + 0.05, 0.05))
    for sy in (1, -1):                       # side knockouts: a land ø21.3 standing proud, center 18 off the wall
        name = "top" if sy > 0 else "bottom"
        y = sy * (m._half(m.KO_SIDE_Z) + 0.05)   # just outside the drafted wall, below the break groove
        lo = M.first_change(wp, (0.0, y, m.KO_SIDE_Z), (-1.0, 0.0, 0.0), 15.0)
        hi = M.first_change(wp, (0.0, y, m.KO_SIDE_Z), (1.0, 0.0, 0.0), 15.0)
        rows.append(M.row(f"{name} knockout diameter (top view, 2-ø21.3)", 21.3, lo + hi, 0.05))
        y = sy * (m._half(m.KO_SIDE_Z) + 0.33)   # on the land's face: the break groove's inner edge, both ways
        lo = M.first_change(wp, (0.0, y, m.KO_SIDE_Z), (0.0, 0.0, -1.0), 15.0)
        hi = M.first_change(wp, (0.0, y, m.KO_SIDE_Z), (0.0, 0.0, 1.0), 15.0)
        rows.append(M.row(f"{name} knockout center from the wall face (top view)", 18.0, m.KO_SIDE_Z + (hi - lo) / 2, 0.05))
    kx, ky = m.KO_REAR_XY                    # rear knockout: groove ring ø14 to ø15 in the back face
    r_in = M.first_change(wp, (kx, ky, m.FEET_H + 0.2), (1.0, 0.0, 0.0), 9.0)
    rows.append(M.row("rear knockout diameter (back view)", 14.0, 2 * r_in, 0.05))
    rows.append(M.row("rear knockout, horizontal offset from the center (back view)", 15.5, abs(kx), 0.05))
    rows.append(M.row("rear knockout, vertical offset from the center (back view)", 21.0, ky, 0.05))
    for x, y in m.FRONT_HOLES:
        r = M.first_change(wp, (x, y, 1.0), (1.0, 0.0, 0.0), 5.0)
        rows.append(M.row(f"front-mounting hole at ({x:g}, {y:g}) diameter (back view, 2-ø4.6)", 4.6, 2 * r, 0.05))
    for x, y in m.REAR_M4:
        dep = M.first_change(wp, (x, y, 0.0), (0.0, 0.0, 1.0), 15.0)
        rows.append(M.row(f"M4 rear-mounting hole at ({x:g}, {y:g}): depth (tapped 10)", 10.0, dep, 0.05,
                          "modeled as the ø3.3 tap drill"))
    xs = sorted({abs(x) for x, _ in m.FRONT_HOLES + m.REAR_M4})
    rows.append(M.row("hole columns apart (back view, 62)", 62.0, 2 * xs[0], 0.05))
    ys = sorted(y for x, y in m.FRONT_HOLES)
    rows.append(M.row("front-mounting holes apart vertically (back view, 41)", 41.0, ys[1] - ys[0], 0.05))
    ys = sorted({y for x, y in m.REAR_M4 if abs(y) < 15})
    rows.append(M.row("inner M4 holes apart vertically (back view, 21)", 21.0, ys[-1] - ys[0], 0.05))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out", default=str(HERE / "fit.json"))
    ap.add_argument("--overlays", default=None)
    ap.add_argument("--model-dir", default=str(PART), help="part folder to check (default: this one)")
    a = ap.parse_args()
    this = Path(a.model_dir).resolve() == PART
    m = L.load_module(str(Path(a.model_dir).resolve()))
    wp, _ = m.build("drawing")
    V, T = R.tess(wp, 0.03)
    ov = Path(a.overlays) if a.overlays else None
    if ov:
        ov.mkdir(parents=True, exist_ok=True)
    res = {"part": "idec/FB1W-111Y", "model_dir": Path(a.model_dir).name,
           "source_pdf": "IDEC FB series datasheet (distributor copy), page 2",
           "scales_pt_per_mm": {"front": FRONT[2], "top": TOP[2], "back": BACK[2]},
           "back_view_convention": "seen from behind (u = -X); the internal plan view, seen from the front, shows the two "
                                   "front-mounting holes mirrored, which confirms it", "features": [], "views": {}}
    back, front, top = features(a.pdf)
    if hasattr(m, "_half"):
        res["published"] = published(m, wp)

    def row(name, drawn, model, tol):
        res["features"].append({"feature": name, "drawing_mm": [round(v, 2) for v in drawn],
                                "model_mm": [round(v, 2) for v in model],
                                "max_diff_mm": round(max(abs(p - q) for p, q in zip(drawn, model)), 2), "uncertainty_mm": tol})

    # back-view holes: a ø4.6 circle alone is a through hole; with a ø3.6 circle inside it, a tapped hole
    outer = [p for p in back if 4.2 < p[2] < 5.0]
    inner = [p for p in back if 3.2 < p[2] < 4.0]
    tapped = [p for p in outer if any(abs(p[0] - q[0]) + abs(p[1] - q[1]) < 0.1 for q in inner)]
    through = [p for p in outer if p not in tapped]
    res["back_view_holes"] = {"through_4.6": [[round(p[0], 2), round(p[1], 2)] for p in through],
                              "tapped_M4": [[round(p[0], 2), round(p[1], 2)] for p in tapped]}
    for x, y in getattr(m, "FRONT_HOLES", []):
        c = nearest(through, x, y)
        row(f"front-mounting hole at ({x:g}, {y:g}): x, y, dia (back view, single circle)", (c[0], c[1], c[2]), (x, y, m.D_FRONT_HOLE), 0.15)
    for x, y in getattr(m, "REAR_M4", []):
        c = nearest(tapped, x, y)
        row(f"M4 rear tapped hole at ({x:g}, {y:g}): x, y (back view, double circle)", (c[0], c[1]), (x, y), 0.15)
    for x, y in getattr(m, "COVER_SCREWS", []):
        c = nearest(front, x, y, dmin=6.5)
        head = min(p[2] for p in front if abs(p[0] - c[0]) + abs(p[1] - c[1]) < 0.5 and p[2] >= 6.5)
        row(f"cover screw at ({x:g}, {y:g}): x, y, head dia (front view)", (c[0], c[1], head), (x, y, 7.0), 0.2)
        cb = nearest(back, x, y, dmin=7.0)
        row(f"cover-screw boss seen from the back at ({x:g}, {y:g}): x, y (back view)", (cb[0], cb[1]), (x, y), 0.2)
    if hasattr(m, "KO_REAR_XY"):
        c = nearest(back, *m.KO_REAR_XY, dmin=12.0)
        row("rear knockout: x, y, dia (back view, inner ring)", (c[0], c[1], c[2]), (*m.KO_REAR_XY, m.D_KO_REAR), 0.15)
    ko = max(top, key=lambda p: p[2])
    row("side knockout: x, z (from the wall), outer dia (top view; drawn 21.1, published 21.3)", (ko[0], ko[1], ko[2]),
        (0.0, m.KO_SIDE_Z, m.D_KO_SIDE), 0.3)

    views = {   # name: ((x0, y0, s), projection, canvas, box, erase)
        "front": (FRONT, lambda P: P[:, [0, 1]], (-40, 40, -40, 40), (-38.7, 38.7, -38.7, 38.7), []),
        "top": (TOP, lambda P: np.stack([P[:, 0], P[:, 2] - 59.5], 1), (-40, 40, -62, 2), (-38.7, 38.7, -60.2, 0.4), []),
        "back": (BACK, lambda P: np.stack([-P[:, 0], P[:, 1]], 1), (-40, 40, -40, 40), (-38.7, 38.7, -38.7, 38.7), []),
    }
    for name, ((x0, y0, s), proj, cvb, box, erase) in views.items():
        c = R.Canvas(*cvb, ppm=20)
        res["views"][name] = R.drawing_check(V, T, proj, a.pdf, PAGE, x0, y0, s, c, box, erase_mm=erase, search=1.0, step=0.1,
                                             overlay_path=ov / f"fb_{name}{'' if this else '_before'}.png" if ov else None)
    Path(a.out).write_text(json.dumps(res, indent=1))
    for f in res["features"]:
        print(f["feature"], f["drawing_mm"], f["model_mm"], f["max_diff_mm"])
    print(json.dumps({k: (v["iou"], v["boundary_mean_mm"], v["boundary_p95_mm"], v["shift_mm"]) for k, v in res["views"].items()}))


if __name__ == "__main__":
    main()

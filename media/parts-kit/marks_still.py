"""One 1920 x 1080 still of ping G's threads and makers' marks, for the v4 video: six close-ups of library parts drawn
with threads=True or markings=True (cad/library/standards/THREADS.md and MARKINGS.md). Vendor CAD is never loaded
(CNT_VENDOR_CAD=off and source "drawing"); every view is drawn from the library's own reconstruction.

    CNT_VENDOR_CAD=off xvfb-run -n 171 -s "-screen 0 1920x1080x24" $PY media/parts-kit/marks_still.py

Writes out/marks/marks_still.png and out/marks/marks_still.json (the parts, options, commit and checks). Each panel
is checked: its view must not be blank, and the text must fit its panel; the whole frame must be 1920 x 1080.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "design" / "build-animations"))
sys.path.insert(0, str(ROOT / "cad" / "library"))
sys.path.insert(0, str(HERE))
os.environ.setdefault("CNT_VENDOR_CAD", "off")
import engine as E   # noqa: E402
import kit_data as KD  # noqa: E402
import libcad as L  # noqa: E402

W, H, TOP, BOT = E.W, E.H, E.TOP, E.BOT
OUT = HERE / "out" / "marks"
COLS, ROWS = 3, 2
GAP = 16                                  # px between panels
LABEL_H = E.TEXT_PX + 20                  # label row under each view
TITLE = "Threads and makers' marks are now drawn on the library parts."
TAG = "RENDER"
SOURCE = "library drawings with threads and marks; no vendor CAD"

# (library ref, label, what to frame, view direction from the target toward the camera, kind, extras)
# frame: "all" for the whole part, else (name fragments, margin): the solids whose names hold a fragment (the marks)
# set the view, grown by the margin so the face around them shows. extras: "up" (the screen's up axis, to lay a long
# part across the panel), "cut" (axis, keep side: the part cut on its center plane so inner threads show) and
# "window" (fractions of the part's box along x, y and z to frame, for a close-up of one feature).
PANELS = [
    ("mcmaster-carr/91292A125", "M5 x 0.8 screw thread", "all", (0.15, -1.0, 0.12), "threads", {}),
    ("kurt-j-lesker/HBS25028138", "1/4-28 CF bolt and nut", "all", (-0.3, -1.0, 0.3), "threads",
     {"up": (-1.0, 0.0, 0.0)}),
    ("swagelok/SS-400-3", "7/16-20 nut, cut open", "window", (-0.12, -1.0, 0.16), "threads",
     {"cut": ("y", 1), "window": ((0.28, 0.72), (0.0, 1.0), (0.5, 1.0))}),
    ("alicat/MC-1SLPM-D-DB9M", "Alicat logo", (["logo"], 1.9), (0.25, -1.0, 0.18), "markings", {}),
    ("mobile-industrial-robots/mir-charge-48v", "MiR charger wordmark", (["logo"], 1.7), (1.0, 0.3, 0.22),
     "markings", {}),
    ("mti/OTF-1200X-S", "MTI furnace labels", (["label_", "badge_", "logo_"], 1.15), (0.18, -1.0, 0.1),
     "markings", {}),
]


def _tol(shape) -> tuple[float, float]:
    b = shape.BoundingBox()
    d = math.dist((b.xmin, b.ymin, b.zmin), (b.xmax, b.ymax, b.zmax))
    return min(max(d / 3000.0, 0.004), 0.25), 0.12


def solids(ref: str):
    """[(name, cq.Shape, color hex)] for the part with every option the close-up needs (markings, threads, knurl)."""
    m = L.load_module(ref)
    fn = KD._parts_fn(m)
    out = []
    if fn is not None:
        ps = fn(**KD._kw(fn))
        items = ps.items() if isinstance(ps, dict) else ((t[0], tuple(t[1:])) for t in ps)
        for n, v in items:
            if isinstance(v, dict):
                shape, c = v.get("shape"), v.get("color") or "#9aa0a6"
            elif isinstance(v, tuple):
                shape, c = v[0], next((x for x in v[1:] if isinstance(x, str)), "#9aa0a6")
            else:
                shape, c = v, "#9aa0a6"
            if shape is None:
                continue
            sh = shape.val() if hasattr(shape, "val") and not hasattr(shape, "BoundingBox") else shape
            if hasattr(sh, "vals"):
                vals = sh.vals()
                import cadquery as cq
                sh = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
            out.append((n, sh, c))
        if out:
            return out, {k: True for k in KD._kw(fn)}
    kw = KD._kw(m.build)
    r = m.build("drawing", **kw)
    wp = r[0] if isinstance(r, tuple) else r
    vals = wp.vals()
    import cadquery as cq
    sh = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    return [("part", sh, "#a9adb2")], {k: True for k in kw}


def mesh(sh):
    import pyvista as pv
    tol, ang = _tol(sh)
    vs, tris = sh.tessellate(tol, ang)
    if not tris:
        return None
    pts = np.array([(v.x, v.y, v.z) for v in vs], np.float64)
    f = np.hstack([np.full((len(tris), 1), 3), np.asarray(tris)]).ravel()
    return pv.PolyData(pts, f)


def camera_for(pts: np.ndarray, v, aspect: float, margin: float, up_axis=(0.0, 0.0, 1.0)):
    v = np.asarray(v, float) / np.linalg.norm(v)
    right = np.cross(-v, np.asarray(up_axis, float))
    right /= np.linalg.norm(right)
    up = np.cross(right, -v)
    c = (pts.min(0) + pts.max(0)) / 2
    x, y = (pts - c) @ right, (pts - c) @ up
    c = c + right * (x.max() + x.min()) / 2 + up * (y.max() + y.min()) / 2
    P = pts - c
    x, y, z = P @ right, P @ up, P @ v
    tv = math.tan(math.radians(E.VIEW_ANGLE / 2))
    th = tv * aspect
    d = max(np.max(np.abs(x) * margin / th + z), np.max(np.abs(y) * margin / tv + z), 1.0)
    return c, c + v * d, d


def _cut(sh, axis: str, keep: int):
    """The shape cut on its bounding box's center plane normal to `axis`, keeping the side `keep` (+1 or -1)."""
    import cadquery as cq
    b = sh.BoundingBox()
    lo, hi = [b.xmin - 1, b.ymin - 1, b.zmin - 1], [b.xmax + 1, b.ymax + 1, b.zmax + 1]
    k = "xyz".index(axis)
    mid = (lo[k] + hi[k]) / 2
    if keep > 0:
        lo[k] = mid
    else:
        hi[k] = mid
    box = cq.Solid.makeBox(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], cq.Vector(*lo))
    return sh.intersect(box)


def render_panel(pl, ref, frame, v, size, extras=None) -> tuple[np.ndarray, dict]:
    extras = extras or {}
    parts, opts = solids(ref)
    if "cut" in extras:
        parts = [(n, _cut(sh, *extras["cut"]), c) for n, sh, c in parts]
    pl.clear_actors()
    pl.window_size = [int(size[0]), int(size[1])]
    all_pts, focus_pts, n_tri = [], [], 0
    for n, sh, c in parts:
        m = mesh(sh)
        if m is None:
            continue
        n_tri += m.n_cells
        all_pts.append(m.points)
        if isinstance(frame, tuple) and any(k in n for k in frame[0]):
            focus_pts.append(m.points)
        pl.add_mesh(m, color=c, smooth_shading=True, split_sharp_edges=True, feature_angle=35, specular=0.25,
                    specular_power=20, diffuse=0.85, ambient=0.18)
    pts = np.vstack(focus_pts if focus_pts else all_pts)
    if "window" in extras:
        lo, hi = pts.min(0), pts.max(0)
        fr = np.asarray(extras["window"], float)          # rows x, y, z; columns from, to
        pts = pts[np.all((pts >= lo + (hi - lo) * fr[:, 0]) & (pts <= lo + (hi - lo) * fr[:, 1]), axis=1)]
    margin = 1.12 if frame in ("all", "window") else frame[1]
    up_axis = extras.get("up", (0.0, 0.0, 1.0))
    c, pos, d = camera_for(pts, v, size[0] / size[1], margin, up_axis)
    pl.camera.focal_point = tuple(c)
    pl.camera.position = tuple(pos)
    pl.camera.up = tuple(up_axis)
    pl.camera.view_angle = E.VIEW_ANGLE
    pl.camera.clipping_range = (max(0.05, d * 0.02), d * 8 + 3000)
    pl.render()                 # pyvista only renders on a plotter's first screenshot(); later ones need this
    img = np.asarray(pl.screenshot(return_img=True))[:, :, :3]
    whole = frame == "all"
    info = {"ref": ref, "options": sorted(opts), "solids": len(parts), "triangles": int(n_tri),
            "framed": ("whole part" if whole else f"window {extras['window']} of the part's box" if frame == "window"
                       else "the marks (" + ", ".join(frame[0]) + f") x {frame[1]}"),
            "focus_solids": len(focus_pts), "whole_part_in_view": bool(whole and _ring_clear(img)),
            "cut_open": "on the center plane normal to " + extras["cut"][0] if "cut" in extras else "no"}
    return img, info


def _ring_clear(img, px=4):
    ring = np.concatenate([img[:px].reshape(-1, 3), img[-px:].reshape(-1, 3), img[:, :px].reshape(-1, 3),
                           img[:, -px:].reshape(-1, 3)])
    return bool((ring.min(axis=1) >= 245).all())


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    pw = (W - 2 * E.MARGIN - (COLS - 1) * GAP) // COLS
    ph = (H - TOP - BOT - (ROWS - 1) * GAP) // ROWS
    vh = ph - LABEL_H
    pl = E.Clip._plotter((pw, vh), "white", "ssaa")
    frame = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(frame)
    ft = E.font(E.TITLE_PX, True)
    lines = E.wrap(TITLE, ft, W - 2 * E.MARGIN)
    assert len(lines) <= 2, lines
    lh = E.TITLE_PX + 12
    y0 = (TOP - lh * len(lines)) // 2 + 2
    for k, ln in enumerate(lines):
        d.text((E.MARGIN, y0 + k * lh), ln, font=ft, fill=E.INK)
    fx = E.font(E.TEXT_PX)
    infos, checks = [], []
    for i, (ref, label, fr, v, kind, extras) in enumerate(PANELS):
        col, row = i % COLS, i // COLS
        x0 = E.MARGIN + col * (pw + GAP)
        yv = TOP + row * (ph + GAP)
        print(f"{ref} ...", flush=True)
        img, info = render_panel(pl, ref, fr, v, (pw, vh), extras)
        assert img.shape[:2] == (vh, pw), img.shape
        blank = bool((img.min(axis=2) >= 245).mean() > 0.985)
        frame.paste(Image.fromarray(img), (x0, yv))
        if fr != "all":     # a close-up: a gray border says the view is cut from a larger part
            d.rectangle([x0, yv, x0 + pw - 1, yv + vh - 1], outline=E.GRAY, width=2)
        tw = fx.getlength(label)
        fits = tw <= pw
        d.text((x0, yv + vh + 6), label, font=fx, fill=E.INK)
        info.update({"label": label, "kind": kind, "panel_px": [pw, vh], "label_px": round(tw), "label_fits": fits,
                     "blank": blank})
        infos.append(info)
        checks.append(fits and not blank and (fr != "all" or info["whole_part_in_view"]))
        print(f"  {info['solids']} solids, {info['triangles']} triangles, label {round(tw)} of {pw} px, "
              f"blank {blank}, whole {info['whole_part_in_view']}", flush=True)
    yb = H - BOT
    tw = fx.getlength(TAG + "   ")
    d.text((E.MARGIN, yb + 14 + E.TEXT_PX + 26), TAG, font=fx, fill=E.GRAY)
    src_fits = fx.getlength(SOURCE) <= W - 2 * E.MARGIN - tw
    d.text((E.MARGIN + tw, yb + 14 + E.TEXT_PX + 26), SOURCE, font=fx, fill=E.DARK)
    frame.save(OUT / "marks_still.png")
    commit = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%h"], capture_output=True,
                            text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", "cad/library"],
                           capture_output=True, text=True).stdout.strip()
    ok = all(checks) and src_fits and frame.size == (W, H)
    rec = {"file": "out/marks/marks_still.png", "size": list(frame.size), "commit": commit,
           "library_clean": not dirty, "vendor_cad": os.environ.get("CNT_VENDOR_CAD"), "title": TITLE,
           "title_lines": len(lines), "tag": f"{TAG}: {SOURCE}", "source_fits": src_fits, "panels": infos,
           "all_checks_pass": ok}
    (OUT / "marks_still.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(f"wrote {OUT / 'marks_still.png'}; checks {'pass' if ok else 'FAIL'}", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

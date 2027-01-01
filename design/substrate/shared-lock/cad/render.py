#!/usr/bin/env python3
"""Stills of the shared load lock (issue 119): the whole arrangement, the lock cut open with a forest presented to the
robot, and the exchange of a coated coupon from the sputter sled to the tube sled.

Every part comes from model.py's build(); nothing is drawn here except the text. No vendor file is read. Frames are
1920 x 1080 in the sputter module's layout (176 px title band, the view, 168 px bottom band with the parts in view and
the tag).

    CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/substrate/shared-lock/cad/render.py
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model as M  # noqa: E402
import cadquery as cq  # noqa: E402

pv.OFF_SCREEN = True
W, H, TOP, BOT = 1920, 1080, 176, 168
VW, VH = W, H - TOP - BOT
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
INK, GRAY = (26, 26, 26), (120, 120, 120)
CUT = {"load_lock", "top_flange", "reducer_6_45", "lower_cross", "adapter_inner", "sputter_gate", "spool", "gv_reducer",
       "sp_cross", "sp_end_flange_ny", "sp_end_flange_py", "sp_aperture_plate", "sp_far_flange", "sp_turbo_reducer",
       "gate_inner", "reducer", "lift_reducer"}


def commit() -> str:
    return subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                          text=True).stdout.strip()


def to_mesh(wp) -> pv.PolyData:
    vals = [v for v in wp.vals() if isinstance(v, cq.Shape)]
    shape = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    verts, tris = shape.tessellate(0.15, 0.25)
    pts = np.array([(v.x, v.y, v.z) for v in verts])
    faces = np.hstack([np.full((len(tris), 1), 3), np.array(tris)]).ravel()
    return pv.PolyData(pts, faces).compute_normals(split_vertices=True, auto_orient_normals=False)


def font(px):
    return ImageFont.truetype(FONT, px)


def bands(img, title, parts_line, tag):
    d = ImageDraw.Draw(img)
    f64, f48 = font(64), font(48)
    words, lines, cur = title.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f64) <= W - 80:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    lines.append(cur)
    assert len(lines) <= 2, f"title too long: {title}"
    for i, ln in enumerate(lines):
        d.text((40, 18 + i * 76), ln, font=f64, fill=INK)
    for i, (ln, col) in enumerate(((parts_line, INK), (tag, GRAY))):
        assert d.textlength(ln, font=f48) <= W - 80, f"bottom line too long: {ln}"
        d.text((40, H - BOT + 14 + i * 74), ln, font=f48, fill=col)


def shot(parts, cam, title, parts_line, tag, path, cut=None, hide=(), opac=None, zoom=None, parallel=None):
    pl = pv.Plotter(off_screen=True, window_size=(VW, VH))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    for n, d in parts.items():
        if n in hide:
            continue
        m = to_mesh(d["shape"])
        if cut is not None and n in CUT:
            m = m.clip(normal=cut[0], origin=cut[1], invert=False)
            if m.n_points == 0:
                continue
        op = d["opacity"] if opac is None else opac.get(n, d["opacity"])
        pl.add_mesh(m, color=d["color"], opacity=op, smooth_shading=True, specular=0.3)
    pl.camera_position = cam
    pl.camera.view_angle = 30.0
    if parallel:
        pl.enable_parallel_projection()
        pl.camera.parallel_scale = parallel
    if zoom:
        pl.camera.zoom(zoom)
    pl.renderer.ResetCameraClippingRange()
    pl.render_window.Render()
    img3 = pl.screenshot(return_img=True)
    pl.close()
    img = Image.new("RGB", (W, H), (255, 255, 255))
    img.paste(Image.fromarray(img3), (0, TOP))
    bands(img, title, parts_line, tag)
    img.save(path)
    return str(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "out" / "stills")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    tag = f"Render. Agent-proposed layout, issue 119. Commit {commit()}"
    X = M.XLL
    made = []
    # 1. the whole arrangement, during growth: the sputter module coating the next coupon
    p = M.build(M.CONFIGS["growth"])
    made.append(shot(p, [(X + 2600, -2900, 1900), (X - 350, 250, -150), (0, 0, 1)],
                     "One lock joins the tube and the sputter chamber: iron reaches the furnace without air",
                     "Furnaces, tube, lock and lid, sputter chamber, pumps, enclosure wall",
                     tag, a.out / "01_whole.png", zoom=1.45,
                     opac={"sp_cross": 1.0, "load_lock": 1.0, "lid": 1.0, "sp_far_flange": 1.0,
                           "enclosure_east_wall": 0.12}))
    # 2. the lock cut open at y = 0, a forest presented to the robot above the open lid's flange
    p = M.build(M.CONFIGS["present"])
    made.append(shot(p, [(X - 300, -820, 520), (X + 10, 40, 60), (0, 0, 1)],
                     "The lock cut open: the lift raises the forest through the top flange to the robot",
                     "Open lid, top flange, fork and carrier, tube sled aside, tube arm",
                     tag, a.out / "02_lock_present.png", cut=((0, 1, 0), (0, 0.0, 0)),
                     hide={"viewport_ny", "lock_gauge", "enclosure_east_wall"},
                     opac={"load_lock": 1.0, "top_flange": 1.0, "lid": 0.3, "sp_cross": 1.0}, zoom=1.1))
    # 3. the exchange: the sputter sled over the tube sled in the lock, the fork lifting the coated coupon off it
    p = M.build(M.CONFIGS["exchange_lifted"])
    made.append(shot(p, [(X + 520, -420, 330), (X, 60, 0), (0, 0, 1)],
                     "The exchange: the fork lifts the coated coupon off the sputter sled above the tube sled",
                     "Sputter sled and slots, fork and carrier, tube sled and post, rails",
                     tag, a.out / "03_exchange.png", cut=((-1, 0, 0), (X - 1.0, 0, 0)),
                     hide={"viewport_ny", "enclosure_east_wall", "lid", "lid_actuator", "x_arm"},
                     opac={"load_lock": 1.0, "sputter_sled": 0.75}))
    # 4. plan view from above (lid and top parts hidden), for the room layout
    p = M.build(M.CONFIGS["growth"])
    made.append(shot(p, [(X - 250, 330, 6000), (X - 250, 330, 0), (0, 1, 0)],
                     "From above: the lock and sputter module stand east of the enclosure wall",
                     "Plan view, growth configuration; enclosure wall in yellow",
                     tag, a.out / "04_plan.png", opac={"enclosure_east_wall": 0.6}, parallel=1000.0))
    (a.out / "stills.json").write_text(json.dumps(dict(stills=[Path(m).name for m in made], commit=commit()), indent=1))
    print("\n".join(made))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Stills of the sputter module (issue 119): outside, cut open, the coupon under the mask, a target change, loading.

Every part comes from model.py's build(); nothing is drawn here except the ellipsometer beam (a line along the axis
the model's ray check uses) and the text. No vendor file is read (run with CNT_VENDOR_CAD=off; the model draws every
part from drawings). Frames are 1920 x 1080 in the e-beam clip's layout: a 176 px title band (64 px text), the view,
and a 168 px bottom band (48 px: the parts in view, then the tag).

    CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/substrate/sputter-module/cad/render.py

Writes out/stills/*.png and out/stills/stills.json.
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
CUT = {"cross", "gun_reducer", "gun_nipple", "gun_mount", "turbo_reducer", "end_flange_nx", "gv_reducer", "gv_spool",
       "gate_valve", "load_lock", "ll_lid", "chimney", "aperture_plate", "frame", "end_flange_py", "end_flange_ny"}


def commit() -> str:
    return subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                          text=True).stdout.strip()


def to_mesh(wp) -> pv.PolyData:
    vals = [v for v in wp.vals() if isinstance(v, cq.Shape)]
    shape = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    verts, tris = shape.tessellate(0.1, 0.2)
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


def beam_line(side_lo=-1, side_hi=1):
    """The ellipsometer beam's axis from the source head's face to the spot and on to the detector's face."""
    pts = []
    for side in (side_lo, side_hi):
        u, s_in, s_out, s_port = M.port_frame(side)
        pts.append(M.SPOT + u * (s_port + 12.7 + M.V["adapter_l"]))
    return pv.Line(pts[0], M.SPOT, resolution=1), pv.Line(M.SPOT, pts[1], resolution=1)


def shot(parts, cam, title, parts_line, tag, path, cut=None, hide=(), beam=False, opac=None, focus_zoom=None):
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
    if beam:
        for ln in beam_line():
            pl.add_mesh(ln.tube(radius=1.2), color="#D55E00")
    pl.camera_position = cam
    pl.camera.view_angle = 30.0
    if focus_zoom:
        pl.camera.zoom(focus_zoom)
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
    c = commit()
    tag = f"Render. Agent-proposed, from makers' drawings. Commit {c}"
    load, dep = M.sled_positions()
    z_red, z_nip, z_top = M.gun_mount_z()
    lift = z_nip + 20.0 - M.z_target()
    made = []
    # 1. outside
    p = M.build()
    made.append(shot(p, [(-1500, -1750, 1250), (150, 0, 300), (0, 0, 1)],
                     "The sputter module: a 3 in. gun in a 6 in. nipple over a 10 in. cross, with a one-carrier load lock",
                     "Gun, nipple, cross, ellipsometer heads, load lock, transfer arm",
                     tag, a.out / "01_outside.png",
                     opac={"cross": 1.0, "gun_nipple": 1.0, "gun_reducer": 1.0, "end_flange_nx": 1.0,
                           "end_flange_ny": 1.0, "end_flange_py": 1.0, "load_lock": 1.0, "ll_lid": 1.0}))
    # 2. cut open at y = 0, looking along +y from the -y side
    made.append(shot(p, [(30, -560, 190), (30, 0, 95), (0, 0, 1)],
                     "Inside: the chimney and the sliding shutter keep iron off the windows, and the beam meets the twin",
                     "Chimney, shutter (open), crystal monitor, mask, sled, beam",
                     tag, a.out / "02_cut.png", cut=((0, 1, 0), (0, 0.0, 0)),
                     hide={"end_flange_ny", "se_window_ny", "se_head_ny", "se_snout_ny"}, beam=True,
                     opac={"cross": 1.0, "gun_nipple": 1.0, "gun_reducer": 1.0, "chimney": 1.0, "aperture_plate": 1.0}))
    # 3. the coupon under the mask, from above at an angle (plate hidden)
    made.append(shot(p, [(-100, -135, 130), (0, 0, M.FACE), (0, 0, 1)],
                     "The 0.1 mm mask hangs 0.3 mm over the sample and its twin; the beam's spot fits the twin's opening",
                     "Mask, carrier turned 90 degrees, rib, sample, twin, beam",
                     tag, a.out / "03_mask.png",
                     hide={"aperture_plate", "cross", "gun", "target", "chimney", "gun_nipple", "gun_reducer", "gun_mount",
                           "shutter", "qcm_head", "end_flange_ny", "end_flange_py", "se_snout_ny", "se_snout_py",
                           "se_window_ny", "se_window_py", "se_head_ny", "se_head_py", "frame", "turbo",
                           "turbo_reducer", "end_flange_nx", "shutter_drive", "gauge_pkr", "capman", "argon_inlet",
                           "vent_valve"}, beam=True))
    # 4. a target change
    pl_ = M.build(gun_lift=lift)
    made.append(shot(pl_, [(-1750, -1950, 1750), (100, 0, 470), (0, 0, 1)],
                     f"A target change: unbolt the mount, lift the gun {lift / 1000:.2f} m straight up; its top reaches "
                     f"{(M.V['z_center'] + M.z_target() + lift + M.V['gun_total_l']) / 1000:.2f} m",
                     "Gun and mount lifted; the nipple and cross stay put",
                     tag, a.out / "04_target_change.png",
                     opac={"cross": 1.0, "gun_nipple": 0.35, "gun_reducer": 1.0}))
    # 5. loading
    pld = M.build(sled_x=load, lid_open=True, gate_open=False, shutter_open=False)
    made.append(shot(pld, [(load + 200, -420, 560), (load - 30, 0, 0), (0, 0, 1)],
                     "Loading: the robot sets one carrier, turned 90 degrees, in the sled's pocket through the open lid",
                     "Load lock (lid open), sled, carrier, gate valve (shut)",
                     tag, a.out / "05_loading.png",
                     opac={"load_lock": 0.6, "ll_lid": 0.6}))
    (a.out / "stills.json").write_text(json.dumps(dict(commit=c, stills=[Path(m).name for m in made]), indent=1) + "\n")
    for m in made:
        print(m)


if __name__ == "__main__":
    main()

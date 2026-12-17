"""Renders and a short clip of option C's in-situ Raman head (issue 84). Agent-proposed, not built.

Stills (out/): raman_overview.png (the head beside option C), raman_section.png (section at the coupon with the
collection cone, the backlight's and camera's light paths), raman_closeup.png (the line on the forest's base).
Clip (out/raman_c_clip.mp4, about 14 s): the overview, a flight down to the section, the cone appearing.
Doumont rules (.claude/skills/doumont-figures/SKILL.md): one-sentence titles, direct labels, a gray RENDER tag.

Run (CadQuery venv, a display):  xvfb-run -a -s "-screen 0 1920x1080x24" python design/in-situ/raman-c/cad/render_raman.py [--no-clip]
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "design/growth/options/cad"))
sys.path.insert(0, str(HERE))
import render_opts as RO  # noqa: E402
import model_raman as MR  # noqa: E402

OUT = HERE / "out"
CONE_C = "#2a9d8f"


def parts(with_cone: bool = True, section: bool = False):
    """Option C (imaging view parts, light paths drawn) plus the Raman parts and the collection cone."""
    P, hide, cut = RO.c_imaging_parts(0.0)
    R, _ = MR.build_raman()
    for k, v in R.items():
        P[k] = v
    if with_cone:
        for k, s in MR.cones().items():
            P["cone_" + k] = dict(shape=s, bom="light path", color=CONE_C, opacity=0.45, material="", step=0,
                                  fidelity="", explode=(0, 0, 0), hot=False)
    names = tuple(cut[0]) + (("raman_box", "raman_snout", "backlight", "raman_camera_shield", "lens", "camera")
                             if section else ())
    return P, hide, (names, cut[1], cut[2])


def frame_band(P, cam, out, title, labels, tg, hide=(), opacity=None, clip_box=None, subtitle=None, view_angle=30.0):
    """render_opts.frame with a white band behind the title (for busy close-ups)."""
    pl = pv.Plotter(off_screen=True, window_size=(RO.W, RO.H), lighting="three lights")
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    for name, part in P.items():
        if part.get("bom") is None or name in hide:
            continue
        m = RO.to_poly(part["shape"], tol=0.02) if name in ("laser_line", "forest_show", "coupon") else RO.mesh(name, part, "s")
        if clip_box is not None and name in clip_box[0]:
            m = m.clip(normal=clip_box[1], origin=clip_box[2], invert=True)
        if m.n_points == 0:
            continue
        pl.add_mesh(m, color=part["color"], opacity=(opacity or {}).get(name, part.get("opacity", 1.0)),
                    smooth_shading=False, specular=0.15)
    pl.camera_position = cam
    pl.camera.view_angle = view_angle
    img = pl.screenshot(return_img=True)
    pts = RO.project(pl, [a for _, a, _ in labels], (RO.W, RO.H))
    pl.close()
    im = RO.overlay(RO.Image.fromarray(img), pts, title, labels, tg, subtitle, band=True)
    im.save(out)
    return im


def tag():
    return RO.tag_text("RENDER", "CadQuery 2.8, PyVista; option C's model with the Raman head")


OVERVIEW_CAM = [(1250.0, -1650.0, 900.0), (180.0, -120.0, -120.0), (0, 0, 1)]
OVERVIEW_LABELS = [
    ("Raman head on\ntwo stages", (120.0, MR.Y_D, MR.Z_D + 20), (1180, 260)),
    ("Dichroic box, behind\nthe backlight", (0.0, -172.0, 20.0), (60, 250)),
    ("Backlight, 470 nm\n(drawn see-through)", (-30.0, -214.1, -30.0), (60, 450)),
    ("Growth furnace", (-60.0, -185.2, -200.0), (60, 660)),
    ("Spectrometer (C22)", (470.0, -200.0, -240.0), (1180, 880)),
    ("Laser (C22a)", (700.0, -200.0, -206.0), (1480, 700)),
]
CLIP_OVERVIEW_CAM = [(1090.0, -1320.0, 760.0), (175.0, -115.0, -105.0), (0, 0, 1)]
SECTION_CAM = [(-1050.0, -60.0, 330.0), (0.0, 0.0, -20.0), (0, 0, 1)]
SECTION_LABELS = [
    ("Collection cone\nNA 0.058 x 0.043", (0.0, -95.0, -3.0), (560, 300)),
    ("Short-pass dichroic", (0.0, MR.Y_D + 6, MR.Z_D + 8), (1180, 300)),
    ("Raman head", (60.0, MR.Y_D, MR.Z_D + 21), (1450, 470)),
    ("Coupon on its sled", (0.0, 0.0, -5.8), (760, 860)),
    ("Light shield over\nthe camera's path", (0.0, 160.0, 26.0), (60, 330)),
    ("Backlight", (0.0, -205.0, 30.0), (1550, 620)),
]
CLOSE_CAM = [(-2.2, -13.0, -3.9), (0.0, -6.5, -5.70), (0, 0, 1)]
CLOSE_LABELS = [
    ("Forest's side face", (-0.6, -6.5, -4.9), (120, 330)),
    ("Laser line, 2 mm long,\n60 µm tall", (-0.5, -6.52, -5.72), (560, 700)),
    ("Coupon top", (0.4, -6.9, -5.8), (1220, 800)),
]


def line_strip(P):
    """The laser line on the forest's face, drawn as a thin bright slab (2 mm x 60 um x 20 um)."""
    s = MR.B(-1.0, 1.0, -6.52, -6.50, MR.SPOT[2] - 0.03, MR.SPOT[2] + 0.03)
    P["laser_line"] = dict(shape=s, bom="light path", color="#2ecc40", opacity=1.0, material="", step=0, fidelity="",
                           explode=(0, 0, 0), hot=False)
    P["forest_show"] = dict(P["forest"], bom="forest", color="#2b2b2b", opacity=1.0)


def stills():
    OUT.mkdir(exist_ok=True)
    import model_c as M
    Pfull = M.build(M.P0, "run")
    R, _ = MR.build_raman()
    Pfull.update(R)
    hide = tuple(k for k in Pfull if k.startswith("furnace_preheat") or k.startswith("x_arm") or k.startswith("y_arm")
                 or k in ("platform_preheat", "shims_preheat", "deck"))
    RO.frame(Pfull, OVERVIEW_CAM, OUT / "raman_overview.png",
             "The Raman head shares the backlight's window flat, through a dichroic in a 47 mm gap",
             OVERVIEW_LABELS, tag(), hide=hide, opacity={"tube": 0.45, "backlight": 0.35})
    P, hide2, cut = parts(section=True)
    RO.frame(P, SECTION_CAM, OUT / "raman_section.png",
             "The Raman light leaves the slot the camera's backlight already uses",
             SECTION_LABELS, tag(), hide=hide2, clip_box=cut, opacity={"tube": 0.30},
             subtitle="Section at the coupon; orange: backlight and camera paths; teal: Raman collection cone")
    P3, hide3, cut3 = parts(with_cone=False, section=True)
    line_strip(P3)
    frame_band(P3, CLOSE_CAM, OUT / "raman_closeup.png",
               "The laser line sits 75 µm above the coupon, on the newest nanotubes",
               CLOSE_LABELS, tag(), hide=hide3 + ("camera_field", "backlight_field", "tube", "forest"),
               subtitle="Root growth: the forest's base is the material made in the last minutes")


def lerp_cam(a, b, t):
    """Ease in and out; focal point linear, view direction normalized, distance geometric (smooth zooms)."""
    s = 0.5 - 0.5 * math.cos(math.pi * t)
    pa, fa, ua = (np.array(v, float) for v in a)
    pb, fb, ub = (np.array(v, float) for v in b)
    da, db = pa - fa, pb - fb
    la, lb = np.linalg.norm(da), np.linalg.norm(db)
    d = da / la * (1 - s) + db / lb * s
    d /= np.linalg.norm(d)
    f = fa * (1 - s) + fb * s
    dist = la ** (1 - s) * lb ** s
    u = ua * (1 - s) + ub * s
    return [tuple(f + d * dist), tuple(f), tuple(u / np.linalg.norm(u))]


def clip(fps: int = 30):
    import imageio.v2 as imageio
    P, hide, cut = parts(section=True)
    line_strip(P)
    pl = pv.Plotter(off_screen=True, window_size=(RO.W, RO.H), lighting="three lights")
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    actors = {}
    for name, part in P.items():
        if part.get("bom") is None or name in hide:
            continue
        m = RO.mesh(name, part, "s")
        if name in cut[0]:
            m = m.clip(normal=cut[1], origin=cut[2], invert=True)
        if m.n_points == 0:
            continue
        op = {"tube": 0.30}.get(name, part.get("opacity", 1.0))
        actors[name] = (pl.add_mesh(m, color=part["color"], opacity=op, smooth_shading=False, specular=0.15), op)
    segs = [  # (camera from, camera to, seconds, title, subtitle, cone and light paths on)
        (CLIP_OVERVIEW_CAM, CLIP_OVERVIEW_CAM, 2.5, "Option C's Raman head sits on the furnace's front, beside the backlight",
         "Agent-proposed for issue 84, not built", False),
        (CLIP_OVERVIEW_CAM, SECTION_CAM, 3.0, "A dichroic passes the 470 nm backlight and turns the Raman light to the head",
         None, False),
        (SECTION_CAM, SECTION_CAM, 3.0, "The collection cone leaves through the slot the backlight already uses",
         "Teal: Raman collection cone, NA 0.058 x 0.043; orange: camera and backlight paths", True),
        (SECTION_CAM, CLOSE_CAM, 3.5, "The laser line sits 75 µm above the coupon, on the newest nanotubes", None, False),
        (CLOSE_CAM, CLOSE_CAM, 3.0, "The laser line sits 75 µm above the coupon, on the newest nanotubes",
         "Middle case: G/D to +-10 % in 27 s at 750 C (model, not measured)", False),
    ]
    pl.camera_position = CLIP_OVERVIEW_CAM
    pl.camera.view_angle = 30.0
    pl.show(auto_close=False, interactive=False)        # the first render; later frames move only the camera
    path = OUT / "raman_c_clip.mp4"
    w = imageio.get_writer(path, fps=fps, codec="libx264", quality=8, macro_block_size=8)
    n = 0
    for a, b, sec, title, sub, cone in segs:
        for k in ("cone_to_dichroic", "cone_to_objective", "camera_field", "backlight_field"):
            if k in actors:
                actors[k][0].SetVisibility(cone or k.endswith("_field") and a is not SECTION_CAM and b is not CLOSE_CAM
                                           and a is not CLOSE_CAM)
        if "tube" in actors:
            actors["tube"][0].SetVisibility(b is not CLOSE_CAM)
        frames = int(sec * fps)
        hold = a == b
        img_hold = None
        for f in range(frames):
            if hold and img_hold is not None:
                w.append_data(img_hold)
                n += 1
                continue
            pl.camera_position = lerp_cam(a, b, f / max(1, frames - 1))
            pl.camera.view_angle = 30.0
            pl.reset_camera_clipping_range()
            pl.render()
            img = pl.screenshot(return_img=True)
            im = RO.overlay(RO.Image.fromarray(img), [], title, [], tag(), sub, band=True)
            arr = np.asarray(im)
            w.append_data(arr)
            n += 1
            if hold:
                img_hold = arr
    w.close()
    pl.close()
    print(f"clip: {path} ({n} frames, {n / fps:.1f} s)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-clip", action="store_true")
    ap.add_argument("--clip-only", action="store_true")
    a = ap.parse_args()
    if not a.clip_only:
        stills()
    if not a.no_clip:
        clip()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

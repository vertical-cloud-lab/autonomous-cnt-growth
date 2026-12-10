#!/usr/bin/env python3
"""Turntable clip: the end-effector stack rebuilt from drawings (left) beside the makers' own geometry (right).

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/robotics/cad/turntable.py \
        --out /tmp/ee_turntable.mp4 [--seconds 10 --fps 30]

Left: UR12e tool flange and wrist 3 (UR's drawing), GRP-ES-CPL-077 coupling and Hand-E (Robotiq's manual
drawings), D405 (Intel's dimensions). Right: UR's wrist3 mesh (BSD-3) and Intel's mesh (Apache-2.0); the Robotiq
parts are the reconstruction on both sides unless --robotiq-step is given, because Robotiq's site terms forbid
publishing its materials (the first clip, YouTube UAZUd5hCEa8, was made with Robotiq's STEP on the right). Both
sides carry the same drawn parts (fingers on the racks, camera bracket on the M4 holes); the Hand-E racks sit at
the stroke of Robotiq's STEP (22.01 mm). The makers' files are read from the gitignored cad/vendor-cache/ and are
not committed; the clip is a render, not a photo.
"""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("robotics_cadlib", HERE / "cadlib.py")
cl = importlib.util.module_from_spec(spec)
sys.modules["robotics_cadlib"] = cl
spec.loader.exec_module(cl)


def stacks(robotiq_step: bool = False):
    ur = cl.load("universal-robots/ur12e-1300")
    cpl = cl.load("robotiq/grp-es-cpl-077")
    hnd = cl.load("robotiq/hnd-grp")
    fing = cl.load("fingers")
    brk = cl.load("camera_bracket")
    cam = cl.load("intel-realsense/82635dsd405")
    s0 = hnd.G["vendor_stroke"]
    seat = np.eye(4)
    seat[2, 3] = cpl.C["seat_z"]
    org, xd, zd = brk.camera_pose()
    tc = np.eye(4)
    tc[:3, :3] = np.column_stack([xd, np.cross(zd, xd), zd])
    tc[:3, 3] = org

    def common():
        out = []
        for side in (1, -1):
            f = cl.to_trimesh(fing.build(side, s0), 0.15)
            f.apply_transform(seat)
            out.append((f, "#d35400"))
        b = cl.to_trimesh(brk.build(), 0.2)
        b.apply_transform(seat)
        out.append((b, "#7f8c8d"))
        return out

    left = [(cl.to_trimesh(ur.build("flange"), 0.2), "#9aa4ad"), (cl.to_trimesh(cpl.drawing(), 0.3), "#3a3a3a")]
    g = cl.to_trimesh(hnd.drawing(s0), 0.3)
    g.apply_transform(seat)
    left.append((g, "#2a2a2a"))
    c = cl.to_trimesh(cam.build(), 0.1)
    c.apply_transform(seat @ tc)
    left += common() + [(c, "#222222")]

    right = []
    w3 = ur.link_mesh("wrist3", "visual")
    if w3 is not None:
        right.append((w3, "#5d8aa8"))
    for mod, tol in ((cpl, 0.4), (hnd, 0.3)):
        if robotiq_step:
            try:
                v = cl.to_trimesh(mod.build("vendor")[0], tol)
            except FileNotFoundError:
                continue
        else:
            v = cl.to_trimesh(mod.drawing() if mod is cpl else mod.drawing(s0), tol)
        if mod is hnd:
            v.apply_transform(seat)
        right.append((v, "#2f4f6f"))
    cm = cam.vendor_mesh()
    if cm is not None:
        cm = cm.copy()
        cm.apply_transform(seat @ tc)
        right.append((cm, "#1f3a52"))
    right += common()
    return left, right


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seconds", type=float, default=10.0)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--robotiq-step", action="store_true", help="show Robotiq's STEP on the right (not for publishing)")
    a = ap.parse_args()
    import imageio.v2 as imageio
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont

    commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                            cwd=HERE).stdout.strip()
    left, right = stacks(a.robotiq_step)
    flip = np.diag([1.0, -1.0, -1.0, 1.0])   # flange on top, fingers pointing down, as on the arm
    gap = 95.0
    pv.OFF_SCREEN = True
    W, H = 1280, 720
    p = pv.Plotter(off_screen=True, window_size=(W, H))
    p.set_background("white")
    p.enable_anti_aliasing("fxaa")
    actors = []
    for items, dx in ((left, -gap), (right, gap)):
        for m, col in items:
            mm = m.copy()
            mm.apply_transform(flip)
            act = p.add_mesh(cl.pv_mesh(mm), color=col, smooth_shading=True, specular=0.25)
            actors.append((act, dx))
    zc = -62.0   # middle of the stack: wrist top +48.75, fingertips -156.7 (flipped)
    p.camera_position = [(0.0, -720.0, zc + 190.0), (0.0, 0.0, zc), (0, 0, 1)]
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    n = int(a.seconds * a.fps)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    wr = imageio.get_writer(a.out, fps=a.fps, codec="libx264", quality=8, pixelformat="yuv420p", macro_block_size=8)
    for k in range(n):
        th = 2 * np.pi * k / n
        c, s = np.cos(th), np.sin(th)
        for act, dx in actors:
            t = np.array([[c, -s, 0, dx], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)
            act.user_matrix = t
        p.render()
        img = Image.fromarray(p.screenshot(return_img=True))
        dr = ImageDraw.Draw(img)
        dr.rectangle((0, 0, W, 64), fill=(255, 255, 255))
        dr.text((20, 8), "UR12e flange, Robotiq coupling and Hand-E, custom fingers, D405 on its bracket", fill=(20, 20, 20), font=f1)
        dr.text((W * 0.20, 38), "Rebuilt from drawings", fill=(60, 60, 60), font=f2)
        dr.text((W * 0.60, 38), "Makers' CAD (UR, Robotiq, Intel)" if a.robotiq_step else
                "Makers' CAD (UR, Intel); Robotiq parts redrawn", fill=(47, 79, 111), font=f2)
        dr.rectangle((0, H - 26, W, H), fill=(255, 255, 255))
        dr.text((20, H - 22), f"Render, not a photo. autonomous-cnt-growth {commit}, design/robotics/cad/turntable.py. "
                f"Orange and gray: this project's parts. Units mm.", fill=(80, 80, 80), font=f2)
        wr.append_data(np.asarray(img))
    wr.close()
    p.close()
    print("wrote", a.out, n, "frames")
    return 0


if __name__ == "__main__":
    sys.exit(main())

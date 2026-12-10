#!/usr/bin/env python3
"""Turntable clip of the Reconstruction 15 panel devices (our CAD only, colored by material): the TDK-Lambda
Z20-10-U, the Omron E5CC-QX2ASM-800 and the four IDEC parts. Each part turns once with its name and its check
numbers on screen. No photos, frames or vendor files are used.

    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/library/tdk-lambda/turntable_panel_devices.py \
        --out /tmp/r15/turntable.mp4 [--parts tdk-lambda/Z20-10-U omron/E5CC-QX2ASM-800 ...]

Frames go to a temporary folder; ffmpeg (on PATH or --ffmpeg) encodes H.264 at 25 fps.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

LIB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LIB))
import libcad  # noqa: E402

SIZE = (1280, 720)
FPS = 25
TURN_FRAMES = 100          # one full turn
HOLD_FRAMES = 20           # still frame with the title before the turn
ZOOM = {"tdk-lambda/Z20-10-U": 1.3}   # a long box: its bounding sphere is much bigger than its height

CAPTIONS = {
    "tdk-lambda/Z20-10-U": ("TDK-Lambda Z20-10-U (Z+ 200 W)",
                            "drawing IoU 0.99 (3 views); video frames 0.96 to 0.99; f = 1300 px from a 3/4 view"),
    "omron/E5CC-QX2ASM-800": ("Omron E5CC-QX2ASM-800 limit controller",
                              "drawing IoU 0.97 to 0.99 (3 views); video frames 0.94 straight-on, 0.95 oblique (f = 1500 px)"),
    "idec/FB1W-111Y": ("IDEC FB1W-111Y one-hole box (E-stop)",
                       "22 published dimensions exact; drawing IoU 0.99 (3 views); video frame 0.993, screws 4.4 px RMS"),
    "idec/FB1W-111Z": ("IDEC FB1W-111Z one-hole box (reset)", "same molding as the FB1W-111Y, in beige; same checks"),
    "idec/HW1B-M1F10-S": ("IDEC HW1B-M1F10-S blue reset pushbutton",
                          "published dimensions exact; drawing IoU 0.98 (3 views); video frame 0.983, rim 3.5 px RMS"),
    "idec/XW1E-BV402M-R": ("IDEC XW1E-BV402M-R emergency stop",
                           "drawing IoU 0.98 (3 views); video frame IoU 0.977, 1.5 px RMS on held-out points"),
}


def poly(shape, tol=0.05, ang=0.2):
    import pyvista as pv
    vs, ts = shape.tessellate(tol, ang)
    if not ts:
        return None
    V = np.array([[v.x, v.y, v.z] for v in vs], float)
    F = np.hstack([np.r_[3, t] for t in ts]).astype(np.int64)
    return pv.PolyData(V, F)


def z_plus(m):
    """(shape, color) pairs for the Z+ from its build functions."""
    out = [(m.case().val(), "#c4c8cc")]
    front = m.front()
    colors = ["#e4e6e8", "#f4f4f4", "#24303c", "#39c039", "#39c039", "#f2f2f2", "#f2f2f2"] + ["#7d8fa3"] * 5 + ["#9aa6b2"]
    out += [(p.val(), c) for p, c in zip(front, colors)]
    rear = m.rear()
    rc = ["#8c9094", "#d9c8a0", "#f0f0f0", "#d9c8a0", "#d4d6d8", "#e8792a", "#9a9c9e", "#1e1e1e", "#c8c8c8", "#c8c8c8"]
    rc += ["#c9a46a", "#b4b8bc", "#a0a4a8"] * 2
    rc += ["#cc2a1f", "#2e3236"]                     # busbar insulators: + red, - dark gray
    out += [(p.val(), c) for p, c in zip(rear, rc)]
    out += [(p.val(), "#2a2a2a") for p in m.feet()]
    return out, (0.0, 0.0, 1.0)


def e5cc(m):
    out = []
    for s in m.drawing().val().Solids():
        b = s.BoundingBox()
        if b.zmin >= m.PACKING_T - 1e-6:
            c = "#1c1e20"                       # bezel and keys
        elif b.zmax <= m.PACKING_T + 1e-6 and b.zmin >= -1e-6:
            c = "#101010"                       # packing
        elif b.zmax <= -1.0:
            c = "#dedcd6"                       # adapter (white on the unit in the oblique frame)
        else:
            c = "#2a2d30"                       # body
        out.append((s, c))
    return out, (0.0, 1.0, 0.0)


def idec(ref, m):
    """IDEC parts from their build functions: E-stop red head, blue reset button, black bezels, gray blocks."""
    L, up = m.L, (0.0, 1.0, 0.0)
    if ref.startswith("idec/FB1W-111"):
        return [(m.drawing().val(), "#f0c419" if ref.endswith("Y") else "#d8cfb6")], up
    if ref == "idec/HW1B-M1F10-S":
        return [(L.revolve_profile(m.BEZEL_RZ).val(), "#232527"), (L.revolve_profile(m.BUTTON_RZ).val(), "#1f5fbf"),
                (m._barrel_and_ring().val(), "#323538"), (m._adapter_and_lever().val(), "#4a4e52"),
                (m._contact_block().val(), "#c9ccc8")], up
    if ref == "idec/XW1E-BV402M-R":
        skirt = L.revolve_profile(m.SKIRT_RZ)
        return [(m._head().val(), "#c8201e"), (skirt.val(), "#c8201e"), (m._operator().cut(skirt).val(), "#232527"),
                (m._block().val(), "#c9ccc8")], up
    return None


def generic(m):
    """Any other part: solids in a neutral palette, largest first."""
    sol = sorted(m.drawing().val().Solids(), key=lambda s: -s.Volume())
    pal = ["#b9bdc1", "#2b2e31", "#d23a2a", "#e6c229", "#7d8fa3", "#e8e8e8", "#55595d"]
    return [(s, pal[i % len(pal)]) for i, s in enumerate(sol)], (0.0, 0.0, 1.0)


def scene(ref):
    m = libcad.load_module(ref)
    if ref == "tdk-lambda/Z20-10-U":
        return z_plus(m)
    if ref == "omron/E5CC-QX2ASM-800":
        return e5cc(m)
    if ref.startswith("idec/") and (got := idec(ref, m)) is not None:
        return got
    if hasattr(m, "turntable_colors"):
        return m.turntable_colors()
    return generic(m)


def render_part(ref, frames_dir, start, caption):
    import pyvista as pv
    parts, up = scene(ref)
    pl = pv.Plotter(off_screen=True, window_size=SIZE)
    pl.set_background("#f7f8fa", top="#dfe3e8")
    for s, c in parts:
        p = poly(s)
        if p is not None:
            pl.add_mesh(p, color=c, smooth_shading=True, split_sharp_edges=True, specular=0.35, specular_power=20)
    title, sub = caption
    pl.add_text(title, position=(24, SIZE[1] - 52), font_size=16, color="#1d2329")
    pl.add_text(sub, position=(24, SIZE[1] - 84), font_size=10, color="#3f4a55")
    pl.add_text("Reconstruction 15: our CAD rebuilt from the makers' drawings and videos", position=(24, 18), font_size=9, color="#5b6670")
    pl.enable_anti_aliasing("ssaa")
    up = np.array(up, float)
    view = np.array((1.0, -1.4, 0.75)) if up[2] else np.array((1.1, 0.75, 1.4))
    pl.view_vector(view, viewup=tuple(up))
    pl.reset_camera()
    pl.camera.zoom(ZOOM.get(ref, 0.8))
    k = start
    for i in range(HOLD_FRAMES + TURN_FRAMES):
        if i > HOLD_FRAMES:
            pl.camera.Azimuth(360.0 / TURN_FRAMES)       # VTK: relative turn about the view-up axis
        pl.render()
        pl.screenshot(str(frames_dir / f"f{k:05d}.png"))
        k += 1
    pl.close()
    return k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/r15/turntable.mp4")
    ap.add_argument("--parts", nargs="*", default=["tdk-lambda/Z20-10-U", "omron/E5CC-QX2ASM-800", "idec/FB1W-111Y",
                                                   "idec/FB1W-111Z", "idec/HW1B-M1F10-S", "idec/XW1E-BV402M-R"])
    ap.add_argument("--captions", nargs="*", default=[], help="extra 'ref=title|subtitle' captions")
    ap.add_argument("--ffmpeg", default=shutil.which("ffmpeg") or "ffmpeg")
    a = ap.parse_args()
    caps = dict(CAPTIONS)
    for c in a.captions:
        ref, txt = c.split("=", 1)
        t, s = (txt.split("|", 1) + [""])[:2]
        caps[ref] = (t, s)
    with tempfile.TemporaryDirectory() as td:
        fd = Path(td)
        k = 0
        for ref in a.parts:
            k = render_part(ref, fd, k, caps.get(ref, (ref, "")))
            print(f"{ref}: frames up to {k}", flush=True)
        subprocess.run([a.ffmpeg, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(fd / "f%05d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", a.out], check=True)
    print("wrote", a.out)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Turntable clip of the IDP-3 reconstruction (both side-panel variants) and the KASW025025 adapter, 1280 x 720.

    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/library/agilent/IDP3B01/render_clip.py /tmp/clip/idp3.mp4

Every frame is a render of the reconstruction (not a photo, not vendor CAD). Frames go to a temporary folder;
ffmpeg encodes H.264 at 30 fps. Nothing here is committed except this script."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, FPS = 1280, 720, 30


def load(path: Path, name: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def mesh(wp, tol=0.15):
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "m.stl"
        cq.exporters.export(wp, str(f), tolerance=tol, angularTolerance=0.15)
        return pv.read(str(f))


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def stamp(arr, title, sub, foot):
    img = Image.fromarray(arr); d = ImageDraw.Draw(img)
    d.text((24, 18), title, fill=(20, 20, 20), font=font(30))
    d.text((24, 58), sub, fill=(70, 70, 70), font=font(20))
    d.text((24, H - 40), foot, fill=(90, 90, 90), font=font(18))
    return np.asarray(img)


def frames(m, center, dist, n, az0, az1, el, title, sub, foot, color="#9aa0a6", zoom=1.0):
    pl = pv.Plotter(off_screen=True, window_size=(W, H)); pl.set_background("white")
    pl.add_mesh(m, color=color, smooth_shading=False, specular=0.2, ambient=0.25)
    out = []
    for k in range(n):
        az = np.radians(az0 + (az1 - az0) * k / max(n - 1, 1)); e = np.radians(el)
        eye = np.array(center) + dist * np.array([np.cos(e) * np.cos(az), np.cos(e) * np.sin(az), np.sin(e)])
        pl.camera_position = [tuple(eye), tuple(center), (0, 0, 1)]
        pl.camera.view_angle = 30.0 / zoom
        out.append(stamp(pl.screenshot(return_img=True), title, sub, foot))
    pl.close()
    return out


def main(dst: str):
    P = load(HERE / "build.py", "idp3b01_build")
    A = load(HERE.parent / "KASW025025" / "build.py", "kasw025025_build")
    rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=HERE).stdout.strip()
    foot = f"render of the reconstruction (not a photo, not vendor CAD); cad/library/agilent at {rev}"
    ag = mesh(P.reconstruction("agilent")); va = mesh(P.reconstruction("varian")); ad = mesh(A.drawing(), tol=0.03)
    c = (0.0, 179.0, 80.0)
    seq = []
    seq += frames(ag, c, 780, 8 * FPS, -40, 320, 22, "Agilent IDP-3 dry scroll pump (IDP3B01): reconstruction",
                  "fitted to drawing S5215's vector paths: silhouette IoU 0.998 to 0.999 in 4 views; Agilent side panel", foot)
    seq += frames(va, c, 760, 4 * FPS, -40, 40, 18, "Varian units: variant=\"varian\"",
                  "finned D windows and hex head bolt of drawing S5215; same outline, inlet, ports and datums", foot)
    seq += frames(ag, (-30.0, 245.0, 70.0), 560, 3 * FPS, 150, 215, 14, "-X side: hour meter and power end",
                  "hour meter back-projected from manual Figure 17 (render B): Y 247 to 290, Z 13 to 45 mm", foot)
    seq += frames(ad, (0, 0, -18.0), 190, 4 * FPS, -40, 320, 25, "Agilent KASW025025: KF25 to 1/4 in. Swagelok adapter",
                  "1.47 in. (37.34 mm) KF face to nut back (Agilent listing); ISO-KF flange; MS-01-140 Swagelok end", foot,
                  color="#b8bcc2")
    with tempfile.TemporaryDirectory() as td:
        for i, f in enumerate(seq):
            Image.fromarray(f).save(f"{td}/f_{i:05d}.png")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", f"{td}/f_%05d.png", "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-crf", "20", dst], check=True)
    print("wrote", dst, len(seq), "frames")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/clip/idp3.mp4")

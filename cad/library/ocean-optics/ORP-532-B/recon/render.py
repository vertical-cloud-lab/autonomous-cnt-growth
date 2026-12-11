"""Renders of the reconstruction (our geometry only): stills from named views, a turntable and a clip.

    xvfb-run -a python recon/render.py still render.png [--barrel lwd47|standard] [--view iso|top|front|rear|bottom]
    xvfb-run -a python recon/render.py turntable out.mp4 [--frames 120]
    xvfb-run -a python recon/render.py clip /tmp/orp_clip.mp4 --gif turntable.gif   # YouTube clip + GIF

Captions are drawn with PIL on each finished frame ("render, not a photo" and the commit).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import subprocess

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mesh import meshes  # noqa: E402

VIEWS = {  # camera direction (from the target toward the camera) and view-up, part frame
    "iso": ((-0.55, 0.62, 0.56), (0, 1, 0)),
    "iso_rear": ((-0.45, 0.6, -0.66), (0, 1, 0)),
    "top": ((0, 1, 0), (0, 0, 1)),
    "front": ((-1, 0, 0), (0, 1, 0)),
    "rear": ((0, 0, -1), (0, 1, 0)),
    "bottom": ((0, -1, 0), (0, 0, 1)),
}


def scene(ms, off_screen=True, size=(1600, 1000)):
    pl = pv.Plotter(off_screen=off_screen, window_size=size)
    pl.set_background("white")
    for name, m in ms.items():
        faces = np.hstack([np.full((len(m["F"]), 1), 3), m["F"]]).ravel()
        mesh = pv.PolyData(m["V"], faces)
        metal = "steel" in m["material"] or "armor" in m["material"]
        pl.add_mesh(mesh, color=m["color"], smooth_shading=True, specular=0.7 if metal else 0.25,
                    specular_power=40 if metal else 12, ambient=0.25, diffuse=0.8 if metal else 0.85)
    pl.enable_anti_aliasing("ssaa")
    return pl


def set_view(pl, ms, view, zoom=1.0, center=None):
    allV = np.vstack([m["V"] for m in ms.values()])
    c = (allV.max(0) + allV.min(0)) / 2 if center is None else np.asarray(center)
    d, up = VIEWS[view] if isinstance(view, str) else view
    d = np.asarray(d, float) / np.linalg.norm(d)
    R = np.linalg.norm(allV.max(0) - allV.min(0))
    pl.camera.position = tuple(c + d * R * 2.2)
    pl.camera.focal_point = tuple(c)
    pl.camera.up = tuple(up)
    pl.camera.view_angle = 30.0
    pl.reset_camera_clipping_range()
    pl.camera.zoom(zoom)
    pl.render()          # off-screen plotters keep the last frame until told to render again


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=str(Path(__file__).parent), capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "uncommitted"


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def caption(img, title, sub, note=None):
    im = Image.fromarray(img[..., :3]) if isinstance(img, np.ndarray) else img
    d = ImageDraw.Draw(im)
    W, H = im.size
    k = W / 1600
    d.text((int(30 * k), int(24 * k)), title, fill=(20, 20, 20), font=font(int(38 * k)))
    d.text((int(30 * k), int(74 * k)), sub, fill=(70, 70, 70), font=font(int(24 * k)))
    if note:
        d.text((int(30 * k), H - int(48 * k)), note, fill=(90, 90, 90), font=font(int(20 * k)))
    return im


def frame_axes(pl, length=15.0):
    """Small part-frame triad at the origin (boss front face)."""
    for v, col in (((1, 0, 0), "red"), ((0, 1, 0), "green"), ((0, 0, 1), "blue")):
        pl.add_mesh(pv.Arrow(start=(0, 0, 0), direction=v, scale=length, tip_length=0.25, shaft_radius=0.03, tip_radius=0.08), color=col)


NOTE = "Render, not a photo. Geometry: Ocean customer drawings CD_ORP-XXX and CD_ORP-LWD-47; plugs, label and engraving fitted to Ocean photos."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["still", "turntable", "clip"])
    ap.add_argument("out")
    ap.add_argument("--barrel", default="lwd47")
    ap.add_argument("--view", default="iso")
    ap.add_argument("--zoom", type=float, default=1.0)
    ap.add_argument("--stub", type=float, default=60.0)
    ap.add_argument("--frames", type=int, default=120)
    ap.add_argument("--markings", default="True")
    ap.add_argument("--gif", default=None)
    a = ap.parse_args()
    mk = {"True": True, "False": False}.get(a.markings, a.markings)
    sha = commit()
    if a.mode == "still":
        ms = meshes(barrel=a.barrel, stub=a.stub, markings=mk)
        pl = scene(ms, size=(1600, 1000))
        set_view(pl, ms, a.view, a.zoom)
        img = pl.screenshot(return_img=True)
        title = "Ocean Optics ORP-532-B Raman probe with ORP-LWD-47 lens barrel" if a.barrel == "lwd47" else "Ocean Optics ORP-532-B Raman probe, standard 2 in. shaft"
        caption(img, title, f"BOM C22b option; reconstruction checked at {sha} (cad/library/ocean-optics/ORP-532-B)", NOTE).save(a.out)
        return
    if a.mode == "turntable":
        ms = meshes(barrel=a.barrel, stub=a.stub, markings=mk)
        pl = scene(ms, size=(1280, 720))
        import imageio.v2 as imageio
        allV = np.vstack([m["V"] for m in ms.values()])
        c = (allV.max(0) + allV.min(0)) / 2
        w = imageio.get_writer(a.out, fps=30, quality=8)
        for i in range(a.frames):
            th = 2 * np.pi * i / a.frames
            d = (np.sin(th) * 0.8, 0.45, np.cos(th) * 0.8)
            set_view(pl, ms, (d, (0, 1, 0)), a.zoom, center=c)
            w.append_data(pl.screenshot(return_img=True))
        w.close()
        return
    clip(a.out, a.gif, a.stub, sha)


def clip(out, gif, stub, sha, size=(1280, 720)):
    """Turntable of the C22b configuration, the barrel swap (LWD-47 off, standard shaft on), then the kit-label variant."""
    import imageio.v2 as imageio
    w = imageio.get_writer(out, fps=30, quality=8, macro_block_size=8)
    gif_frames = []
    sub = f"Reconstruction from Ocean's drawings and photo fits; checked at {sha}"
    # 1: turntable, LWD-47 (C22b)
    ms = meshes(barrel="lwd47", stub=stub, markings=True)
    pl = scene(ms, size=size)
    allV = np.vstack([m["V"] for m in ms.values()])
    c = (allV.max(0) + allV.min(0)) / 2
    n1 = 180
    for i in range(n1):
        th = 2 * np.pi * i / n1 - 0.9
        d = (np.sin(th) * 0.8, 0.45, np.cos(th) * 0.8)
        set_view(pl, ms, (d, (0, 1, 0)), 1.7, center=c)
        im = caption(pl.screenshot(return_img=True), "ORP-532-B + ORP-LWD-47 (BOM C22b option)", sub, NOTE)
        w.append_data(np.asarray(im))
        if i % 3 == 0:
            gif_frames.append(im.resize((640, 360), Image.LANCZOS))
    pl.close()
    # 2: barrel swap: the LWD-47 unscrews along +Z (M7 x 0.5 on the boss), the standard shaft comes in
    ms_l = meshes(barrel="lwd47", stub=stub, markings=True)
    ms_s = meshes(barrel="standard", stub=stub, markings=True)
    d = (np.sin(-0.9) * 0.8, 0.45, np.cos(-0.9) * 0.8)
    n2 = 150
    for i in range(n2):
        tt = i / (n2 - 1)
        cur = {k: m for k, m in ms_l.items() if not k.startswith("lwd47")}
        if tt < 0.5:
            dz = 160 * (tt / 0.5) ** 2
            for k in ("lwd47_barrel", "lwd47_lens"):
                cur[k] = dict(ms_l[k], V=ms_l[k]["V"] + np.array([0, 0, dz]))
            label = "The ORP-LWD-47 screws onto the boss (M7 x 0.5) in place of the 2 in. shaft"
        else:
            dz = 160 * ((1 - tt) / 0.5) ** 2
            for k in ("shaft", "shaft_window"):
                cur[k] = dict(ms_s[k], V=ms_s[k]["V"] + np.array([0, 0, dz]))
            label = "Standard 3/8 x 2 in. shaft with the 10 mm lens (WD 7 mm)"
        pl = scene(cur, size=size)
        set_view(pl, cur, (d, (0, 1, 0)), 1.7, center=c)
        im = caption(pl.screenshot(return_img=True), label, sub, NOTE)
        pl.close()
        w.append_data(np.asarray(im))
        if i % 3 == 0:
            gif_frames.append(im.resize((640, 360), Image.LANCZOS))
    # 3: the label variant (the unit in Ocean's videos), half a turn
    ms = meshes(barrel="standard", stub=stub, markings="label")
    pl = scene(ms, size=size)
    allV = np.vstack([m["V"] for m in ms.values()])
    c2 = (allV.max(0) + allV.min(0)) / 2
    n3 = 120
    for i in range(n3):
        th = -0.9 + np.pi * i / n3
        d3 = (np.sin(th) * 0.7, 0.62, np.cos(th) * 0.7)
        set_view(pl, ms, (d3, (0, 1, 0)), 1.8, center=c2)
        im = caption(pl.screenshot(return_img=True), "Kit label variant, as on the unit in Ocean's videos", sub, NOTE)
        w.append_data(np.asarray(im))
        if i % 3 == 0:
            gif_frames.append(im.resize((640, 360), Image.LANCZOS))
    pl.close()
    w.close()
    if gif:
        gif_frames[0].save(gif, save_all=True, append_images=gif_frames[1:], duration=100, loop=0, optimize=True)


if __name__ == "__main__":
    main()

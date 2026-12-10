#!/usr/bin/env python3
"""Turntable of the Swagelok reconstructions (renders, not photos).

    xvfb-run -a /tmp/cadvenv/bin/python cad/library/swagelok/_turntable.py --mp4 /tmp/tt/swagelok.mp4 --gif cad/library/swagelok/out/turntable.gif

The mp4 (1280 x 720, 30 fps): a half-section of the 1/4 in. joint (SS-400-1-2 with its tube) going from
finger-tight to made up (1-1/4 turns, 1.5875 mm of nut travel), then each part turning once with its catalog
source and its best reference-view fit. The gif: all thirteen parts turning together, small enough to commit.
Needs ffmpeg (FFMPEG env var, or on PATH). Units: mm.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import _evidence as E  # noqa: E402
import _swagelok as S  # noqa: E402

PARTS = ["SS-400-1-2", "SS-400-3", "SS-400-4", "SS-400-9", "SS-400-61", "SS-4C-1_3", "SS-CHS8-1-3", "SS-4FW-7",
         "SS-SS4", "6LVV-DPS4-C", "6LVV-DPS4-O", "6LVV-DPS4-CM-2", "6LVV-DPLS4"]
STEEL, NUT, FERRULE, TUBE = "#c3cbd3", "#9ea9b4", "#c8ad6e", "#7f8b96"


def font(size: int):
    for f in ("DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def load(pn: str):
    spec = importlib.util.spec_from_file_location("tt_" + pn.replace("-", "_"), HERE / pn / "build.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def meshes(shape_list):
    """(PolyData, color) per solid: the first solid is the body; then nuts and ferrules by size."""
    out = []
    for i, s in enumerate(shape_list):
        v, t = s.tessellate(0.03, 0.2)
        if not t:
            continue
        pts = np.array([p.toTuple() for p in v])
        faces = np.hstack([[3, *tri] for tri in t])
        pd = pv.PolyData(pts, faces)
        vol = s.Volume()
        col = STEEL if i == 0 else (NUT if vol > 400 else FERRULE)
        out.append((pd, col))
    return out


def label(img: np.ndarray, title: str, sub: str = "", foot: str = "render from a reconstruction (not a photo, not vendor CAD); mm") -> Image.Image:
    im = Image.fromarray(img).convert("RGBA")
    band = Image.new("RGBA", im.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rectangle([0, 0, im.width, 64 + (26 * len(sub.split("\n")) if sub else 0)], fill=(255, 255, 255, 215))
    bd.rectangle([0, im.height - 42, im.width, im.height], fill=(255, 255, 255, 215))
    im = Image.alpha_composite(im, band).convert("RGB")
    d = ImageDraw.Draw(im)
    d.text((24, 18), title, fill=(20, 24, 28), font=font(30))
    for i, line in enumerate(sub.split("\n") if sub else []):
        d.text((24, 58 + 26 * i), line, fill=(70, 76, 84), font=font(20))
    d.text((24, im.height - 34), foot, fill=(110, 116, 124), font=font(16))
    return im


def plotter(size):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def add(pl, parts):
    for pd, col in parts:
        pl.add_mesh(pd, color=col, smooth_shading=True, split_sharp_edges=True, specular=0.45, specular_power=18)


def orbit(pl, center, radius, az_deg, el_deg, up=(0, 0, 1)):
    az, el = math.radians(az_deg), math.radians(el_deg)
    eye = (center[0] + radius * math.cos(el) * math.sin(az), center[1] - radius * math.cos(el) * math.cos(az),
           center[2] + radius * math.sin(el))
    pl.camera_position = [eye, tuple(center), up]


def joint_section(advance: float):
    """SS-400-1-2 with a 40 mm tube bottomed on its stop, cut on y > 0 (closed sections)."""
    m = load("SS-400-1-2")
    sols = list(m.drawing(advance=advance).val().Solids())
    r_o, r_i = S.TUBE_OD / 2, S.TUBE_OD / 2 - S.TUBE_WALL
    tube = cq.Solid.makeCylinder(r_o, 40.0, cq.Vector(0, 0, m.STOP)).cut(cq.Solid.makeCylinder(r_i, 40.0, cq.Vector(0, 0, m.STOP)))
    keep = cq.Solid.makeBox(200, 100, 200, cq.Vector(-100, -100, -100))       # y < 0 half
    cut = [s.intersect(keep) for s in sols]
    parts = meshes(cut)
    tv, tt = tube.intersect(keep).tessellate(0.03, 0.2)
    tpd = pv.PolyData(np.array([p.toTuple() for p in tv]), np.hstack([[3, *x] for x in tt]))
    return parts + [(tpd, TUBE)], m


def best_view(pn: str) -> str:
    if pn == "SS-400-1-2":     # its only body view is a larger-NPT connector; the joint is the check that applies
        return "joint section vs the MS-01-140 p. 17 cutaway: nut IoU 0.94, ferrules 0.90 and 0.91, outline RMS 0.05 to 0.17 mm"
    ev = E.EVIDENCE.get(f"swagelok/{pn}")
    views = ev["views"] if ev else (E.DP_VIEWS_LOCK if pn == "6LVV-DPLS4" else E.DP_VIEWS_PNEU)
    v = max(views, key=lambda q: q["iou"])
    rms = v.get("outline_rms_mm")
    return f"best fit to a reference view: {v['id']}, IoU {v['iou']:.3f}" + (f", outline RMS {rms:.2f} mm" if rms is not None else "")


DESC = {
    "SS-400-1-2": "male connector, 1/4 in. tube x 1/8 NPT (MS-01-140 p. 17)",
    "SS-400-3": "union tee, 1/4 in. (MS-01-140 p. 40)",
    "SS-400-4": "union cross, 1/4 in. (MS-01-140 p. 46)",
    "SS-400-9": "union elbow, 1/4 in. (MS-01-140 p. 33)",
    "SS-400-61": "bulkhead union, 1/4 in., locknut on a 6.35 mm panel (MS-01-140 p. 16)",
    "SS-4C-1_3": "SS-4C-1/3 check valve, 1/3 psig (MS-01-176 p. 11)",
    "SS-CHS8-1-3": "SS-CHS8-1/3 check valve, 1/2 in. (MS-01-176 p. 12)",
    "SS-4FW-7": "inline filter, 7 micron (MS-01-92 p. 6)",
    "SS-SS4": "S series metering valve (MS-01-142 p. 5)",
    "6LVV-DPS4-C": "DP diaphragm valve, pneumatic, normally closed (MS-01-165 p. 5)",
    "6LVV-DPS4-O": "DP diaphragm valve, pneumatic, normally open (MS-01-165 p. 5)",
    "6LVV-DPS4-CM-2": "DP valve with the indicator switch (MS-01-165 p. 8; switch from the photo)",
    "6LVV-DPLS4": "DP valve with the integral lockout handle (MS-01-165 p. 5)",
}


def build_part(pn: str):
    m = load(pn)
    kw = {"panel_t": 6.35} if pn == "SS-400-61" else {}
    return meshes(list(m.drawing(**kw).val().Solids()))


def mp4(path: Path, fps: int = 30, size=(1280, 720)):
    ff = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not ff:
        raise SystemExit("ffmpeg not found (set FFMPEG)")
    with tempfile.TemporaryDirectory() as td:
        n = 0

        def save(im: Image.Image):
            nonlocal n
            im.save(Path(td) / f"f{n:05d}.png")
            n += 1
        # title
        pl = plotter(size)
        blank = pl.screenshot(return_img=True)
        pl.close()
        t = label(blank, "Swagelok valves and tube fittings: reconstructions", "built from Swagelok's public catalogs and checked against "
                  "their cutaways, drawings and product photos")
        for _ in range(int(2.0 * fps)):
            save(t)
        # joint section: finger-tight to made up
        nstep = int(3.5 * fps)
        for k in range(nstep + int(1.5 * fps)):
            a = min(k, nstep) / nstep * S.MAKEUP_ADVANCE
            parts, m = joint_section(a) if (k <= nstep and k % 3 == 0) or k == 0 else (parts, m)
            pl = plotter(size)
            add(pl, parts)
            orbit(pl, (0, 0, m.STOP + 3.0), 62.0, 180 - 10 + 20 * k / (nstep + 45), 10)     # the cut face (y = 0) faces +Y
            img = pl.screenshot(return_img=True)
            pl.close()
            st = "finger-tight" if a == 0 else ("made up: 1-1/4 turns" if a >= S.MAKEUP_ADVANCE - 1e-6 else f"tightening: {a / S.PITCH:.2f} turns")
            save(label(img, "The 1/4 in. joint, half section (SS-400-1-2 with its tube)",
                       f"{st}; nut travel {a:.2f} mm (ferrules shown undeformed)\n"
                       "nut, ferrules, camming mouth and tube stop read from the MS-01-140 p. 17 cutaway (nut IoU 0.94)"))
        # each part turning once
        for pn in PARTS:
            parts = build_part(pn)
            allp = np.vstack([p.points for p, _ in parts])
            c = (allp.min(0) + allp.max(0)) / 2
            L = float(np.linalg.norm(allp.max(0) - allp.min(0)))
            nf = int(2.6 * fps)
            for k in range(nf):
                pl = plotter(size)
                add(pl, parts)
                orbit(pl, c, 2.3 * L, 360.0 * k / nf, 22)
                img = pl.screenshot(return_img=True)
                pl.close()
                save(label(img, f"Swagelok {pn.replace('_', '/').replace('CHS8-1-3', 'CHS8-1/3')}", DESC[pn] + "\n" + best_view(pn)))
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(Path(td) / "f%05d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(path)], check=True)
        print("mp4", path, n, "frames")


def gif(path: Path, n: int = 36, size=(1000, 600)):
    allparts = [(pn, build_part(pn)) for pn in PARTS]
    frames = []
    for k in range(n):
        pl = pv.Plotter(off_screen=True, window_size=size, shape=(3, 5), border=False)
        pl.set_background("white")
        for i, (pn, parts) in enumerate(allparts):
            pl.subplot(i // 5, i % 5)
            add(pl, parts)
            allp = np.vstack([p.points for p, _ in parts])
            c = (allp.min(0) + allp.max(0)) / 2
            L = float(np.linalg.norm(allp.max(0) - allp.min(0)))
            orbit(pl, c, 2.3 * L, 360.0 * k / n, 22)
            pl.add_text(pn.replace("_", "/").replace("CHS8-1-3", "CHS8-1/3"), font_size=7, color="#333333", position="upper_left")
        pl.subplot(2, 3)
        pl.add_text("Swagelok\nreconstructions\n(renders,\nnot photos)", font_size=8, color="#555555", position="upper_left")
        img = pl.screenshot(return_img=True)
        pl.close()
        frames.append(Image.fromarray(img).resize((800, 480), Image.LANCZOS).convert("P", palette=Image.ADAPTIVE, colors=96))
    path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=100, loop=0, optimize=True)
    print("gif", path, path.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mp4", type=Path)
    ap.add_argument("--gif", type=Path)
    a = ap.parse_args()
    if a.gif:
        gif(a.gif)
    if a.mp4:
        a.mp4.parent.mkdir(parents=True, exist_ok=True)
        mp4(a.mp4)

#!/usr/bin/env python3
"""Turntable and motion clip of reconstruction run 13's parts (renders of the reconstructions, not photos).

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python cad/library/kurt-j-lesker/turntable_valves_gauges.py --mp4 /tmp/r13/clip.mp4

The mp4 (1280 x 720, 30 fps): a title, half sections of the three moving valves (the gate valve's gate shut
and retracted, the vent valve's diaphragm actuator and the angle valve's poppet lifting through their stroke,
the check valve's poppet and spring), then each of the eight parts turning once with its sources and its
fit scores (from part.yaml). Moving parts are drawn in orange. Needs ffmpeg (FFMPEG env var, or on PATH).
Units: mm.

Run 13's cut is on YouTube, unlisted. The first upload (oUq5jw7CHN0) has caption errors (the gate stroke credited to
Lesker's 3D view, "checked, not used" for views that were also measured, two 248D photos instead of three);
the corrected cut replaces it: https://www.youtube.com/watch?v=8gZcnBgB4gs
(The vent valve's caption here was updated after that upload, for the LightGlue pose cross-check; the uploaded
caption gives the earlier 0.959 lower bound and f 2398 +- 9 px.)
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

LIB = Path(__file__).resolve().parents[1]
BODY, DARK, MOVING, SECTION = "#c3cbd3", "#4a5058", "#d0893a", "#9aa4ae"
FOOT = "render of a reconstruction (not a photo, not vendor CAD); mm; moving parts in orange"

# (library ref, title, two lines of evidence); the numbers are the ones recorded in each part.yaml
PARTS = [
    ("kurt-j-lesker/AGV0250PVIF", "Kurt J. Lesker AGV0250PVIF pneumatic gate valve (ISO63-F)",
     "Lesker's drawing and manual, measured on and checked against Lesker's 3D view (not committed):\n"
     "mean IoU 0.9957 over 14 views, 96 % of the surface within 0.5 mm; the gate's stroke is proposed"),
    ("kurt-j-lesker/ASVQF25-24DC", "Kurt J. Lesker ASVQF25-24DC vent valve (MKS 145 Vacuum Sentry, KF25)",
     "drawing plus MKS's rebuild video (youtu.be/K1dXmRcYOm8): IoU 0.961 to 0.974 in four frames, f 2398 +- 10 px;\n"
     "poses cross-checked by LightGlue matches (5.2 and 7.2 px); boss, side plate, label and actuator measured there"),
    ("kurt-j-lesker/C41411000", "Kurt J. Lesker C41411000 angle valve (Edwards PV40PKA, KF40)",
     "Edwards manual Table 2, the rest measured on Lesker's 3D view (not committed): IoU 0.999 over\n"
     "14 views with the 3D view's heights; poppet, bellows and 10 mm stroke are proposed (no internals published)"),
    ("kurt-j-lesker/CV0150SVQF", "Kurt J. Lesker CV0150SVQF check valve (KF40, 316L)",
     "Lesker's drawing and stated weight, ports measured on Lesker's 3D view (not committed): mean IoU\n"
     "0.9976 over 14 views, outside surface p95 0.20 mm; chambers, poppet and spring proposed to match the 0.75 kg"),
    ("kurt-j-lesker/SE024D3XX", "Kurt J. Lesker SE024D3XX 3-way solenoid valve (Humphrey 310, 24 VDC)",
     "Lesker's drawing (18 dimensions within 0.22 %), port depths measured on sections of Lesker's 3D view\n"
     "(not committed); against that view: mean IoU 0.9995 over 14 views, surface p95 0.022 mm"),
    ("kurt-j-lesker/KJL275808", "Kurt J. Lesker KJL275808 275i convection gauge (KF40)",
     "275i manual section 1.3 and three calibrated product photos (SAM 2.1 masks):\n"
     "IoU 0.965, 0.962 and 0.955 (0.971 uncropped part), DE-9P connector placed from the photos"),
    ("mks-instruments/0248D-10000SV", "MKS 0248D-10000SV proportional control valve (1/4 in. Swagelok)",
     "manual Figure 3 (IoU 0.978 front, 0.991 bottom) and three product photos with fitted cameras\n"
     "(IoU 0.971, 0.970 and 0.981); fittings and nuts from Swagelok's catalog"),
    ("mks-instruments/AA01A13TGAS3B00000", "MKS AA01A13TGAS3B00000 alpha-Baratron (1000 Torr, KF16)",
     "Lesker drawing end and side views (IoU 0.994 and 0.990) and two product images with fitted\n"
     "cameras (IoU 0.971 and 0.951); D-sub flange and ribs from the end view"),
]


def font(size: int):
    for f in ("DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def load(ref: str):
    spec = importlib.util.spec_from_file_location("tt13_" + ref.replace("/", "_").replace("-", "_"), LIB / ref / "build.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def solids(wp) -> list:
    out = []
    for v in (wp.vals() if isinstance(wp, cq.Workplane) else [wp]):
        if isinstance(v, cq.Shape):
            out += v.Solids() or [v]
    return out


def meshes(shape_list, color=None):
    """(PolyData, color) per solid; without a color the largest solid is the body and the rest are darker."""
    vols = [s.Volume() for s in shape_list]
    big = max(vols) if vols else 0.0
    out = []
    for s, vol in zip(shape_list, vols):
        v, t = s.tessellate(0.08, 0.3)
        if not t:
            continue
        pd = pv.PolyData(np.array([p.toTuple() for p in v]), np.hstack([[3, *tri] for tri in t]))
        out.append((pd, color or (BODY if vol > 0.25 * big else SECTION)))
    return out


def cut(shape_list, keep: str):
    """Half section: keep y >= 0 ("y") or x >= 0 ("x")."""
    box = (cq.Solid.makeBox(4000, 2000, 4000, cq.Vector(-2000, -2000, -2000)) if keep == "y"
           else cq.Solid.makeBox(2000, 4000, 4000, cq.Vector(-2000, -2000, -2000)))
    out = []
    for s in shape_list:
        try:
            r = s.cut(box)
            out += r.Solids()
        except Exception:      # a solid the Boolean cannot cut is left whole
            out.append(s)
    return out


def label(img: np.ndarray, title: str, sub: str = "", foot: str = FOOT) -> Image.Image:
    im = Image.fromarray(img).convert("RGBA")
    band = Image.new("RGBA", im.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rectangle([0, 0, im.width, 64 + (26 * len(sub.split("\n")) if sub else 0)], fill=(255, 255, 255, 215))
    bd.rectangle([0, im.height - 42, im.width, im.height], fill=(255, 255, 255, 215))
    im = Image.alpha_composite(im, band).convert("RGB")
    d = ImageDraw.Draw(im)
    d.text((24, 18), title, fill=(20, 24, 28), font=font(28))
    for i, line in enumerate(sub.split("\n") if sub else []):
        d.text((24, 58 + 26 * i), line, fill=(70, 76, 84), font=font(19))
    d.text((24, im.height - 34), foot, fill=(110, 116, 124), font=font(16))
    return im


def shot(parts, center, radius, az, el, size=(1280, 720)) -> np.ndarray:
    """Camera on a sphere around center; the aim point is raised so the part clears the title band."""
    center = (center[0], center[1], center[2] + 0.035 * radius)
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    for pd, col in parts:
        pl.add_mesh(pd, color=col, smooth_shading=True, split_sharp_edges=True, specular=0.4, specular_power=18)
    a, e = math.radians(az), math.radians(el)
    eye = (center[0] + radius * math.cos(e) * math.sin(a), center[1] - radius * math.cos(e) * math.cos(a),
           center[2] + radius * math.sin(e))
    pl.camera_position = [eye, tuple(center), (0, 0, 1)]
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def frame_of(parts):
    p = np.vstack([pd.points for pd, _ in parts])
    return (p.min(0) + p.max(0)) / 2, float(np.linalg.norm(p.max(0) - p.min(0)))


def ease(u: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * min(max(u, 0.0), 1.0))


def motion_segments(fps: int):
    """Yields (image, title, subtitle) for the half sections."""
    # gate valve: section on x = 0 (bore along z, gate travel along +y), viewed from -x (the cut face)
    m = load("kurt-j-lesker/AGV0250PVIF")
    static = meshes(cut(solids(m.reconstruction(part="body")), "x"))
    states = {o: meshes(cut(solids(m.reconstruction(part="gate", open=o)), "x"), MOVING) for o in (False, True)}
    c, L = frame_of(static)
    n = int(4.0 * fps)
    for k in range(n):
        o = (k >= n // 4) and (k < 3 * n // 4)
        img = shot(static + states[o], c, 1.6 * L, -90 - 18 + 36 * k / n, 12)
        yield img, "AGV0250PVIF gate valve, half section", (
            ("gate retracted into the bonnet (valve open)" if o else "gate shut across the 65.4 mm bore") +
            "\nthe 80 mm stroke and 3 mm seal stroke are proposed (the manual gives the L-motion, not numbers)")
    # vent valve: section on y = 0, viewed from -y; the diaphragm actuator lifts STROKE
    m = load("kurt-j-lesker/ASVQF25-24DC")
    static = meshes(cut(solids(m.reconstruction(part="body")) + solids(m.reconstruction(part="solenoid")), "y"))
    c, L = frame_of(static)
    n, cache = int(4.5 * fps), {}
    for k in range(n):
        f = round(ease(2 * k / n) if k < n // 2 else ease(2 - 2 * k / n), 2)
        f = round(f * 10) / 10
        if f not in cache:
            cache[f] = meshes(cut(solids(m.reconstruction(part="actuator", actuator_at=f)), "y"), MOVING)
        img = shot(static + cache[f], c, 2.1 * L, -15 + 30 * k / n, 10)
        yield img, "ASVQF25-24DC vent valve, half section", (
            f"diaphragm actuator at {f:.1f} of its stroke (lift {m.actuator_pose(f):.1f} mm): plate, diaphragm, piston, spring"
            "\ndiameters from MKS's rebuild video (2:56, 3:53, 5:30); heights and stroke are proposed")
    # angle valve: section on y = 0, viewed from -y; the poppet lifts STROKE
    m = load("kurt-j-lesker/C41411000")
    static = meshes(cut(solids(m.reconstruction()), "y"))
    c, L = frame_of(static)
    n, cache = int(4.0 * fps), {}
    for k in range(n):
        f = ease(2 * k / n) if k < n // 2 else ease(2 - 2 * k / n)
        f = round(f * 10) / 10
        if f not in cache:
            cache[f] = meshes(cut(solids(m.reconstruction(part="poppet", poppet_at=f)), "y"), MOVING)
        img = shot(static + cache[f], c, 2.1 * L, -15 + 30 * k / n, 10)
        yield img, "C41411000 angle valve (Edwards PV40PKA), half section", (
            f"poppet at {f:.1f} of its stroke (lift {m.poppet_pose(f)['lift_mm']:.1f} mm); air opens, the spring closes"
            "\nthe envelope matches Lesker's 3D view of the valve; pad, bellows and stroke are proposed")
    # check valve: section on y = 0, static (closed)
    m = load("kurt-j-lesker/CV0150SVQF")
    static = meshes(cut(solids(m.reconstruction()), "y"))
    mov = meshes(cut(solids(m.reconstruction(part="poppet")) + solids(m.reconstruction(part="spring")), "y"), MOVING)
    c, L = frame_of(static)
    n = int(2.5 * fps)
    for k in range(n):
        img = shot(static + mov, c, 2.2 * L, -20 + 40 * k / n, 12)
        yield img, "CV0150SVQF check valve, half section (closed)", (
            "flow enters the six-pad end (top) and lifts the poppet against the spring at about 7 mbar"
            "\nports from Lesker's 3D view; chambers, poppet and spring are proposed to match the stated 0.75 kg")


def turn_segments(fps: int):
    for ref, title, sub in PARTS:
        m = load(ref)
        if ref.endswith("AGV0250PVIF"):
            wp = m.reconstruction(part="full")
        else:
            wp = m.reconstruction()
        parts = meshes(solids(wp))
        c, L = frame_of(parts)
        n = int(3.0 * fps)
        for k in range(n):
            yield shot(parts, c, 2.2 * L, 360.0 * k / n, 22), title, sub


def preview(out: Path, fps: int = 30):
    """One frame per segment (the first of each title, and the middle of each motion), for checking framing."""
    out.mkdir(parents=True, exist_ok=True)
    seen = {}
    for img, title, sub in list(motion_segments(fps)) + list(turn_segments(fps)):
        seen.setdefault(title, []).append((img, sub))
    for i, (title, frames) in enumerate(seen.items()):
        for j in (0, len(frames) // 2):
            label(frames[j][0], title, frames[j][1]).save(out / f"p{i:02d}_{j:03d}.png")
    print("preview", out, len(seen), "segments")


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
        blank = np.full((size[1], size[0], 3), 255, np.uint8)
        t = label(blank, "Reconstruction 13: Lesker valves and gauges, MKS gauges",
                  "eight parts rebuilt as parametric CadQuery models from manuals, drawings, product photos and\n"
                  "MKS's rebuild video; fitted to silhouettes, scored by IoU, checked against Lesker's 3D views")
        for _ in range(int(2.5 * fps)):
            save(t)
        for img, title, sub in motion_segments(fps):
            save(label(img, title, sub))
        for img, title, sub in turn_segments(fps):
            save(label(img, title, sub))
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(Path(td) / "f%05d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(path)], check=True)
        print("mp4", path, n, "frames")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mp4", type=Path)
    ap.add_argument("--preview", type=Path, help="write one frame per segment here instead (low frame rate)")
    a = ap.parse_args()
    if a.preview:
        preview(a.preview, fps=2)
    if a.mp4:
        a.mp4.parent.mkdir(parents=True, exist_ok=True)
        mp4(a.mp4)

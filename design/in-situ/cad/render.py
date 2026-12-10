#!/usr/bin/env python3
"""Renders for model.py (imported by `model.py --render`; run under xvfb-run).

Writes, per reactor tag: <tag>_overview.png (labeled 3D view), <tag>_section.png (cutaway along the
optical axis with the measured band shown), and for the cold wall a close-up of the stage seen from
the camera side. Every image says what it is (render of the checked design at a commit, not a photo).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont


def _commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"


def _font(px: int):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, px)
    return ImageFont.load_default(size=px)


def caption(img: np.ndarray, title: str, sub: str) -> np.ndarray:
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    w, h = im.size
    d.rectangle([0, 0, w, int(h * 0.075)], fill=(255, 255, 255))
    d.text((18, 10), title, fill=(20, 20, 20), font=_font(max(16, h // 34)))
    d.text((18, h - h // 26 - 8), sub, fill=(90, 90, 90), font=_font(max(12, h // 52)))
    return np.asarray(im)


def meshes(parts: dict, out: Path, tag: str) -> dict:
    stl = out.parent / f"{out.name}_stl"
    return {n: pv.read(str(stl / f"{tag}_{n}.stl")) for n in parts}


LABELS = {
    "coldwall": {
        "camera": "camera (Alvium 1800 U-319m)", "telecentric_lens": "0.5X telecentric lens", "filter_cell": "filter cell: 470/10 nm + KG3", "lens_clamp": "lens clamp on a 1/2 in. post",
        "viewport_cam": "side viewport (purged)", "heater_stage": "heated stage, 3 substrates", "backlight": "470 nm backlight",
        "viewport_top": "top viewport: TRR or Raman", "aux_blank_kf40": "reserved port: balance or probe",
    },
    "tube": {
        "camera": "camera", "telecentric_lens": "0.5X telecentric lens", "furnace_shell": "furnace with viewing slots",
        "quartz_tube": "quartz tube", "quartz_boat": "boat, 3 substrates", "backlight": "470 nm collimated backlight",
    },
}


def _anchor(m: pv.PolyData, name: str) -> np.ndarray:
    b = m.bounds
    c = np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[5]])
    if name in ("heater_stage", "quartz_boat"):
        c[2] = b[5]
    return c


def overview(parts, ms, meta, p, out: Path, tag: str, size=(1600, 1000)) -> str:
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for n, d in parts.items():
        pl.add_mesh(ms[n], color=d["color"], opacity=d["opacity"], smooth_shading=True, split_sharp_edges=True)
    lab = LABELS[tag]
    off = {"aux_blank_kf40": np.array([0, 30, 25]), "viewport_top": np.array([0, -10, 10]), "camera": np.array([0, 0, 12])}
    pts = np.array([_anchor(ms[n], n) + off.get(n, np.array([0, 0, 6])) for n in lab])
    pl.add_point_labels(pts, list(lab.values()), font_size=20, point_size=8, point_color="#d9822b",
                        shape_color="#ffffff", shape_opacity=0.85, always_visible=True, text_color="#222222")
    if tag == "coldwall":
        pl.camera_position = [(-330, -640, 360), (-95, 0, 5), (0, 0, 1)]
    else:
        pl.camera_position = [(-360, -660, 380), (-95, 0, 0), (0, 0, 1)]
    pl.camera.zoom(1.0)
    pl.enable_anti_aliasing("ssaa")
    img = pl.screenshot(return_img=True)
    pl.close()
    title = ("Side-view height imaging on a generic cold-wall chamber" if tag == "coldwall"
             else "Side-view height imaging on a hot-wall tube furnace with viewing slots")
    img = caption(img, title, f"Render of the checked model at {_commit()} (design/in-situ/cad/model.py); reactor is a placeholder; not a photo")
    f = out / f"{tag}_overview.png"
    Image.fromarray(img).save(f)
    return f.name


def section(parts, ms, meta, p, out: Path, tag: str, size=(1600, 900)) -> str:
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for n, d in parts.items():
        try:
            m = ms[n].clean().clip_closed_surface(normal=(0, 1, 0), origin=(0, 0.0, 0))
        except Exception:
            m = ms[n].clip(normal=(0, 1, 0), origin=(0, 0.0, 0), invert=False)
        if m.n_points == 0:
            continue
        op = d["opacity"] if d["opacity"] < 1 else 1.0
        if n in ("chamber_body", "lid", "furnace_shell"):
            op = 1.0
        pl.add_mesh(m, color=d["color"], opacity=op, smooth_shading=True, split_sharp_edges=True)
    zax, top = meta["z_axis"], meta["sub_top"]
    x0 = -(p.lens_wd + p.lens_offset)
    x1 = meta["vp_face"] + p.bl_gap
    band = pv.Box(bounds=(x0, x1, 0.0, p.fov_y / 2, top, top + p.h_req))
    pl.add_mesh(band, color="#f2c14e", opacity=0.45)
    fov = pv.Box(bounds=(x0, x1, 0.0, p.fov_y / 2, zax - p.fov_z / 2, zax + p.fov_z / 2))
    pl.add_mesh(fov.extract_all_edges(), color="#d9822b", line_width=2)
    pl.camera_position = [(-60, -520, 40), (-60, 0, 0), (0, 0, 1)]
    pl.camera.zoom(1.35)
    pl.enable_anti_aliasing("ssaa")
    img = pl.screenshot(return_img=True)
    pl.close()
    img = caption(img, "Cutaway along the optical axis: yellow = height band checked for line of sight (0 to 6 mm); orange = camera field",
                  f"Render of the checked model at {_commit()}; half of each part removed at y = 0; not a photo")
    f = out / f"{tag}_section.png"
    Image.fromarray(img).save(f)
    return f.name


def closeup(parts, ms, meta, p, out: Path, tag: str, size=(1400, 900)) -> str:
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    keep = [n for n in parts if n.startswith(("substrate_", "forest_")) or n in ("heater_stage", "stage_posts", "quartz_boat", "purge_spacer_cam", "window_cam")]
    for n in keep:
        d = parts[n]
        pl.add_mesh(ms[n], color=d["color"], opacity=d["opacity"], smooth_shading=True, split_sharp_edges=True)
    zax, top = meta["z_axis"], meta["sub_top"]
    fov = pv.Box(bounds=(-p.sub_x / 2 - 0.3, -p.sub_x / 2 - 0.2, -p.fov_y / 2, p.fov_y / 2, zax - p.fov_z / 2, zax + p.fov_z / 2))
    pl.add_mesh(fov.extract_all_edges(), color="#d9822b", line_width=3)
    pl.add_point_labels(np.array([[-p.sub_x / 2 - 0.3, -p.fov_y / 2, zax + p.fov_z / 2 + 0.6]]),
                        [f"camera field {p.fov_y:.1f} x {p.fov_z:.1f} mm"], font_size=18, point_size=1, shape_opacity=0.8, always_visible=True)
    pl.camera_position = [(-60, -40, 22), (0, 0, 2.5), (0, 0, 1)]
    pl.camera.zoom(1.1)
    pl.enable_anti_aliasing("ssaa")
    img = pl.screenshot(return_img=True)
    pl.close()
    img = caption(img, "Three substrates in the camera's field, forests drawn at 2.1 to 4.6 mm",
                  f"Render of the checked model at {_commit()}; forests are drawn blocks, not grown; not a photo")
    f = out / f"{tag}_closeup.png"
    Image.fromarray(img).save(f)
    return f.name


def render_all(parts: dict, meta: dict, p, out: Path, tag: str) -> list[str]:
    ms = meshes(parts, out, tag)
    files = [overview(parts, ms, meta, p, out, tag), section(parts, ms, meta, p, out, tag)]
    if tag == "coldwall":
        files.append(closeup(parts, ms, meta, p, out, tag))
    print("rendered", ", ".join(files))
    return files

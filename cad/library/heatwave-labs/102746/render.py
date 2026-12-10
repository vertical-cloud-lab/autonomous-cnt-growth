#!/usr/bin/env python3
"""Renders of the HeatWave 102746 reconstruction and its stage (pyvista, headless).

    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/library/heatwave-labs/102746/render.py --out cad/library/heatwave-labs/102746
    ... --turntable /tmp/hw-turntable.mp4     # also the turntable clip (and a GIF next to it)
    ... --ortho /tmp/hw-ortho                 # orthographic face and side views at 2:1 for the fidelity overlay

Writes render.png (the heater), stage.png (the heater on its stage in the cell's -Z port) and views.png
(face and side views with the drawing's dimensions as measured on the model). Every image is a render
of a reconstruction, not a photo, and says so.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


H = _load("hw102746", "build.py")
S = _load("hw102746_stage", "stage.py")


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, check=True,
                              cwd=HERE).stdout.strip()
    except Exception:
        return "unknown"


def mesh(wp, tol=0.02, ang=0.15) -> pv.PolyData:
    pts, tris, off = [], [], 0
    for sol in wp.vals():
        vs, ts = sol.tessellate(tol, ang)
        pts += [(v.x, v.y, v.z) for v in vs]
        tris += [(3, a + off, b + off, c + off) for a, b, c in ts]
        off += len(vs)
    if not pts:
        return pv.PolyData()
    return pv.PolyData(np.array(pts), np.array(tris).ravel())


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def wrap(d, text, f, width):
    words, line, out = text.split(), "", []
    for w in words:
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) > width and line:
            out.append(line)
            line = w
        else:
            line = t
    return out + [line]


def caption(img: Image.Image, lines: list[str], size=22) -> Image.Image:
    d = ImageDraw.Draw(img)
    y = 14
    for i, t in enumerate(lines):
        f = font(size if i == 0 else int(size * 0.72))
        for ln in wrap(d, t, f, img.size[0] - 36):
            d.text((18, y), ln, fill=(20, 20, 20) if i == 0 else (90, 90, 90), font=f)
            y += (size + 8) if i == 0 else int(size * 0.72) + 6
    return img


def plotter(w=1600, h=1000):
    pl = pv.Plotter(off_screen=True, window_size=(w, h))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def add_parts(pl, parts, opacity=None, tol=0.02):
    for n, d in parts.items():
        m = mesh(d["shape"], tol=tol)
        if m.n_points == 0:
            continue
        op = opacity.get(n, d.get("opacity", 1.0)) if opacity else d.get("opacity", 1.0)
        pl.add_mesh(m, color=d["color"], smooth_shading=True, opacity=op, specular=0.25, specular_power=20,
                    ambient=0.28, diffuse=0.75)


def render_heater(out: Path, dash="-01"):
    parts = H.heater(dash)
    tc = {k: dict(v, shape=v["shape"].translate((0, 0, H.datums(dash)["tc_bore"]["top_z"])))
          for k, v in H.thermocouple("-01", wire_tail=8).items()}
    parts.update(tc)
    pl = plotter(1600, 1200)
    add_parts(pl, parts, tol=0.01)
    pl.camera_position = [(62, -78, 52), (0, 0, -14), (0, 0, 1)]
    pl.camera.zoom(1.05)
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    caption(img, [f"HeatWave Labs 102746{dash}: 1.0 in. 1200 C O2/UHV button heater, with the 101689-01 thermocouple",
                  "Reconstruction from HeatWave's drawings 102746 rev A1 and 101275 rev K (render, not a photo). "
                  "Alumina button and stem, 14 exposed Pt/Rh runs, clip groove, two coil-wrapped leads.",
                  f"cad/library/heatwave-labs/102746/build.py at {commit()}"], 26)
    img.save(out / "render.png")


def cell_context(s=S.S):
    """Translucent -Z arm of the 6-way cross, for context only (task 1 owns the cell)."""
    import cadquery as cq
    ro, ri = 63.5 / 2, 63.5 / 2 - 1.65
    arm = cq.Solid.makeCylinder(ro, 104.6, cq.Vector(0, 0, -104.6), cq.Vector(0, 0, 1))
    arm = arm.cut(cq.Solid.makeCylinder(ri, 300, cq.Vector(0, 0, -200), cq.Vector(0, 0, 1)))
    # keep the +Y half (behind the stage from the camera) so the stage shows
    w = H.W(arm).cut(H.W(cq.Solid.makeBox(200, 200, 400, cq.Vector(-100, -200, -200))))
    return {"cross_arm": dict(shape=w, color="#b8c4ce", opacity=0.18)}


def render_stage(out: Path):
    parts = S.build()
    carrier = H.W(__import__("cadquery").Solid.makeBox(44, 32, 1.6, __import__("cadquery").Vector(-22, -16, -12)))
    parts["carrier (G30, for scale)"] = dict(shape=carrier, color="#dfeff6", opacity=0.45)
    parts.update(cell_context())
    pl = plotter(1600, 1300)
    add_parts(pl, parts, tol=0.03)
    pl.camera_position = [(210, -260, 60), (0, 0, -58), (0, 0, 1)]
    pl.camera.zoom(1.0)
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    caption(img, ["102746-01 on its stage in the growth cell's -Z port (cross cut away, carrier translucent)",
                  "Split clamp on the stem's groove, Mo shields, 316 plate, 1/4 in. posts, Accu-Glass 15D-4TC2P-450 flange, "
                  "101470-03 connectors, beaded 16 AWG copper and the Type K pair to the in-vacuum D-type connector.",
                  f"Render of a reconstruction, not a photo. stage.py at {commit()}; custom parts agent-proposed."], 26)
    img.save(out / "stage.png")


def ortho(parts, view: str, px_per_mm: float, size=(1400, 1000), center=(0, 0, 0)):
    """Parallel projection at a known scale: 'face' looks down -Z, 'side' looks along +X."""
    pl = plotter(*size)
    add_parts(pl, parts, tol=0.005)
    pl.enable_parallel_projection()
    c = np.array(center, float)
    if view == "face":
        pl.camera_position = [tuple(c + [0, 0, 300]), tuple(c), (0, 1, 0)]
    else:
        pl.camera_position = [tuple(c + [-300, 0, 0]), tuple(c), (0, 0, 1)]
    pl.camera.parallel_scale = size[1] / 2 / px_per_mm
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    return img


def render_views(out: Path, ortho_dir: Path | None, dash="-01"):
    parts = H.heater(dash)
    px = 20.0   # px per mm
    face = ortho(parts, "face", px, (900, 900))
    side = ortho(parts, "side", px, (900, 1300), center=(0, 0, -19))
    if ortho_dir:
        ortho_dir.mkdir(parents=True, exist_ok=True)
        face.save(ortho_dir / "face.png")
        side.save(ortho_dir / "side.png")
    W_, H_ = 1900, 1400
    img = Image.new("RGB", (W_, H_), "white")
    img.paste(face, (30, 220))
    img.paste(side, (980, 90))
    d = ImageDraw.Draw(img)
    f = font(22)
    dd = H.datums(dash)
    lines = [f"Face view (looking down -Z), {px:.0f} px/mm", "Ø25.40 (1.00 in.) button; Ø21.34 element field",
             "14 runs of Ø0.51 Pt/Rh at 1.52 mm (0.060 in.) pitch",
             f"wire-end holes at x = ±9.65, y = -3.86 mm (lead exits)"]
    for i, t in enumerate(lines):
        d.text((40, 1130 + i * 30), t, fill=(40, 40, 40), font=f)
    lines = [f"Side view (looking along +X), {px:.0f} px/mm",
             f"button {-dd['back_face']['point'][2]:.2f} mm (0.30 in.), stem Ø6.35 x {dd['back_face']['point'][2] - dd['stem_end']['point'][2]:.2f} mm (1.00 in.)",
             f"clip groove {dd['clip_groove']['z'][0]:.2f} to {dd['clip_groove']['z'][1]:.2f} mm, bottom Ø{dd['clip_groove']['bottom_diameter']}",
             f"Ø2.79 thermocouple bore to z = {dd['tc_bore']['top_z']} mm; leads to z = {dd['lead_end_+x']['point'][2]} mm"]
    for i, t in enumerate(lines):
        d.text((1000, 1260 - (3 - i) * 30 + 30), t, fill=(40, 40, 40), font=f)
    caption(img, [f"HeatWave 102746{dash} reconstruction: orthographic views at the drawing's 2:1 scale (20 px/mm here)",
                  "Dimensions as built in build.py (z = 0 at the heating surface). Render of a reconstruction, not a photo; "
                  "HeatWave's own drawing is cited by URL in part.yaml, not reproduced.",
                  f"build.py at {commit()}"], 26)
    img.save(out / "views.png")


def turntable(path: Path, seconds=24, fps=30):
    """Heater alone (one turn), then the stage assembling from below, then one turn of the stage."""
    import imageio.v2 as imageio
    import cadquery as cq
    w, h = 1280, 720
    heater = H.heater("-01")
    tc = {k: dict(v, shape=v["shape"].translate((0, 0, H.datums("-01")["tc_bore"]["top_z"])))
          for k, v in H.thermocouple("-01", wire_tail=8).items()}
    heater.update(tc)
    stage = S.build()
    for k in list(heater):
        stage.pop(k, None)
    hm = {n: (mesh(d["shape"], 0.01), d["color"]) for n, d in heater.items()}
    sm = {n: (mesh(d["shape"], 0.03), d["color"]) for n, d in stage.items()}
    order = ["stage_flange", "feedthrough_pins", "uhv_connector", "post_studs", "posts", "mount_plate", "shield_lower",
             "stem_clamp_px", "stem_clamp_mx", "screws_4_40", "shield_upper", "inline_connectors", "power_wires",
             "tc_extension", "beads"]
    n1, n2, n3 = int(fps * seconds * 0.33), int(fps * seconds * 0.34), int(fps * seconds * 0.33)
    writer = imageio.get_writer(str(path), fps=fps, codec="libx264", quality=8, macro_block_size=16)
    frames_gif = []
    pl = pv.Plotter(off_screen=True, window_size=(w, h))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    title = ImageDraw.Draw
    for i in range(n1 + n2 + n3):
        pl.clear()
        if i < n1:     # heater alone, one turn, the heater placed at its part frame (heating surface z = 0)
            a = 2 * math.pi * i / n1
            for n, (m, c) in hm.items():
                pl.add_mesh(m, color=c, smooth_shading=True, specular=0.25)
            r = 95
            pl.camera_position = [(r * math.cos(a - 1.1), r * math.sin(a - 1.1), 40), (0, 0, -18), (0, 0, 1)]
            label = "HeatWave 102746-01 button heater + 101689-01 thermocouple (reconstruction)"
        else:
            j = i - n1
            k = min(1.0, j / n2) if j < n2 else 1.0
            for n, (m, c) in hm.items():
                pl.add_mesh(m.translate((0, 0, -12.0), inplace=False), color=c, smooth_shading=True, specular=0.25)
            for idx, n in enumerate(order):
                if n not in sm:
                    continue
                m, c = sm[n]
                # each part rises into place in turn
                t0 = idx / len(order)
                u = min(1.0, max(0.0, (k - t0) * len(order) / 2.0))
                dz = -120 * (1 - u) ** 2
                if u <= 0:
                    continue
                pl.add_mesh(m.translate((0, 0, dz), inplace=False), color=c, smooth_shading=True, specular=0.2)
            a = -1.0 + (2 * math.pi * (j - n2) / n3 if j >= n2 else 0.0)
            r = 230
            pl.camera_position = [(r * math.cos(a), r * math.sin(a), 30), (0, 0, -62), (0, 0, 1)]
            label = ("Stage builds up: flange, posts, plate, shields, groove clamp, connectors, wiring" if j < n2
                     else "102746-01 on its stage: Accu-Glass 15D-4TC2P-450 flange, groove clamp, Mo shields")
        img = Image.fromarray(pl.screenshot(return_img=True))
        caption(img, [label, f"Render of a reconstruction from HeatWave's drawings, not a photo. {commit()}"], 22)
        writer.append_data(np.asarray(img))
        if i % 3 == 0:
            frames_gif.append(img.resize((640, 360)))
    writer.close()
    pl.close()
    frames_gif[0].save(path.with_suffix(".gif"), save_all=True, append_images=frames_gif[1:], duration=100, loop=0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--only", choices=["heater", "stage", "views"], action="append")
    ap.add_argument("--ortho", type=Path, help="also save the bare orthographic views here (fidelity overlay)")
    ap.add_argument("--turntable", type=Path, help="write the turntable MP4 here (and a GIF next to it)")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    todo = a.only or ["heater", "stage", "views"]
    if "heater" in todo:
        render_heater(a.out)
    if "stage" in todo:
        render_stage(a.out)
    if "views" in todo:
        render_views(a.out, a.ortho)
    if a.turntable:
        turntable(a.turntable)
    print("done")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Renders of the NETZSCH TMA 512 Hyperion Supreme reconstruction (pyvista, headless).

    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/library/netzsch/TMA512-Hyperion-Supreme/render.py
    ... --clip /tmp/tma512_clip.mp4      # also the turntable and furnace-swap clip (1280 x 720); GIF to out/
    ... --frames 0                       # stills only (default)

Writes render.png (the library thumbnail) next to this file and, under out/, views.png (front, left and top
orthographic views with the fitted dimensions and the swing envelope), states.png (closed, raised, swapped,
and the Select with the H2Secure option) and turntable.gif. Every image is a render of a reconstruction, not a
photo, and says so.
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
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


B = _load("netzsch_tma512_build", "build.py")
geom = B.geom
P = B.P
LOOK = dict(smooth_shading=True, specular=0.2, specular_power=20, ambient=0.42, diffuse=0.68)
TITLE = "NETZSCH TMA 512 Hyperion Supreme (BOM M92)"
NOTE = "Render of a reconstruction, not a photo: fitted to NETZSCH's published renders and video (see part.yaml)."


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, check=True,
                              cwd=HERE).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def mesh(shape, tol=0.4, ang=0.2) -> pv.PolyData:
    vs, ts = shape.tessellate(tol, ang)
    if not ts:
        return pv.PolyData()
    pts = np.array([(v.x, v.y, v.z) for v in vs])
    faces = np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).ravel()
    return pv.PolyData(pts, faces)


def meshes(parts: dict, tol=0.4) -> dict:
    out = {}
    for k, v in parts.items():
        m = mesh(v.shape, tol)
        if m.n_points:
            out[k] = (m, v.color)
    return out


def plotter(w, h):
    pl = pv.Plotter(off_screen=True, window_size=(w, h))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def add(pl, ms: dict, floor=True):
    for k, (m, c) in ms.items():
        pl.add_mesh(m, color=c, **LOOK)
    if floor:
        pl.add_mesh(pv.Disc(center=(-40, 300, -0.5), normal=(0, 0, 1), inner=0, outer=700, c_res=96),
                    color=(0.96, 0.96, 0.97), ambient=0.65, diffuse=0.35)


def orbit(az, el, d=2700.0, c=(-40.0, 300.0, 330.0)):
    a, e = math.radians(az), math.radians(el)
    return [(c[0] + d * math.sin(a) * math.cos(e), c[1] - d * math.cos(a) * math.cos(e), c[2] + d * math.sin(e)), c, (0, 0, 1)]


def stamp(img: Image.Image, title: str, lines: list[str], size=24) -> Image.Image:
    d = ImageDraw.Draw(img)
    y = 12
    d.text((16, y), title, fill=(20, 20, 20), font=font(size))
    y += size + 8
    for t in lines:
        d.text((16, y), t, fill=(90, 90, 90), font=font(int(size * 0.66)))
        y += int(size * 0.66) + 6
    return img


def shot(ms, cam, w, h, parallel=None, floor=True):
    pl = plotter(w, h)
    add(pl, ms, floor)
    pl.camera_position = cam
    if parallel:
        pl.enable_parallel_projection()
        pl.camera.parallel_scale = parallel
    img = Image.fromarray(pl.screenshot(return_img=True))

    def to_px(X):
        r = pl.renderer
        r.SetWorldPoint(float(X[0]), float(X[1]), float(X[2]), 1.0)
        r.WorldToDisplay()
        x, y, _ = r.GetDisplayPoint()
        return x, h - y
    pts = to_px
    return img, pl, pts


def dim(d: ImageDraw.ImageDraw, a, b, text, off=(0, 0), color=(200, 40, 40), f=None):
    a = (a[0] + off[0], a[1] + off[1])
    b = (b[0] + off[0], b[1] + off[1])
    d.line([a, b], fill=color, width=2)
    for q in (a, b):
        d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], fill=color)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    d.text((mx + 6, my - 9), text, fill=color, font=f or font(16))


def render_main(p, out: Path, rev: str):
    ms = meshes(B.build_parts(p, "closed"))
    img, pl, px = shot(ms, orbit(-35, 16, d=2150, c=(-40, 300, 300)), 1600, 1200)
    pl.close()
    stamp(img, TITLE, [NOTE, f"Closed: SiC furnace over the sample, steel furnace parked; commit {rev}"])
    img.save(out)


def render_views(p, out: Path, rev: str):
    ms = meshes(B.build_parts(p, "closed"))
    W, H = 1000, 800
    sw = B.swivel_geometry(p)
    z = geom.f1_levels(p)
    tiles = []
    # front (looking +y)
    img, pl, px = shot(ms, [(-40, -4000, 330), (-40, 300, 330), (0, 0, 1)], W, H, parallel=400, floor=False)
    d = ImageDraw.Draw(img)
    dim(d, px((-300, 0, 0)), px((300, 0, 0)), "W 600 (published)", off=(0, 30))
    dim(d, px((330, 0, 0)), px((330, 0, p.Hb)), f"deck {p.Hb:.1f}")
    zt = p.Hb + p.tw_h_above_deck
    dim(d, px((-420, 0, 0)), px((-420, 0, zt)), f"{zt:.0f}", off=(0, 0))
    d.text(px((-470, 0, zt + 25)), f"hoist cap {zt:.1f} (S3: H 650)", fill=(200, 40, 40), font=font(16))
    dim(d, px((p.xs - p.f_d_ring / 2, 0, z[1] - 8)), px((p.xs + p.f_d_ring / 2, 0, z[1] - 8)), f"furnace ring Ø{p.f_d_ring:.1f}")
    pl.close()
    tiles.append(stamp(img, "Front", ["orthographic; red: fitted dimensions, mm"], 22))
    # left (looking +x)
    img, pl, px = shot(ms, [(-4000, 300, 330), (0, 300, 330), (0, 0, 1)], W, H, parallel=400, floor=False)
    d = ImageDraw.Draw(img)
    dim(d, px((-300, 0, 0)), px((-300, 600, 0)), "D 600 (published)", off=(0, 30))
    dim(d, px((-300, 0, p.Hb + 30)), px((-300, p.ys, p.Hb + 30)), f"sample axis y {p.ys:.1f}", off=(0, -12))
    x0, x1, y0, y1, *_ = geom.tower_box(p)
    dim(d, px((-300, y0, zt + 30)), px((-300, y1, zt + 30)), f"tower y {y0:.0f} to {y1:.0f}", off=(0, 0))
    dim(d, px((-300, p.kf_y, p.kf_z)), px((-300, p.kf_y, p.kf_z)), f"KF port z {p.kf_z:.0f}", off=(-40, 0))
    pl.close()
    tiles.append(stamp(img, "Left side", ["orthographic"], 22))
    # top (looking -z), with the swing sector drawn in
    img, pl, px = shot(ms, [(-40, 300, 4000), (-40, 300, 0), (0, 1, 0)], W, H, parallel=430, floor=False)
    d = ImageDraw.Draw(img)
    sx, sy = sw["axis"]
    r_out = sw["radius"] + max(p.f_d_ring, p.f2_d_ring) / 2
    a0, a1 = sw["angle_active"] - sw["swap_deg"], sw["angle_parked"]
    arc = [px((sx + r_out * math.cos(math.radians(a)), sy + r_out * math.sin(math.radians(a)), 700))
           for a in np.linspace(a0, a1, 40)]
    d.line(arc, fill=(40, 90, 200), width=3)
    for a in (a0, a1):
        d.line([px((sx, sy, 700)), px((sx + r_out * math.cos(math.radians(a)), sy + r_out * math.sin(math.radians(a)), 700))],
               fill=(40, 90, 200), width=2)
    for (x, y, t) in [(sx, sy, "swivel axis"), (*B.sample_axis(p), "sample axis"), (*sw["parked_left"], "SiC parked (swapped)")]:
        q = px((x, y, 700))
        d.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=(40, 90, 200))
        d.text((q[0] + 8, q[1] - 8), t, fill=(40, 90, 200), font=font(16))
    dim(d, px((-300, -20, 700)), px((sw["parked_left"][0] - p.f_d_ring / 2, -20, 700)),
        f"overhang {-300 - (sw['parked_left'][0] - p.f_d_ring / 2):.0f}", color=(40, 90, 200))
    pl.close()
    tiles.append(stamp(img, "Top", [f"blue: swing envelope at full lift, R {r_out:.0f} mm, {sw['swap_deg']:.0f} deg about the fitted axis"], 22))
    # raised 3/4
    ms_r = meshes(B.build_parts(p, "raised"))
    img, pl, px = shot(ms_r, orbit(-35, 18, d=2900), W, H)
    pl.close()
    tiles.append(stamp(img, "Furnace raised", [f"lift {p.hoist_travel:.0f} mm as at 0:09 of NETZSCH's video (full travel at least {p.travel_min_full:.0f})"], 22))
    sheet = Image.new("RGB", (2 * W, 2 * H + 70), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 2) * W, 70 + (i // 2) * H))
    stamp(sheet, TITLE + ": views", [NOTE + f" Commit {rev}."], 26)
    sheet.save(out)


def render_states(p, out: Path, rev: str):
    W, H = 900, 760
    std, wide, front = (orbit(-30, 20, d=2500, c=(-60, 300, 330)), orbit(-30, 20, d=3000, c=(-230, 300, 300)),
                        orbit(-8, 10, d=2700, c=(-90, 300, 430)))
    rows = [("closed", "supreme", False, "Closed (S1 p.1)", std), ("raised", "supreme", False, "Raised", std),
            ("swapped", "supreme", False, "Swapped: steel furnace active, SiC parked left", std),
            ("closed", "select", True, "Select with H2Secure: gas column, box and sensor (S1 p.9)", wide),
            ("closed", "video", False, "Unit in the videos (S5, S10): two SiC-type housings", std),
            ("raised_swapped", "video", False, "Unit in the videos, raised and swapped as at S5 0:09", front)]
    tiles = []
    for st, cfg, h2, label, cam in rows:
        ms = meshes(B.build_parts(p, st, h2=h2, config=cfg))
        img, pl, _ = shot(ms, cam, W, H)
        pl.close()
        tiles.append(stamp(img, label, [], 22))
    sheet = Image.new("RGB", (3 * W, 2 * H + 70), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 3) * W, 70 + (i // 3) * H))
    stamp(sheet, TITLE + ": hoist states", [NOTE + f" Commit {rev}."], 26)
    sheet.save(out)


def clip(p, out_mp4: Path, out_gif: Path, rev: str, fps=24):
    """Turntable (closed) then a furnace swap: lift, swivel, lower, and back."""
    import imageio.v2 as imageio
    sw = B.swivel_geometry(p)
    sx, sy = sw["axis"]
    base = B.build_parts(p, "closed")
    fixed = {k: v for k, v in base.items() if not k.startswith(B.CARRIER)}
    moving = {k: v for k, v in base.items() if k.startswith(B.CARRIER)}
    mf, mm = meshes(fixed), meshes(moving)
    x0, x1, y0, y1, z_b, *_ = geom.tower_box(p)
    col_d = p.lc_d                      # lift column, fitted from S5 0:09
    W, H = 1280, 720
    pl = plotter(W, H)
    add(pl, mf)
    actors = {k: pl.add_mesh(m.copy(), color=c, **LOOK) for k, (m, c) in mm.items()}
    turns = {k: k.startswith(B.SWIVEL) for k in actors}       # the tower only lifts
    col = pl.add_mesh(pv.Cylinder(center=(sx, sy, z_b + 0.5), direction=(0, 0, 1), radius=col_d / 2, height=1.0,
                                  resolution=60), color=(0.74, 0.75, 0.77), **LOOK)
    seq = []
    n_orbit = 5 * fps
    for i in range(n_orbit):
        seq.append((-35 + 360 * i / n_orbit, 0.0, 0.0, "Turntable, closed"))
    ease = lambda t: 0.5 - 0.5 * math.cos(math.pi * t)  # noqa: E731
    T = p.hoist_travel
    S = -sw["swap_deg"]
    for n, f in [(int(1.5 * fps), lambda t: (T * ease(t), 0.0, f"Lift {T:.0f} mm (as at 0:09 of NETZSCH's video)")),
                 (2 * fps, lambda t: (T, S * ease(t), "Swivel: the parked furnace comes over the sample")),
                 (int(1.5 * fps), lambda t: (T * (1 - ease(t)), S, "Lower: steel furnace active")),
                 (fps // 2, lambda t: (0.0, S, "Lower: steel furnace active")),
                 (int(1.5 * fps), lambda t: (T * ease(t), S, "Lift")),
                 (2 * fps, lambda t: (T, S * (1 - ease(t)), "Swivel back")),
                 (int(1.5 * fps), lambda t: (T * (1 - ease(t)), 0.0, "Lower: SiC furnace active"))]:
        for i in range(n):
            lf, sv, lab = f(i / max(n - 1, 1))
            seq.append((-35.0, lf, sv, lab))
    seq += [(-35.0, 0.0, 0.0, "SiC furnace active")] * fps
    frames, gif = [], []
    for k, (az, lf, sv, lab) in enumerate(seq):
        ang = math.radians(sv)
        c, s = math.cos(ang), math.sin(ang)
        M = np.array([[c, -s, 0, sx - c * sx + s * sy], [s, c, 0, sy - s * sx - c * sy], [0, 0, 1, lf], [0, 0, 0, 1]])
        Ml = np.eye(4)
        Ml[2, 3] = lf
        for name, a in actors.items():
            a.user_matrix = M if turns[name] else Ml
        h = max(lf, 0.01)   # lift column: 1 mm cylinder on the base block, stretched to the lift
        col.user_matrix = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, h, z_b - h * z_b], [0, 0, 0, 1]])
        col.SetVisibility(lf > 0.5)
        pl.camera_position = orbit(az, 16, d=2650, c=(-70, 300, 470))
        pl.render()
        img = Image.fromarray(pl.screenshot(return_img=True))
        stamp(img, TITLE, [NOTE, f"{lab}   |   commit {rev}"], 22)
        frames.append(np.array(img))
        if k < n_orbit and k % 3 == 0:
            gif.append(img.resize((480, 270)))
    pl.close()
    imageio.mimwrite(out_mp4, frames, fps=fps, codec="libx264", quality=8, macro_block_size=8)
    gif[0].save(out_gif, save_all=True, append_images=gif[1:], duration=int(3000 / fps), loop=0, optimize=True)
    return len(frames) / fps


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--clip", type=Path, default=None)
    a = ap.parse_args(argv)
    p = P()
    rev = commit()
    (a.out / "out").mkdir(parents=True, exist_ok=True)
    render_main(p, a.out / "render.png", rev)
    render_views(p, a.out / "out" / "views.png", rev)
    render_states(p, a.out / "out" / "states.png", rev)
    if a.clip:
        sec = clip(p, a.clip, a.out / "out" / "turntable.gif", rev)
        print(f"clip {a.clip} {sec:.1f} s")
    print("wrote render.png, out/views.png, out/states.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())

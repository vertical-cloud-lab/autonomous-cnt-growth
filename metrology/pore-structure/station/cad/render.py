#!/usr/bin/env python3
"""Station figure: the whole droplet station (left) and the twin on the fork under the needle (right).

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python metrology/pore-structure/station/cad/render.py

Concept envelopes from model.py, no vendor CAD. Writes out/station.png.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model  # noqa: E402

OUT = HERE / "out"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def meshes(parts, tmp):
    out = []
    for q in parts:
        f = Path(tmp) / f"{q.name}.stl"
        q.solid.val().exportStl(str(f), tolerance=0.02, angularTolerance=0.1)
        out.append((q, pv.read(str(f))))
    return out


def project(pl, pt):
    r = pl.renderer
    r.SetWorldPoint(pt[0], pt[1], pt[2], 1.0)
    r.WorldToDisplay()
    x, y, _ = r.GetDisplayPoint()
    return x, pl.window_size[1] - y


def shot(ms, cam, size, hide=(), clip=None):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    for q, m in ms:
        if q.name in hide:
            continue
        if clip is not None:
            m = m.clip_box(clip, invert=False) if m.n_points else m
            if m.n_points == 0:
                continue
        kw = dict(color=q.color, smooth_shading=False, specular=0.2)
        if q.opacity < 1:
            kw.update(opacity=q.opacity)
        pl.add_mesh(m, **kw)
        if q.opacity >= 1:
            pl.add_mesh(m.extract_feature_edges(35), color=(0.25, 0.25, 0.28), line_width=1)
    pl.camera_position = cam
    img = pl.screenshot(return_img=True)
    return pl, img


def main():
    tag = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                         cwd=HERE).stdout.strip()
    P = model.P
    L = model.levels()
    nseq = len(model.sequence()[0])
    parts = model.build(F=P["test"], twin="fork", needle_down=True)
    cx, cy, ty = P["cx"], P["cy"], L["ty"]
    dx_ = cx + P["test"]
    zc = L["forest_top"] + 1.0
    sty = ty + P["stage_dy"]
    for q in parts:                  # the backlight hides the drop from this side: draw it see-through
        if q.name in ("backlight", "backlight_post"):
            q.opacity = 0.35
    with tempfile.TemporaryDirectory() as tmp:
        ms = meshes(parts, tmp)
        ft = L["forest_top"]
        hcap, acap = P["needle_gap"], 0.5
        rs = (acap ** 2 + hcap ** 2) / (2 * hcap)
        drop = pv.Sphere(radius=rs, center=(dx_, ty, ft + hcap - rs), theta_resolution=60, phi_resolution=60)
        drop = drop.clip(normal=(0, 0, -1), origin=(dx_, ty, ft + 0.005))
        ms.append((model.Part("drop", None, (0.55, 0.8, 0.95), opacity=0.85), drop))
        W, H = 1150, 900
        cam_a = [(-280, -520, 760), (240, 215, 45), (0, 0, 1)]
        pla, ia = shot(ms, cam_a, (W, H))
        labels_a = [
            ("Nest: the robot sets the carrier here", (cx, cy - 16, L["carrier_top"])),
            ("Fork on a 200 mm stage", (cx + 235, sty + 20, 25)),
            ("LED backlight (drawn see-through)", (dx_ - 30, ty - 79.6, zc + 35)),
            ("Needle and its 20 mm lift", (dx_ - 45, ty - 45, L["forest_top"] + 46)),
            ("Side camera, telecentric lens", (dx_, ty + 200, zc + 20)),
            ("Comb and waste box", (cx + 150, ty - 15, 20)),
            ("Syringe pump, 100 uL syringe", (cx + 255, ty + 150, 60)),
            ("Fan heater holds the box at 28 C", (407, 377, 60)),
            ("Polycarbonate box, exhaust port", (380, 447, 200)),
        ]
        anchors_a = [(t, project(pla, p)) for t, p in labels_a]
        zt = L["twin_on_fork"] + 2
        path_a = [project(pla, (cx + f, ty, zt)) for f in (0, 25, 50, 75, P["test"], 135,
                                                          P["comb_x"] - P["piece"][0] / 2)]
        pla.close()
        # close-up: cut away the enclosure, the cameras, the backlight, the pump and the stages
        cam_b = [(dx_ - 26, ty - 44, ft + 28), (dx_ + 3, ty + 2, ft - 1.5), (0, 0, 1)]
        plb, ib = shot(ms, cam_b, (750, H), hide=("enclosure", "side_camera", "side_cam_post", "syringe_pump",
                                                  "heater", "zstage_post", "needle_zstage", "fork_stage",
                                                  "backlight", "backlight_post"))
        labels_b = [            # (text, point, side)
            ("Plain twin on the fork", (dx_ - 4.0, ty - 3.5, L["twin_on_fork"] + 0.25), "R"),
            ("Fork tines, 0.3 mm", (dx_ - 8.6, ty - 2.9, L["fork_z"] + 0.3), "R"),
            ("32 G needle stays in the drop", (dx_, ty, ft + 7), "R"),
            ("Forest, 6 x 13 mm window", (dx_ + 3.5, ty + 2.0, ft), "R"),
            ("Drop: the pump holds\nits foot 1 mm wide", (dx_ + 0.3, ty - 0.3, ft + 0.15), "R"),
            ("Fork's arm to the stage", (dx_ + 12, ty + 15, L["bz"] + 2.5), "R"),
        ]
        anchors_b = {side: [(t, project(plb, p)) for t, p, sd in labels_b if sd == side] for side in "LR"}
        # the camera's line of sight across the drop, drawn as a dashed arrow
        sight = [project(plb, (dx_, ty + s_, ft + 0.15)) for s_ in (-16.0, 16.0)]
        plb.close()
    fig = Image.new("RGB", (W + 750, H + 150), "white")
    fig.paste(Image.fromarray(ia), (0, 110))
    fig.paste(Image.fromarray(ib), (W, 110))
    d = ImageDraw.Draw(fig)
    ft = ImageFont.truetype(FONTB, 34)
    fl = ImageFont.truetype(FONT, 22)
    fs = ImageFont.truetype(FONT, 19)
    d.text((30, 22), "One side camera films the needle's drop across the twin; no camera looks down", font=ft,
           fill=(20, 20, 20))
    d.text((30, 68), "Robot loads the carrier at the front; pins lift the twin; the fork carries it into a 28 C box, "
           "under the needle, then past a comb into a waste box", font=fl, fill=(70, 70, 70))
    def place(anchors, x0, width, force=None):
        cols = {"L": [], "R": []}
        for t, (ax, ay) in anchors:
            if not (0 <= ax <= width and 0 <= ay <= H):
                continue
            cols[force or ("L" if ax < width * 0.45 else "R")].append((ay, ax, t))
        for side, items in cols.items():
            items.sort()
            last = -1e9
            for ay, ax, t in items:
                lines = t.split("\n")
                tw = max(d.textlength(q, font=fl) for q in lines)
                th = 26 * len(lines)
                ly = max(ay - th / 2, last + 10)
                last = ly + th
                lx = 16 if side == "L" else width - tw - 16
                X, Y = x0 + lx, 110 + ly
                d.rectangle([X - 4, Y - 3, X + tw + 6, Y + th + 1], fill=(255, 255, 255))
                for k, q in enumerate(lines):
                    d.text((X, Y + 26 * k), q, font=fl, fill=(25, 25, 25))
                ex = X + tw + 6 if side == "L" else X - 4
                d.line([(ex, Y + th / 2), (x0 + ax, 110 + ay)], fill=(0, 114, 178), width=2)
                d.ellipse([x0 + ax - 4, 110 + ay - 4, x0 + ax + 4, 110 + ay + 4], fill=(0, 114, 178))

    pa = [(x, y + 110) for x, y in path_a]
    d.line(pa, fill=(213, 94, 0), width=5)
    (x1, y1), (x2, y2) = pa[-2], pa[-1]
    ang = np.arctan2(y2 - y1, x2 - x1)
    for s_ in (2.6, -2.6):
        d.line([(x2, y2), (x2 - 18 * np.cos(ang + s_ / 6), y2 - 18 * np.sin(ang + s_ / 6))], fill=(213, 94, 0), width=5)
    mx, my = pa[1]
    d.rectangle([mx + 18, my - 2, mx + 140, my + 24], fill=(255, 255, 255))
    d.text((mx + 22, my - 2), "twin's path", font=fl, fill=(213, 94, 0))
    place(anchors_a, 0, W)
    place(anchors_b["L"], W, 750, force="L")
    place(anchors_b["R"], W, 750, force="R")
    d.line([(W, 120), (W, H + 100)], fill=(200, 200, 200), width=2)
    d.rectangle([W + 10, 114, W + 740, 142], fill=(255, 255, 255))
    d.text((W + 20, 118), "Close-up at the drop (box, camera, backlight, pump and stages hidden)", font=fs, fill=(90, 90, 90))
    (sx1, sy1), (sx2, sy2) = sight
    for k in range(0, 24, 2):
        a0, a1 = k / 24, (k + 1) / 24
        d.line([(W + sx1 + (sx2 - sx1) * a0, 110 + sy1 + (sy2 - sy1) * a0),
                (W + sx1 + (sx2 - sx1) * a1, 110 + sy1 + (sy2 - sy1) * a1)], fill=(0, 114, 178), width=3)
    d.text((W + sx2 + 8, 110 + sy2 - 24), "to the camera", font=fs, fill=(0, 114, 178))
    d.text((30, H + 112), f"RENDER, concept envelopes (no vendor CAD) from model.py at {tag}; {nseq} poses checked "
           "for collisions. Breadboard 450 x 450 mm on bench S2. Agent-proposed, not a checked design.", font=fs,
           fill=(90, 90, 90))
    OUT.mkdir(exist_ok=True)
    fig.save(OUT / "station.png", optimize=True)
    print("wrote", OUT / "station.png", fig.size)


if __name__ == "__main__":
    main()

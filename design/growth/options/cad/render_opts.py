"""Stills and short clips of reactor options B and C for the v5 re-cut (issue 84, child 1).

Doumont rules (.claude/skills/doumont-figures/SKILL.md): one full-sentence title per frame, direct labels with thin
leaders (no legend), gray RENDER tag bottom-left with the tools named, the subject whole, 1920 x 1080 frames with a
64 px title and labels of at least 40 px (48 px where the frame has room).

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/growth/options/cad/render_opts.py --what c_overview
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 1920, 1080
_MESH: dict = {}


def commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short=7", "HEAD"], cwd=HERE, text=True).strip()
    except Exception:
        return "uncommitted"


def to_poly(shape, tol=0.4) -> pv.PolyData:
    s = shape.val() if hasattr(shape, "val") else shape
    verts, tris = s.tessellate(tol, 0.3)
    if not tris:
        return pv.PolyData()
    v = np.array([[p.x, p.y, p.z] for p in verts])
    f = np.hstack([[3, *t] for t in tris])
    return pv.PolyData(v, f)


def mesh(name: str, part: dict, key) -> pv.PolyData:
    k = (name, key)
    if k not in _MESH:
        _MESH[k] = to_poly(part["shape"])
    return _MESH[k]


def frame(P: dict, cam, out: Path | None, title: str, labels: list, tag: str, hide=(), opacity: dict | None = None,
          static_key="s", moving=(), clip_box=None, size=(W, H), subtitle: str | None = None) -> Image.Image:
    """Render parts P from cam = (position, focal_point, view_up) and draw the title, labels and tag.
    labels: [(text, anchor_xyz, (tx, ty) in px or None)]; moving: part names re-tessellated every call."""
    pl = pv.Plotter(off_screen=True, window_size=size, lighting="three lights")
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    for name, part in P.items():
        if part.get("bom") is None or name in hide:
            continue
        m = to_poly(part["shape"]) if name in moving else mesh(name, part, static_key)
        if m.n_points == 0:
            continue
        if clip_box is not None and name in clip_box[0]:      # (names, normal, origin): section the named parts
            m = m.clip(normal=clip_box[1], origin=clip_box[2], invert=True)
            if m.n_points == 0:
                continue
        op = (opacity or {}).get(name, part.get("opacity", 1.0))
        pl.add_mesh(m, color=part["color"], opacity=op, smooth_shading=False, specular=0.15)
    pl.camera_position = cam
    pl.camera.view_angle = 30.0
    img = pl.screenshot(return_img=True)
    pts = project(pl, [a for _, a, _ in labels], size)
    pl.close()
    im = overlay(Image.fromarray(img), pts, title, labels, tag, subtitle, size)
    if out is not None:
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out)
    return im


def project(pl, anchors, size=(W, H)) -> list[tuple[float, float]]:
    """Pixel positions of world points in the plotter's current view."""
    import vtk
    coord = vtk.vtkCoordinate()
    coord.SetCoordinateSystemToWorld()
    pts = []
    for a in anchors:
        coord.SetValue(*a)
        x, y = coord.GetComputedDisplayValue(pl.renderer)
        pts.append((x, size[1] - y))
    return pts


def overlay(im: Image.Image, pts, title: str, labels: list, tag: str, subtitle: str | None = None,
            size=(W, H), band: bool = False) -> Image.Image:
    """Title (one sentence, two lines at most), optional subtitle, direct labels with leaders, gray tag.
    band: a white band behind the title, for clips where parts pass under it."""
    if band:
        im = im.convert("RGBA")
        veil = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(veil).rectangle([0, 0, size[0], 236 if subtitle else 180], fill=(255, 255, 255, 225))
        im = Image.alpha_composite(im, veil).convert("RGB")
    d = ImageDraw.Draw(im)
    ft = ImageFont.truetype(FONT_B, 60)
    fl = ImageFont.truetype(FONT, 46)
    fs = ImageFont.truetype(FONT, 30)
    words, lines, cur = title.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=ft) > size[0] - 120:
            lines.append(cur)
            cur = w_
        else:
            cur = t
    lines.append(cur)
    y = 28
    for ln in lines[:2]:
        d.text((60, y), ln, font=ft, fill="#1a1a1a")
        y += 72
    if subtitle:
        d.text((60, y + 4), subtitle, font=ImageFont.truetype(FONT, 40), fill="#555555")
    for (text, a, txy), (px, py) in zip(labels, pts):
        tx, ty = txy if txy else (px + 40, py - 60)
        rows = text.split("\n")                       # a label may take two lines; one leader, one dot
        tw = max(d.textlength(r, font=fl) for r in rows)
        hgt = 58 * len(rows)
        lx = tx if px < tx else tx + tw               # leader from the text's nearest edge to the anchor
        d.line([(lx, ty + hgt / 2), (px, py)], fill="#555555", width=3)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill="#d1495b")
        d.rectangle([tx - 8, ty - 4, tx + tw + 8, ty + hgt - 2], fill=(255, 255, 255))
        for i, r in enumerate(rows):
            d.text((tx, ty + 58 * i), r, font=fl, fill="#1a1a1a")
    d.text((40, size[1] - 50), tag, font=fs, fill="#8a8a8a")
    return im


def tag_text(kind="RENDER", tools="CadQuery 2.8, PyVista") -> str:
    return f"{kind}  |  {tools}  |  agent-proposed, not built  |  commit {commit()}"


# ------------------------------------------------------------------------------------------------- option C frames
def c_overview(out: Path):
    import model_c as M
    P = M.build(M.P0, "run")
    xs = M.x_positions(M.P0)
    f = np.array([700.0, 180.0, -120.0])
    d = np.array([-0.30, -0.62, 0.72])
    cam = [tuple(f + 4300.0 * d / np.linalg.norm(d)), tuple(f), (0, 0, 1)]
    labels = [
        ("Preheat furnace", (-420, -60, 118), (60, 400)),
        ("Camera", (0, 300, 22), (360, 260)),
        ("Growth furnace, viewing slots", (60, -100, 60), (820, 790)),
        ("Backlight", (0, -205, 30), (330, 930)),
        ("Load lock", (xs["x_ll"], 0, 127), (1020, 250)),
        ("Transfer arms", (1500, 0, 40), (1420, 500)),
        ("Robot hand-off shelf", (xs["x_ll"], -470, -22), (1290, 680)),
    ]
    frame(P, cam, out, "Option C grows in a hot-wall tube that the robot loads through a load lock",
          labels, tag_text(), hide=("deck",), opacity={"tube": 0.45})


C_SECTION_CUT = ("furnace_growth_base", "furnace_growth_chamber_body", "furnace_growth_lid", "platform_growth",
                 "shims_growth", "tube", "deck")


def c_imaging_parts(x_cut: float = 0.0):
    """Option C in the run position with the light path drawn: the camera's and backlight's telecentric bundles
    (model_c's line-of-sight envelopes), and the growth furnace cut at x = x_cut (the far half kept)."""
    import model_c as M
    P = M.build(M.P0, "run", envelopes=True)
    for k, colr in (("camera_field", "#f28e2b"), ("backlight_field", "#f28e2b")):
        P[k] = dict(P[k], bom="light path", color=colr, opacity=0.45)
    def far(k):        # the outlet, valves and load lock sit behind the growth furnace in this view
        sh = P[k]["shape"]
        return (sh.val() if hasattr(sh, "val") else sh).BoundingBox().xmin > 250.0
    hide = tuple(k for k in P if k.startswith("furnace_preheat") or k.startswith("x_arm") or k.startswith("y_arm") or k in (
        "platform_preheat", "shims_preheat", "forest", "deck", "coupling_in", "inlet_cap") or far(k))
    return P, hide, (C_SECTION_CUT, (-1, 0, 0), (x_cut, 0, 0))


C_IMAGING_CAM = [(-1150.0, -330.0, 420.0), (0.0, 95.0, -40.0), (0, 0, 1)]
C_IMAGING_LABELS = [
    ("Camera", (0, 380, 10), (60, 300)),
    ("Light path\nto the lens", (0, 160, 4), (330, 560)),
    ("Flat quartz wall", (2, 25, 12), (560, 290)),
    ("Coupon on its sled", (2, 0, -5.8), (640, 930)),
    ("Slot through the\nfurnace wall", (2, -140, 0), (1380, 800)),
    ("Backlight", (0, -205, 40), (1500, 300)),
]


def c_imaging(out: Path):
    P, hide, cut = c_imaging_parts(0.0)
    frame(P, C_IMAGING_CAM, out, "Option C's camera looks across the growth zone through two slots in the furnace",
          C_IMAGING_LABELS, tag_text(), hide=hide, clip_box=cut, opacity={"tube": 0.45},
          subtitle="Section at the coupon; slots 24 x 16 mm where the furnace halves meet")


# ------------------------------------------------------------------------------------------------- option B frames
def b_closeup_parts(M, P):
    """The cell without its stands and exhaust cross, the parts cut at y = 0, the camera and the labels."""
    def keep(k):
        b = M.solid(P, k).BoundingBox()
        c2 = ((b.xmin + b.xmax) / 2) ** 2 + ((b.ymin + b.ymax) / 2) ** 2 + ((b.zmin + b.zmax) / 2) ** 2
        return c2 < 190.0 ** 2 and b.zmin > -260.0          # the cell, not its stands or the exhaust cross
    near = {k: v for k, v in P.items() if v.get("bom") is not None and keep(k)}
    cut = tuple(k for k in near if k == "cell_cross" or k.startswith("hw_") or k.startswith("gate") or k in (
        "top_hw_stage", "stage_flange", "top_stage_flange", "inlet_adapter", "tube_seal", "preheat_tube", "cooling_coil",
        "hw_inlet_kf", "viewport_flange"))
    f = np.array([-110.0, 0.0, 45.0])
    d = np.array([-0.38, -1.0, 0.30])
    cam = [tuple(f + 1080.0 * d / np.linalg.norm(d)), tuple(f), (0, 0, 1)]
    labels = [
        ("Viewport for the side camera", (-25, 111, 30), (60, 260)),
        ("Top heater, face 8 mm\nabove the coupon", (-12.7, 0, 14), (60, 420)),
        ("Coupon on its quartz carrier", (-14, 2, -10.2), (60, 640)),
        ("Bottom heater, as today", (-12.7, 0, -26), (60, 860)),
        ("Its flange replaces\nthe top nipple", (58, 0, 112), (1420, 300)),
    ]
    return near, cut, cam, labels


def b_closeup(out: Path):
    import model_b as M
    P, info = M.build()
    near, cut, cam, labels = b_closeup_parts(M, P)
    frame(near, cam, out, "Option B adds a second heater 8 mm above the coupon in today's cell",
          labels, tag_text(), clip_box=(cut, (0, -1, 0), (0, 0, 0)),
          subtitle="Cutaway: the near half of the cross and the robot-side gate valve are removed")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", default="c_overview")
    ap.add_argument("--out", type=Path, default=HERE / "img")
    a = ap.parse_args()
    fn = globals()[a.what]
    fn(a.out / f"{a.what}.png")
    print("wrote", a.out / f"{a.what}.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

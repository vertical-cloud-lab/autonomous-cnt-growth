"""Stills and a short clip of option C's gas ends (issue 84), from model_ends.py.

Doumont rules (.claude/skills/doumont-figures/SKILL.md): one full-sentence title per frame (64 px at 1080p), direct
labels with thin leaders (48 px, no legend), the gray RENDER tag bottom-left, the subject whole. Option C's own parts
are gray context; the new parts are colored by function (exhaust path, relief, sensing, water, leak-check valve).

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/growth/gas-ends/cad/render_ends.py --what stills
    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/growth/gas-ends/cad/render_ends.py --what clip
"""
from __future__ import annotations

import argparse
import itertools
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "design/growth/options/cad"))
import model_ends as ME  # noqa: E402
import render_opts as RO  # noqa: E402  (to_poly, project)

OUT = HERE.parent / "out" / "cad"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 1920, 1080
FPS = 30
GRAY = {"furnace": "#d3d3d3", "tube": "#cfe8f3", "deck": "#e3e6ea", "other": "#b9bec4"}
RISERS = ("GE09_line_to_collar", "GE16_relief_line")
# the load lock group stands between most views and the exhaust: drawn faint in the exhaust view
GHOST = {k: 0.15 for k in ("gate_inner", "gate_door", "load_lock", "adapter_inner", "adapter_door", "reducer", "ll_top_blank",
                           "ll_pump_port", "x_arm", "x_arm_carriage", "x_arm_rod", "x_arm_key", "y_arm", "y_arm_carriage",
                           "y_arm_rod", "y_arm_key", "shelf", "shelf_bracket")}


def commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short=7", "HEAD"], cwd=HERE, text=True).strip()
    except Exception:
        return "uncommitted"


def tag_text() -> str:
    return f"RENDER | CadQuery, PyVista | agent-proposed, not built | {commit()}"


def context_color(name: str, part: dict) -> str:
    if part.get("new"):
        return part["color"]
    if name.startswith("furnace_"):
        return GRAY["furnace"]
    if name == "tube":
        return GRAY["tube"]
    if name == "deck":
        return GRAY["deck"]
    return GRAY["other"]


_MESH: dict = {}


def mesh(name, part) -> pv.PolyData:
    if name not in _MESH:
        _MESH[name] = RO.to_poly(part["shape"])
    return _MESH[name]


def scene(P: dict, hide=(), opacity=None, clip_z: dict | None = None, size=(W, H)) -> pv.Plotter:
    pl = pv.Plotter(off_screen=True, window_size=size, lighting="three lights")
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    pl.enable_depth_peeling(number_of_peels=8)     # translucent parts sorted per pixel: no frame-to-frame flicker
    for name, part in P.items():
        if part.get("bom") is None or name in hide:
            continue
        m = mesh(name, part)
        if m.n_points == 0:
            continue
        if clip_z and name in clip_z:                       # cut the risers at a height (they run on to the collar)
            m = m.clip(normal=(0, 0, 1), origin=(0, 0, clip_z[name]), invert=True)
            if m.n_points == 0:
                continue
        op = (opacity or {}).get(name, part.get("opacity", 1.0))
        pl.add_mesh(m, color=context_color(name, part), opacity=op, smooth_shading=False, specular=0.15)
    pl.screenshot(return_img=True)          # pyvista resets the camera on the first render: take that one first
    return pl


def setcam(pl, c):
    """Set the VTK camera itself (pyvista's camera_position does not reach the renderer once it has rendered)."""
    cm = pl.renderer.GetActiveCamera()
    cm.SetPosition(*c[0])
    cm.SetFocalPoint(*c[1])
    cm.SetViewUp(*c[2])
    cm.SetViewAngle(30.0)
    cm.OrthogonalizeViewUp()
    pl.renderer.ResetCameraClippingRange()
    pl.render()


def overlay(im: Image.Image, pts, title: str, labels: list, tag: str, alpha: float = 1.0, band: bool = True,
            size=(W, H)) -> Image.Image:
    """Title (one sentence, at most two lines, 64 px), labels (48 px) with leaders, gray tag (48 px), bottom-left.
    alpha fades the labels in (0 to 1)."""
    if band:
        im = im.convert("RGBA")
        veil = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(veil).rectangle([0, 0, size[0], 190], fill=(255, 255, 255, 230))
        im = Image.alpha_composite(im, veil).convert("RGB")
    d = ImageDraw.Draw(im)
    ft = ImageFont.truetype(FONT_B, 64)
    fl = ImageFont.truetype(FONT, 48)
    words, lines, cur = title.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=ft) > size[0] - 110:
            lines.append(cur)
            cur = w_
        else:
            cur = t
    lines.append(cur)
    assert len(lines) <= 2, f"title runs to {len(lines)} lines: {title}"
    y = 22
    for ln in lines:
        d.text((55, y), ln, font=ft, fill="#1a1a1a")
        y += 80
    if alpha > 0 and labels:
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        a8 = int(255 * alpha)
        for (text, _a, txy), (px, py) in zip(labels, pts):
            tx, ty = txy
            rows = text.split("\n")
            tw = max(dl.textlength(r, font=fl) for r in rows)
            hgt = 60 * len(rows)
            lx = tx if px < tx else tx + tw
            dl.line([(lx, ty + hgt / 2), (px, py)], fill=(85, 85, 85, a8), width=3)
            dl.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(209, 73, 91, a8))
            dl.rectangle([tx - 8, ty - 4, tx + tw + 8, ty + hgt - 2], fill=(255, 255, 255, int(235 * alpha)))
            for i, r in enumerate(rows):
                dl.text((tx, ty + 60 * i), r, font=fl, fill=(26, 26, 26, a8))
        im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
    d = ImageDraw.Draw(im)
    d.text((40, size[1] - 64), tag, font=ImageFont.truetype(FONT, 48), fill="#8a8a8a")
    return im


PROBLEMS: list = []
TOP, BOTTOM = 205, H - 80                                     # label area between the title band and the tag


def _geom(text, tx, ty, px, py, d, fl):
    """A label's box (as drawn by overlay) and its leader, from the box edge facing the anchor to the anchor."""
    rows = text.split("\n")
    tw = max(d.textlength(r, font=fl) for r in rows)
    box = (tx - 8, ty - 4, tx + tw + 8, ty + 60 * len(rows) - 2)
    lx = tx if px < tx else tx + tw
    return box, ((lx, ty + 60 * len(rows) / 2), (px, py))


def seg_hits_box(p, q, b, pad=2.0) -> bool:
    """Does segment p-q pass through box b (x0, y0, x1, y1), grown by pad? (Liang-Barsky clipping)"""
    x0, y0, x1, y1 = b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pp == 0:
            if qq < 0:
                return False
            continue
        r = qq / pp
        if pp < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return False
    return True


def segs_cross(a, b, c, d) -> bool:
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def seg_point_dist(p, q, c) -> float:
    dx, dy = q[0] - p[0], q[1] - p[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((c[0] - p[0]) * dx + (c[1] - p[1]) * dy) / L2))
    return math.hypot(p[0] + t * dx - c[0], p[1] + t * dy - c[1])


def crossings(geoms) -> list:
    """Leaders that cross another label's box, another leader, or pass within 14 px of another label's anchor dot:
    [(i, j, kind)]."""
    out = []
    for i, (_bi, (p, q)) in enumerate(geoms):
        for j, (bj, (p2, q2)) in enumerate(geoms):
            if i == j:
                continue
            if seg_hits_box(p, q, bj):
                out.append((i, j, "box"))
            if i < j and segs_cross(p, q, p2, q2):
                out.append((i, j, "leader"))
            if seg_point_dist(p, q, q2) < 14.0:
                out.append((i, j, "anchor"))
    return out


_LAYOUT: dict = {}


def layout(labels, pts, size=(W, H), split=None):
    """Place each label in the left or right column by its anchor's side, as close to the anchor's height as the
    column allows (no overlaps). Within a column, try every top-to-bottom order (up to 7 labels) and keep the one
    whose leaders cross no other label's text and no other leader, then the one nearest the anchors' heights.
    Returns labels with (tx, ty) filled."""
    key = (tuple(t for t, _a, _ in labels), tuple((round(px), round(py)) for px, py in pts), size, split)
    if key in _LAYOUT:
        return _LAYOUT[key]
    fl = ImageFont.truetype(FONT, 48)
    d = ImageDraw.Draw(Image.new("RGB", size))
    split = size[0] / 2 if split is None else split
    out = [None] * len(labels)
    for side in ("L", "R"):
        idx = [i for i, (px, py) in enumerate(pts) if (px < split) == (side == "L")]
        if not idx:
            continue
        tws = {i: max(d.textlength(r, font=fl) for r in labels[i][0].split("\n")) for i in idx}
        hs = {i: 60 * len(labels[i][0].split("\n")) + 14 for i in idx}
        base = sorted(idx, key=lambda i: pts[i][1])
        orders = itertools.permutations(base) if len(base) <= 7 else [tuple(base)]
        best = None
        for order in orders:
            ys = [min(max(pts[i][1] - hs[i] / 2, TOP), BOTTOM - hs[i]) for i in order]
            for k in range(1, len(ys)):                   # push down to clear the one above
                ys[k] = max(ys[k], ys[k - 1] + hs[order[k - 1]])
            over = ys[-1] + hs[order[-1]] - BOTTOM
            if over > 0:                                  # then push the column up as a block where it overflows
                ys[-1] -= over
                for k in range(len(ys) - 2, -1, -1):
                    ys[k] = min(ys[k], ys[k + 1] - hs[order[k]])
            if ys[0] < TOP:
                continue
            geoms = []
            for i, y in zip(order, ys):
                tx = 60 if side == "L" else size[0] - 60 - tws[i]
                geoms.append(_geom(labels[i][0], tx, y + 4, pts[i][0], pts[i][1], d, fl))
            disp = sum(abs(y + hs[i] / 2 - pts[i][1]) for i, y in zip(order, ys))
            score = (len(crossings(geoms)), disp)
            if best is None or score < best[0]:
                best = (score, order, ys)
        if best is None:                                  # the column cannot fit: keep the sorted order
            best = (None, tuple(base), [TOP + sum(hs[j] for j in base[:k]) for k in range(len(base))])
        for i, y in zip(best[1], best[2]):
            text, a, _ = labels[i]
            tx = 60 if side == "L" else size[0] - 60 - tws[i]
            out[i] = (text, a, (tx, y + 4))
    _LAYOUT[key] = out
    return out


OWNER = {   # label text -> the parts it names (they don't count as hiding their own anchor)
    "GE03 particle\ntrap": ("GE03_trap",), "G112 check valve,\n7 mbar": ("G112_check_valve",),
    "GE05 flashback\narrestor FA-1": ("GE05_arrestor", "GE06_connectors"), "GE07 oil bubbler": ("GE07_bubbler",),
    "GE10 two relief\nvalves, 0.5 psig": ("GE10_RV1a", "GE10_RV1b"),
    "GE09, GE16 lines,\nopen at the collar": RISERS,
    "GE17 pressure\ntransmitter PT-1": ("GE17_PT1",), "GE18 pressure\nswitch PS-1": ("GE18_PS1",),
    "G39 pump valve,\nleak checks only": ("G39_pump_valve", "G39_pump_stub"), "GW01 MFC-W,\n50 sccm argon": ("GW01_MFC_W",),
    "GW02 valves VW1\nand VW2, in series": ("GW02_VW1", "GW02_VW2"),
    "GW03 saturator,\n150 mL, in GW16 block": ("GW03_saturator",), "GW08 cold plate": ("GW08_cold_plate",),
    "GW11 2 µm filter": ("GW11_filter",), "GW12 check valve CV-W": ("GW12_check_valve",),
    "GW13 mixing tee": ("GW13_mixing_tee", "process_line"),
    "Process gas\nto the tube": ("process_line",),
    "Water line": ("GW06_bored_through", "GW15_dip_tube", "GW15_ar_line", "GW05_head_tee"),
    "Preheat and growth\nfurnaces": ("furnace_preheat_lid", "furnace_preheat_chamber_body", "furnace_preheat_base"),
    "Exhaust end": ("GE17_PT1",), "Exhaust collar,\nstand-in": ("collar",), "Load lock": ("load_lock",),
    "G44 hygrometer": ("G44_hygrometer", "G44_adapter"),
}


def hidden_by(P, v, text, a, cam_pos, tol=3.0) -> float:
    """How far (mm) in front of the anchor an opaque part (opacity 0.5 or more, not the part the label names) cuts
    the ray from the camera to it; 0 if the anchor is in plain view."""
    cpos = np.array(cam_pos, float)
    own = OWNER.get(text, ())
    ms = []
    seg_min, seg_max = np.minimum(cpos, a), np.maximum(cpos, a)
    for name, part in P.items():
        if part.get("bom") is None or name in v["hide"] or name in own:
            continue
        if (v["opacity"] or {}).get(name, part.get("opacity", 1.0)) < 0.5:
            continue
        m = mesh(name, part)
        if v["clip"] and name in v["clip"]:
            m = m.clip(normal=(0, 0, 1), origin=(0, 0, v["clip"][name]), invert=True)
        if m.n_points:
            b = m.bounds
            if b[0] > seg_max[0] or b[1] < seg_min[0] or b[2] > seg_max[1] or b[3] < seg_min[1] or b[4] > seg_max[2] \
                    or b[5] < seg_min[2]:
                continue
            ms.append(m)
    if not ms:
        return 0.0
    mm = ms[0].merge(ms[1:]) if len(ms) > 1 else ms[0]
    hits, _ = mm.extract_surface(algorithm="dataset_surface").triangulate().ray_trace(cpos, np.array(a, float),
                                                                                    first_point=True)
    if np.size(hits):
        dh = np.linalg.norm(np.array(hits) - cpos)
        da = np.linalg.norm(np.array(a) - cpos)
        if dh < da - tol:
            return float(da - dh)
    return 0.0


def resolve_anchors(P, v) -> list:
    """A label's anchor may be a list of candidate points: take the first the camera sees (else the first)."""
    out = []
    for text, a, txy in v["labels"]:
        if isinstance(a, list):
            seen = [c for c in a if hidden_by(P, v, text, c, v["cam"][0]) == 0.0]
            a = seen[0] if seen else a[0]
        out.append((text, a, txy))
    return out


def occluded(P, v, labels, cam_pos, where="", tol=3.0):
    """Flag an anchor that an opaque part hides from the camera (hidden_by)."""
    for text, a, _ in labels:
        dh = hidden_by(P, v, text, a, cam_pos, tol)
        if dh:
            PROBLEMS.append(f"{where}: anchor hidden: {text.replace(chr(10), ' ')} ({dh:.0f} mm behind a part)")


def check_labels(labels, pts, size=(W, H), where=""):
    """Every label box inside the frame and clear of the title band and the tag; boxes don't overlap; no leader
    crosses another label's text or another leader."""
    fl = ImageFont.truetype(FONT, 48)
    d = ImageDraw.Draw(Image.new("RGB", size))
    boxes, geoms = [], []
    for (text, _a, (tx, ty)), (px, py) in zip(labels, pts):
        b, ld = _geom(text, tx, ty, px, py, d, fl)
        geoms.append((b, ld))
        t1 = text.replace("\n", " ")
        if not (b[0] >= 0 and b[2] <= size[0] and b[1] >= 195 and b[3] <= size[1] - 70):
            PROBLEMS.append(f"{where}: label off frame: {t1} {tuple(round(c) for c in b)}")
        if not (0 <= px <= size[0] and 195 <= py <= size[1] - 70):
            PROBLEMS.append(f"{where}: anchor off frame: {t1} ({px:.0f}, {py:.0f})")
        for o in boxes:
            if not (b[2] < o[0] or o[2] < b[0] or b[3] < o[1] or o[3] < b[1]):
                PROBLEMS.append(f"{where}: labels overlap: {t1}")
        boxes.append(b)
        print(f"  {where}: {t1:45s} anchor ({px:5.0f}, {py:5.0f}) box {tuple(round(c) for c in b)}")
    for i, j, kind in crossings(geoms):
        ti, tj = (labels[k][0].replace("\n", " ") for k in (i, j))
        what = {"box": "the text of", "leader": "the leader of", "anchor": "the anchor dot of"}[kind]
        PROBLEMS.append(f"{where}: the leader of '{ti}' crosses {what} '{tj}'")


# ------------------------------------------------------------------------------------------------- views
def ortho_up(pos, f):
    """World z projected square to the view direction: VTK keeps a reused camera's old up unless it is orthogonal."""
    d = np.array(f, float) - np.array(pos, float)
    d /= np.linalg.norm(d)
    u = np.array([0.0, 0.0, 1.0]) - d[2] * d
    return tuple(u / np.linalg.norm(u))


def cam(f, d, dist):
    f = np.array(f, float)
    d = np.array(d, float)
    pos = tuple(f + dist * d / np.linalg.norm(d))
    return [pos, tuple(f), ortho_up(pos, f)]


def views(info, P):
    p = info["points"]
    new = [k for k in P if P[k].get("new") and P[k].get("bom") is not None]
    exh = [k for k in new if P[k].get("func") == "exhaust"]
    wat = [k for k in new if P[k].get("func") == "water"] + ["process_line"]
    bl = P["furnace_preheat_lid"]["shape"].val().BoundingBox()
    lid_top = ((bl.xmin + bl.xmax) / 2, bl.ymin + 0.95 * (bl.ymax - bl.ymin), bl.zmax)
    ex = dict(
        cam=cam((540.0, 130.0, -190.0), (0.606, 0.536, 0.588), 1500.0),
        title="The exhaust passes a trap, check valve, arrestor and bubbler; two relief valves vent separately",
        clip={k: 40.0 for k in RISERS},
        hide=("collar",),
        whole=exh,
        opacity={"deck": 0.35, "tube": 0.4, **GHOST},
        labels=[
            ("G39 pump valve,\nleak checks only", p["pump_valve"], None),
            ("GE17 pressure\ntransmitter PT-1", p["pt1_candidates"], None),
            ("GE18 pressure\nswitch PS-1", p["ps1"], None),
            ("GE03 particle\ntrap", p["trap"], None),
            ("G112 check valve,\n7 mbar", p["cv"], None),
            ("GE05 flashback\narrestor FA-1", p["arrestor"], None),
            ("GE07 oil bubbler", p["bubbler"], None),
            ("G44 hygrometer", p["hygrometer"], None),
            ("GE10 two relief\nvalves, 0.5 psig", p["relief"], None),
            ("GE09, GE16 lines,\nopen at the collar", (p["relief_end"][0], p["relief_end"][1], 30.0), None),
        ],
    )
    wa = dict(
        cam=cam((-805.0, -60.0, -115.0), (-0.66, -0.64, 0.50), 1120.0),
        title="A 10 °C saturator on its own argon line adds the water just before the tube",
        clip=None,
        hide=("collar",),
        whole=wat,
        opacity={"deck": 0.6, "tube": 0.4, "GW16_cold_block": 0.3},
        labels=[
            ("GW01 MFC-W,\n50 sccm argon", p["mfc"], (60, 830)),
            ("GW03 saturator,\n150 mL, in GW16 block", p["saturator"], (60, 410)),
            ("GW08 cold plate", p["cold_plate"], (1450, 860)),
            ("GW11 2 µm filter", p["filter"], (1440, 520)),
            ("GW12 check valve CV-W", p["check_w"], (1380, 640)),
            ("GW02 valves VW1\nand VW2, in series", p["vw1"], None),
            ("GW13 mixing tee", p["mixing_tee"], (1350, 390)),
            ("Process gas\nto the tube", p["process_line"], (900, 240)),
        ],
    )
    ov = dict(
        cam=cam((60.0, 40.0, 200.0), (-0.22, -0.90, 0.36), 3150.0),
        title="Option C takes water in at the inlet and lets the exhaust out below the outlet tee",
        clip=None, hide=(), opacity={"deck": 0.5, "tube": 0.4},
        whole=[k for k in P if P[k].get("bom") is not None and (P[k].get("new") or k == "tube" or k.startswith(
            ("furnace_", "load_lock", "gate_")))],               # the deck and the transfer arms are context
        labels=[
            ("Water line", p["head"], None),
            ("Preheat and growth\nfurnaces", lid_top, None),
            ("Exhaust end", p["pt1"], None),
            ("Exhaust collar,\nstand-in", p["collar"], None),
            ("Load lock", (856.0, -127.0, 60.0), None),
        ],
    )
    return dict(exhaust=ex, water=wa, overview=ov)


def project_np(pl, xyz, size=(W, H)) -> np.ndarray:
    """Pixel positions of many world points at once (the camera's composite projection)."""
    m = pl.renderer.GetActiveCamera().GetCompositeProjectionTransformMatrix(size[0] / size[1], -1, 1)
    T = np.array([[m.GetElement(i, j) for j in range(4)] for i in range(4)])
    h = np.c_[np.asarray(xyz, float), np.ones(len(xyz))] @ T.T
    ndc = h[:, :3] / h[:, 3:4]
    return np.c_[(ndc[:, 0] + 1) / 2 * size[0], (1 - ndc[:, 1]) / 2 * size[1]]


def whole_check(pl, P, v, labels, size=(W, H), where=""):
    """The view's subject parts are whole in the frame (inside it, below the title band) and no label box covers
    more than 2 % of one of them."""
    fl = ImageFont.truetype(FONT, 48)
    d = ImageDraw.Draw(Image.new("RGB", size))
    boxes = [(_geom(t, tx, ty, 0, 0, d, fl)[0], t.replace("\n", " ")) for t, _a, (tx, ty) in labels]
    for name in v["whole"]:
        m = mesh(name, P[name])
        if v["clip"] and name in v["clip"]:
            m = m.clip(normal=(0, 0, 1), origin=(0, 0, v["clip"][name]), invert=True)
        if m.n_points == 0:
            continue
        xy = project_np(pl, m.points[:: max(1, m.n_points // 3000)], size)
        if (xy[:, 0] < 0).any() or (xy[:, 0] > size[0]).any() or (xy[:, 1] < 192).any() or (xy[:, 1] > size[1]).any():
            PROBLEMS.append(f"{where}: not whole in the frame: {name} (x {xy[:, 0].min():.0f} to {xy[:, 0].max():.0f}, "
                            f"y {xy[:, 1].min():.0f} to {xy[:, 1].max():.0f})")
        for b, t in boxes:
            frac = ((xy[:, 0] > b[0]) & (xy[:, 0] < b[2]) & (xy[:, 1] > b[1]) & (xy[:, 1] < b[3])).mean()
            if frac > 0.02:
                PROBLEMS.append(f"{where}: label '{t}' covers {frac:.0%} of {name}")


def still(P, info, v, out: Path, size=(W, H)):
    v = dict(v, labels=resolve_anchors(P, v))
    pl = scene(P, hide=v["hide"], opacity=v["opacity"], clip_z=v["clip"], size=size)
    setcam(pl, v["cam"])
    img = pl.screenshot(return_img=True)
    pts = RO.project(pl, [a for _, a, _ in v["labels"]], size)
    dev = np.abs(project_np(pl, [a for _, a, _ in v["labels"]], size) - np.array(pts)).max()
    assert dev < 2.0, f"projection mismatch {dev:.1f} px"
    occluded(P, v, v["labels"], v["cam"][0], where=out.stem)
    labels = layout(v["labels"], pts, size, split=v.get("split"))
    check_labels(labels, pts, size, where=out.stem)
    whole_check(pl, P, v, labels, size, where=out.stem)
    pl.close()
    im = overlay(Image.fromarray(img), pts, v["title"], labels, tag_text(), size=size)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


# ------------------------------------------------------------------------------------------------- clip
def ease(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * (3 - 2 * s)


def _sph(v):
    v = np.asarray(v, float)
    r = float(np.linalg.norm(v))
    return math.atan2(v[1], v[0]), math.asin(max(-1.0, min(1.0, v[2] / r))), r


def lerp_cam(a, b, s, bump=0.0):
    """Interpolate the camera in azimuth, elevation and distance about a moving focal point: the azimuth turns the
    short way round, the elevation stays between the two views' (never overhead, where the up vector would flip), the
    distance zooms geometrically, and bump pulls back mid-move."""
    pa, fa, _ = (np.array(x, float) for x in a)
    pb, fb, _ = (np.array(x, float) for x in b)
    f = fa + (fb - fa) * s
    aza, ela, ra = _sph(pa - fa)
    azb, elb, rb = _sph(pb - fb)
    daz = (azb - aza + math.pi) % (2 * math.pi) - math.pi
    az = aza + daz * s
    el = ela + (elb - ela) * s
    r = ra * (rb / ra) ** s * (1.0 + bump * math.sin(math.pi * s))
    u = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    pos = tuple(f + r * u)
    return [pos, tuple(f), ortho_up(pos, f)]


def clip(P, info, out: Path, frames_only: int = 0):
    V = views(info, P)
    V = {k: dict(v, labels=resolve_anchors(P, v)) for k, v in V.items()}
    plan = []                                                 # (camera, title, labels, alpha, clip_z, opacity)
    ov, ex, wa = V["overview"], V["exhaust"], V["water"]

    def hold(v, sec, fade=0.0):
        n = round(sec * FPS)
        nf = round(fade * FPS)
        for i in range(n):
            a = 1.0 if not v["labels"] else (min(1.0, (i + 1) / nf) if nf else 1.0)
            plan.append((v["cam"], v["title"], v["labels"], a, v))

    def move(va, vb, sec, bump=0.0):
        n = round(sec * FPS)
        for i in range(n):
            s = ease((i + 1) / n)
            plan.append((lerp_cam(va["cam"], vb["cam"], s, bump), vb["title"], [], 0.0, vb if s > 0.5 else va))
    hold(ov, 2.5)
    move(ov, ex, 3.0)
    hold(ex, 6.0, fade=0.6)
    move(ex, wa, 3.5, bump=1.3)                               # pull back over the furnaces, then in
    hold(wa, 6.0, fade=0.6)
    if frames_only:
        idx = np.linspace(0, len(plan) - 1, frames_only).astype(int)
        plan = [plan[i] for i in idx]
    # one plotter per scene setting (the exhaust view cuts the risers; the others show them whole)
    tmp = Path(tempfile.mkdtemp(prefix="gas_ends_"))
    pls = {}
    for key, v in (("ov", ov), ("ex", ex), ("wa", wa)):
        pls[key] = scene(P, hide=v["hide"] if key != "ov" else (), opacity=v["opacity"], clip_z=v["clip"])
    tag = tag_text()
    for j, (c, title, labels, alpha, v) in enumerate(plan):
        key = "ex" if v is ex else "wa" if v is wa else "ov"
        pl = pls[key]
        setcam(pl, c)                                         # resets the clipping range for each camera too
        img = pl.screenshot(return_img=True)
        pts = RO.project(pl, [a for _, a, _ in labels]) if labels else []
        if labels:
            labels = layout(labels, pts, split=v.get("split"))
        im = overlay(Image.fromarray(img), pts, title, labels, tag, alpha=alpha)
        im.save(tmp / f"f{j:04d}.png")
    for pl in pls.values():
        pl.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    if frames_only:
        ims = [Image.open(tmp / f"f{j:04d}.png").resize((480, 270)) for j in range(len(plan))]
        cols = 4
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (480 * cols, 270 * rows), "white")
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
        sheet.save(out.with_name(out.stem + "_sheet.png"))
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "f%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "slow", "-movflags",
                        "+faststart", str(out)], check=True)
    shutil.rmtree(tmp)
    return len(plan)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", default="stills", choices=("stills", "clip", "preview", "sheet"))
    a = ap.parse_args()
    P, info = ME.build()
    V = views(info, P)
    if a.what in ("stills", "preview"):
        size = (W, H) if a.what == "stills" else (W, H)
        for name in ("exhaust", "water", "overview"):
            f = OUT / f"gas_ends_{name}.png"
            still(P, info, V[name], f, size)
            print("wrote", f)
        if PROBLEMS:
            print("\n".join(PROBLEMS))
            return 1
    elif a.what == "sheet":
        n = clip(P, info, OUT / "gas_ends_clip.mp4", frames_only=16)
        print("sheet of", n, "frames")
    else:
        n = clip(P, info, OUT / "gas_ends_clip.mp4")
        print("clip:", n, "frames")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

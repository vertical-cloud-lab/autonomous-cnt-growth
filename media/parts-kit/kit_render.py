#!/usr/bin/env python3
"""Unboxing and kitting clips: every bought line of bom/bom.csv comes out of its carton, one subsystem kit at a time,
with its vendor, part number, quantity and BOM price on screen, and each kit ends on a table with every part laid out,
the count and the subtotal (PR 70, ping G; Sterling at 7:56 of the v3 video).

Frames follow ping B's engine (design/build-animations/engine.py) and the doumont-figures skill: 1920 x 1080, a
title band (64 px), a 1920 x 736 view and a bottom band (48 px, the RENDER tag in gray at the bottom left). In the
view, the left 860 px show the part rising out of its carton and the right 1060 px its label at 48 px or larger.
Small parts (screws, gaskets, fittings) come out by the bag: one tray per vendor box, up to eight lines at a time.

Each frame is checked as it is written: the close-up and the table view must leave a white margin on every side
(nothing cropped), and no text may run past the band or panel it is drawn in (it is shortened with an ellipsis and
logged instead). The clip's steps, timings and checks go to out/<kit>/steps.json.

    xvfb-run -a -s "-screen 0 1920x1080x24" python media/parts-kit/kit_render.py growth [--quick]
    xvfb-run -a ... python media/parts-kit/kit_render.py full      # the full cut from the kit clips, with cards
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "design" / "build-animations"))
sys.path.insert(0, str(HERE))
import engine as E   # noqa: E402  (bands, fonts and colors of ping B's build animations)
import kit_data as KD  # noqa: E402
import shipping as PKG  # noqa: E402  (how the large items ship: crate on a pallet, carton on a pallet)

W, H, TOP, BOT, VH = E.W, E.H, E.TOP, E.BOT, E.VH
CW = 860                      # close-up view width; the label panel takes the rest
LW = W - CW
FPS = 25
KRAFT, KRAFT_IN, TRAY, TABLE = "#c9a273", "#b88f60", "#4d5863", "#e3e5e8"
SMALL_WORDS = ("screw", "bolt", "nut", "washer", "gasket", "o-ring", "ferrule", "pin", "rivet", "spacer", "standoff",
               "clip", "fuse", "insert", "seal", "ring", "plug", "cap", "spring", "tee", "elbow", "union", "fitting",
               "connector", "terminal", "clamp")
TRAY_ROWS = 8
CLOSE_BUDGET, TABLE_BUDGET = 150_000, 8_000     # triangles per line in the close-up and on the table
AZ, EL = -58.0, 24.0                            # close-up camera: from the front left, above
PX = E.TEXT_PX


# ---------------------------------------------------------------- text
def money(x: float | None) -> str:
    if x is None:
        return "?"
    if x >= 100:
        return f"${x:,.0f}"
    return f"${x:,.2f}"


def price_text(it) -> str:
    lo, hi, q, u = it["lo"], it["hi"], it["qty"], (it["unit"] or "").strip().lower()
    qs = f"{q:g}"
    each = u in ("", "ea", "each", "pc", "pcs", "piece", "pieces", "unit", "units", "set", "kit", "pack", "box", "pair",
                 "lot")
    if lo is None:
        return f"{qs} {'' if each else u + ' '}(no price in the BOM yet)".replace("  ", " ")
    p = money(lo) if abs((hi or lo) - lo) < 0.005 else f"{money(lo)} to {money(hi)}"
    if each:
        unit_word = "each" if u in ("", "ea", "each", "pc", "pcs", "piece", "pieces", "unit", "units") else f"per {u}"
        return f"{qs} at {p} {unit_word}"
    return f"{qs} {u} at {p} per {u}"


TRUNCATED: list[str] = []


def fit(text: str, f, width: int) -> str:
    if f.getlength(text) <= width:
        return text
    TRUNCATED.append(text)
    while text and f.getlength(text + "...") > width:
        text = text[:-1]
    return text.rstrip(" ,;-") + "..."


def bands(title: str, line1: str, line2: str, tag: str = "RENDER") -> tuple[np.ndarray, np.ndarray]:
    top = Image.new("RGB", (W, TOP), "white")
    d = ImageDraw.Draw(top)
    ft = E.font(E.TITLE_PX, True)
    lines = E.wrap(title, ft, W - 2 * E.MARGIN)
    if len(lines) > 2:
        lines = [lines[0], fit(" ".join(lines[1:]), ft, W - 2 * E.MARGIN)]
    lh = E.TITLE_PX + 12
    y0 = (TOP - lh * len(lines)) // 2 + 2
    for k, ln in enumerate(lines):
        d.text((E.MARGIN, y0 + k * lh), ln, font=ft, fill=E.INK)
    bot = Image.new("RGB", (W, BOT), "white")
    d = ImageDraw.Draw(bot)
    fx = E.font(PX)
    d.text((E.MARGIN, 14), fit(line1, fx, W - 2 * E.MARGIN), font=fx, fill=E.INK)
    tw = fx.getlength(tag + "   ")
    d.text((E.MARGIN, 14 + PX + 26), tag, font=fx, fill=E.GRAY)
    d.text((E.MARGIN + tw, 14 + PX + 26), fit(line2, fx, int(W - 2 * E.MARGIN - tw)), font=fx, fill=E.DARK)
    return np.asarray(top), np.asarray(bot)


def wrap_fit(text: str, sizes: tuple, width: int, max_lines: int, bold: bool):
    """(font, lines): the text on one line at the largest size in `sizes` that fits; else wrapped at the smallest
    size, by words, and a word wider than the panel (a long part number) broken after a hyphen or between
    characters; past `max_lines` the last line is shortened (logged in TRUNCATED)."""
    for px in sizes:
        f = E.font(px, bold)
        if f.getlength(text) <= width:
            return f, [text]
    f = E.font(sizes[-1], bold)
    out = []
    for word_line in E.wrap(text, f, width):
        cur = ""
        for ch in word_line:
            if cur and f.getlength(cur + ch) > width:
                k = cur.rfind("-")
                if k >= len(cur) // 2:
                    out.append(cur[:k + 1])
                    cur = cur[k + 1:] + ch
                else:
                    out.append(cur)
                    cur = ch
            else:
                cur += ch
        out.append(cur)
    out = [ln.strip() for ln in out if ln.strip()]
    if len(out) > max_lines:
        out = out[:max_lines - 1] + [fit(" ".join(out[max_lines - 1:]), f, width)]
    return f, out


def panel_part(it, pack: list[str] | None = None) -> np.ndarray:
    """The label of one line: vendor, part number, what it is, quantity and price, the price's date, the size (or,
    for a large item, what it ships in). Vendor and part number are never shortened: they step down to 48 px, then
    wrap (a part number after a hyphen); the description takes up to 3 lines (fewer when the packaging lines need
    the room)."""
    for desc_max in (3, 2, 1):
        im = Image.new("RGB", (LW, VH), "white")
        d = ImageDraw.Draw(im)
        x, wd = 24, LW - 24 - E.MARGIN
        fx = E.font(PX)
        rows = []                                  # (text, font, color, space after)
        fv, vl = wrap_fit(short_vendor(it["vendor"]), (56, PX), wd, 2, True)
        rows += [(ln, fv, E.INK, 14) for ln in vl]
        fp, pl_ = wrap_fit(it["pn"] or "(no part number)", (52, PX), wd, 3, True)
        rows[-1] = rows[-1][:3] + (20,)
        rows += [(ln, fp, E.EMPH, 12) for ln in pl_]
        rows[-1] = rows[-1][:3] + (24,)
        _, dl = wrap_fit(it["item"], (PX,), wd, desc_max, False)
        rows += [(ln, fx, E.INK, 14) for ln in dl]
        rows[-1] = rows[-1][:3] + (32,)
        rows.append((fit(price_text(it), fx, wd), fx, E.INK, 14))
        est = " (estimate)" if "estim" in (it["basis"] or "").lower() else ""
        rows.append((fit(f"BOM price{est}, {it['date'] or 'no date'}", fx, wd), fx, E.DARK, 14 if pack else 14))
        if pack:                                   # a large item: how it ships, in place of its size
            rows[-1] = rows[-1][:3] + (26,)
            for ln in pack:
                for ln2 in E.wrap(ln, fx, wd):
                    rows.append((ln2, fx, E.DARK, 8))
        elif it.get("dims") and " + " in it["source"]:
            n = it["source"].count(" + ") + 1
            rows.append((f"{n} parts, shown side by side", fx, E.GRAY, 0))
        elif it.get("dims"):
            a, b, c = it["dims"]
            rows.append((fit(f"size {a:.0f} x {b:.0f} x {c:.0f} mm", fx, wd), fx, E.GRAY, 0))
        else:
            rows.append(("no 3-D model yet: its carton only", fx, E.GRAY, 0))
        height = sum(f.size + gap for _, f, _, gap in rows)
        if height <= VH - 32 or desc_max == 1:
            break
    y = 64 if height <= VH - 64 - 24 else max(16, (VH - height) // 2)
    for text, f, color, gap in rows:
        d.text((x, y), text, font=f, fill=color)
        y += f.size + gap
    assert y <= VH, f"label taller than the panel: {it['id']}"
    return np.asarray(im)


def panel_tray(page, n_pages, k_page) -> np.ndarray:
    """A bag of small parts: one row per line (part number, quantity, unit price)."""
    im = Image.new("RGB", (LW, VH), "white")
    d = ImageDraw.Draw(im)
    x, wd = 24, LW - 24 - E.MARGIN
    fb, fx = E.font(52, True), E.font(PX)
    y = 40
    head = f"Small parts, {plural(len(page), 'line')}" + (f" ({k_page + 1} of {n_pages})" if n_pages > 1 else "")
    d.text((x, y), fit(head, fb, wd), font=fb, fill=E.INK)
    y += 80
    for it in page:
        lo, hi = it["lo"], it["hi"]
        p = "no price" if lo is None else (money(lo) if abs((hi or lo) - lo) < 0.005 else f"{money(lo)}-{money(hi)}")
        # a line without a catalog number shows its BOM description instead, in ink rather than the part-number blue
        left = it["pn"] or it["item"]
        right = f"{it['qty']:g} x {p}"
        rw = fx.getlength(right)
        d.text((x, y), fit(left, fx, int(wd - rw - 24)), font=fx, fill=E.EMPH if it["pn"] else E.DARK)
        d.text((x + wd - rw, y), right, font=fx, fill=E.INK)
        y += PX + 23
    return np.asarray(im)


# ---------------------------------------------------------------- meshes
def lay_flat(pts: np.ndarray) -> np.ndarray:
    """Rotation (3 x 3) putting the part's smallest extent vertical and its largest along x."""
    ext = pts.max(0) - pts.min(0)
    order = np.argsort(-ext)
    R = np.zeros((3, 3))
    for new, old in enumerate(order):
        R[new, old] = 1.0
    if np.linalg.det(R) < 0:
        R[1] *= -1
    return R


def poly(mesh_list, budget: int, R: np.ndarray | None = None, smooth: bool = True) -> pv.PolyData:
    """[(points, triangles, color)] -> one PolyData with rgb point colors, decimated to about `budget` triangles,
    rotated by R, centered in x and y with its bottom at z = 0."""
    import fast_simplification as fs
    total = sum(len(t) for _, t, _ in mesh_list)
    keep = 1.0 if total <= budget else budget / total
    P, F, C, n0 = [], [], [], 0
    for pts, tris, col in mesh_list:
        pts, tris = np.asarray(pts, np.float64), np.asarray(tris, np.int64)
        if keep < 1.0 and len(tris) > 400:
            try:
                p2, t2 = fs.simplify(pts.astype(np.float32), tris.astype(np.int32), target_reduction=1.0 - keep)
                if len(t2):
                    pts, tris = np.asarray(p2, np.float64), np.asarray(t2, np.int64)
            except Exception:  # noqa: BLE001
                pass
        rgb = (E.hex2rgb(col if isinstance(col, str) else "#b8bcc2") * 255).astype(np.uint8)
        P.append(pts)
        F.append(tris + n0)
        C.append(np.tile(rgb, (len(pts), 1)))
        n0 += len(pts)
    pts = np.concatenate(P)
    if R is not None:
        pts = pts @ R.T
    lo, hi = pts.min(0), pts.max(0)
    pts = pts - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
    tris = np.concatenate(F)
    m = pv.PolyData(pts, np.hstack([np.full((len(tris), 1), 3), tris]).ravel())
    m.point_data["rgb"] = np.concatenate(C)
    if smooth and m.n_cells < 400_000:
        try:
            m = m.compute_normals(split_vertices=True, feature_angle=35.0, auto_orient_normals=False,
                                  consistent_normals=False)
        except Exception:  # noqa: BLE001
            pass
    return m


def box(b, color) -> tuple[pv.PolyData, str]:
    return pv.Box(bounds=b), color


def carton(dx: float, dy: float, dz: float):
    """An open-top carton: (body PolyData, [(flap PolyData, hinge point, hinge axis)]). Flaps are drawn closed (lying
    over the opening) and open by rotating about their hinges."""
    t = max(1.5, 0.018 * max(dx, dy, dz))
    walls = [(-dx / 2, dx / 2, -dy / 2, dy / 2, 0, t), (-dx / 2, dx / 2, -dy / 2, -dy / 2 + t, 0, dz),
             (-dx / 2, dx / 2, dy / 2 - t, dy / 2, 0, dz), (-dx / 2, -dx / 2 + t, -dy / 2, dy / 2, 0, dz),
             (dx / 2 - t, dx / 2, -dy / 2, dy / 2, 0, dz)]
    body = pv.Box(bounds=walls[0])
    for b in walls[1:]:
        body = body.merge(pv.Box(bounds=b))
    flaps = []
    for d, ln in (((0, 1, 0), dy / 2), ((0, -1, 0), dy / 2), ((1, 0, 0), dx / 2), ((-1, 0, 0), dx / 2)):
        d = np.array(d, float)
        edge = -d * (dy / 2 if d[1] else dx / 2)          # the wall the flap hangs from
        hinge = np.array([edge[0], edge[1], dz])
        if d[1]:
            b = (-dx / 2, dx / 2, min(hinge[1], hinge[1] + d[1] * ln), max(hinge[1], hinge[1] + d[1] * ln), dz,
                 dz + t)
        else:
            b = (min(hinge[0], hinge[0] + d[0] * ln), max(hinge[0], hinge[0] + d[0] * ln), -dy / 2, dy / 2, dz,
                 dz + t)
        axis = np.cross(d, (0, 0, 1.0))
        flaps.append((pv.Box(bounds=b), hinge, axis))
    return body, flaps, t


# ---------------------------------------------------------------- crates and pallets (Sterling at 0:53 of v4)
PLY, BATTEN, PALLET_COL = "#dcbd8c", "#b38b54", "#a47844"
H_BOT, H_RUN, H_DECK = 22.0, 95.0, 22.0       # a stringer pallet: bottom boards, runners, deck boards (mm)
PALLET_H = H_BOT + H_RUN + H_DECK
CLEAR = 60.0                                  # a crate's inside clearance round the part when no size is published
LIFT = 0.55                                   # the cover rises this fraction of its height while it fades out
PACK_SECONDS = 4.2                            # a packed item's beat: cover off, then the item turning in view
COLLAR_SECONDS = 7.0                          # a collar crate's beat: the lid, then each collar, then the item
COLLAR_H, COLLAR_T = 200.0, 20.0              # a EUR pallet collar: 200 mm tall, boards about 20 mm thick
COLLAR_LIFT = 300.0                           # how far the lid and each collar rise while they fade out (mm)
STEEL = "#80868c"


def _merge(boxes) -> pv.PolyData:
    out = pv.Box(bounds=boxes[0])
    for b in boxes[1:]:
        out = out.merge(pv.Box(bounds=b))
    return out


def pallet(dx: float, dy: float) -> pv.PolyData:
    """A stringer pallet under a dx by dy load (mm), its deck at z = PALLET_H: three runners along x, deck boards
    across them, three bottom boards."""
    b = [(-dx / 2, dx / 2, yc - 45.0, yc + 45.0, H_BOT, H_BOT + H_RUN) for yc in (-dy / 2 + 45.0, 0.0, dy / 2 - 45.0)]
    n = max(5, int(round(dx / 170.0)) + 1)
    b += [(xc - 50.0, xc + 50.0, -dy / 2, dy / 2, H_BOT + H_RUN, PALLET_H)
          for xc in np.linspace(-dx / 2 + 50.0, dx / 2 - 50.0, n)]
    b += [(xc - 50.0, xc + 50.0, -dy / 2, dy / 2, 0.0, H_BOT) for xc in (-dx / 2 + 50.0, 0.0, dx / 2 - 50.0)]
    return _merge(b)


def crate_cover(dx: float, dy: float, dz: float) -> tuple[pv.PolyData, pv.PolyData]:
    """A plywood crate's cover (its four walls and the lid, which lift off the pallet as one piece), outside dx by dy,
    dz tall, bottom at z = 0: (plywood panels, battens)."""
    t, bw, bt = 12.0, 70.0, 19.0                   # plywood; batten width and thickness
    panels = [(-dx / 2, dx / 2, -dy / 2, -dy / 2 + t, 0, dz), (-dx / 2, dx / 2, dy / 2 - t, dy / 2, 0, dz),
              (-dx / 2, -dx / 2 + t, -dy / 2, dy / 2, 0, dz), (dx / 2 - t, dx / 2, -dy / 2, dy / 2, 0, dz),
              (-dx / 2, dx / 2, -dy / 2, dy / 2, dz - t, dz)]
    X, Y = dx / 2 + bt, dy / 2 + bt
    bat = []
    for z0 in (0.0, dz - bw):                      # rails round the four walls, at the bottom and the top
        bat += [(-X, X, -Y, -dy / 2, z0, z0 + bw), (-X, X, dy / 2, Y, z0, z0 + bw),
                (-X, -dx / 2, -dy / 2, dy / 2, z0, z0 + bw), (dx / 2, X, -dy / 2, dy / 2, z0, z0 + bw)]
    for sy in (-1, 1):                             # uprights on the long walls
        y0, y1 = sorted((sy * dy / 2, sy * Y))
        for xc in np.linspace(-dx / 2 + bw / 2, dx / 2 - bw / 2, max(2, int(dx // 600) + 2)):
            bat.append((xc - bw / 2, xc + bw / 2, y0, y1, bw, dz - bw))
    for sx in (-1, 1):                             # and on the short walls
        x0, x1 = sorted((sx * dx / 2, sx * X))
        for yc in np.linspace(-dy / 2 + bw / 2, dy / 2 - bw / 2, max(2, int(dy // 600) + 2)):
            bat.append((x0, x1, yc - bw / 2, yc + bw / 2, bw, dz - bw))
    for xc in np.linspace(-dx / 2 + bw / 2, dx / 2 - bw / 2, max(2, int(dx // 500) + 2)):   # lid battens
        bat.append((xc - bw / 2, xc + bw / 2, -dy / 2, dy / 2, dz, dz + bt))
    return _merge(panels), _merge(bat)


def collar(dx: float, dy: float) -> tuple[pv.PolyData, pv.PolyData]:
    """One wooden pallet collar, outside dx by dy, bottom at z = 0: (four boards, the steel hinge straps at its
    corners). Collars stack into the crate's walls; a plywood lid goes on the top one."""
    t, h = COLLAR_T, COLLAR_H - 4.0
    boards = [(-dx / 2, dx / 2, -dy / 2, -dy / 2 + t, 0, h), (-dx / 2, dx / 2, dy / 2 - t, dy / 2, 0, h),
              (-dx / 2, -dx / 2 + t, -dy / 2 + t, dy / 2 - t, 0, h), (dx / 2 - t, dx / 2, -dy / 2 + t, dy / 2 - t, 0, h)]
    straps = []
    for sx in (-1, 1):
        x0, x1 = sorted((sx * dx / 2, sx * (dx / 2 - 80.0)))
        for sy in (-1, 1):
            y0, y1 = sorted((sy * dy / 2, sy * (dy / 2 + 3.0)))
            for z0 in (22.0, h - 62.0):
                straps.append((x0, x1, y0, y1, z0, z0 + 40.0))
    return _merge(boards), _merge(straps)


def collar_lid(dx: float, dy: float) -> pv.PolyData:
    """The crate's plywood lid (the ramp the robot drives down), bottom at z = 0, with three battens across it."""
    b = [(-dx / 2, dx / 2, -dy / 2, dy / 2, 0.0, 12.0)]
    b += [(xc - 35.0, xc + 35.0, -dy / 2, dy / 2, 12.0, 31.0) for xc in (-dx / 2 + 60.0, 0.0, dx / 2 - 60.0)]
    return _merge(b)


def product_groups(mesh_list, gap: float = 40.0) -> list[list]:
    """Split a line that ships as several products (kit_data.composite_mesh puts them side by side along x, 80 mm
    apart) back into one mesh list per product, by gaps in x."""
    spans = []
    for m in mesh_list:
        p = np.asarray(m[0])
        spans.append((float(p[:, 0].min()), float(p[:, 0].max())))
    order = sorted(range(len(mesh_list)), key=lambda i: spans[i][0])
    groups, hi = [], None
    for i in order:
        if hi is None or spans[i][0] > hi + gap:
            groups.append([])
            hi = spans[i][1]
        groups[-1].append(i)
        hi = max(hi, spans[i][1])
    return [[mesh_list[i] for i in g] for g in groups]


def tray_layout(items) -> tuple[list, tuple]:
    """Small parts laid flat and packed in rows in a tray: ([(item, mesh, x, y)], (tray dx, dy, wall height))."""
    meshes = []
    for it in items:
        pts = np.concatenate([m[0] for m in it["mesh"]])
        meshes.append((it, poly(it["mesh"], 30_000, lay_flat(pts))))
    dims = [(m.bounds[1] - m.bounds[0], m.bounds[3] - m.bounds[2]) for _, m in meshes]
    gap = max(4.0, 0.25 * max(max(a, b) for a, b in dims))
    area = sum((a + gap) * (b + gap) for a, b in dims)
    tw = max(max(a for a, _ in dims) + gap, math.sqrt(area * 1.5))
    pos, x, y, row = [], 0.0, 0.0, 0.0
    for a, b in dims:
        if x + a > tw and x > 0:
            x, y, row = 0.0, y - row - gap, 0.0
        pos.append((x + a / 2, y - b / 2))
        x += a + gap
        row = max(row, b)
    xs = [p[0] + dims[i][0] / 2 for i, p in enumerate(pos)]
    W_, D_ = max(xs), -(y - row)
    out = [(it, m, px - W_ / 2, py + D_ / 2) for (it, m), (px, py) in zip(meshes, pos)]
    hmax = max(m.bounds[5] for _, m in meshes)
    return out, (W_ + 2 * gap, D_ + 2 * gap, max(4.0, 0.5 * hmax))


# ---------------------------------------------------------------- the clip
class Writer:
    def __init__(self, path: Path):
        self.path, self.n, self.issues = path, 0, []
        self.ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
             str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)

    def write(self, fr: np.ndarray, n: int = 1):
        assert fr.shape == (H, W, 3), fr.shape
        b = fr.tobytes()
        for _ in range(n):
            self.ff.stdin.write(b)
            self.n += 1

    def close(self):
        self.ff.stdin.close()
        self.ff.wait()


def margin_ok(img: np.ndarray, px: int = 4) -> bool:
    """True when the outer `px` pixels of a rendered view are all background (the subject is whole)."""
    ring = np.concatenate([img[:px].reshape(-1, 3), img[-px:].reshape(-1, 3), img[:, :px].reshape(-1, 3),
                           img[:, -px:].reshape(-1, 3)])
    return bool((ring.min(axis=1) >= 245).all())


def fit_camera(pts: np.ndarray, az: float, el: float, aspect: float, margin: float = 1.14):
    """(focal point, camera position) showing every point, from direction (az, el), view angle 30 degrees."""
    v = E.direction(az, el)
    right = E.unit(np.cross(-v, (0, 0, 1.0)))
    up = np.cross(right, -v)
    c = (pts.min(0) + pts.max(0)) / 2
    x, y = (pts - c) @ right, (pts - c) @ up
    c = c + right * (x.max() + x.min()) / 2 + up * (y.max() + y.min()) / 2
    P = pts - c
    x, y, z = P @ right, P @ up, P @ v
    tv = math.tan(math.radians(E.VIEW_ANGLE / 2))
    th = tv * aspect
    d = max(np.max(np.abs(x) * margin / th + z), np.max(np.abs(y) * margin / tv + z), 1.0)
    return c, c + v * d, d


def set_cam(pl, c, pos, d):
    pl.camera.focal_point = tuple(c)
    pl.camera.position = tuple(pos)
    pl.camera.up = (0.0, 0.0, 1.0)
    pl.camera.view_angle = E.VIEW_ANGLE
    pl.camera.clipping_range = (max(0.5, d * 0.02), d * 6 + 3000)


_PL = None


def plotter(size):
    """One off-screen plotter for the whole process, resized as needed: a second GL window under xvfb can fail
    (GLX BadAccess when two renders share the machine), so the table and every kit reuse the first."""
    global _PL
    if _PL is None:
        _PL = E.Clip._plotter(size, "white", "ssaa")
        # a crate's cover fades as it lifts off: depth peeling draws its see-through walls in the right order every
        # frame (no A-B-A flicker from sorting); opaque parts render as before
        _PL.enable_depth_peeling(number_of_peels=6, occlusion_ratio=0.0)
    else:
        _PL.clear_actors()
        _PL.window_size = [int(size[0]), int(size[1])]
    return _PL


class KitClip:
    def __init__(self, slug: str, data: dict, quick: bool = False, only: set | None = None, tag: str = "",
                 with_table: bool = True):
        """only: render just these BOM lines (the others still count in the running total), into
        out/v5/<slug>-<tag>/; with_table: end on the kit's table (always, for a whole kit)."""
        self.slug, self.quick, self.only, self.with_table = slug, quick, only, with_table or not only
        self.kit = data["kits"][slug]
        self.out = HERE / "out" / slug if not only else HERE / "out" / "v5" / f"{slug}-{tag}"
        (self.out / "keys").mkdir(parents=True, exist_ok=True)
        for f in (self.out / "keys").glob("*.jpg"):
            f.unlink()
        self.pa = plotter((CW, VH))
        self.writer = Writer(self.out / (f"{slug}.mp4" if not only else f"{slug}-{tag}.mp4"))
        self.large_unpacked = []
        self.steps, self.bad_frames = [], []
        self.lines = [it for b in self.kit["boxes"].values() for it in b]
        self.n_lines = len(self.lines)
        self.done, self.lo, self.hi = 0, 0.0, 0.0

    def nf(self, s: float) -> int:
        n = max(1, int(round(s * FPS)))
        return min(n, 2) if self.quick else n

    def compose(self, view: np.ndarray, panel: np.ndarray, top, bot) -> np.ndarray:
        fr = np.empty((H, W, 3), np.uint8)
        fr[:TOP] = top
        fr[TOP:TOP + VH, :CW] = view
        fr[TOP:TOP + VH, CW:] = panel
        fr[TOP + VH:] = bot
        return fr

    def card(self, title: str, body: list[str], seconds: float = 3.0, key: str = "00-card"):
        im = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(im)
        ft, fx = E.font(E.TITLE_PX, True), E.font(PX)
        y = 330
        for ln in E.wrap(title, ft, W - 2 * E.MARGIN - 160):
            d.text((E.MARGIN + 80, y), ln, font=ft, fill=E.INK)
            y += E.TITLE_PX + 14
        y += 30
        for para in body:
            for ln in E.wrap(para, fx, W - 2 * E.MARGIN - 160):
                d.text((E.MARGIN + 80, y), ln, font=fx, fill=E.DARK)
                y += PX + 14
            y += 14
        assert y < H - 120, "card text runs off the frame"
        d.text((E.MARGIN, H - E.MARGIN - PX), "RENDER", font=fx, fill=E.GRAY)
        fr = np.asarray(im)
        self.writer.write(fr, self.nf(seconds))
        im.save(self.out / "keys" / f"{key}.jpg", quality=88)

    def status(self) -> str:
        return (f"Unboxed {self.done} of {self.n_lines} lines; subtotal so far {money(self.lo)} to {money(self.hi)}")

    def beat_packed(self, title: str, products: list, panel: np.ndarray, seconds: float, line2: str, key=None):
        """A large item as its maker ships it (shipping.py): each product on its own pallet, in a plywood crate whose
        cover (walls and lid in one piece) lifts off and fades, in a crate of pallet collars whose lid and then each
        collar (top first) lift off and fade, or in a carton whose flaps open and the product rises out. Nothing spins
        on its pallet: the camera turns slowly round the unpacked item instead.

        products: [(PolyData or None, packaging entry)], each PolyData placed as kit_data lays the line out (side by
        side along x, bottoms at z = 0); a product with no model is its closed package, drawn at its published size."""
        pa = self.pa
        actors, covers, flaps_all, risers, pts, stack = [], [], [], [], [], []
        for mesh, pk in products:
            if mesh is not None:
                b = mesh.bounds
                cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
                dx, dy, dz = b[1] - b[0], b[3] - b[2], b[5] - b[4]
            else:
                cx, cy, dx, dy, dz = pk.get("x", 0.0), 0.0, 0.0, 0.0, 0.0
            if pk["kind"] == "collars":             # EUR pallet size; as many collars as clear the item
                L_, W_ = pk["outside"][:2]
                cdx, cdy = max(L_, dx + 2 * (COLLAR_T + 20.0)), max(W_, dy + 2 * (COLLAR_T + 20.0))
                n_col = int(np.ceil((dz + CLEAR) / COLLAR_H))
                cdz = n_col * COLLAR_H
            elif pk.get("outside") and pk["outside"][2]:
                L_, W_, H_ = pk["outside"]
                cdx, cdy, cdz = max(L_, dx + 2 * 20.0), max(W_, dy + 2 * 20.0), max(H_ - PALLET_H, dz + 20.0)
            else:
                cdx, cdy, cdz = dx + 2 * CLEAR, dy + 2 * CLEAR, dz + CLEAR
            pal = pallet(cdx, cdy).translate((cx, cy, 0.0), inplace=False)
            actors.append(pa.add_mesh(pal, color=E.hex2rgb(PALLET_COL), specular=0.05, diffuse=0.9, ambient=0.22))
            S = max(cdx, cdy, cdz)
            top = PALLET_H + cdz
            if pk["kind"] == "collars":
                lid = pa.add_mesh(collar_lid(cdx, cdy).translate((cx, cy, PALLET_H + cdz), inplace=False),
                                  color=E.hex2rgb(PLY), specular=0.05, diffuse=0.9, ambient=0.22)
                stack.append(([lid], 0.03))
                actors.append(lid)
                for k_ in range(n_col - 1, -1, -1):  # the top collar comes off first
                    boards, straps = collar(cdx, cdy)
                    z_ = PALLET_H + k_ * COLLAR_H
                    a1 = pa.add_mesh(boards.translate((cx, cy, z_), inplace=False), color=E.hex2rgb(BATTEN),
                                     specular=0.05, diffuse=0.9, ambient=0.22)
                    a2 = pa.add_mesh(straps.translate((cx, cy, z_), inplace=False), color=E.hex2rgb(STEEL),
                                     specular=0.2, diffuse=0.8, ambient=0.2)
                    stack.append(([a1, a2], 0.10 + 0.05 * (n_col - 1 - k_)))
                    actors += [a1, a2]
                top = PALLET_H + cdz + 31.0 + COLLAR_LIFT
                if mesh is not None:
                    part = pa.add_mesh(mesh.translate((0.0, 0.0, PALLET_H), inplace=False), scalars="rgb", rgb=True,
                                       specular=0.3, specular_power=25, diffuse=0.85, ambient=0.18, smooth_shading=True)
                    actors.append(part)
                    pts.append(np.array([[cx + sx * dx / 2, cy + sy * dy / 2, PALLET_H + dz]
                                         for sx in (-1, 1) for sy in (-1, 1)]))
            elif pk["kind"] == "crate":
                panels, bat = crate_cover(cdx, cdy, cdz)
                a1 = pa.add_mesh(panels.translate((cx, cy, PALLET_H), inplace=False), color=E.hex2rgb(PLY),
                                 specular=0.05, diffuse=0.9, ambient=0.22)
                a2 = pa.add_mesh(bat.translate((cx, cy, PALLET_H), inplace=False), color=E.hex2rgb(BATTEN),
                                 specular=0.05, diffuse=0.9, ambient=0.22)
                covers.append((a1, a2, cdz))
                actors += [a1, a2]
                top = PALLET_H + cdz * (1.0 + LIFT) + 19.0
                if mesh is not None:
                    part = pa.add_mesh(mesh.translate((0.0, 0.0, PALLET_H), inplace=False), scalars="rgb", rgb=True,
                                       specular=0.3, specular_power=25, diffuse=0.85, ambient=0.18, smooth_shading=True)
                    actors.append(part)
                    pts.append(np.array([[cx + sx * dx / 2, cy + sy * dy / 2, PALLET_H + dz]
                                         for sx in (-1, 1) for sy in (-1, 1)]))
            else:                                   # a carton on the pallet (or a plain carton, kind "carton")
                body, flaps, t = carton(cdx, cdy, cdz)
                actors.append(pa.add_mesh(body.translate((cx, cy, PALLET_H), inplace=False),
                                          color=E.hex2rgb(KRAFT), specular=0.05, diffuse=0.9, ambient=0.2))
                fl_len = max(cdx, cdy) / 2
                for f, h, ax in flaps:
                    a = pa.add_mesh(f.translate((cx, cy, PALLET_H), inplace=False), color=E.hex2rgb(KRAFT_IN),
                                    specular=0.05, diffuse=0.9, ambient=0.2)
                    flaps_all.append((a, np.asarray(h) + np.array([cx, cy, PALLET_H]), ax, mesh is not None))
                    actors.append(a)
                rise = cdz + 0.10 * S if mesh is not None else 0.0
                if mesh is not None:
                    part = pa.add_mesh(mesh.translate((0.0, 0.0, PALLET_H + t), inplace=False), scalars="rgb",
                                       rgb=True, specular=0.3, specular_power=25, diffuse=0.85, ambient=0.18,
                                       smooth_shading=True)
                    actors.append(part)
                    risers.append((part, rise - t))
                    pts.append(np.array([[cx + sx * dx / 2, cy + sy * dy / 2, PALLET_H + rise + z]
                                         for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, dz)]))
                grow = 0.55 if mesh is not None else 0.0
                top = PALLET_H + cdz + (fl_len * 0.9 if grow else t)
                cdx, cdy = cdx + 2 * fl_len * grow, cdy + 2 * fl_len * grow
            pts.append(np.array([[cx + sx * cdx / 2, cy + sy * cdy / 2, z] for sx in (-1, 1) for sy in (-1, 1)
                                 for z in (0.0, top)]))
        pts = np.concatenate(pts)
        # one steady, slow turn of the camera: the framing that fits every angle of the turn, kept for the whole beat
        azs = np.linspace(AZ - 10.0, AZ + 14.0, 13)
        fits = [fit_camera(pts, a, EL, CW / VH) for a in azs]
        d = max(f_[2] for f_ in fits)
        c = np.mean([f_[0] for f_ in fits], axis=0)
        n = self.nf(seconds)
        top_b, bot_b = bands(title, self.status(), line2)
        white = np.full_like(panel, 255)
        for f in range(n):
            u = f / max(1, n - 1)
            lift = E.smootherstep((u - 0.05) / 0.35)
            fade = 1.0 - E.smootherstep((u - 0.15) / 0.25)
            for a1, a2, cdz_ in covers:
                for a in (a1, a2):
                    a.user_matrix = E.T((0.0, 0.0, lift * LIFT * cdz_))
                    a.SetVisibility(fade > 0.002)
                    a.GetProperty().SetOpacity(max(0.0, min(1.0, fade)))
            for acts, s0 in stack:                  # collar crates: the lid, then the collars one by one
                lift_ = E.smootherstep((u - s0) / 0.16) * COLLAR_LIFT
                fade_ = 1.0 - E.smootherstep((u - s0 - 0.04) / 0.12)
                for a in acts:
                    a.user_matrix = E.T((0.0, 0.0, lift_))
                    a.SetVisibility(fade_ > 0.002)
                    a.GetProperty().SetOpacity(max(0.0, min(1.0, fade_)))
            a_open = E.smootherstep(u / 0.22) * 118.0
            for a, h, ax, opens in flaps_all:
                if opens:
                    a.user_matrix = E.rot_about(ax, a_open, h)
            r = E.smootherstep((u - 0.12) / 0.45)
            for part, dz_rise in risers:
                part.user_matrix = E.T((0.0, 0.0, dz_rise * r))
            az = AZ - 10.0 + 24.0 * E.smootherstep(u)
            set_cam(pa, c, c + E.direction(az, EL) * d, d)
            pa.render()
            img = pa.screenshot(return_img=True)
            if not margin_ok(img):
                self.bad_frames.append((self.writer.n, title))
            k = min(1.0, f / 4.0)
            pan = (white * (1 - k) + panel * k).astype(np.uint8) if k < 1.0 else panel
            fr = self.compose(img, pan, top_b, bot_b)
            self.writer.write(fr)
            if key and f == int(n * 0.7):
                Image.fromarray(fr).save(self.out / "keys" / f"{key}.jpg", quality=88)
        for a in actors:
            pa.remove_actor(a)

    def beat(self, title: str, mesh: pv.PolyData | None, panel: np.ndarray, seconds: float, line2: str, key=None,
             tray=None):
        """One carton: it opens and the part (or the tray of small parts) rises out of it and turns slowly."""
        pa = self.pa
        actors = []
        if mesh is not None:
            b = mesh.bounds
            dx, dy, dz = b[1] - b[0], b[3] - b[2], b[5] - b[4]
        else:
            dx, dy, dz = 160.0, 110.0, 90.0
        S = max(dx, dy, dz)
        pad = 0.10 * S + 8.0
        cdx, cdy = dx + 2 * pad, dy + 2 * pad
        cdz = max(dz + pad, 0.45 * max(cdx, cdy)) if mesh is not None else dz
        body, flaps, t = carton(cdx, cdy, cdz)
        actors.append(pa.add_mesh(body, color=E.hex2rgb(KRAFT), specular=0.05, diffuse=0.9, ambient=0.2))
        fl_actors = [(pa.add_mesh(f, color=E.hex2rgb(KRAFT_IN), specular=0.05, diffuse=0.9, ambient=0.2), h, a)
                     for f, h, a in flaps]
        actors += [a for a, _, _ in fl_actors]
        part = None
        if mesh is not None:
            part = pa.add_mesh(mesh, scalars="rgb", rgb=True, specular=0.3, specular_power=25, diffuse=0.85,
                               ambient=0.18, smooth_shading=True)
            actors.append(part)
        rise = cdz + 0.10 * S                    # the part's bottom ends this far up
        r_xy = math.hypot(dx, dy) / 2
        open_deg = 118.0 if mesh is not None else 0.0
        el = 50.0 if tray else EL
        if tray:
            rise = cdz + 0.22 * S
        fl_len = max(cdx, cdy) / 2
        # framing: the open carton and the risen part turning about z
        ang = np.linspace(0, 2 * math.pi, 24, endpoint=False)
        ring = np.stack([np.cos(ang), np.sin(ang)], 1)
        grow = 0.55 if mesh is not None else 0.0          # a closed carton (no model) is framed without open flaps
        pts = [np.array([[sx * (cdx / 2 + fl_len * grow), sy * (cdy / 2 + fl_len * grow), z]
                         for sx in (-1, 1) for sy in (-1, 1) for z in (0, cdz + (fl_len * 0.9 if grow else t))])]
        if mesh is not None:
            for z in (rise, rise + dz):
                pts.append(np.column_stack([ring * r_xy, np.full(len(ring), z)]))
        pts = np.concatenate(pts)
        c, pos, d = fit_camera(pts, AZ, el, CW / VH)
        set_cam(pa, c, pos, d)
        n = self.nf(seconds)
        top, bot = bands(title, self.status(), line2)
        white = np.full_like(panel, 255)
        for f in range(n):
            u = f / max(1, n - 1)
            a_open = E.smootherstep(u / 0.22) * open_deg
            for act, h, ax in fl_actors:
                act.user_matrix = E.rot_about(ax, a_open, h)
            if part is not None:
                r = E.smootherstep((u - 0.12) / 0.45)
                z = t + (rise - t) * r
                spin = -25.0 + 25.0 * r + 22.0 * max(0.0, (u - 0.57) / 0.43)
                part.user_matrix = E.T((0, 0, z)) @ E.rot_about((0, 0, 1), spin, (0, 0, 0))
            pa.render()
            img = pa.screenshot(return_img=True)
            if not margin_ok(img):
                self.bad_frames.append((self.writer.n, title))
            k = min(1.0, f / 4.0)
            pan = (white * (1 - k) + panel * k).astype(np.uint8) if k < 1.0 else panel
            fr = self.compose(img, pan, top, bot)
            self.writer.write(fr)
            if key and f == int(n * 0.7):
                Image.fromarray(fr).save(self.out / "keys" / f"{key}.jpg", quality=88)
        for a in actors:
            pa.remove_actor(a)

    def run(self):
        t0 = time.time()
        k = self.kit
        boxes = list(k["boxes"].items())
        vendors = len(boxes)
        js = summary_for(k)
        if not self.only:
            self.card(f"The {k['title'].lower()} kit is {self.n_lines} bought lines from {plural(vendors, 'vendor')}",
                      ["Each part comes out of its box with its vendor, part number and BOM price; large items come "
                       "as their makers ship them, on a pallet, and small parts by the bag. Made parts and services "
                       "are left out."], 3.5)
        for bi, (vendor, items) in enumerate(boxes):
            big = [it for it in items if not is_small(it)]
            small = [it for it in items if is_small(it)]
            title = (f"{short_vendor(vendor)} sends {len(items)} of the {k['title'].lower()} kit's {self.n_lines} lines "
                     f"(box {bi + 1} of {vendors})")
            for j, it in enumerate(big):
                draw = self.only is None or it["id"] in self.only
                if it["mesh"]:
                    m = poly(it["mesh"], CLOSE_BUDGET) if draw else None
                    if m is not None:
                        b = m.bounds
                        it["dims"] = (b[1] - b[0], b[3] - b[2], b[5] - b[4])
                else:
                    m = None
                    it["dims"] = None
                products = packed_products(it) if draw else None
                secs = ((COLLAR_SECONDS if any(p["kind"] == "collars" for _, p in products) else PACK_SECONDS)
                        if products else (1.9 if j == 0 else 1.7))
                if draw and products:
                    self.beat_packed(title, products, panel_part(it, pack_rows(it, products)), secs,
                                     src_text(it["source"]), key=f"{bi + 1:02d}-{j:02d}")
                elif draw:
                    self.beat(title, m, panel_part(it), secs, src_text(it["source"]),
                              key=f"{bi + 1:02d}-{j:02d}" if j == 0 or self.only else None)
                    if m is not None and max(it["dims"]) >= PKG.LARGE_MM and PKG.lookup(it["id"]) is None:
                        self.large_unpacked.append([it["id"], it["pn"], round(max(it["dims"]))])
                self.done += 1
                self.lo += (it["lo"] or 0.0) * it["qty"]
                self.hi += (it["hi"] or 0.0) * it["qty"]
                if draw:
                    self.steps.append(dict(kind="part", box=vendor, id=it["id"], pn=it["pn"], seconds=secs,
                                           source=it["source"],
                                           packaging=[dict(kind=p["kind"], basis=p["basis"], what=p.get("what", ""))
                                                      for _, p in (products or ([(None, PKG.lookup(it["id"]))]
                                                                               if PKG.lookup(it["id"]) else []))]))
            pages = [small[i:i + TRAY_ROWS] for i in range(0, len(small), TRAY_ROWS)]
            for pi, page in enumerate(pages):
                if self.only is not None and not any(it["id"] in self.only for it in page):
                    for it in page:                     # not drawn: still counted in the running total
                        self.done += 1
                        self.lo += (it["lo"] or 0.0) * it["qty"]
                        self.hi += (it["hi"] or 0.0) * it["qty"]
                    continue
                lay, (tdx, tdy, th) = tray_layout(page)
                tray = carton(tdx, tdy, th)[0]
                parts = [tray.copy()]
                cols = [np.tile((E.hex2rgb(TRAY) * 255).astype(np.uint8), (tray.n_points, 1))]
                for it, m, x, y in lay:
                    mm = m.copy()
                    mm.points = mm.points + np.array([x, y, max(1.5, 0.018 * max(tdx, tdy, th))])
                    parts.append(mm)
                    cols.append(np.asarray(m.point_data["rgb"]))
                tr = parts[0]
                for p in parts[1:]:
                    tr = tr.merge(p, merge_points=False)
                tr.point_data["rgb"] = np.concatenate(cols)
                secs = max(2.6, 0.55 * len(page))
                self.beat(title, tr, panel_tray(page, len(pages), pi), secs,
                          "shapes: cad/library and the CAD models; small parts by the bag",
                          key=f"{bi + 1:02d}-t{pi}", tray=True)
                for it in page:
                    self.done += 1
                    self.lo += (it["lo"] or 0.0) * it["qty"]
                    self.hi += (it["hi"] or 0.0) * it["qty"]
                    self.steps.append(dict(kind="bag", box=vendor, id=it["id"], pn=it["pn"],
                                           seconds=round(secs / len(page), 2), source=it["source"]))
            print(f"  [{self.slug}] box {bi + 1}/{vendors} {vendor[:30]:30s} {len(items):3d} lines "
                  f"({time.time() - t0:.0f} s, {self.writer.n} frames)", flush=True)
        if self.with_table:
            self.table(js)
        self.writer.close()
        res = dict(slug=self.slug, title=k["title"], frames=self.writer.n, seconds=round(self.writer.n / FPS, 1),
                   only=sorted(self.only) if self.only else None, large_unpacked=self.large_unpacked,
                   render_seconds=round(time.time() - t0), lines=self.n_lines, vendors=vendors,
                   subtotal_low_usd=round(self.lo, 2), subtotal_high_usd=round(self.hi, 2),
                   summary_low_usd=js["subtotal_low_usd"], summary_high_usd=js["subtotal_high_usd"],
                   frames_touching_edge=len(self.bad_frames), touching_edge=self.bad_frames[:20],
                   truncated_text=sorted(set(TRUNCATED)), steps=self.steps, quick=self.quick)
        (self.out / "steps.json").write_text(json.dumps(res, indent=1))
        contact_sheet(self.out)
        print(f"[{self.slug}] {self.writer.n} frames, {self.writer.n / FPS:.1f} s in {time.time() - t0:.0f} s; "
              f"{len(self.bad_frames)} frames touch the edge; {len(set(TRUNCATED))} labels shortened", flush=True)
        return res

    def table(self, js: dict):
        """Every line laid out on one table, the count and the subtotal."""
        items = []
        for vendor, its in self.kit["boxes"].items():
            small = [it for it in its if is_small(it)]
            for it in its:
                if is_small(it):
                    continue
                line = PKG.PACK.get(it["id"])
                if it["mesh"] and line is not None and line.get("assemble"):
                    items.append(assembled_mesh(it, TABLE_BUDGET, smooth=False))   # as it came off its pallet
                elif it["mesh"]:
                    pts = np.concatenate([m[0] for m in it["mesh"]])
                    S = float((pts.max(0) - pts.min(0)).max())
                    R = None if S >= 200.0 else lay_flat(pts)
                    items.append(poly(it["mesh"], TABLE_BUDGET, R, smooth=False))
                else:                                  # no model: its closed carton
                    items.append(carton(160.0, 110.0, 90.0)[0].merge(pv.Box(bounds=(-80, 80, -55, 55, 88.0, 90.0))))
            for i in range(0, len(small), 24):
                lay, (tdx, tdy, th) = tray_layout(small[i:i + 24])
                tray = carton(tdx, tdy, th)[0]
                tray.point_data["rgb"] = np.tile((E.hex2rgb(TRAY) * 255).astype(np.uint8), (tray.n_points, 1))
                tr = tray
                for _, m, x, y in lay:
                    mm = m.copy()
                    mm.points = mm.points + np.array([x, y, 2.0])
                    tr = tr.merge(mm, merge_points=False)
                items.append(tr)
        for m in items:
            if "rgb" not in m.point_data:
                m.point_data["rgb"] = np.tile((E.hex2rgb(KRAFT) * 255).astype(np.uint8), (m.n_points, 1))
        # shelf packing, rows left to right, deepest first
        gap = 40.0
        dims = [(m.bounds[1] - m.bounds[0], m.bounds[3] - m.bounds[2]) for m in items]
        area = sum((a + gap) * (b + gap) for a, b in dims)
        tw = max(max(a for a, _ in dims) + gap, math.sqrt(area * 3.2) * 1.08)
        order = sorted(range(len(items)), key=lambda i: -dims[i][1])
        place, x, y, row_d = {}, 0.0, 0.0, 0.0
        for i in order:
            a, b = dims[i]
            if x + a > tw and x > 0:
                x, y, row_d = 0.0, y - row_d - gap, 0.0
            place[i] = (x + a / 2, y - b / 2)
            x += a + gap
            row_d = max(row_d, b)
        depth = -(y - row_d)
        pl = plotter((W, VH))
        slab = pv.Box(bounds=(-gap * 2, tw + gap, -depth - gap * 2, gap * 2, -25.0, 0.0))
        pl.add_mesh(slab, color=E.hex2rgb(TABLE), specular=0.05, diffuse=0.9, ambient=0.25)
        acts = []
        seq = []                                   # the order the parts appear: box order
        for i in range(len(items)):
            m = items[i]
            px, py = place[i]
            mm = m.translate((px, py, 0.0), inplace=False)
            a = pl.add_mesh(mm, scalars="rgb", rgb=True, specular=0.25, diffuse=0.85, ambient=0.2)
            a.SetVisibility(False)
            acts.append(a)
            seq.append(i)
        pts = np.array([[sx, sy, sz] for sx in (-gap * 2, tw + gap) for sy in (-depth - gap * 2, gap * 2)
                        for sz in (-25.0, max(m.bounds[5] for m in items))])
        lo, hi = js["subtotal_low_usd"], js["subtotal_high_usd"]
        title = (f"The {self.kit['title'].lower()} kit: {self.n_lines} bought lines from "
                 f"{plural(len(self.kit['boxes']), 'vendor')} cost {money(lo)} to {money(hi)}")
        d0, d1 = js["price_dates"] if js["price_dates"] else ("?", "?")
        line1 = f"{self.n_lines} lines: {js['modeled']} drawn, {len(js['not_modeled'])} as closed cartons (no model yet)"
        line2 = "BOM unit price x qty, priced " + (d0 if d0 == d1 else f"{d0} to {d1}")
        top, bot = bands(title, line1, line2)
        n_in, n_hold = self.nf(3.2), self.nf(4.0)
        shown = 0
        for f in range(n_in + n_hold):
            u = min(1.0, f / max(1, n_in - 1))
            target = int(round(len(seq) * E.smootherstep(u)))
            while shown < target:
                acts[seq[shown]].SetVisibility(True)
                shown += 1
            el = 60.0 - 15.0 * E.smootherstep(f / (n_in + n_hold - 1))
            c, pos, d = fit_camera(pts, -90.0, el, W / VH, margin=1.06)
            set_cam(pl, c, pos, d)
            pl.render()
            img = pl.screenshot(return_img=True)
            if not margin_ok(img):
                self.bad_frames.append((self.writer.n, "table"))
            fr = np.empty((H, W, 3), np.uint8)
            fr[:TOP], fr[TOP:TOP + VH], fr[TOP + VH:] = top, img, bot
            self.writer.write(fr)
            if f == n_in + n_hold - 1:
                Image.fromarray(fr).save(self.out / "keys" / "99-table.jpg", quality=88)
        pl.clear_actors()
        pl.window_size = [CW, VH]
        self.steps.append(dict(kind="table", items=len(items), seconds=round((n_in + n_hold) / FPS, 1),
                               table_mm=[round(tw), round(depth)]))


def packed_products(it) -> list | None:
    """[(PolyData or None, packaging entry with 'what')] for a line shipping.py lists, else None. A line that ships as
    several products (kit_data.COMPOSITES) gets one package per product, at its place in the side-by-side layout."""
    line = PKG.PACK.get(it["id"])
    if line is not None and line["kind"] == "carton":
        return None                                 # a plain carton: the usual beat (the entry is in steps.json)
    if line is not None and line.get("assemble") and it["mesh"]:
        return [(assembled_mesh(it), line)]
    refs = KD.COMPOSITES.get(it["id"])
    if refs and any(PKG.lookup(it["id"], r) for r in refs) and it["mesh"]:
        groups = product_groups(it["mesh"])
        if len(groups) != len(refs):
            raise SystemExit(f"{it['id']}: {len(groups)} products found for {len(refs)} library parts")
        allp = np.concatenate([np.asarray(m[0]) for m in it["mesh"]])
        glo, ghi = allp.min(0), allp.max(0)
        g0 = np.array([(glo[0] + ghi[0]) / 2, (glo[1] + ghi[1]) / 2, glo[2]])
        out = []
        for ref, grp in zip(refs, groups):
            pk = PKG.lookup(it["id"], ref) or dict(kind="carton-pallet", basis="assumed", what=ref.split("/")[-1])
            p = np.concatenate([np.asarray(m[0]) for m in grp])
            lo, hi = p.min(0), p.max(0)
            m = poly(grp, CLOSE_BUDGET // len(refs))
            m.translate(np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) - g0, inplace=True)
            out.append((m, pk))
        return out
    pk = PKG.lookup(it["id"])
    if pk is None:
        return None
    if not it["mesh"]:
        return [(None, pk)]
    return [(poly(it["mesh"], CLOSE_BUDGET), pk)]


# Where each product's bounding-box corner (least x, middle y, least z) goes when the MC250 ships assembled, in the
# MiR250's frame (floor center, x forward). The ER-FLEX shares that frame (cad/library/enabled-robotics/102450/build.py:
# the tower's rear face at x = -389.8 with the 55 mm teach pendant behind it, the module on the MiR250's 303 mm top).
ASSEMBLY = {"mobile-industrial-robots/mir250": (-400.0, 0.0, 0.0),
            "enabled-robotics/102450": (-444.8, 0.0, 303.0)}
UR_REF, UR_COLOR = "universal-robots/ur12e-1300", "#c9cfd6"


def assembled_mesh(it, budget: int = CLOSE_BUDGET, smooth: bool = True) -> pv.PolyData:
    """The MC250 as it ships: the ER-FLEX on the MiR250 and the UR12e on the tower, folded in the robot model's stow
    pose (design/robotics/cad/model.py STOW_Q, UR's own link meshes, BSD-3-Clause), instead of the kit's side-by-side
    layout of the three products (whose UR12e is only its base and flange)."""
    refs = KD.COMPOSITES[it["id"]]
    groups = product_groups(it["mesh"])
    if len(groups) != len(refs):
        raise SystemExit(f"{it['id']}: {len(groups)} products found for {len(refs)} library parts")
    out = []
    for ref, grp in zip(refs, groups):
        if ref == UR_REF:
            continue
        p = np.concatenate([np.asarray(m[0]) for m in grp])
        lo, hi = p.min(0), p.max(0)
        off = np.asarray(ASSEMBLY[ref]) - np.array([lo[0], (lo[1] + hi[1]) / 2, lo[2]])
        out += [(np.asarray(m[0], np.float64) + off, m[1], m[2]) for m in grp]
    sys.path.insert(0, str(ROOT / "design" / "robotics" / "cad"))
    import model as RM                               # the robotics model's arm, mount and stow pose
    arm = RM.Arm("ur12e")
    frames = arm.frames(RM.STOW_Q, RM.tf((RM.P["arm_mount_x"], RM.P["arm_mount_y"], RM.P["module_top_z"])))
    for ln, f in zip(["base"] + RM.LINK_MESHES, frames):
        m = RM.UR.link_mesh(ln, "collision")
        if m is None:
            raise SystemExit("UR's link meshes are not cached and cannot be fetched (CAD_OFFLINE?)")
        m = m.copy()
        m.apply_transform(f)
        out.append((np.asarray(m.vertices), np.asarray(m.faces), UR_COLOR))
    return poly(out, budget, smooth=smooth)


def pack_rows(it, products) -> list[str]:
    """The label's packaging lines: what each product ships in, and whether that is the maker's word or assumed."""
    if len(products) == 1:
        return [PKG.label(products[0][1])]
    rows = []
    for _, p in products:
        what = {"crate": "crate on a pallet", "collars": "collar crate on a pallet", "carton-pallet": "carton on a pallet",
                "carton": "carton"}[p["kind"]]
        rows.append(f"{p.get('what', '')}: {what}" + (" (assumed)" if p["basis"] == "assumed" else ""))
    return rows


def short_vendor(v: str) -> str:
    """The vendor as the title and label name it: the BOM's wording without notes in parentheses or 'authorized'."""
    v = re.sub(r"\s*\([^)]*\)", "", v).strip()
    return v.replace(" authorized distributor", " distributor")


def plural(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


def src_text(src: str) -> str:
    """Where the shape on screen comes from, for the bottom band."""
    if src.startswith("library: "):
        refs = src[len("library: "):].split(" + ")
        if len(refs) == 1:
            return "shape: " + refs[0]
        return "shapes: cad/library " + ", ".join(r.split("/")[-1] for r in refs)
    if src.startswith("model: "):
        return "shape: the CAD model, " + src[len("model: "):]
    if src.startswith("stock: "):
        return "shape: a stock block at the BOM's size"
    if src.startswith("fastener: "):
        return "shape: a plain ISO fastener at the BOM's size"
    return "shape: none yet (carton only)"


def summary_for(k: dict) -> dict:
    """Count, subtotal and price dates of one kit (the numbers kit_data.summary() writes to out/kit.json)."""
    lines = [it for b in k["boxes"].values() for it in b]
    dates = sorted({it["date"] for it in lines if it["date"]})
    return dict(lines=len(lines), subtotal_low_usd=round(sum((it["lo"] or 0.0) * it["qty"] for it in lines), 2),
                subtotal_high_usd=round(sum((it["hi"] or 0.0) * it["qty"] for it in lines), 2),
                price_dates=[dates[0], dates[-1]] if dates else [], modeled=sum(1 for it in lines if it["mesh"]),
                not_modeled=[it["id"] for it in lines if not it["mesh"]])


def is_small(it) -> bool:
    if not it["mesh"]:
        return False
    if (it.get("lo") or 0.0) >= 500.0:          # an expensive part gets its own close-up and label, however small
        return False
    s = it.get("size_mm") or 0.0
    words = it["item"].lower()
    return s < KD.SMALL_MM or (s < 90.0 and any(w in words for w in SMALL_WORDS))


def contact_sheet(out: Path, cols: int = 4, w: int = 480):
    keys = sorted((out / "keys").glob("*.jpg"))
    if not keys:
        return
    h = int(w * H / W)
    rows = math.ceil(len(keys) / cols)
    sheet = Image.new("RGB", (cols * w, rows * h), "white")
    for i, k in enumerate(keys):
        sheet.paste(Image.open(k).resize((w, h), Image.LANCZOS), ((i % cols) * w, (i // cols) * h))
    sheet.save(out / "contact_sheet.jpg", quality=85)


def full_cut(data: dict, quick: bool = False):
    """The full cut: an opening card, every kit clip in order, a closing card with each kit's count and subtotal."""
    out = HERE / "out" / "full"
    (out / "keys").mkdir(parents=True, exist_ok=True)
    rows = []
    for slug in KD.KITS:
        s = json.loads((HERE / "out" / slug / "steps.json").read_text())
        rows.append((s["title"], s["lines"], s["vendors"], s["summary_low_usd"], s["summary_high_usd"]))
    n = sum(r[1] for r in rows)
    lo, hi = sum(r[3] for r in rows), sum(r[4] for r in rows)
    vend = len({v for k in data["kits"].values() for v in k["boxes"]})

    def card_mp4(name, title, body_rows, seconds):
        im = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(im)
        ft, fx = E.font(E.TITLE_PX, True), E.font(PX)
        y = 200 if len(body_rows) > 3 else 330
        for ln in E.wrap(title, ft, W - 2 * E.MARGIN - 160):
            d.text((E.MARGIN + 80, y), ln, font=ft, fill=E.INK)
            y += E.TITLE_PX + 14
        y += 40
        for left, right in body_rows:
            d.text((E.MARGIN + 80, y), left, font=fx, fill=E.DARK)
            if right:
                rw = fx.getlength(right)
                d.text((W - E.MARGIN - 80 - rw, y), right, font=fx, fill=E.INK)
            y += PX + 22
        assert y < H - 110
        d.text((E.MARGIN, H - E.MARGIN - PX), "RENDER", font=fx, fill=E.GRAY)
        im.save(out / "keys" / f"{name}.jpg", quality=88)
        p = out / f"{name}.mp4"
        w = Writer(p)
        w.write(np.asarray(im), max(1, int(seconds * FPS)) if not quick else 2)
        w.close()
        return p

    a = card_mp4("00-open", f"Every bought part of the instrument, unboxed: {n} BOM lines from {vend} vendors",
                 [("Six kits: one per subsystem, one box per vendor", ""),
                  ("Prices: the BOM's unit range times the quantity", "")], 4.0)
    body = [(f"{t}: {ln} lines", f"{money(l_)} to {money(h_)}") for t, ln, _, l_, h_ in rows]
    body.append((f"All bought parts: {n} lines", f"{money(lo)} to {money(hi)}"))
    z = card_mp4("99-close", "What the bought parts add up to, by kit", body, 6.0)
    lst = out / "concat.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in [a] + [HERE / "out" / s / f"{s}.mp4" for s in KD.KITS] + [z]))
    mp4 = out / "full.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(mp4)], check=True)
    secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                 "default=nw=1:nk=1", str(mp4)], capture_output=True, text=True).stdout.strip() or 0)
    # the BOM these clips show: the last commit that changed bom/bom.csv in this tree (check_clips.py reconciles
    # against bom/cost.md at that commit, since sibling runs keep adding lines after a render)
    bc = subprocess.run(["git", "log", "-1", "--format=%h", "--", "bom/bom.csv"], cwd=KD.ROOT, capture_output=True,
                        text=True).stdout.strip() or None
    res = dict(slug="full", lines=n, vendors=vend, total_low_usd=round(lo, 2), total_high_usd=round(hi, 2),
               bom_commit=bc,
               kits=[dict(title=t, lines=ln, vendors=v, low=l_, high=h_) for t, ln, v, l_, h_ in rows],
               seconds=round(secs, 1))
    (out / "steps.json").write_text(json.dumps(res, indent=1))
    contact_sheet(out)
    print(f"[full] {secs:.1f} s; {n} lines, {money(lo)} to {money(hi)}", flush=True)
    return res


if __name__ == "__main__":
    # --only=R1,R11,R2 --tag=robot [--no-table]: just those lines (the others still count in the running total), into
    # out/v5/<kit>-<tag>/, for re-cutting one span of a video (v5: the large items as their makers ship them)
    quick = "--quick" in sys.argv
    opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    only = set(opt["only"].split(",")) if "only" in opt else None
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    data = KD.build()
    for slug in args or list(KD.KITS):
        if slug == "full":
            full_cut(data, quick)
        else:
            TRUNCATED.clear()
            KitClip(slug, data, quick, only=only, tag=opt.get("tag", "only"),
                    with_table="--no-table" not in sys.argv).run()

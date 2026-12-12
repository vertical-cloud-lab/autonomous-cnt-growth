"""Omron E5CC-QX2ASM-800: 48 x 48 mm (1/16 DIN) temperature controller, screw terminals, used as an independent
over-temperature limit (DigiKey E5CC-QX2ASM-800-ND, BOM G83). Door mounted.

Panel frame (part.yaml `frame`): the panel's (door's) outer face at z = 0, +Z out of the panel toward the
operator, X to the right and Y up when facing the front; the body is behind the panel at z < 0.

Reconstruction from Omron's E5CC-800 datasheet (2019), Dimensions page 14, read from the PDF's vector paths:
published numbers (48 x 48 front, 4 bezel, 1 packing, 60 from the bezel's back face to the rear of the terminal
block, 73.1 with the E53-COV17 cover, 44.8 body, 48.8 cover, 58 adapter, 45 +0.6 cutout) are used exactly; the
rest (front-panel layout, adapter, screws, terminal pitch, body relief) is read off the same views with each
view's own scale (front 0.994, side 0.9965, rear 0.976 pt/mm), good to about 1 % (0.5 mm), and checked against
the drawing silhouettes and Omron's own video (cad/library/omron/E5CC-QX2ASM-800/recon/). The packing (Y92S-P8)
and the adapter come in the box; the terminal cover E53-COV17 is sold separately and is off by default (BOM G83
does not list it), drawing(cover=True) adds it.

    build(source="auto") -> (cq.Workplane, source used); drawing(panel_t=PANEL_T, cover=False) -> cq.Workplane; DATUMS
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402
from libcad import box  # noqa: E402

# ---------------------------------------------------------------- published (Omron E5CC-800 datasheet, p. 14)
BEZEL = 48.0                 # front 48 x 48
BEZEL_T = 4.0                # bezel thickness
PACKING_T = 1.0              # waterproof packing (accessory, in the box) between the bezel and the panel
DEPTH = 60.0                 # bezel back face to the rear of the terminal block
DEPTH_COVER = 73.1           # bezel back face to the rear of the E53-COV17 terminal cover (sold separately)
BODY = 44.8                  # body 44.8 x 44.8
COVER_H = 48.8               # terminal cover height (and width)
ADAPTER_H = 58.0             # adapter height over its top and bottom bars
CUTOUT = 45.0                # panel cutout 45 +0.6/0 square; 60 min. center pitch when stacked vertically
CUTOUT_TOL = 0.6
PANEL_T_RANGE = (1.0, 5.0)   # recommended panel thickness
PANEL_T = 1.9                # default panel: the SCE-16H1208LP door face (automationdirect/SCE-16H1208LP)

# ---------------------------------------------------------------- read from the vector views (about +/-0.5 mm)
R_BEZEL = 3.2                # bezel corner radius (front view; 3.2 fits the drawn corners better than 2.6)
FACE_INSET = (22.55, 22.55, 22.7, 20.0)    # operation-panel face: x -/+ and y +/- extents (front view)
R_FACE = 2.7
FACE_RECESS = 0.4            # face below the bezel rim (side view shows a stepped rim; depth estimated)
LCD = (-18.9, 17.55, -10.9, 16.9)          # display window x0, x1, y0, y1 (front view)
LCD_RECESS = 0.5
KEY_STRIP = (-19.95, 19.9, -19.1, -14.65)  # rounded key strip
KEY_X = (-17.0, -8.5, 0.0, 8.5, 17.0)      # five keys: level, mode, PF/shift, down, up (8.5 pitch)
KEY_Y, KEY_W, KEY_H, KEY_PROUD = -17.15, 4.5, 3.4, 0.35   # keys stand 0.35 proud of the strip (side view)
# Omron's IGES (issue 48) draws 4.0 x 3.0 keys at y -17.0 whose tops are 1.009 above the bezel rim (z 6.009), and the
# 1-6 column's terminal screw heads 0.128 proud of the rear face: build(cad_true=True), for the fidelity check only.
KEYS_FILE = (-17.0, 4.0, 3.0, 1.409)
ADAPTER_W = 48.0             # adapter frame width, read off the front and rear views (48.0 +/- 0.5; not dimensioned)
ADAPTER_D = 19.1             # adapter depth from the panel's back face (side view u 3.9 to 23.0)
ADAPTER_BAR_T = 3.2          # top and bottom bars to the 58 envelope; inner edge at 25.8 (front 25.95, rear 25.69,
                             # side 25.65 and 25.97: line centers after each view's registration)
ADAPTER_TOP_X = (-12.9, 17.1)            # top bar's lower strip (front view); the bottom bar is its point mirror
ADAPTER_BAR_X0 = -24.0       # the bar's upper part runs on to the lug end (front view: no edge between x -24 and -13)
ADAPTER_LUG_R = 3.0          # round on the bar's outer corner at the lug (front view arc about the screw, R 3 +/- 0.5)
FRAME_H = 49.8               # adapter frame outer height (front view band to +/-24.95, rear +/-24.7; +/-0.15)
FRAME_SETBACK = 3.75         # frame starts this far behind the panel's back face (side view u 7.64; the bars reach the panel)
ADAPTER_SCREWS = ((-20.6, 26.0), (20.95, -26.2))   # front view: upper left and lower right (rear view: mirrored)
ADAPTER_HAND = "drawing"     # "drawing": the adapter as Omron draws it (above). "mirrored": its mirror image in x
                             # (screws upper right and lower left), as on the unit in EPSTEC's clip; see
                             # recon/adapter_hand.py. The envelope and datums are the same either way.
SCREW_HEAD = (5.0, 2.5)      # pan head diameter and height (side view)
SCREW_PROUD = 4.9            # screw head's rear face behind the adapter's rear face (side view u 23.0 to 27.9)
FRONT_HOUSING = 26.5         # full 44.8 section from the bezel back face (side view)
MID_H = 44.1                 # mid housing height: the side view's outer line (44.1 +/- 0.4; an inner line at
                             # +/-20.85 is a step on the flank, not the outline); width kept at 44.8 (not visible)
TB_START = 53.1              # terminal block starts (side view)
TERM_X = (13.2, -0.3, -13.3)             # terminal columns in the front frame (rear view mirrored): 1-6, 13-18, 7-12
TERM_Y0, TERM_PITCH = 17.4, 7.04         # six rows, top to bottom
TERM_HEAD = 5.5              # M3 terminal screw head diameter (rear view)
TERM_SINK = 1.0              # screw head below the block's rear face
TERM_OUT_FILE = {13.2: -0.128}   # the IGES's 1-6 column (cad_true)


def _rrect(x0, x1, y0, y1, z0, z1, r):
    w, h = x1 - x0, y1 - y0
    s = cq.Workplane("XY").rect(w, h).extrude(z1 - z0)
    if r > 0:
        s = s.edges("|Z").fillet(min(r, w / 2 - 0.01, h / 2 - 0.01))
    return s.translate(((x0 + x1) / 2, (y0 + y1) / 2, z0))


def drawing(panel_t: float = PANEL_T, cover: bool = False, adapter: bool = True, cad_true: bool = False) -> cq.Workplane:
    """The controller in its panel frame; adapter=False leaves out the mounting adapter, which is fitted from
    behind the panel after the controller goes through the cutout (adapter_part() draws it alone)."""
    zb = PACKING_T                       # bezel back face
    zf = zb + BEZEL_T                    # bezel front face (rim)
    zr = zb - DEPTH                      # rear of the terminal block
    h = BEZEL / 2
    # bezel with a rim, a recessed operation face, the display window and five keys
    bezel = _rrect(-h, h, -h, h, zb, zf, R_BEZEL).edges(">Z").chamfer(0.4)
    xl, xr, yt, yb = FACE_INSET
    bezel = bezel.cut(_rrect(-xl, xr, -yb, yt, zf - FACE_RECESS, zf + 1, R_FACE))
    bezel = bezel.cut(_rrect(LCD[0], LCD[1], LCD[2], LCD[3], zf - FACE_RECESS - LCD_RECESS, zf, 0.6))
    strip = _rrect(*KEY_STRIP, zf - FACE_RECESS - 0.3, zf, 2.2)
    bezel = bezel.cut(strip)
    for x in KEY_X:
        ky, kw, kh, kp = KEYS_FILE if cad_true else (KEY_Y, KEY_W, KEY_H, KEY_PROUD)
        bezel = bezel.union(_rrect(x - kw / 2, x + kw / 2, ky - kh / 2, ky + kh / 2,
                                   zf - FACE_RECESS - 0.3, zf - FACE_RECESS + kp, 1.0))
    packing = _rrect(-h + 0.6, h - 0.6, -h + 0.6, h - 0.6, 0.0, zb, R_BEZEL - 1.2).cut(   # one closed ring
        box(-BODY / 2 - 0.1, BODY / 2 + 0.1, -BODY / 2 - 0.1, BODY / 2 + 0.1, -1, zb + 1))
    b = BODY / 2
    front = box(-b, b, -b, b, zb - FRONT_HOUSING, zb)
    mid = (cq.Workplane("XY").rect(BODY, MID_H).extrude(TB_START - FRONT_HOUSING)
           .translate((0, 0, zb - TB_START)))
    mid = mid.union(box(-b, b, -b, b, zb - FRONT_HOUSING - 1.9, zb - FRONT_HOUSING))   # chamfered step (side view)
    tb = box(-b, b, -b, b, zr, zb - TB_START)
    # terminal pockets and screw heads (M3, 18 terminals) on the rear face
    for x in TERM_X:
        tb = tb.cut(box(x - 6.0, x + 6.0, -21.3, 21.3, zr - 1, zr + 2.5))
        for k in range(6):
            y = TERM_Y0 - k * TERM_PITCH
            tb = tb.union(box(x - 6.0, x + 6.0, y + TERM_PITCH / 2 - 0.35, y + TERM_PITCH / 2 + 0.35, zr, zr + 2.5)) if k else tb
            sink = TERM_OUT_FILE.get(x, TERM_SINK) if cad_true else TERM_SINK
            head = libcad.cyl(TERM_HEAD / 2, zr + sink, zr + 2.5, x, y)
            slot = (box(x - 2.0, x + 2.0, y - 0.35, y + 0.35, zr + sink - 0.1, zr + sink + 0.7)
                    .union(box(x - 0.35, x + 0.35, y - 2.0, y + 2.0, zr + sink - 0.1, zr + sink + 0.7)))
            tb = tb.union(head.cut(slot))
    body = front.union(mid).union(tb)
    parts = [bezel.val(), packing.val(), body.val()] + ([_adapter(panel_t).val()] if adapter else [])
    if cover:
        c = COVER_H / 2
        cov = (box(-c, c, -c, c, zb - DEPTH_COVER, zb - DEPTH + 18.6)
               .cut(box(-c + 1.2, c - 1.2, -c + 1.2, c - 1.2, zb - DEPTH_COVER + 1.2, zb - DEPTH + 19)))
        for x in TERM_X:   # wiring slots between the cover's fins (one per terminal row)
            for k in range(6):
                y = TERM_Y0 - k * TERM_PITCH
                cov = cov.cut(box(x - 4.0, x + 4.0, y - 1.6, y + 1.6, zb - DEPTH_COVER - 1, zb - DEPTH_COVER + 2))
        parts.append(cov.val())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(parts)])


def _adapter(panel_t: float = PANEL_T) -> cq.Workplane:
    """The mounting adapter alone (accessory, in the box): it clamps on the panel's back face with two diagonal
    screws. It is 58 mm tall over its bars, so it cannot pass the 45 mm cutout: fit it from behind."""
    b = BODY / 2
    za = -panel_t                        # adapter front = panel back face
    aw, ah, fh = ADAPTER_W / 2, ADAPTER_H / 2, FRAME_H / 2
    zs, zq = za - FRAME_SETBACK, za - ADAPTER_D        # frame front, adapter rear
    frame = (box(-aw, aw, -fh, fh, zq, zs)
             .cut(box(-b - 0.05, b + 0.05, -b - 0.05, b + 0.05, zq - 1, zs + 1)))
    x0, x1 = ADAPTER_TOP_X
    # top bar: the full adapter depth, from the lug end to x1, rounded at the lug. Behind the setback a web joins
    # its lug end (x -24 to x0) to the frame: the side view shows no edge between bar and frame there, while the
    # front and rear views show the strip between them open from x0 to x1. The bottom bar is its point mirror.
    yb = ah - ADAPTER_BAR_T
    top = (cq.Workplane("XY").center((ADAPTER_BAR_X0 + x1) / 2, (yb + ah) / 2).rect(x1 - ADAPTER_BAR_X0, ah - yb)
           .extrude(ADAPTER_D).translate((0, 0, zq)).edges("|Z and <X and >Y").fillet(ADAPTER_LUG_R))
    top = top.union(box(ADAPTER_BAR_X0, x0, fh - 0.05, yb + 0.05, zq, zs))
    bars = top.union(top.rotate((0, 0, 0), (0, 0, 1), 180))
    adapter = frame.union(bars)
    hd, ht = SCREW_HEAD
    for x, y in ADAPTER_SCREWS:
        adapter = adapter.union(libcad.cyl(2.8, za - ADAPTER_D, za - ADAPTER_D + 3, x, y))
        adapter = adapter.union(libcad.cyl(1.25, za - ADAPTER_D - SCREW_PROUD + ht, za - ADAPTER_D, x, y))
        adapter = adapter.union(libcad.cyl(hd / 2, za - ADAPTER_D - SCREW_PROUD, za - ADAPTER_D - SCREW_PROUD + ht, x, y))
    if ADAPTER_HAND == "mirrored":      # the frame is symmetric in x, so only the bars and screws change sides
        adapter = adapter.mirror("YZ")
    return adapter


def adapter_part(panel_t: float = PANEL_T) -> cq.Workplane:
    """The mounting adapter as its own part, in the controller's panel frame (assembly steps fit it from behind)."""
    return cq.Workplane("XY").newObject([_adapter(panel_t).val()])


DATUMS = {
    "panel_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "cutout": CUTOUT, "cutout_tol": CUTOUT_TOL,
                   "panel_t": "1 to 5 mm recommended (Omron); drawn for 1.9 (enclosure door)",
                   "note": "packing (1 mm) between the bezel and this face; 60 mm min. vertical center pitch when mounted separately"},
    "bezel_front": {"origin": (0.0, 0.0, PACKING_T + BEZEL_T), "normal": (0.0, 0.0, 1.0)},
    "rear_terminals": {"origin": (0.0, 0.0, PACKING_T - DEPTH), "normal": (0.0, 0.0, -1.0),
                       "note": "rear of the screw terminals, 59.0 behind the panel's outer face; wiring needs room behind this"},
    "rear_with_cover": {"origin": (0.0, 0.0, PACKING_T - DEPTH_COVER), "normal": (0.0, 0.0, -1.0),
                        "note": "72.1 behind the panel's outer face with the E53-COV17 terminal cover (not in BOM G83)"},
    "terminals": {"columns_x": TERM_X, "rows_y": tuple(round(TERM_Y0 - k * TERM_PITCH, 2) for k in range(6)),
                  "numbering": "x = +13.2: 1 to 6; x = -0.3: 13 to 18; x = -13.3: 7 to 12 (top to bottom)", "screw": "M3"},
}


def build(source: str = "auto", cad_true: bool = False):
    """cad_true=True draws the IGES's keys and terminal screws (issue 48; the fidelity check's variant)."""
    if cad_true:
        return drawing(cad_true=True), "drawing"
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")

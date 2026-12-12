"""Agilent IDP3B01: IDP-3 dry scroll vacuum pump, 1 phase, 115 V, 60 Hz, NW16 inlet.

Reconstruction fitted to Agilent's (Varian's) interface drawing S5215 rev 2 ("Callisto interface & installation",
IDP-3 manual 699904350 Figure 1; the same drawing is Figure 15 of the 2023 edition). In the Rev B and Rev D manuals
S5215 is printed as vector paths generated from Varian's CAD, so each of its five orthographic views is an exact
projection of the maker's model at 1:8 on the page. fit/s5215_profiles.py measures those paths and writes
s5215_profiles.json (silhouettes, cowling plan lines, round and chamfer edges); this file builds the solid from
them, section by section:

  front cowl  (exhaust end, Y 0 to 93.47)   side x plan x end silhouettes, then the top-corner round cut along
                                              the measured edge curves; 3 x 10 grille, 4 M5 screws, exhaust
                                              recess with the 1/4 in. NPT x 10 mm barb, gas ballast port
  frame       (Y 93.47 to 207.78)           drafted cast frame with elliptical top rounds, the D panel on each
                                              side (variant "agilent": flush, seam and bolt cap; "varian": window
                                              with 11 fins and the hex head bolt), the NW16 inlet, the loop handle
  rear cowl   (power end, Y 207.78 to 357.91) side x plan silhouettes, then lofted upper and lower chamfer cuts
                                              through the measured edge curves; 3 x 8 top grille, 3 x 8 end grille,
                                              the IEC 320 inlet and rocker switch, 4 M5 screws, hour meter
  base plate  (Y 93.73 to 262.14)           1/8 in. plate, 4 slots 7 x 17 on 127 x 102, holes, 4 rubber feet

Variants: reconstruction("agilent") (default; current units, 2023 manual Figure 17 lower render, 2026 teardown
video: flush D panel, exhaust fitting 13.3 mm longer) and reconstruction("varian") (S5215 as drawn); datums(variant).
The model was then fitted to the manual's renders, two video frames and a VGGT reconstruction (fit/views.json).

Agilent publishes a 3D model without a sign-in, but its site terms forbid public redistribution and its zip
returns 403 to runners and to the lab tunnel, so it is never committed: a person can save it in
cad/vendor-cache/agilent/IDP3B01/, list it in part.yaml `vendor_cad.files`, and build() returns it instead.
Every feature's source and confidence is in part.yaml; the method is in RECONSTRUCTION.md.

Frame (mm): origin on the base plane (bottom of the feet), on the pump's long centerline, at the exhaust-end
cowling face; +Y runs along the pump toward the power end, +Z up, the NW16 inlet on the -X side of the centerline
(on the left seen from the exhaust end).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

VENDOR, PN = "agilent", "IDP3B01"
PROF = json.loads((HERE / "s5215_profiles.json").read_text())

# ---- published and measured numbers (drawing S5215: inches primary, mm in brackets; measured = vector paths) ----
L = 357.91                          # exhaust cowl face to the IEC module face: 14.09 in. [358] stated, 357.91 measured
L_END = 357.52                      # rear cowl end face (measured); the IEC module stands 0.39 proud of it
W = 139.70                          # base plate width: 5.50 in. [140] stated
H = 181.12                          # base plane to the NW16 sealing face: 7.13 in. [181] stated, 181.12 measured
INLET = (-31.75, 121.41)            # 1.25 in. [32] off the centerline (stated); Y = 128.35 - 6.94 (stated .27 in. [7])
SLOTS = dict(across=127.0, along=101.6, first=128.35, w=7.11, l=16.76)   # 5.00, 4.00, 5.05 in.; .28 x .66 in. (stated)
EXHAUST_Z = 42.47                   # 1.67 in. [42] stated, 42.47 measured
Y_FC, Y_RC = 93.47, 207.78          # cowl / frame joints (side and top views)
PLATE = dict(y0=93.73, y1=262.14, z0=3.80, z1=6.97, r=9.5)       # 1/8 in. plate (side and bottom views)
WELL = dict(x=45.5, y0=157.4, y1=204.0, floor=158.7, r=6.0)    # finger well under the handle: outline from the wire
                                                                 # channels (S5215 top view), floor from COLMAP (+-1.0)
FEET = dict(y=(111.48, 244.83), x=63.5, d_bot=9.90, d_top=12.34, h=2.78)   # rubber feet (bottom and side views)
PLATE_HOLES = [(101.86, 6.05, 4.05), (101.86, -6.05, 4.05), (101.86, 63.5, 3.5), (101.86, -63.5, 3.5),
               (253.76, 63.5, 3.49), (253.76, -63.5, 3.49)]          # (Y, X, dia), bottom and top views
FRAME_SCREWS = [(135.38, 33.8), (135.38, -33.8), (186.18, 33.8), (186.18, -33.8)]   # under the plate, dia 4.0
FOOT_H = PLATE["z0"]                # plate underside above the base plane (feet 2.78 + rubber neck)
BARB = dict(tip=-2.54, ridges=3, ridge_len=4.31, od=10.8, root=8.3, shank_end=20.6, hex_af=12.7, hex_end=28.6, wall=29.97)
# Agilent units: manual Figure 17's lower render (fitted camera, fit/views.json) puts the barb tip 13.3 mm (+-3) further
# out than S5215's, and the 2026 teardown video shows a different (black body, white barb) fitting; Varian units as drawn
EXHAUST_EXT = dict(agilent=13.3, varian=0.0)
# Agilent units, checked on the maker's STEP (cached privately; PR 40 integration pass): the barb's root is 9.65 mm
# (S5215 draws 8.3) and a plain 9.65 mm lead-in runs 2.55 mm ahead of the first ridge, so the tip (where the hose
# starts) sits 18.39 mm beyond the exhaust face; the ridges (10.8 mm) and their pitch agree within 0.6 mm.
BARB_AGILENT = dict(root=9.65, lead_in=2.55)


def datums(variant: str = "agilent") -> dict:
    tip = BARB["tip"] - EXHAUST_EXT.get(variant, 0.0) - (BARB_AGILENT["lead_in"] if variant == "agilent" else 0.0)
    return dict(
    inlet=dict(origin=[INLET[0], INLET[1], H], normal=[0, 0, 1], xref=[1, 0, 0],
               note="NW16 (KF16) sealing face, pointing up"),
    base=dict(origin=[0, L / 2, 0], normal=[0, 0, -1], xref=[1, 0, 0], note="bottom of the feet"),
    exhaust=dict(origin=[0, round(tip, 2), EXHAUST_Z], normal=[0, -1, 0], xref=[1, 0, 0],
                 note="tip of the 10 mm hose barb (1/4 in. NPT fitting in the exhaust-end recess)"
                 + ("; Agilent units: 13.3 +- 3 mm further out than S5215 (manual Figure 17 lower render)" if tip < BARB["tip"] else "")),
    slots=dict(origin=[0, SLOTS["first"], PLATE["z0"]], normal=[0, 0, -1], xref=[1, 0, 0],
               note="4 slots 7.1 x 16.8 (long axis along +Y) at x = +-63.5, y = 128.35 and 229.93; 1/4 in. or M6"),
    power=dict(origin=[0, L, 26.0], normal=[0, 1, 0], xref=[-1, 0, 0],
               note="IEC 320 C14 inlet face (rocker switch above it) on the rear cowl end"),
    gas_ballast=dict(origin=[0, 55.3, 172.6], normal=[0, 0, 1], xref=[1, 0, 0],
                     note="gas ballast port, 1/8 in. NPT adapter supplied (manual Figure 17 item 6)"),
    )


DATUMS = datums("agilent")


# ---------------------------------------------------------------- helpers
def _interp(pts, t):
    """piecewise-linear y(t) through [(t, y), ...] (clamped)"""
    pts = sorted(pts)
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, y0), (t1, y1) in zip(pts, pts[1:]):
        if t <= t1:
            return y0 + (y1 - y0) * (t - t0) / (t1 - t0) if t1 > t0 else y1
    return pts[-1][1]


def _poly_z_at(poly, y, top=True):
    """highest (or lowest) crossing of the vertical line Y = y with a closed (Y, Z) polygon"""
    zs = []
    for (y0, z0), (y1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
            zs.append(z0 + (z1 - z0) * (y - y0) / (y1 - y0))
    return max(zs) if top else min(zs)


def _prism_x(yz, x0, x1):
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline([tuple(p) for p in yz]).close().extrude(x1 - x0)


def _prism_z(yx, z0, z1):
    return cq.Workplane("XY", origin=(0, 0, z0)).polyline([(x, y) for y, x in yx]).close().extrude(z1 - z0)


def _prism_y(xz, y0, y1):
    return cq.Workplane("XZ", origin=(0, y1, 0)).polyline([tuple(p) for p in xz]).close().extrude(y1 - y0)


def _loft(sections, ruled=True) -> cq.Solid:
    """sections: [(y, [(x, z), ...]), ...], same vertex count, each in the plane Y = y"""
    wires = [cq.Wire.makePolygon([cq.Vector(x, y, z) for x, z in pts], close=True) for y, pts in sections]
    return cq.Solid.makeLoft(wires, ruled)


def _mirror_x(solid: cq.Solid) -> cq.Shape:
    return solid.mirror("YZ")


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def _round_cut_section(a, w, zt, zs, n=10, m=12.0):
    """+X top corner, outside the quarter ellipse from the top-face edge (a, zt) to the side-face edge (w, zs)"""
    pts = [(a, zt + m)]
    for i in range(n + 1):
        th = math.pi / 2 * (1 - i / n)
        pts.append((a + (w - a) * math.cos(th), zs + (zt - zs) * math.sin(th)))
    pts += [(w + m, zs), (w + m, zt + m)]
    return pts


def _chamfer_cut_section(p_top, p_side, m=14.0):
    """+X corner beyond the straight edge from p_top (on the top face) to p_side (on the side face)"""
    (a, zt), (w, zu) = p_top, p_side
    return [(a, zt + m), (a, zt), (w, zu), (w + m, zu), (w + m, zt + m)]


def _lower_cut_section(p_side, p_bot, m=14.0):
    """+X lower corner beyond the straight edge from p_side (side face) down to p_bot (bottom face)"""
    (w, zl), (b, zb) = p_side, p_bot
    return [(w + m, zl), (w, zl), (b, zb), (b, zb - m), (w + m, zb - m)]


def _stadium(cx, cy, length, width, plane="XY", origin=(0, 0, 0), depth=3.0, angle=0.0):
    wp = cq.Workplane(plane, origin=origin).center(cx, cy).slot2D(length, width, angle)
    return wp.extrude(depth)


# ---------------------------------------------------------------- sections
def front_cowl() -> cq.Workplane:
    fc = PROF["front_cowl"]
    body = _prism_x(fc["side_yz"], -75, 75).intersect(_prism_z(fc["plan_yx"], 0, 185)).intersect(
        _prism_y(fc["end_xz"], -1, Y_FC + 0.01))
    # the side silhouette carries the barb across the open exhaust notch, so the hull above holds a barb-shaped slab
    # the full width of the cowl; the notch is open below its ceiling (Z 56.5 to 64.5) back to the wall at Y 29.97
    # (side, bottom and end views), and the barb is its own part (exhaust_fitting)
    body = body.cut(_box(-80.0, 80.0, -5.0, BARB["wall"] - 0.02, 0.0, 52.0))
    # top-corner rounds along the measured edges (top face edge in plan, side face top edge in the side view)
    ys = [0.0, 4.21, 7.35, 20, 35, 50, 67.08, 80, Y_FC + 0.5]
    secs = []
    for y in ys:
        a = _interp(fc["top_edge_plan"], y)
        w = _interp(fc["side_plan"], y) if y >= 4.21 else 52.92
        zt = _interp(fc["top_line"], y)
        zs = _interp(fc["side_top_edge"], y)
        secs.append((y, _round_cut_section(a, w + 0.6, zt, zs)))
    cut = _loft(secs)
    body = body.cut(cq.Workplane().add(cut)).cut(cq.Workplane().add(_mirror_x(cut)))
    # exhaust-end grille: 3 columns x 10 rows of 5.45-wide slots, pitch 9.144 (exhaust end view)
    g = None
    for i in range(10):
        z = 72.64 + 9.1444 * i
        cols = [(0.0, 24.95)] + ([(-30.875, 24.31), (30.875, 24.31)] if 0 < i < 9 else [(-26.22, 15.0), (26.22, 15.0)])
        for x, ln in cols:
            s = _stadium(x, z, ln, 5.45, "XZ", (0, 3.0, 0), 3.5)
            g = s if g is None else g.union(s)
    body = body.cut(g)
    # tongue over the frame top (top view: Y 93.47 to 108.5, X +-11.8; side view: Z 170.35, rounding down at Y 107)
    tab = (cq.Workplane("XY", origin=(0, 0, 160.0)).center(0, 100.5).rect(23.6, 15.0).extrude(10.35)
           .edges("|Z and >Y").fillet(5.0).edges(">Z and >Y").fillet(3.0))
    body = body.union(tab.translate((0, 0, 0)))
    # oval finger recesses at the top front of each side (side view: Y 0.9 to 19.3, Z 136.4 to 147.6)
    for sx in (1, -1):
        ov = cq.Workplane("YZ", origin=(sx * 75, 0, 0)).center(9.6, 142.0).ellipse(9.6, 5.6).extrude(-sx * 9.0)
        body = body.cut(ov)
    return body


def frame(variant: str = "agilent") -> cq.Workplane:
    fr = PROF["frame"]
    (y1, a), (_, w1), (y0, w0) = fr["side_plan"]                # (207.78, 53.82), (207.78, 60.22), (93.47, 62.22)
    (_, zt0), (_, zt1), (_, zs) = fr["top_line"]               # 167.26 at Y 93.47, 165.27 at 207.78, side edge 158.87

    def sec(w, zt):
        pts = [(-w, PLATE["z1"]), (w, PLATE["z1"])]
        for i in range(9):                                      # +X elliptical round, side edge to top edge
            th = math.pi / 2 * i / 8
            pts.append((a + (w - a) * math.cos(th), zs + (zt - zs) * math.sin(th)))
        for i in range(9):
            th = math.pi / 2 * (1 - i / 8)
            pts.append((-a - (w - a) * math.cos(th), zs + (zt - zs) * math.sin(th)))
        return pts
    body = cq.Workplane().add(_loft([(Y_FC - 0.3, sec(w0, zt0)), (Y_RC + 0.01, sec(w1, zt1))]))

    for sx in (1, -1):
        body = body.cut(_box(sx * 46.0 if sx > 0 else -80.0, 80.0 if sx > 0 else -46.0, Y_FC - 1.0, Y_RC + 1.0, PLATE["z1"] - 1.0, 13.6))

    def side_x(y):
        return w0 + (w1 - w0) * (y - Y_FC) / (Y_RC - Y_FC)
    def d_outline(wp):
        return (wp.moveTo(104.6, 40.2).lineTo(162.0, 40.2).threePointArc((179.6, 94.12), (162.0, 148.0))
                .lineTo(104.6, 148.0).close())
    if variant != "varian":
        # Agilent units (2023 manual Figure 17 lower view, 2026 teardown video): the D is a flush panel, only its
        # seam shows, with a round cap over the bolt (item 14). Built on the +X side face, turned with its 1 deg
        # draft, then mirrored.
        tilt = math.degrees(math.atan2(w0 - w1, Y_RC - Y_FC))
        seam = (d_outline(cq.Workplane("YZ", origin=(w0 - 0.6, 0, 0))).offset2D(0.35).extrude(4.0)
                .cut(d_outline(cq.Workplane("YZ", origin=(w0 - 0.6, 0, 0))).offset2D(-0.35).extrude(4.0)))
        cap = (cq.Workplane("YZ", origin=(w0 - 1.0, 0, 0)).center(131.33, 94.12).circle(14.0 / 2).extrude(2.2)
               .faces(">X").edges().chamfer(0.5))
        seam = seam.rotate((w0, Y_FC, 0), (w0, Y_FC, 1), tilt)
        cap = cap.rotate((w0, Y_FC, 0), (w0, Y_FC, 1), tilt)
        for part, op in ((seam, "cut"), (cap, "union")):
            both = part.union(cq.Workplane().add(_mirror_x(part.val())))
            body = getattr(body, op)(both)
    # Varian units (drawing S5215, Figure 17 upper views): D windows with 11 fins and the hex head bolt, both sides
    depth = 5.0
    for sx in ((1, -1) if variant == "varian" else ()):
        xs = sx * side_x(140.0)
        win = d_outline(cq.Workplane("YZ", origin=(xs - sx * depth, 0, 0))).extrude(sx * 8.0)
        body = body.cut(win)
        for k in range(11):
            zc = 44.6 + 10.06 * k
            dy = math.sqrt(max(88.6 ** 2 - (zc - 94.12) ** 2, 0.0))
            fin = (cq.Workplane("YZ", origin=(xs - sx * depth - sx * 0.01, 0, 0)).center((105.5 + 91.0 + dy) / 2, zc)
                   .slot2D(91.0 + dy - 105.5 + 2.6, 2.6).extrude(sx * (depth - 0.05)))
            body = body.union(fin)
        bolt = (cq.Workplane("YZ", origin=(xs - sx * depth, 0, 0)).center(131.33, 94.12).circle(13.88 / 2).extrude(sx * 1.2)
                .union(cq.Workplane("YZ", origin=(xs - sx * (depth - 1.2), 0, 0)).center(131.33, 94.12)
                       .polygon(6, 10.0 / math.cos(math.pi / 6)).extrude(sx * (depth - 1.3))))
        body = body.union(bolt)
    # loop handle: 6.3 mm bar, grip at Y 162.28 rising 3.2 above the top, pivots near Y 200 (top and side views)
    path = (cq.Workplane("XY").moveTo(40.87, 196.5).lineTo(40.87, 162.28 + 7.6)
            .radiusArc((40.87 - 7.6, 162.28), 7.6).lineTo(-40.87 + 7.6, 162.28)
            .radiusArc((-40.87, 162.28 + 7.6), 7.6).lineTo(-40.87, 196.5))
    # finger well under the handle: one recess under the whole loop, floor at Z 158.7. The COLMAP points on the
    # label inside the loop sit 6.7 mm below the top (fit/views.json sfm_colmap.far_points); S5215's top view
    # draws only the wire's edges here, and the old model had channels under the wire alone.
    well = (cq.Workplane("XY", origin=(0, 0, WELL["floor"])).center(0, (WELL["y0"] + WELL["y1"]) / 2)
            .rect(2 * WELL["x"], WELL["y1"] - WELL["y0"]).extrude(12.0).edges("|Z").fillet(WELL["r"]))
    body = body.cut(well)
    bar = cq.Workplane("XZ", origin=(40.87, 196.5, 0)).center(0, 0).circle(3.15).sweep(path, transition="round")
    tilt = math.degrees(math.atan2(168.8 - 165.6, 196.5 - 162.28))
    bar = bar.translate((0, 0, 162.45)).rotate((0, 196.5, 162.45), (1, 196.5, 162.45), -tilt)
    pivots = None
    for x in (40.87, -40.87):   # pivot pins run into the well's side walls
        x0, x1 = (x - 4.0, WELL["x"] + 2.0) if x > 0 else (-WELL["x"] - 2.0, x + 4.0)
        pv = cq.Workplane("YZ", origin=(x0, 0, 0)).center(196.5, 162.45).circle(3.15).extrude(x1 - x0)
        pivots = pv if pivots is None else pivots.union(pv)
    body = body.union(bar).union(pivots)
    # NW16 inlet: 25.35 boss, 3/4 in. tube, KF16 flange (side and end views)
    ix, iy = INLET
    boss = cq.Workplane("XY", origin=(ix, iy, 164.0)).circle(25.35 / 2).extrude(169.77 - 164.0)
    kd = V.kf_flange_depth("KF16", 19.05)
    stub = cq.Workplane("XY", origin=(ix, iy, 169.7)).circle(19.05 / 2).extrude(H - kd - 169.7 + 0.02)
    flange = V.kf_flange("KF16", 19.05, 0.0).translate((ix, iy, H))
    body = body.union(boss).union(stub).union(flange)
    body = body.cut(cq.Workplane("XY", origin=(ix, iy, 160.0)).circle(8.0).extrude(H - 160.0 + 1))
    return body


def rear_cowl() -> cq.Workplane:
    rc = PROF["rear_cowl"]
    side = rc["side_yz"]
    body = _prism_x(side, -75, 75).intersect(_prism_z(rc["plan_yx"], 0, 185))
    w_pts = [(Y_RC, 59.7)] + [tuple(p) for p in rc["side_plan"]]
    a_pts = [(Y_RC, 53.3), (221.0, 53.0), (229.0, 55.4)] + [tuple(p) for p in rc["top_edge_plan"]]
    zu_pts = [(Y_RC, 158.87), (227.3, 158.37)] + [tuple(p) for p in rc["upper_chamfer_edge"]]
    zl_pts = ([(Y_RC, 29.33), (224.87, 29.77), (226.08, 31.37)] + [tuple(p) for p in rc["lower_scoop"]]
              + [tuple(p) for p in rc["lower_chamfer_edge"]][1:])
    b_pts = [(Y_RC, 46.62)] + [tuple(p) for p in rc["bottom_edge"]]
    ys = [Y_RC - 0.5, 215, 221, 225, 227.3, 229, 232, 235, 238, 241, 244, 246.5, 248.66, 251.05, 265, 280, 295,
          310, 325, 340, 353.8, 358.5]
    up, lo = [], []
    for y in ys:
        yc = min(max(y, Y_RC + 0.05), 357.4)
        zt = _poly_z_at(side, yc, top=True)
        zb = _poly_z_at(side, yc, top=False)
        wv, av = _interp(w_pts, y), _interp(a_pts, y)
        up.append((y, _chamfer_cut_section((av, zt), (wv + 0.3, _interp(zu_pts, y)))))
        lo.append((y, _lower_cut_section((wv + 0.3, _interp(zl_pts, y)), (_interp(b_pts, y), zb - 0.2))))
    for secs in (up, lo):
        cut = _loft(secs)
        body = body.cut(cq.Workplane().add(cut)).cut(cq.Workplane().add(_mirror_x(cut)))
    # top grille: 8 columns x 3 rows, pitch 9.143 along Y (top view); side rows follow the narrowing top face
    x_out = [45.0, 45.0, 44.98, 44.57, 42.67, 40.57, 38.17, 35.6]
    g = None
    for j in range(8):
        y = 256.53 + 9.143 * j
        zt = _poly_z_at(side, y, top=True)
        pieces = [(0.0, 25.15)] + [(s * (19.17 + x_out[j]) / 2, x_out[j] - 19.17) for s in (1, -1)]
        for x, ln in pieces:
            s = cq.Workplane("XY", origin=(0, 0, zt - 3.0)).center(x, y).slot2D(ln, 5.6, 0).extrude(20.0)
            g = s if g is None else g.union(s)
    body = body.cut(g)
    # power-end grille: 3 x 8 slots, pitch 9.145 in Z (power end view)
    g = None
    for i in range(8):
        z = 69.47 + 9.145 * i
        cols = [(0.0, 24.95)] + ([(-31.35, 24.3), (31.35, 24.3)] if 0 < i < 7 else [(-26.75, 15.05), (26.75, 15.05)])
        for x, ln in cols:
            s = _stadium(x, z, ln, 5.45, "XZ", (0, L_END + 1.0, 0), 4.5)
            g = s if g is None else g.union(s)
    body = body.cut(g)
    # IEC 320 C14 inlet and rocker switch in a recessed panel (power end view; side view: module face at 357.91)
    body = body.cut(cq.Workplane("XZ", origin=(0, L_END + 1.0, 0)).center(0, 32.15).rect(44.6, 43.1).extrude(7.0)
                    .edges("|Y").fillet(5.0))
    module = cq.Workplane("XZ", origin=(0, L, 0)).center(0, 29.8).rect(27.18, 31.2).extrude(8.0)   # +-13.59 (top view)
    c14 = (cq.Workplane("XZ", origin=(0, L + 0.01, 0)).polyline([(-12.25, 34.6), (12.25, 34.6), (12.25, 21.6),
           (8.25, 17.6), (-8.25, 17.6), (-12.25, 21.6)]).close().extrude(9.0))
    module = module.cut(c14)
    for px, pz in ((-7.0, 28.6), (7.0, 28.6), (0.0, 22.4)):
        module = module.union(cq.Workplane("XZ", origin=(0, L - 2.0, 0)).center(px, pz).rect(2.4, 4.0).extrude(5.0))
    module = module.cut(cq.Workplane("XZ", origin=(0, L + 0.01, 0)).center(0, 41.0).rect(26.0, 8.6).extrude(2.0))
    switch = (cq.Workplane("XZ", origin=(0, L - 0.3, 0)).center(-2.5, 41.0).rect(18.0, 6.4).extrude(2.0)
              .union(cq.Workplane("XZ", origin=(0, L - 0.3, 0)).center(8.6, 41.0).circle(1.6).extrude(2.0)))
    body = body.union(module).union(switch)
    # M5 screws: two on top in the scoops (top view), two low on the end face (power end view)
    for sx in (1, -1):
        y, x = 236.78, sx * 50.85
        zt = 155.07
        body = body.cut(cq.Workplane("XY", origin=(x, y, zt - 2.0)).circle(6.44 / 2 + 1.0).extrude(12))
        body = body.union(cq.Workplane("XY", origin=(x, y, zt - 4.5)).circle(4.2).extrude(2.5))
        body = body.cut(cq.Workplane("XZ", origin=(sx * 49.28, L_END + 1.0, 0)).center(0, 33.14).circle(4.6).extrude(4.0))
        body = body.union(cq.Workplane("XZ", origin=(sx * 49.28, L_END - 0.6, 0)).center(0, 33.14).circle(4.0).extrude(2.6))
    # hour meter on the -X side, low on the rear cowl (manual Figure 17 item 13, both Varian and Agilent units; not on
    # S5215): 42 x 28 bezel with a 26 x 12 LCD window on the lower face, which leans out 13 deg; its corners
    # back-projected from render B with the fitted camera land at Y 247 to 290, Z 13 to 45 (fit/views.json)
    hm = (cq.Workplane("YZ", origin=(-1.4, 0, 0)).rect(42.0, 28.0).extrude(6.0).edges("|X").fillet(2.0)
          .cut(cq.Workplane("YZ", origin=(-1.5, 0, 0)).rect(26.0, 12.0).extrude(0.7)))
    body = body.union(hm.rotate((0, 0, 0), (0, 1, 0), -13.1).translate((-51.4, 268.5, 29.5)))
    return body


def base_plate(x_off: float = 0.0) -> cq.Workplane:
    """x_off moves the plate with its slots, holes and feet along X (the cad_true variant)."""
    p = PLATE
    plate = (cq.Workplane("XY", origin=(0, (p["y0"] + p["y1"]) / 2, p["z0"])).rect(W, p["y1"] - p["y0"])
             .extrude(p["z1"] - p["z0"]).edges("|Z").fillet(p["r"]))
    for x in (-SLOTS["across"] / 2, SLOTS["across"] / 2):
        for y in (SLOTS["first"], SLOTS["first"] + SLOTS["along"]):
            plate = plate.cut(cq.Workplane("XY", origin=(x, y, p["z0"] - 1)).slot2D(SLOTS["l"], SLOTS["w"], 90).extrude(6))
    for y, x, d in PLATE_HOLES:
        plate = plate.cut(cq.Workplane("XY", origin=(x, y, p["z0"] - 1)).circle(d / 2).extrude(6))
    for y, x in FRAME_SCREWS:
        plate = plate.cut(cq.Workplane("XY", origin=(x, y, p["z0"] - 1)).circle(3.6).extrude(1.0 + 1.6))
    f = FEET
    for y in f["y"]:
        for x in (-f["x"], f["x"]):
            foot = (cq.Workplane("XY", origin=(x, y, 0)).circle(f["d_bot"] / 2).workplane(offset=f["h"])
                    .circle(f["d_top"] / 2).loft()
                    .union(cq.Workplane("XY", origin=(x, y, f["h"] - 0.01)).circle(f["d_top"] / 2)
                           .extrude(p["z0"] - f["h"] + 0.02)))
            plate = plate.union(foot)
    return plate.translate((x_off, 0, 0)) if x_off else plate


def exhaust_fitting(variant: str = "agilent") -> cq.Workplane:
    b = BARB
    z = EXHAUST_Z
    ext = EXHAUST_EXT.get(variant, 0.0)
    tip = b["tip"] - ext
    fit = cq.Workplane("XZ", origin=(0, b["wall"] + 0.5, 0)).center(0, z).circle(13.7 / 2).extrude(b["wall"] + 0.5 - b["hex_end"])
    fit = fit.union(cq.Workplane("XZ", origin=(0, b["hex_end"], 0)).center(0, z)
                    .polygon(6, b["hex_af"] / math.cos(math.pi / 6)).extrude(b["hex_end"] - b["shank_end"]))
    shank0 = b["shank_end"]
    if ext:                                                     # Agilent units: longer body ahead of the hex
        fit = fit.union(cq.Workplane("XZ", origin=(0, shank0, 0)).center(0, z).circle(11.5 / 2).extrude(ext))
        shank0 -= ext
    root = BARB_AGILENT["root"] if variant == "agilent" else b["root"]
    lead = BARB_AGILENT["lead_in"] if variant == "agilent" else 0.0
    y_r = tip + b["ridges"] * b["ridge_len"]
    fit = fit.union(cq.Workplane("XZ", origin=(0, shank0, 0)).center(0, z).circle(root / 2).extrude(shank0 - y_r))
    for k in range(b["ridges"]):
        y0 = tip + k * b["ridge_len"]
        ridge = (cq.Workplane("XZ", origin=(0, y0, 0)).center(0, z).circle(root / 2)
                 .workplane(offset=-b["ridge_len"]).circle(b["od"] / 2).loft())
        fit = fit.union(ridge)
    if lead:                                                    # plain lead-in ahead of the first ridge
        fit = fit.union(cq.Workplane("XZ", origin=(0, tip, 0)).center(0, z).circle(root / 2).extrude(lead))
    fit = fit.cut(cq.Workplane("XZ", origin=(0, b["wall"] + 1, 0)).center(0, z).circle(3.0)
                  .extrude(b["wall"] + 1 - (tip - lead) + 1))
    for sx in (1, -1):                                          # front cowl M5 screws (exhaust end view)
        fit = fit.union(cq.Workplane("XZ", origin=(0, 5.6, 0)).center(sx * 53.97, 141.74).circle(4.0).extrude(-2.5))
        fit = fit.union(cq.Workplane("XZ", origin=(0, b["wall"] + 0.01, 0)).center(sx * 53.97, 46.47).circle(4.0).extrude(-2.5)
                        .translate((0, 2.49, 0)))
    gb = (cq.Workplane("XY", origin=(0, 55.3, 170.0)).circle(11.2 / 2).extrude(172.6 - 170.0)
          .cut(cq.Workplane("XY", origin=(0, 55.3, 170.6)).polygon(6, 5.0 / math.cos(math.pi / 6)).extrude(3.0)))
    return fit.union(gb)


# Agilent's STEP (issue 48) has the base plate, its slots and holes 0.192 mm toward -X of the housing's center line
# (holes at X -63.692 and 63.308) and the front cowl's +X side drafted 2 deg out to X 70.039 over Y 67.233 to 93.625,
# Z 30.778 to 166.989; drawing S5215 centers the 5.50 in. plate. cad_true=True draws the file's (the fidelity check).
CAD_TRUE_PLATE_X = -0.192
CAD_TRUE_FLARE = dict(xy=((69.118, 67.233), (70.039, 93.625)), x_in=68.5, z=(30.778, 166.989))


def reconstruction(variant: str = "agilent", cad_true: bool = False) -> cq.Workplane:
    """variant "agilent" (default; current units: flush D panel with a bolt cap) or "varian" (drawing S5215: finned
    D windows with the hex head bolt). Everything else is common to both. cad_true: Agilent's STEP's offsets."""
    plate = base_plate(CAD_TRUE_PLATE_X if cad_true else 0.0)
    body = (front_cowl().union(frame(variant)).union(rear_cowl()).union(plate).union(exhaust_fitting(variant)))
    if cad_true:
        (xa, ya), (xb, yb) = CAD_TRUE_FLARE["xy"]
        z0, z1 = CAD_TRUE_FLARE["z"]
        xi = CAD_TRUE_FLARE["x_in"]
        flare = cq.Workplane("XY", origin=(0, 0, z0)).polyline([(xi, ya), (xa, ya), (xb, yb), (xi, yb)]).close().extrude(z1 - z0)
        body = body.union(flare)
    return body


def build(source: str = "auto", **kw):
    """(Workplane, source used): Agilent's model from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction fitted to drawing S5215."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    print(PN, used, round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2), round(bb.zmin, 2), round(bb.zmax, 2))

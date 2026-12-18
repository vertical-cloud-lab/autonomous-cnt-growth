#!/usr/bin/env python3
"""Finite-element model of the growth bench (Run 4): T-slot frame, deck, shelf, gas panel, stands, equipment.

    from bench_model import build, BenchParams
    m, info = build(BenchParams())          # core.Model and named nodes, masses and metadata

Geometry from out/geometry.json (geometry.py: the growth model's build() and the frame's layout()) and the
in-situ camera train (IF-20, docs/interfaces.md). Units: SI (m, N, kg). Coordinates are the growth model's
(origin at the cell center, +X along the gas flow, -Y toward the robot, +Z up), converted from mm.

What is modeled and how (each choice with its basis; "agent-proposed" where no source exists yet):
  - Rails: McMaster 5537T902 as Timoshenko beams with the section from sections.py (A, I, J, shear areas;
    within 0.12 % of the maker's cached model), 6560-T6 taken as 6061-T6 (E 68.9 GPa).
  - Rail-to-leg and cross-rail joints: one 5537T536 open gusset bracket under each rail end (groups/frame.py),
    modeled as a zero-length 6-DOF spring at the leg face: rotation in the bracket's plane k_theta (the
    deciding, uncertain number: BenchParams.k_joint, swept in the uncertainty runs), the other two rotations
    k_theta * k_joint_other, translations k_joint_t.
  - Legs on 5537T983 leveling mounts: an M8 steel stem (beam) to the swivel, pinned there (7.5 deg swivel), and
    the rubber pad as springs to the floor (vertical k_pad_v, horizontal k_pad_h). Floor rigid.
  - Deck (1/2 in.), shelf (1/4 in.), gas panel (1/4 in.) and camera shelf (1/2 in.) 6061 plates: MITC4 shells at
    mid-plane. Plate to rail: at every plate node on a rail line a stiff spring in the normal direction
    (bearing on the 30 mm face, preloaded by gravity and the screws); in-plane springs only at the screws
    (k_screw_shear). conn="composite" ties all three translations along the whole rail line (upper bound).
  - Equipment as rigid bodies (mass and inertia at the center of mass; masses from geometry.json):
    the cell and everything it carries on the two stand tops; the furnace with its platform on the deck at its
    four feet; the pump on its four feet (rubber, k_pump_foot) on the shelf; the heater supply and DAQ on the
    shelf; the controls enclosure on its two hanger rails; the MFCs and valves on the gas panel.
  - Camera train (IF-20): BA2 base, PH6 post holder (6061, 25 mm dia, 12.8 mm bore) with the TR6 stainless post
    (12.7 mm dia) 77.5 mm inside it, lens clamp, Edmund 62-932 lens (432 g) and Alvium camera (60 g) as a
    rigid body at the post top; the screw joints BA2-shelf and PH6-BA2 as rotational springs (k_post_joint).
Not modeled: holes other than the stage hole, the quartz tube's stiffness (it is free in the furnace's 26 mm
liner channel), cables and gas lines, the enclosure around the bench, contact nonlinearity (gaps opening).
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, asdict
from pathlib import Path

import numpy as np

import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "fe"))
import core  # noqa: E402

GEO = json.loads((HERE / "out" / "geometry.json").read_text())
SEC = json.loads((HERE / "out" / "section_5537T902.json").read_text())

AL = core.Material(68.9e9, 0.33, 2700.0, "6061-T6")
STEEL = core.Material(200e9, 0.29, 7900.0, "steel")
SS303 = core.Material(193e9, 0.29, 8000.0, "303 stainless")
RAIL = core.BeamSection(SEC["A"] * 1e-6, SEC["Ixx"] * 1e-12, SEC["Iyy"] * 1e-12, SEC["J"] * 1e-12,
                        SEC["As_x"] * 1e-6, SEC["As_y"] * 1e-6, 0.015, 0.015, "5537T902")
MM = 1e-3
# 30 x 60 class rail (agent estimate: two 5537T902 sections stacked vertically, centroids 15 mm off the axis):
# Iz (about the horizontal local z; local y is vertical for vref (0, 0, 1)) 2 (I0 + A0 15^2), Iy 2 I0, J four times
_A0, _I0 = SEC["A"] * 1e-6, SEC["Ixx"] * 1e-12
RAIL60 = core.BeamSection(2 * _A0, 2 * _I0, 2 * (_I0 + _A0 * 0.015 ** 2), 4 * SEC["J"] * 1e-12,
                          2 * SEC["As_x"] * 1e-6, 2 * SEC["As_y"] * 1e-6, 0.030, 0.015, "30x60 (estimate)")
# controls enclosure feet: Saginaw SCE-16H1208LP mounting feet on 9.50 in. (across, x) x 17.19 in. (up, z) centers
# (groups/controls.py); the box hangs centered at x = -830 mm (controls.ENCL), so its feet sit at x = -830 +- 120.65
X_CTRL_FEET = (-830.0 - 120.65, -830.0 + 120.65)


@dataclass
class BenchParams:
    h: float = 30.0                 # target plate mesh size (mm); the rail beams take the plate grid lines
    k_joint: float = 3.5e3          # N m/rad, bracket joint rotation in its plane: 3.5 nominal, swept 0.5 to 20 and
                                    #   rigid (literature/findings_A.md 4.2: Kopets et al. 2022 Table 2, 3.7; Golewski and
                                    #   Sadowski 2019 FE, 3.66; Kopets' measured brackets back-calculate to 0.15 to 0.64)
    k_joint_other: float = 0.3      # fraction of k_joint for the out-of-plane rotation and torsion (agent-proposed)
    k_joint_t: float = 2.0e7        # N/m, joint translations (agent-proposed)
    k_pad_v: float = 5.0e6          # N/m per leveling mount, vertical (rubber pad 25 mm dia x 3 mm: Ec ~30 MPa)
    k_pad_h: float = 2.0e5          # N/m per leveling mount, horizontal (pad shear, G ~1 MPa) (agent-proposed)
    swivel: str = "pinned"          # 'pinned' (7.5 deg swivel) or 'fixed' (friction-locked; bound)
    conn: str = "bearing"           # plate-to-rail: 'bearing' (normal everywhere, shear at screws) or 'composite'
    k_bear: float = 2.0e8           # N/m per plate node on a rail line, normal (agent-proposed: stiff)
    k_screw_shear: float = 1.0e7    # N/m per screw, in-plane (agent-proposed: M6 in a T-nut, friction-grip)
    k_pump_foot: float = 2.0e5      # N/m per pump foot, vertical (rubber foot, agent-proposed); horizontal 1/3 of it
    k_post_joint: float = 2.0e3     # N m/rad, BA2-to-shelf and PH6-to-BA2 single-screw joints (agent-proposed)
    pump_on: str = "shelf"          # 'shelf' (as designed) or 'floor' (isolated: its mass leaves the bench)
    brace: tuple = ()               # bracing options for the design study (see _bracing): bay diagonals 'diag_back_right',
                                    #   'diag_back_left', 'diag_front_left', 'diag_front_right', 'diag_end_left',
                                    #   'diag_end_right', 'diag_mid' (groups: 'x_back', 'x_front', 'x_both', 'y_ends',
                                    #   'y_all'); knee braces 'knee_top', 'knee_shelf'; gas panel post knee 'gas_knee'
    knee_a: float = 150.0           # mm, knee brace legs: distance from the joint along the leg and along the rail
    k_brace_end: float = 2.0e7      # N/m, axial stiffness of each bolted brace end (two M6 T-nuts; agent-proposed,
                                    #   the same as k_joint_t)
    base: str = "leveling"          # 'leveling' (5537T983 swivel mounts on rubber pads, as designed) or 'anchored'
                                    #   (floor-mount base plates bolted to the slab: the seismic restraint option)
    k_anchor_rot: float = 2.0e4     # N m/rad per anchored base plate about each horizontal axis (agent-proposed)
    camera_post: str = "TR6"        # 'TR6' (Ø1/2 in. post in a PH6 holder on a BA2, IF-20 as designed) or 'pedestal'
                                    #   (Ø1 in. 303 stainless pedestal post, 152 mm, clamped to the camera shelf)
    camera_mount: str = "deck"      # 'deck' (camera shelf bolted to the deck, as designed) or 'cell' (the post's base
                                    #   carried by a stiff bracket from the cell stands, so camera and cell move together;
                                    #   the bracket taken as rigid: an upper bound on the benefit)
    cam_bracket_k: tuple = ()       # camera_mount 'cell' only: () rigid bracket; or (k_trans N/m, k_rot N m/rad) of the
                                    #   bracket between the cell and the camera shelf, as one 6-DOF spring at the shelf's
                                    #   center (agent-proposed sweep in cam_bracket.py)
    furnace_scale: float = 1.0      # multiplies the furnace mass (geometry.json has 35 kg; 18/35 is the manual's value)
    stand_rail: str = ""            # '' (as designed), '30x30' or '30x60': extra top-ring cross rails right under the two
                                    #   cell stands (x = +-104.8), to carry the stands' base moments straight into the frame
    camera: bool = True
    hole_stage: bool = True


def P(*xyz):
    return tuple(v * MM for v in xyz)


def part(name):
    for q in GEO["parts"]:
        if q["name"] == name:
            return q
    raise KeyError(name)


def rigid_body(parts):
    """Mass, center of mass (mm) and inertia tensor about it (kg m2) of a set of parts, each as a solid box of
    its bounding box (the CAD's center of mass, the box's own inertia)."""
    M = sum(q["mass_kg"] or 0 for q in parts)
    c = np.zeros(3)
    for q in parts:
        c += (q["mass_kg"] or 0) * np.asarray(q["com_mm"])
    c /= M
    I = np.zeros((3, 3))
    for q in parts:
        m = q["mass_kg"] or 0
        b = q["bbox_mm"]
        dx, dy, dz = (b[1] - b[0]) * MM, (b[3] - b[2]) * MM, (b[5] - b[4]) * MM
        Ib = m / 12 * np.diag([dy ** 2 + dz ** 2, dx ** 2 + dz ** 2, dx ** 2 + dy ** 2])
        # envelopes of open assemblies overstate the box: use half of it (agent-proposed)
        Ib *= 0.5
        r = (np.asarray(q["com_mm"]) - c) * MM
        I += Ib + m * (np.dot(r, r) * np.eye(3) - np.outer(r, r))
    return M, c, I


class Bench:
    """Builder state: the model, named nodes and bookkeeping."""

    def __init__(self, p: BenchParams):
        self.p = p
        self.m = core.Model()
        self.info = dict(nodes={}, groups={}, bodies={}, params=asdict(p))
        self.slaves = set()

    def node(self, xyz_mm, tag=None):
        n = self.m.node(*P(*xyz_mm))
        if tag:
            self.info["nodes"][tag] = n
        return n

    def link(self, s, mst, dofs="all"):
        assert s not in self.slaves, f"node {s} already a slave"
        self.slaves.add(s)
        self.m.link(s, mst, dofs)

    def beam_line(self, pts_mm, mat, sec, vref, tag):
        ns = [self.node(q) for q in pts_mm]
        for a, b in zip(ns[:-1], ns[1:]):
            self.m.beam(a, b, mat, sec, vref, tag)
        return ns


def joint_spring(B: Bench, rail_end, anchor, axis, plane_normal, p: BenchParams, tag):
    """Bracket joint: spring between the rail end node and a node rigidly tied to the anchor (leg or rail), in
    local axes (rail axis, in-plane normal, bracket-plane normal)."""
    j = B.m.node(*B.m.X[rail_end])
    B.link(j, anchor)
    e1 = np.asarray(axis, float) / np.linalg.norm(axis)
    e3 = np.asarray(plane_normal, float) / np.linalg.norm(plane_normal)
    e2 = np.cross(e3, e1)
    R = np.vstack([e1, e2, e3])
    kt, kr, ko = p.k_joint_t, p.k_joint, p.k_joint * p.k_joint_other
    # local DOFs: translations along e1, e2, e3; rotations about e1 (torsion), e2 (out of plane), e3 (in plane)
    B.m.spring(rail_end, j, [kt, kt, kt, ko, ko, kr], R, tag)


def build(p: BenchParams = BenchParams()):
    B = Bench(p)
    m = B.m
    G = GEO["params"]
    F = GEO["frame"]
    s = F["s"]
    h = s / 2
    z_deck, deck_t = G["z_deck"], G["deck_t"]
    zd0 = z_deck - deck_t
    z_floor = zd0 - G["leg_h"]
    z_leg0 = z_floor + 32.5                         # rail end above the floor (5537T983 at its 5.5 mm gap)
    z_sw = z_floor + 14.5                           # swivel center (drawing: cone and collar 13.5 to 15.5 mm)
    zt = zd0 - h                                    # top ring rail axis
    zs = G["shelf_z"] - h                           # shelf ring rail axis
    xs = [G["deck_x0"] + h, F["x_mid"], G["deck_x1"] - h]
    ys = [-(G["deck_y"] - h), G["deck_y"] - h]
    xc_top = list(F["x_cross"])
    xc_sh = list(F["x_cross_shelf"])
    x_seam = F["x_seam"]
    hmax = p.h

    # ------------------------------------------------------------------ plate grids (deck, shelf) and key points
    def scaled(q, f):
        q = dict(q)
        q["mass_kg"] = (q["mass_kg"] or 0) * f
        return q
    furn = rigid_body([scaled(part(n), p.furnace_scale) for n in ("furnace", "furnace_chamber", "furnace_lid")] +
                      [part(n) for n in ("furnace_riser", "furnace_shims")])
    rp = np.asarray(F["riser_posts"])
    rx0, rx1 = rp[:, 0].min() - 20.0, rp[:, 0].max() + 20.0
    ry0, ry1 = rp[:, 1].min() - 20.0, rp[:, 1].max() + 20.0
    feet_f = [(x, y) for x in (rx0 + 26.0, rx1 - 26.0) for y in (ry0 + 26.0, ry1 - 26.0)]
    c45 = G["cross_c2f"]
    if p.stand_rail:
        xc_top = sorted(xc_top + [-c45, c45])
    stand_scr = [(sg * c45 + dx, dy) for sg in (1, -1) for dx in (-12.7, 12.7) for dy in (-35.0, 35.0)]
    post_x = (F["panel_x"][0] + h, F["panel_x"][1] - h)
    # screw points on the top-ring slots (groups/frame.py _plate_screw_points, same rules)
    def screw_points(xlist, avoid):
        pts = []
        xl = sorted(xlist)
        for y in ys:
            for x0, x1 in zip(xl[:-1], xl[1:]):
                if x1 - x0 < 200:
                    continue
                for fr in (0.2, 0.5, 0.8):
                    pts.append((round(x0 + fr * (x1 - x0), 1), y))
        for x in xl:
            for y in (-135.0, 135.0):
                pts.append((x, y))
        return [q for q in pts if not any(b[0] <= q[0] <= b[1] and b[2] <= q[1] <= b[3] for b in avoid)]
    post_y = G["deck_y"] - h
    avoid_deck = [(px - h - 32, px + h + 32, post_y - h - 32, post_y + h + 1) for px in post_x]
    avoid_deck.append((rx0 - 8, rx1 + 8, ry0 - 8, ry1 + 8))
    deck_scr = screw_points(xs + xc_top, avoid_deck)
    shelf_scr = screw_points(xs + xc_sh, [])
    # camera shelf (IF-20): x -60..60, y 180..365.5 on the deck, four 1/4-20 screws over y 180..300 (agent-proposed
    # at x +-40, y 200 and 280)
    cam_scr = [(-40.0, 200.0), (40.0, 200.0), (-40.0, 280.0), (40.0, 280.0)] if p.camera else []
    # pump feet (cad/library/agilent/IDP3B01: feet at Y +-111.48... X +-244.83/2 in its frame; the pump is turned so
    # its long axis runs along the growth model's Y): the footprint from the CAD box
    pb = part("pump")["bbox_mm"]
    pcx, pcy = (pb[0] + pb[1]) / 2, (pb[2] + pb[3]) / 2
    feet_p = [(pcx + dx, pcy + dy) for dx in (-111.48 / 2, 111.48 / 2) for dy in (-244.83 / 2, 244.83 / 2)]
    hs = part("heater_supply")["bbox_mm"]
    feet_hs = [(x, y) for x in (hs[0] + 15, hs[1] - 15) for y in (hs[2] + 30, hs[3] - 30)]

    def lines(lo, hi, extra):
        pts = [lo, hi] + [v for v in extra if lo < v < hi]
        return core.refine_lines(pts, hmax)

    knee = [b for b in p.brace if b.startswith("knee")]
    kx = [x + sg * p.knee_a for x in xs for sg in (-1, 1)] if knee else []
    ky = [y + sg * p.knee_a for y in ys for sg in (-1, 1)] if knee else []
    deck_x_pts = kx + xs + xc_top + [x_seam, G["deck_x0"], G["deck_x1"]] + [q[0] for q in deck_scr] + \
        [q[0] for q in stand_scr] + [q[0] for q in feet_f] + list(post_x) + [-60.0, 60.0] + [q[0] for q in cam_scr] + [0.0]
    gk = [225.0] if "gas_knee" in p.brace else []
    deck_y_pts = gk + ky + ys + [-G["deck_y"], G["deck_y"], -135.0, 135.0, 0.0] + [q[1] for q in stand_scr] + \
        [q[1] for q in feet_f] + [180.0] + [q[1] for q in cam_scr]
    shelf_x_pts = kx + xs + xc_sh + [x_seam, G["deck_x0"], G["deck_x1"]] + [q[0] for q in shelf_scr] + \
        [q[0] for q in feet_p] + [q[0] for q in feet_hs]
    shelf_y_pts = ky + ys + [-G["deck_y"], G["deck_y"], -135.0, 135.0, 0.0] + [q[1] for q in feet_p] + [q[1] for q in feet_hs]

    z_dm = z_deck - deck_t / 2                      # deck mid-plane
    t_sh = F["plate_t_shelf"]
    z_sm = G["shelf_z"] + t_sh / 2                  # shelf mid-plane

    def plate(x0, x1, y0, y1, z, t, xpts, ypts, tag, hole=None):
        xg = lines(x0, x1, xpts)
        yg = lines(y0, y1, ypts)
        grid = {}
        for x in xg:
            for y in yg:
                grid[(round(x, 3), round(y, 3))] = B.node((x, y, z))
        for i in range(len(xg) - 1):
            for j in range(len(yg) - 1):
                cx, cy = (xg[i] + xg[i + 1]) / 2, (yg[j] + yg[j + 1]) / 2
                if hole and math.hypot(cx - hole[0], cy - hole[1]) < hole[2]:
                    continue
                n = [grid[(round(xg[a], 3), round(yg[b], 3))] for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                m.shell(*n, AL, t * MM, tag)
        B.info["groups"].setdefault(tag, []).extend(grid.values())
        return grid, xg, yg

    hole = (0.0, 0.0, 75.0) if p.hole_stage else None
    deckL = plate(G["deck_x0"], x_seam, -G["deck_y"], G["deck_y"], z_dm, deck_t, deck_x_pts, deck_y_pts, "deck")
    deckR = plate(x_seam, G["deck_x1"], -G["deck_y"], G["deck_y"], z_dm, deck_t, deck_x_pts, deck_y_pts, "deck", hole)
    shelfL = plate(G["deck_x0"], x_seam, -G["deck_y"], G["deck_y"], z_sm, t_sh, shelf_x_pts, shelf_y_pts, "shelf")
    shelfR = plate(x_seam, G["deck_x1"], -G["deck_y"], G["deck_y"], z_sm, t_sh, shelf_x_pts, shelf_y_pts, "shelf")

    def at(gridset, x, y, tol=1.0):
        best, bd = None, 1e9
        for g in gridset:
            for (gx, gy), n in g[0].items():
                d = math.hypot(gx - x, gy - y)
                if d < bd:
                    best, bd = n, d
        if bd > tol:
            raise ValueError(f"no plate node within {tol} mm of ({x}, {y}): nearest {bd:.2f}")
        return best

    # ------------------------------------------------------------------ legs, feet, rings
    vz = (1, 0, 0)       # reference vector for vertical members
    legs = {}
    for x in xs:
        for y in ys:
            zl = sorted(set([z_leg0, zs, zt, zd0]))
            zl = list(core.refine_lines(zl, hmax * 2))
            ns = B.beam_line([(x, y, z) for z in zl], AL, RAIL, vz, "leg")
            legs[(x, y)] = dict(z=zl, n=ns)
            # stem and foot
            nf = B.node((x, y, z_sw), tag=f"foot_{x:.0f}_{y:.0f}")
            if p.base == "anchored":
                # floor-mount base plate under the rail end (no stem, no swivel), anchored to the slab
                m.beam(nf, ns[0], AL, RAIL, vz, "stem")
                m.spring(nf, None, [1e8, 1e8, 1e9, p.k_anchor_rot, p.k_anchor_rot, 0], tag="pad")
            else:
                stem = core.circ_section(6.8 * MM)
                m.beam(nf, ns[0], STEEL, stem, vz, "stem")
                m.spring(nf, None, [p.k_pad_h, p.k_pad_h, p.k_pad_v,
                                    *((0, 0, 0) if p.swivel == "pinned" else (1e6, 1e6, 0))], tag="pad")
            m.fix(nf, (5,))                       # the stem cannot spin about its axis (pad friction)
            B.info["nodes"][f"leg_top_{x:.0f}_{y:.0f}"] = ns[-1]

    def leg_node(x, y, z):
        L = legs[(x, y)]
        return L["n"][int(np.argmin([abs(v - z) for v in L["z"]]))]

    def ring(zc, xcross, plate_sets, tag, zplate):
        """X rails, Y rails at the leg lines, cross rails; returns rail node lookups by (x, y)."""
        rail_nodes = {}
        gx = sorted(set(round(k[0], 3) for g in plate_sets for k in g[0]))
        gy = sorted(set(round(k[1], 3) for g in plate_sets for k in g[0]))
        for y in ys:
            for x0, x1 in zip(xs[:-1], xs[1:]):
                pts = [x0 + h] + [v for v in gx if x0 + h < v < x1 - h] + [x1 - h]
                ns = B.beam_line([(v, y, zc) for v in pts], AL, RAIL, (0, 0, 1), f"{tag}_x")
                for v, n in zip(pts, ns):
                    rail_nodes[(round(v, 3), y)] = n
                joint_spring(B, ns[0], leg_node(x0, y, zc), (1, 0, 0), (0, 1, 0), p, f"{tag}_joint")
                joint_spring(B, ns[-1], leg_node(x1, y, zc), (-1, 0, 0), (0, 1, 0), p, f"{tag}_joint")
        for x in xs + list(xcross):
            y0, y1 = ys[0] + h, ys[1] - h
            pts = [y0] + [v for v in gy if y0 < v < y1] + [y1]
            sec_y = RAIL
            if tag == "top" and p.stand_rail and abs(abs(x) - c45) < 1e-6:
                sec_y = RAIL if p.stand_rail == "30x30" else RAIL60
            ns = B.beam_line([(x, v, zc) for v in pts], AL, sec_y, (0, 0, 1), f"{tag}_y")
            for v, n in zip(pts, ns):
                rail_nodes[(x, round(v, 3))] = n
            for end, yy, d in ((ns[0], ys[0], (0, 1, 0)), (ns[-1], ys[1], (0, -1, 0))):
                if x in xs:
                    anchor = leg_node(x, yy, zc)
                else:
                    anchor = rail_nodes.get((round(x, 3), yy))
                    if anchor is None:
                        raise ValueError(f"cross rail at x={x} has no X-rail node at y={yy}")
                joint_spring(B, end, anchor, d, (1, 0, 0), p, f"{tag}_joint")
        return rail_nodes

    top = ring(zt, xc_top, [deckL, deckR], "top", z_dm)
    shelf = ring(zs, xc_sh, [shelfL, shelfR], "shelf", z_sm)

    # ------------------------------------------------------------------ plates onto rails and leg tops
    def connect(plate_sets, rails, screws, zrail, zplate, tag):
        n_bear = n_scr = 0
        scr = set((round(a, 1), round(b, 1)) for a, b in screws)
        for g in plate_sets:
            for (x, y), pn in g[0].items():
                rn = rails.get((round(x, 3), round(y, 3)))
                if rn is None:
                    continue
                j = m.node(x * MM, y * MM, zplate * MM)
                B.link(j, rn)
                is_scr = (round(x, 1), round(y, 1)) in scr
                if p.conn == "composite":
                    k = [p.k_bear, p.k_bear, p.k_bear, 0, 0, 0]
                else:
                    ks = p.k_screw_shear if is_scr else 0.0
                    k = [ks, ks, p.k_bear, 0, 0, 0]
                m.spring(pn, j, k, tag=tag)
                n_bear += 1
                n_scr += is_scr
        return n_bear, n_scr

    nb_d, ns_d = connect([deckL, deckR], top, deck_scr, zt, z_dm, "deck_conn")
    nb_s, ns_s = connect([shelfL, shelfR], shelf, shelf_scr, zs, z_sm, "shelf_conn")
    # deck rests on the six leg tops (rail end faces)
    for (x, y), L in legs.items():
        pn = at([deckL, deckR], x, y)
        m.spring(pn, L["n"][-1], [0, 0, p.k_bear, 0, 0, 0], tag="deck_on_leg")
    B.info["connections"] = dict(deck_bearing=nb_d, deck_screws=ns_d, deck_screws_layout=len(deck_scr),
                                 shelf_bearing=nb_s, shelf_screws=ns_s, shelf_screws_layout=len(shelf_scr))

    # ------------------------------------------------------------------ cell stands and the cell
    zc_stand_top = -h * 0 + (-G["cf45_od"] / 2)     # cradle bottom = flange bottom (z = -57.15)
    stand_sec = core.rect_section(F["stand_w"] * MM, F["stand_d"] * MM)  # local y = global x (vref (1,0,0))
    stand_tops = []
    for sg in (1, -1):
        xc = sg * c45
        ns = B.beam_line([(xc, 0.0, z_deck), (xc, 0.0, (z_deck + zc_stand_top) / 2), (xc, 0.0, zc_stand_top)],
                         AL, stand_sec, (1, 0, 0), "stand")
        base = ns[0]
        for (x, y) in stand_scr:
            if abs(x - xc) < 30:
                pn = at([deckR], x, y)
                B.link(pn, base)                    # 4 M6 screws clamp the 50.8 x 101.6 mm base to the deck
        stand_tops.append(ns[-1])
    cell_names = [q["name"] for q in GEO["parts"] if q["support"] in ("cell_stands", "exhaust_drop") and q["mass_kg"]]
    Mc, cc, Ic = rigid_body([part(n) for n in cell_names])
    ncell = B.node(tuple(cc), tag="cell_com")
    m.mass(ncell, Mc, Ic, "cell")
    for st in stand_tops:
        B.link(st, ncell)
    B.info["bodies"]["cell"] = dict(mass=Mc, com_mm=cc.tolist(), parts=len(cell_names))
    # points of interest on the cell (slaves of its center of mass)
    for tag, xyz in (("substrate", (0.0, 4.0, -10.0)), ("viewport", (0.0, 113.0, 0.0)), ("top_port", (0.0, 0.0, 254.0)),
                     ("gate_face", (0.0, -284.3, 0.0)), ("tube_seal", (-184.3, 0.0, 0.0))):
        n = B.node(xyz, tag=tag)
        B.link(n, ncell)

    # ------------------------------------------------------------------ furnace and platform on the deck
    nf = B.node(tuple(furn[1]), tag="furnace_com")
    m.mass(nf, furn[0], furn[2], "furnace")
    for (x, y) in feet_f:
        pn = at([deckL], x, y)
        B.link(pn, nf, "trans")
    # the furnace's tube bore at its cell-side end cap (for the quartz tube check): x of the end cap from the CAD box
    fb = part("furnace_chamber")["bbox_mm"]
    nb = B.node((fb[1], 0.0, 0.0), tag="furnace_bore_cell_end")
    B.link(nb, nf)
    B.info["bodies"]["furnace"] = dict(mass=furn[0], com_mm=furn[1].tolist())

    # ------------------------------------------------------------------ pump on the shelf (rubber feet) or on the floor
    pump = part("pump")
    if p.pump_on == "shelf":
        Mp, cp, Ip = rigid_body([pump])
        npump = B.node(tuple(cp), tag="pump_com")
        m.mass(npump, Mp, Ip, "pump")
        kf = p.k_pump_foot
        for (x, y) in feet_p:
            pn = at([shelfR], x, y)
            fn = B.node((x, y, G["shelf_z"] + t_sh))
            B.link(fn, npump)
            m.spring(fn, pn, [kf / 3, kf / 3, kf, 0, 0, 0], tag="pump_foot")
        B.info["bodies"]["pump"] = dict(mass=Mp, com_mm=cp.tolist())
    # heater supply and DAQ on the shelf (rubber legs: tied in translation)
    Ms, cs, Is = rigid_body([part("heater_supply"), part("daq")])
    nhs = B.node(tuple(cs), tag="heater_supply_com")
    m.mass(nhs, Ms, Is, "heater_supply")
    for (x, y) in feet_hs:
        B.link(at([shelfR], x, y), nhs, "trans")

    # ------------------------------------------------------------------ controls enclosure on its hanger rails
    ch = part("controls_hangers")["bbox_mm"]
    zh = [ch[4] + h, ch[5] - h]                    # the two hanger rails' axes
    yh = 285.0
    hang = {}
    for zz in zh:
        x0, x1 = xs[0] + h, xs[1] - h
        pts = core.refine_lines([x0, x1, *X_CTRL_FEET], hmax * 2)
        ns = B.beam_line([(v, yh, zz) for v in pts], AL, RAIL, (0, 1, 0), "hanger")
        joint_spring(B, ns[0], _leg_at(B, legs, xs[0], yh, zz, hmax), (1, 0, 0), (0, 1, 0), p, "hanger_joint")
        joint_spring(B, ns[-1], _leg_at(B, legs, xs[1], yh, zz, hmax), (-1, 0, 0), (0, 1, 0), p, "hanger_joint")
        for v, n in zip(pts, ns):
            hang[(round(v, 1), zz)] = n
    ctrl = [q for q in GEO["parts"] if q["support"] == "controls_hangers" and q["mass_kg"]]
    Mk, ck, Ik = rigid_body(ctrl)
    nk = B.node(tuple(ck), tag="controls_com")
    m.mass(nk, Mk, Ik, "controls")
    for zz in zh:
        for xx in X_CTRL_FEET:
            rn = hang[(round(xx, 1), zz)]
            j = m.node(xx * MM, 270.0 * MM, zz * MM)
            B.link(j, nk)
            m.spring(j, rn, [5e6, 5e6, 5e6, 0, 0, 0], tag="controls_feet")  # M6 into T-nuts through the steel feet
    B.info["bodies"]["controls"] = dict(mass=Mk, com_mm=ck.tolist())

    # ------------------------------------------------------------------ gas panel: posts on the deck, plate behind
    zp1 = F["panel_top"]
    gp_x = core.refine_lines([F["panel_x"][0], F["panel_x"][1], *post_x, -900.0, -655.0, -410.0], hmax)
    gp_z = core.refine_lines([zd0 - s, zp1, zt, -150.0, 0.0, 150.0, z_deck], hmax)
    y_gp = G["deck_y"] + F["plate_t_panel"] / 2
    gpg = {}
    for x in gp_x:
        for z in gp_z:
            gpg[(round(x, 3), round(z, 3))] = B.node((x, y_gp, z))
    for i in range(len(gp_x) - 1):
        for j in range(len(gp_z) - 1):
            n = [gpg[(round(gp_x[a], 3), round(gp_z[b], 3))] for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            m.shell(*n, AL, F["plate_t_panel"] * MM, "gas_panel")
    B.info["groups"]["gas_panel"] = list(gpg.values())
    posts = {}
    for px in post_x:
        zl = [z_deck] + [v for v in gp_z if z_deck < v < zp1] + [zp1]
        ns = B.beam_line([(px, post_y, v) for v in zl], AL, RAIL, (1, 0, 0), "gas_post")
        posts[px] = dict(z=zl, n=ns)
        # two brackets into tapped deck holes (front and inner side): base spring to the deck node under the post
        pn = at([deckL], px, post_y, tol=16.0)
        k = p.k_joint * 2
        m.spring(ns[0], pn, [p.k_joint_t, p.k_joint_t, p.k_joint_t, k, k, k * p.k_joint_other], tag="post_base")
        for zz in (-150.0, 0.0, 150.0):
            j = m.node(px * MM, y_gp * MM, zz * MM)
            B.link(j, ns[int(np.argmin([abs(v - zz) for v in zl]))])
            m.spring(gpg[(round(px, 3), round(zz, 3))], j, [5e6, 5e6, 5e6, 0, 0, 0], tag="panel_screw")
    for xx in (-900.0, -655.0, -410.0):
        rn = top.get((round(xx, 3), ys[1]))
        if rn is None:
            rn = min(((k_, v) for k_, v in top.items() if k_[1] == ys[1]), key=lambda kv: abs(kv[0][0] - xx))[1]
        j = m.node(xx * MM, y_gp * MM, zt * MM)
        B.link(j, rn)
        m.spring(gpg[(round(xx, 3), round(zt, 3))], j, [5e6, 5e6, 5e6, 0, 0, 0], tag="panel_screw")
    if "gas_knee" in p.brace:
        # knee braces at the two gas panel posts, in the YZ plane, forward over the deck: the left post's runs 150 mm
        # down and 150 mm forward (to y = 135); the right post's is steep (150 down, 60 forward to y = 225) to stay
        # behind the furnace (its back face at y = 208)
        for px, dy in ((post_x[0], 150.0), (post_x[1], 60.0)):
            P_ = posts[px]
            ln = P_["n"][int(np.argmin([abs(v - (z_deck + 150.0)) for v in P_["z"]]))]
            dn = at([deckL], px, post_y - dy, tol=1.0)
            _axial_member(B, p, ln, dn, "knee")
    gas = [q for q in GEO["parts"] if q["support"] == "gas_panel" and q["mass_kg"]]
    used = set()
    for q in gas:
        c = q["com_mm"]
        # nearest two panel nodes at the component's x, z (its screws), rigidly carried (translations)
        cand = sorted(gpg.items(), key=lambda kv: math.hypot(kv[0][0] - c[0], kv[0][1] - c[2]))
        att = [n for _, n in cand if n not in used][:2]
        Mq, cq_, Iq = rigid_body([q])
        nq = B.node(tuple(c))
        m.mass(nq, Mq, Iq, "gas_item")
        for k_, n in enumerate(att):
            used.add(n)
            B.link(n, nq, "all" if k_ == 0 else "trans")
    B.info["bodies"]["gas_panel_items"] = dict(mass=sum(q["mass_kg"] for q in gas))

    # ------------------------------------------------------------------ camera shelf and post stack (IF-20)
    if p.camera:
        z_cm = z_deck + 12.7 / 2
        cx = core.refine_lines([-60.0, 60.0, -40.0, 40.0, 0.0, -25.4, 25.4], 20.0)
        cy = core.refine_lines([180.0, 365.5, 200.0, 280.0, 300.0, 292.0, 342.8, 317.4], 20.0)
        cg = {}
        for x in cx:
            for y in cy:
                cg[(round(x, 3), round(y, 3))] = B.node((x, y, z_cm))
        for i in range(len(cx) - 1):
            for j in range(len(cy) - 1):
                n = [cg[(round(cx[a], 3), round(cy[b], 3))] for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                m.shell(*n, AL, 12.7 * MM, "camera_shelf")
        B.info["groups"]["camera_shelf"] = list(cg.values())
        # bearing on the deck over y 180..300 and the four screws (or, for camera_mount 'cell', every shelf node
        # carried rigidly by the cell)
        nbr = None
        if p.camera_mount == "cell" and p.cam_bracket_k:
            # the shelf rides on a bracket root node; a cell-side node at the same point is carried rigidly by the
            # cell; one 6-DOF spring between them stands for the bracket (coincident nodes, so no lever-arm error)
            kt, kr = p.cam_bracket_k
            xyz = (0.0, 272.75, z_cm)
            nbr = B.node(xyz, tag="cam_bracket")
            ncb = B.node(xyz)
            B.link(ncb, B.info["nodes"]["cell_com"])
            m.spring(nbr, ncb, [kt, kt, kt, kr, kr, kr], tag="cam_bracket")
        for (x, y), n in cg.items():
            if p.camera_mount == "cell":
                B.link(n, nbr if nbr is not None else B.info["nodes"]["cell_com"])
                continue
            if y <= 300.0 + 1e-6:
                try:
                    dn = at([deckL, deckR], x, y, tol=0.5)
                except ValueError:
                    continue
                scr = any(abs(x - a) < 1 and abs(y - b) < 1 for a, b in cam_scr)
                ks = p.k_screw_shear if scr else 0.0
                m.spring(n, dn, [ks, ks, p.k_bear if (scr or True) else 0, 0, 0, 0], tag="camera_shelf_conn")
        z_ba = z_deck + 12.7
        z_ph0, z_ph1 = z_ba + 9.5, z_ba + 9.5 + 152.4
        z_tr0 = z_ph1 - 77.5
        z_tr1 = z_tr0 + 152.4
        if p.camera_post == "pedestal":
            # one Ø25.4 mm 303 stainless pedestal post from the camera shelf to the same top height, its base clamped
            # (fork or base plate with two screws; base joint 2e4 N m/rad, agent-proposed)
            zl = core.refine_lines([z_ba, z_tr1], 15.0)
            ntr = B.beam_line([(0.0, 317.4, z) for z in zl], SS303, core.circ_section(25.4 * MM), (1, 0, 0), "tr6")
            for y in (292.0, 342.8):              # base plate screws, as for the BA2 (two-point couple about z)
                j = m.node(0.0, y * MM, z_cm * MM)
                B.link(j, ntr[0])
                m.spring(cg[(0.0, round(y, 3))], j, [1e7, 1e7, 1e7, 1e4, 1e4, 1e3], tag="ped_base")
        else:
            # BA2 base (9.5 mm 6061, 50.8 x 76.2) as a rigid plate tied at its two screws by rotational springs
            n_ba = B.node((0.0, 317.4, z_ba + 4.75), tag="ba2")
            m.mass(n_ba, 0.10, np.eye(3) * 1e-5, "ba2")
            for y in (292.0, 342.8):
                j = m.node(0.0, y * MM, z_cm * MM)
                B.link(j, n_ba)
                m.spring(cg[(0.0, round(y, 3))], j, [1e7, 1e7, 1e7, p.k_post_joint, p.k_post_joint, 1e3], tag="ba2_screw")
            # PH6 (6061 tube 25 / 12.8 mm) from the BA2 top up 152.4 mm; TR6 (303 stainless, 12.7 mm) 77.5 mm inside it
            ph = core.tube_section(25.0 * MM, 12.8 * MM)
            tr = core.circ_section(12.7 * MM)
            zl = core.refine_lines([z_ph0, z_ph1, z_tr0], 15.0)
            nph = B.beam_line([(0.0, 317.4, z) for z in zl], AL, ph, (1, 0, 0), "ph6")
            m.spring(nph[0], n_ba, [1e8, 1e8, 1e8, p.k_post_joint, p.k_post_joint, 1e3], tag="ph6_screw")
            zl2 = core.refine_lines([z_ph1, z_tr1], 15.0)
            ntr = B.beam_line([(0.0, 317.4, z) for z in zl2], SS303, tr, (1, 0, 0), "tr6")
            # the TR6 inside the PH6: locked by the thumbscrew at the top and bearing in the bore; tie it to the PH6
            # top node (all DOFs) - the inner 77.5 mm adds no flexibility (agent-proposed: tight bore, 12.7 in 12.8)
            m.spring(ntr[0], nph[-1], [1e9, 1e9, 1e9, 1e5, 1e5, 1e3], tag="tr6_in_ph6")
        # lens, camera and clamp at the post top: Edmund 62-932 (432 g, 174.9 mm, front 180 mm from the forest),
        # Alvium 1800 U-319m (60 g), 63-442 clamp (150 g, agent-proposed)
        Ml, Il = 0.642, np.diag([2.2e-3, 0.25e-3, 2.2e-3])
        nl = B.node((0.0, 278.8, -5.8), tag="lens_com")
        m.mass(nl, Ml, Il, "lens")
        B.link(ntr[-1], nl)
        nfront = B.node((0.0, 180.0, 0.0), tag="lens_front")
        B.link(nfront, nl)
        # the camera's aim point: the point of the object plane on the optical axis, carried rigidly by the camera,
        # placed where the substrate is. Its motion minus the substrate's is the image motion in object space
        # (translation and rotation of the camera train together)
        naim = B.node((0.0, 4.0, -10.0), tag="cam_aim")
        B.link(naim, nl)
        B.info["bodies"]["camera_train"] = dict(mass=Ml + 0.10, post_top_z=z_tr1)

    # ------------------------------------------------------------------ bracing options (design study)
    _bracing(B, p, legs, xs, ys, zs, zt, top, shelf, hmax)

    # ------------------------------------------------------------------ orphan nodes (inside the stage hole): fixed
    used_n = set()
    for b in m.beams:
        used_n.update(b[:2])
    for sh in m.shells:
        used_n.update(sh[:4])
    for sp_ in m.springs:
        used_n.add(sp_[0])
        if sp_[1] is not None:
            used_n.add(sp_[1])
    for ms_ in m.masses:
        used_n.add(ms_[0])
    for (sl, ma, _) in m.links:
        used_n.update((sl, ma))
    orphans = [n for n in range(m.nn) if n not in used_n]
    for n in orphans:
        m.fix(n)
    B.info["orphans_fixed"] = len(orphans)

    # ------------------------------------------------------------------ bookkeeping
    tot = 0.0
    for (n, mm_, I, tag) in m.masses:
        tot += mm_
    B.info["point_mass_total"] = tot
    B.info["nn"] = m.nn
    B.info["n_shells"] = len(m.shells)
    B.info["n_beams"] = len(m.beams)
    B.info["leg_xy"] = [list(k) for k in legs]
    B.info["deck_nodes"] = {"L": {f"{k[0]},{k[1]}": v for k, v in deckL[0].items()},
                            "R": {f"{k[0]},{k[1]}": v for k, v in deckR[0].items()}}
    B.info["feet"] = [B.info["nodes"][k] for k in B.info["nodes"] if k.startswith("foot_")]
    return m, B.info


def _leg_at(B, legs, x, y, z, hmax):
    """Leg node at height z, adding one to the leg if needed (hanger rails meet the legs between the rings)."""
    L = legs[(x, y)]
    i = int(np.argmin([abs(v - z) for v in L["z"]]))
    if abs(L["z"][i] - z) < 1.0:
        return L["n"][i]
    # split the leg beam that spans z
    m = B.m
    for k, (n1, n2, mat, sec, vref, tag) in enumerate(m.beams):
        z1, z2 = m.X[n1][2] / MM, m.X[n2][2] / MM
        if n1 in L["n"] and n2 in L["n"] and min(z1, z2) < z < max(z1, z2):
            nn = B.node((x, y, z))
            m.beams[k] = (n1, nn, mat, sec, vref, tag)
            m.beams.append((nn, n2, mat, sec, vref, tag))
            idx = L["n"].index(n2)
            L["n"].insert(idx, nn)
            L["z"].insert(idx, z)
            return nn
    raise ValueError(f"no leg segment at z={z}")


DIAGONALS = {
    # name: (leg at the shelf ring, leg at the top ring), as (x index, y index) into (xs, ys)
    "diag_back_left": ((0, 1), (1, 1)), "diag_back_right": ((1, 1), (2, 1)),
    "diag_front_left": ((0, 0), (1, 0)), "diag_front_right": ((1, 0), (2, 0)),
    "diag_end_left": ((0, 0), (0, 1)), "diag_end_right": ((2, 1), (2, 0)), "diag_mid": ((1, 0), (1, 1)),
}
DIAG_GROUPS = {"x_back": ("diag_back_left", "diag_back_right"), "x_front": ("diag_front_left", "diag_front_right"),
               "x_both": ("diag_back_left", "diag_back_right", "diag_front_left", "diag_front_right"),
               "y_ends": ("diag_end_left", "diag_end_right"), "y_all": ("diag_end_left", "diag_end_right", "diag_mid")}


def _axial_member(B, p, na, nb, tag):
    """A brace as an axial member: the 30 mm rail body in series with two bolted ends (k_brace_end each), with
    negligible bending (pinned ends through the brace's single-bolt-pair end plates)."""
    m = B.m
    L = float(np.linalg.norm(np.asarray(m.X[na]) - np.asarray(m.X[nb])))
    k_ax = 1.0 / (L / (AL.E * RAIL.A) + 2.0 / p.k_brace_end)
    A_eff = k_ax * L / AL.E
    sec = core.BeamSection(A_eff, RAIL.Iy * 1e-6, RAIL.Iz * 1e-6, RAIL.J * 1e-6, None, None)
    d = np.asarray(m.X[nb]) - np.asarray(m.X[na])
    vref = (0, 0, 1) if abs(d[2]) < 1e-9 * max(L, 1) else ((1, 0, 0) if abs(d[0]) < 0.5 * L else (0, 1, 0))
    m.beam(na, nb, AL, sec, vref, tag)
    B.info.setdefault("braces", []).append(dict(tag=tag, L_mm=L / MM, k_axial_N_per_m=k_ax))
    return k_ax


def _bracing(B, p, legs, xs, ys, zs, zt, top, shelf, hmax):
    """Bay diagonals (shelf ring to top ring, leg to leg) and knee braces (45 deg, legs knee_a) at the rings.
    Knee braces are left out of the back-left bay, where the controls enclosure's hanger rails sit (they would
    cross the hangers at z = -402 and -868)."""
    names = set()
    for b in p.brace:
        names.update(DIAG_GROUPS.get(b, (b,)))
    for name in sorted(n for n in names if n in DIAGONALS):
        (i0, j0), (i1, j1) = DIAGONALS[name]
        na = _leg_at(B, legs, xs[i0], ys[j0], zs, hmax)
        nb = _leg_at(B, legs, xs[i1], ys[j1], zt, hmax)
        _axial_member(B, p, na, nb, "brace")
    a = p.knee_a
    for ring, zc, rails, sgz in (("knee_top", zt, top, -1.0), ("knee_shelf", zs, shelf, +1.0)):
        if ring not in names:
            continue
        for (x, y) in legs:
            dirs = []
            for sx in (-1, 1):
                if min(xs) <= x + sx * a <= max(xs):
                    dirs.append(((round(x + sx * a, 3), y), sx, 0))
            sy = 1 if y < 0 else -1
            dirs.append(((x, round(y + sy * a, 3)), 0, sy))
            for key, sx, sy_ in dirs:
                if sx != 0 and y > 0 and x + sx * a / 2 < xs[1]:
                    continue                      # back-left bay: controls hangers
                rn = rails.get(key)
                if rn is None:
                    raise ValueError(f"{ring}: no rail node at {key}")
                ln = _leg_at(B, legs, x, y, zc + sgz * a, hmax)
                _axial_member(B, p, ln, rn, "knee")


if __name__ == "__main__":
    import time
    t0 = time.time()
    m, info = build(BenchParams())
    print({k: v for k, v in info.items() if k in ("nn", "n_shells", "n_beams", "point_mass_total", "connections", "bodies")})
    f, Phi, extra = m.modes(n=20)
    print(np.round(f, 2))
    print(f"{time.time() - t0:.1f} s")

#!/usr/bin/env python3
"""HeatWave Labs 102746: 1.0 in. 1200 C O2/UHV button heater, reconstructed from HeatWave's drawings.

HeatWave publishes no CAD for this heater, so this is a reconstruction (source rank 2 of the fidelity
rules) from HeatWave's dimensioned drawing 102746 rev A1 (https://www.cathode.com/pdf/102746a1.pdf), the
101275 rev K family table that lists 102746-01 and -02 (https://www.cathode.com/pdf/101275K.pdf), and
HeatWave's product photo on https://www.cathode.com/h_uhv.htm for what the drawing does not show (rank
3). Every number below carries its source and a confidence; `part.yaml` repeats them with the datums.
HeatWave's drawings say they may not be reproduced, so none is committed: cite them by URL.

    python cad/library/heatwave-labs/102746/build.py               # self-check, exit 1 on a failure
    python cad/library/heatwave-labs/102746/build.py --export DIR  # also a STEP of each dash (--stl adds STL)

Part frame (mm): origin at the center of the heating surface (the top of the alumina rim, where a
carrier or sample rests), +Z out of the heating surface, the stem along -Z, the two power leads on
the -Y side, the exposed element runs parallel to Y. A subsystem model places the part with
`placed(shape, origin, ...)`: the growth cell puts the heating surface at z = -12 mm (README 4.2).

Also here, because they are what this heater plugs into: HeatWave's 101689 Type K thermocouple
(drawing 101689 rev A, https://www.cathode.com/pdf/101689a.pdf), which slides into the stem's bore,
and HeatWave's 101470 inline power connection and 101471 fish-spine bead (accessories page 7.1.1,
https://www.cathode.com/pdf/7.1.1.pdf). The stage that holds the heater in the cell, the feedthrough
flange and the wiring are in `stage.py`.
"""
from __future__ import annotations

import argparse
import math
import sys
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import cadquery as cq

IN = 25.4  # mm per inch; HeatWave dimensions its drawings in inches


@dataclass(frozen=True)
class Dash:
    """The three dimensions that differ between the dash numbers (102746 rev A1, Table A)."""
    body_t: float      # "A": button thickness, in.
    stem_len: float    # "L": stem length below the button, in.
    groove_to_end: float  # "B": from the stem end to the clip groove's near edge (the one toward the stem end), in.


# 102746 rev A1 Table A; the 101275 rev K table agrees: dash -40 = 102746-01 (B .30, C 1.30 = .30 + 1.00)
# and dash -41 = 102746-02 (B .32, C .72 = .32 + .40).
DASHES = {"-01": Dash(0.30, 1.00, 0.46), "-02": Dash(0.32, 0.40, 0.06)}


@dataclass(frozen=True)
class Params:
    """Inches, as HeatWave dimensions them. Source and confidence on every line (high = dimensioned on
    the drawing; medium = measured off the drawing's views, which are drawn to scale 2:1; low = read
    from a photo or proposed by the agent). D1 = drawing 102746 rev A1; P1 = HeatWave's product photo,
    calibrated in recon/ (camera fitted to the part; numbers are medians of 40 refits, recon/results/p1_mc.json)."""
    od: float = 1.00             # D1 "Ø1.00"; 101275 table "A" 1.00 (high); D1's general tolerance .XX = +-.020
    rim_id: float = 0.84         # D1 face view: field circle 0.839 of the OD (Hough fit, 0.8392); not dimensioned (medium)
    recess_depth: float = 0.053  # P1: floor 1.35 mm under the rim top (16-84 %: 1.29-1.41) from the far wall's
                                 #   corner; Depth Anything V2 gives 1.54 (1.12-1.96); not on D1 (low-medium)
    n_runs: int = 14             # D1 face view: 14 wires (high: counted)
    run_pitch: float = 0.060     # D1 face view 0.0598 (medium); P1 1.509 mm = 0.0594 (12 visible runs)
    wire_d: float = 0.020        # D1 "Ø.020 Pt/Rh Wire" (high)
    run_groove_w: float = 0.026  # each run in a groove, wire + clearance; D1 draws only the wire (low)
    run_groove_d: float = 0.015  # the wire 0.005 in. proud of the floor; P1's runs are dark stripes 0.50 mm wide (low)
    run_end_inset: float = 0.020  # D1 face view (800 dpi): rounded wire ends 0.2-0.4 mm inside the field wall, so the
                                 #   wire's end center 0.45-0.65 mm in; 0.020 in. = 0.51 mm (medium-low)
    tunnel_len: float = 0.030    # D1 face view: a run's other end runs into the field wall (its lines stop at the
                                 #   wall circle): the wire passes under the rim; 0.03 in. past the wall (agent-proposed, low)
    turn_depth: float = 0.040    # the turns between runs pass inside the alumina (D1 draws none, P1 shows none);
                                 #   placed 1 mm under the groove floor (agent-proposed, low)
    bend_r: float = 0.020        # wire bend radius at dives and turns, one wire diameter (agent-proposed, low)
    dive_hole_d: float = 0.024   # holes and tunnels the wire takes inside the alumina: wire + 0.002 in. on the radius
                                 #   (kept off the groove's 0.026 so the solids are not tangent) (low)
    stem_d: float = 0.25         # D1 "Ø.25"; 101275 table "D" .250 (high)
    clip_groove: bool = True     # D1 has it; P1 (2000) shows no band on the stem's front where it would be (low)
    clip_groove_w: float = 0.03  # D1 ".03" (high)
    clip_groove_d: float = 0.02  # D1 ".02", radial; groove bottom 0.21 in. measured (high)
    tc_bore_d: float = 0.11      # D1 "Ø.11 Thru" (high)
    tc_bore_top: float | None = 0.080  # D1's face view has no center hole, so the bore stops under the heating
                                 #   surface: 0.08 in. down (agent-proposed; 101491 brings its thermocouple to
                                 #   0.05 in., low). None = through to the field, as P1 shows
    lead_len: float = 1.25       # D1 "1.25", from the back of the button to the lead end (high)
    lead_x: float = 0.38         # D1 face view: element ends dive at x = +-0.380 and +-0.378 (medium)
    lead_y: float = -0.152       # D1 face view 0.152, side view 0.155 (at its fitted scale), to the same side (medium)
    lead_core_d: float = 0.020   # D1 side view 0.020 between the line centers (0.018 between inner edges): the element wire (medium)
    lead_coil_od: float = 0.042  # D1 side view 0.042 (medium); P1 1.02 mm = 0.040 (low)
    lead_coil_pitch: float = 0.0112  # close-wound: coil wire (0.042 - 0.020) / 2 = 0.011 in. plus 2 % (low)
    lead_bare_end: float = 0.075  # D1 side view: the wrap stops 0.074-0.076 short of the core end (medium)
    lead_hole_d: float = 0.030   # D1 face view: wire-end holes about 0.025-0.03 (low)
    run_offset: float = 0.0      # x shift of the whole run pattern (D1: symmetric)
    lead_len_pm: tuple | None = None   # per-lead length (-x, +x), in., where the two differ (photo-2000)
    lead_end_dx: tuple = (0.0, 0.0)    # x offset (in.) of the (-x, +x) lead ends: a straight bend from the back face
    edge_r: float = 0.005        # D1 title block "EDGES AND CORNERS .005 R MAX": outer edges broken at the maximum
                                 #   (high, as a limit)


P = Params()

# The photographed unit (P1, camera date 2000-07-15, before D1's 2004 drawing and its 2007 dash numbers), as
# measured in recon/. Where P1 agrees with D1 within D1's +-.020 in. general tolerance the measured value is
# still used, so this variant is the photographed part; what differs beyond tolerance is the field (Ø0.720
# in. against 0.84), 12 runs, the open bore, probably no clip groove, the leads' y (4.87 mm against 3.86, low: one view
# trades it against the lead length) and the -x lead, 1.03 mm short of 1.25 in.
PHOTO = replace(
    P,
    rim_id=18.30 / IN,        # P1 field circle at the rim top, 18.30 mm (16-84 %: 18.23-18.41) (medium)
    n_runs=12,                # P1 rectified floor: 12 runs (all 40 refits) (high: counted)
    run_pitch=1.509 / IN,     # P1: 1.509 mm (1.507-1.511) (medium)
    stem_d=6.23 / IN,         # P1: 6.222 mm (6.189-6.250, p1_mc.py); the width profile's median 6.234 (p1_stem_profile.py) (medium)
    clip_groove=False,        # P1: the stem's front is smooth where a -01 groove would be (13.3-14.0 mm below the button,
                              # within 2.1 gray levels of its running median); the outline cannot show one from this
                              # view (p1_stem_profile.py) (low)
    tc_bore_top=None,         # P1: a dark hole Ø2.35 mm (2.62 mm at a 0.3 threshold), 0.14, 0.36 mm off axis (p1_mc.py):
                              # the open Ø2.79 mm bore seen 47 deg off its axis (medium)
    lead_len=31.42 / IN,      # P1: 30.72 and 32.12 mm (mean; the +x lead is bent out 2.6 mm), with D1's length as prior (low)
    lead_x=9.95 / IN,         # P1: +-9.957 (9.928-9.972) (medium)
    lead_y=-4.96 / IN,        # P1: -4.87 (-5.07 to -4.62), traded against the lead length (low)
    lead_coil_od=1.02 / IN,   # P1: 1.020 mm (1.016-1.024) (medium)
    lead_coil_pitch=(1.02 / IN - 0.020) / 2 * 1.02,
    run_offset=0.122 / IN,    # P1: the run pattern sits 0.12 mm toward +x (0.10-0.16; the reference camera 0.084) (low)
    lead_len_pm=(30.72 / IN, 32.12 / IN),   # P1: -x and +x leads 30.72 and 32.12 mm below the button (low)
    lead_end_dx=(0.667 / IN, 2.557 / IN),   # P1: both lead ends sit toward +x, by 0.67 and 2.56 mm: bent in handling (low: 11 % and 3 % spread)
)
PHOTO_BODY = Dash(7.24 / IN, 25.68 / IN, 0.46)   # P1: thickness 7.24 mm (7.20-7.30) (medium), stem 25.68 mm (25.38-25.97) (low: 1.2 %)

VARIANTS = {"photo-2000": (PHOTO_BODY, PHOTO)}


def spec(dash: str = "-01", p: Params | None = None) -> tuple[Dash, Params]:
    """(body dimensions, parameters) of a dash number ("-01", "-02") or a variant ("photo-2000")."""
    if dash in VARIANTS:
        d, pv = VARIANTS[dash]
        return d, (p or pv)
    return DASHES[dash], (p or P)


def W(shape) -> cq.Workplane:
    return cq.Workplane("XY").newObject([shape])


def cyl(r: float, p0, d, h: float) -> cq.Solid:
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p0), cq.Vector(*d))


def mm(x: float) -> float:
    return x * IN


def break_edges(s: cq.Shape, r: float, circles) -> cq.Shape:
    """Fillet the circular edges of `s` given as (radius, z) pairs (an edge break, D1's .005 R max)."""
    if r <= 0:
        return s
    pick = []
    for e in s.Edges():
        if e.geomType() != "CIRCLE":
            continue
        c, rad = e.Center(), e.radius()
        if any(abs(rad - R0) < 1e-3 and abs(c.z - z0) < 1e-3 for R0, z0 in circles):
            pick.append(e)
    return s.fillet(r, pick) if pick else s


# ----------------------------------------------------------------------------------------------- heater
def run_x(p: Params = P) -> list[float]:
    """x of each element run (mm): n runs at the pitch, symmetric about the axis (half a pitch off it)."""
    n = p.n_runs
    return [mm((i - (n - 1) / 2) * p.run_pitch + p.run_offset) for i in range(n)]


def levels(dash: str = "-01", p: Params | None = None) -> dict:
    """z (mm) of the element's levels: field floor, groove floor, wire center in the runs, buried turns."""
    d, p = spec(dash, p)
    zf = -mm(p.recess_depth)
    zg = zf - mm(p.run_groove_d)
    return dict(t=mm(d.body_t), floor=zf, groove=zg, wire=zg + mm(p.wire_d) / 2, turn=zg - mm(p.turn_depth))


def end_types(n: int) -> list[tuple[str, str]]:
    """(bottom, top) end of each run, from D1's face view, which is mirror-symmetric about x = 0: the outer
    runs reach the lead holes at the bottom and pass under the rim at the top; then, going in, the odd runs
    end in a rounded cap inside the field at the top (a "dive": the wire goes down a hole there) and pass
    under the rim at the bottom (a "tunnel"), and the even runs the other way round. So each turn joins one
    run's tunnel to the next run's dive (the middle turn joins two tunnels), all inside the alumina."""
    out = []
    for i in range(n):
        k = min(i, n - 1 - i)
        out.append(("lead", "tunnel") if k == 0 else ("tunnel", "dive") if k % 2 else ("dive", "tunnel"))
    return out


def run_ends(dash: str = "-01", p: Params | None = None) -> list[dict]:
    """Each run's x and its two ends: kind ("dive", "tunnel" or "lead") and y (mm). Dives end
    run_end_inset inside the field wall; tunnels pass tunnel_len beyond it under the rim; a lead end
    reaches the lead hole's y when the hole opens into the field (D1), and is a tunnel otherwise (P1)."""
    d, p = spec(dash, p)
    rf = mm(p.rim_id) / 2
    e, tl = mm(p.run_end_inset), mm(p.tunnel_len)
    lx, ly = mm(p.lead_x), mm(p.lead_y)
    lead_in_field = math.hypot(lx, ly) < rf
    out = []
    for x, kinds in zip(run_x(p), end_types(p.n_runs)):
        ends = []
        for sgn, kind in zip((-1, 1), kinds):
            if kind == "lead" and not lead_in_field:
                kind = "tunnel"
            if kind == "dive":
                y = sgn * math.sqrt(max((rf - e) ** 2 - x ** 2, 0.0))
            elif kind == "tunnel":
                y = sgn * math.sqrt(max((rf + tl) ** 2 - x ** 2, 0.0))
            else:
                y = ly
            ends.append(dict(kind=kind, y=y))
        out.append(dict(x=x, bottom=ends[0], top=ends[1], chord=math.sqrt(max(rf ** 2 - x ** 2, 0.0))))
    return out


def element_path(dash: str = "-01", p: Params | None = None) -> list[tuple]:
    """The element wire's centerline as a polyline (mm), from inside the -x lead hole to inside the +x lead
    hole: up the lead hole to the turn level, then run by run (a serpentine: the first run goes +Y, so with
    an even run count both leads are on the -Y side, as on D1). At each run's ends the wire leaves the
    field (down a dive hole, or along a tunnel under the rim), bends down to the turn level, and a buried
    link takes it to the next run's end. Where a lead hole opens into the field at a run's end (D1), the
    wire goes straight down into it."""
    d, p = spec(dash, p)
    z = levels(dash, p)
    lx, ly = mm(p.lead_x), mm(p.lead_y)
    z_in = -z["t"] + 0.2                # inside the lead hole, just above the back face (the lead core joins here)
    runs = run_ends(dash, p)
    pts = [(-lx, ly, z_in)]
    n = len(runs)
    for i, r in enumerate(runs):
        x = r["x"]
        a, b = (r["bottom"], r["top"]) if i % 2 == 0 else (r["top"], r["bottom"])
        if i == 0 and a["kind"] == "lead":
            pts += [(-lx, ly, z["turn"]), (x, a["y"], z["wire"])]
        else:
            if i == 0:
                pts.append((-lx, ly, z["turn"]))
            pts += [(x, a["y"], z["turn"]), (x, a["y"], z["wire"])]
        pts.append((x, b["y"], z["wire"]))
        if i == n - 1 and b["kind"] == "lead":
            pts.append((lx, ly, z["turn"]))
        else:
            pts.append((x, b["y"], z["turn"]))
            if i == n - 1:
                pts.append((lx, ly, z["turn"]))
    pts.append((lx, ly, z_in))
    return pts


def _fillet_polyline(pts, r_bend, r_wire):
    """Replace each corner of a 3D polyline with a tangent arc of radius r_bend (smaller where the segments
    are short, never under 1.1 wire radii). Returns a list of ("line", a, b) and ("arc", a, m, b) pieces."""
    V = [cq.Vector(*q) for q in pts]
    n = len(V)
    tl = [0.0] * n            # tangent length taken at each corner
    rr = [0.0] * n
    for i in range(1, n - 1):
        u1 = (V[i] - V[i - 1]).normalized()
        u2 = (V[i + 1] - V[i]).normalized()
        cosang = max(-1.0, min(1.0, u1.dot(u2)))
        th = math.acos(cosang)   # turning angle
        if th < 1e-6:
            continue
        L1 = (V[i] - V[i - 1]).Length
        L2 = (V[i + 1] - V[i]).Length
        share1 = 1.0 if i - 1 == 0 else 0.5
        share2 = 1.0 if i + 1 == n - 1 else 0.5
        a_max = min(L1 * share1, L2 * share2) * 0.98
        r = r_bend
        a = r * math.tan(th / 2)
        if a > a_max:
            r = a_max / math.tan(th / 2)
            a = a_max
        if r < 1.1 * r_wire:
            continue                # leave this corner sharp (a sphere closes it)
        tl[i], rr[i] = a, r
    pieces = []
    start = V[0]
    for i in range(1, n):
        u = (V[i] - V[i - 1]).normalized()
        end = V[i] - u * tl[i] if i < n - 1 else V[i]
        if (end - start).Length > 1e-6:
            pieces.append(("line", start, end))
        if i < n - 1:
            if tl[i] > 0:
                u2 = (V[i + 1] - V[i]).normalized()
                t1, t2 = V[i] - u * tl[i], V[i] + u2 * tl[i]
                nrm = (u2 - u * u.dot(u2)).normalized()
                ctr = t1 + nrm * rr[i]
                mid = ctr + ((V[i] - ctr).normalized() * rr[i])
                pieces.append(("arc", t1, mid, t2))
                start = t2
            else:
                pieces.append(("joint", V[i]))
                start = V[i]
    return pieces


def _sweep_pieces(pieces, r: float) -> list[cq.Solid]:
    out = []
    for pc in pieces:
        if pc[0] == "line":
            a, b = pc[1], pc[2]
            out.append(cq.Solid.makeCylinder(r, (b - a).Length, a, (b - a).normalized()))
        elif pc[0] == "arc":
            a, m, b = pc[1], pc[2], pc[3]
            edge = cq.Edge.makeThreePointArc(a, m, b)
            prof = cq.Wire.makeCircle(r, a, edge.tangentAt(0))
            out.append(cq.Solid.sweep(prof, [], cq.Wire.assembleEdges([edge]), makeSolid=True, isFrenet=False))
        else:
            out.append(cq.Solid.makeSphere(r, pc[1], angleDegrees1=-90, angleDegrees2=90))
    return out


def element_pieces(dash: str = "-01", p: Params | None = None):
    d, p = spec(dash, p)
    return _fillet_polyline(element_path(dash, p), mm(p.bend_r), mm(p.wire_d) / 2)


def element(dash: str = "-01", p: Params | None = None, detail: str = "full") -> cq.Shape:
    """The Pt/Rh element: one continuous wire, swept as cylinders and bent arcs along element_path().
    detail="light" gives only the exposed runs (the old envelope), for quick checks."""
    d, p = spec(dash, p)
    r = mm(p.wire_d) / 2
    if detail == "light":
        z = levels(dash, p)
        rf, e = mm(p.rim_id) / 2, mm(p.run_end_inset)
        sols = []
        for x in run_x(p):
            half = math.sqrt(max((rf - e) ** 2 - x ** 2, 0.0))
            sols.append(cyl(r, (x, -half, z["wire"]), (0, 1, 0), 2 * half))
        return cq.Compound.makeCompound(sols)
    return cq.Compound.makeCompound(_sweep_pieces(element_pieces(dash, p), r))


def wire_length(dash: str = "-01", p: Params | None = None) -> dict:
    """Length of the element wire (mm): exposed in the runs, buried (dives, turns, links), and the two
    leads' cores (in series)."""
    d, p = spec(dash, p)
    z = levels(dash, p)
    tot = exposed = 0.0
    for pc in element_pieces(dash, p):
        if pc[0] == "line":
            L = (pc[2] - pc[1]).Length
            if abs(pc[1].z - z["wire"]) < 1e-6 and abs(pc[2].z - z["wire"]) < 1e-6:
                exposed += L
        elif pc[0] == "arc":
            e = cq.Edge.makeThreePointArc(pc[1], pc[2], pc[3])
            L = e.Length()
        else:
            L = 0.0
        tot += L
    return dict(element_mm=round(tot, 2), exposed_runs_mm=round(exposed, 2),
                leads_mm=round(sum(lead_geometry(p, sx)[0] + 0.2 for sx in (-1, 1)), 2))


def body(dash: str = "-01", p: Params | None = None, detail: str = "full") -> cq.Solid:
    """Alumina button and stem in one piece ("All Alumina Construction"): element field, run grooves,
    the holes and channels the wire takes inside the alumina, the lead holes, the clip groove (if any),
    the thermocouple bore and D1's .005 in. edge breaks."""
    d, p = spec(dash, p)
    t, L = mm(d.body_t), mm(d.stem_len)
    R, rs = mm(p.od) / 2, mm(p.stem_d) / 2
    er = mm(p.edge_r)
    z = levels(dash, p)
    button = break_edges(cyl(R, (0, 0, -t), (0, 0, 1), t), er, [(R, 0.0), (R, -t)])
    stem = break_edges(cyl(rs, (0, 0, -t - L), (0, 0, 1), L + 0.01), er, [(rs, -t - L)])
    s = button.fuse(stem).clean()
    # element field, recessed inside the rim; its top edge broken too
    rf = mm(p.rim_id) / 2
    s = s.cut(cyl(rf, (0, 0, z["floor"]), (0, 0, 1), -z["floor"] + 1)).clean()
    s = break_edges(s, er, [(rf, 0.0)])
    # one groove per run, parallel to Y: a slot from end to end, rounded at a dive or a lead hole, and
    # running on into the wall's base at a tunnel
    gw, gd = mm(p.run_groove_w), mm(p.run_groove_d)
    tools = []
    for r in run_ends(dash, p):
        ys = [math.copysign(r["chord"] + 0.3, e_["y"]) if e_["kind"] == "tunnel" else e_["y"] for e_ in (r["bottom"], r["top"])]
        y0, y1 = min(ys), max(ys)
        tools.append(cq.Workplane("XY", origin=(r["x"], (y0 + y1) / 2, z["groove"])).slot2D(y1 - y0 + gw, gw, angle=90)
                     .extrude(gd + 0.001).val())
    # the holes and tunnels the wire takes through the alumina: its whole path swept with the hole radius
    # (in the grooves this only rounds the groove floor under the wire by 0.002 in.)
    if detail == "full":
        tools += _sweep_pieces(element_pieces(dash, p), mm(p.dive_hole_d) / 2)
    # lead holes from the back face up to the turn level
    for sx in (1, -1):
        tools.append(cyl(mm(p.lead_hole_d) / 2, (sx * mm(p.lead_x), mm(p.lead_y), -t - 1), (0, 0, 1), 1 + t + z["turn"]))
    # clip groove on the stem: width .03, depth .02, its near edge "B" above the stem end (D1's side view)
    z_end = -t - L
    if p.clip_groove:
        z0 = z_end + mm(d.groove_to_end)
        ring = cyl(rs + 1, (0, 0, z0), (0, 0, 1), mm(p.clip_groove_w))
        tools.append(ring.cut(cyl(rs - mm(p.clip_groove_d), (0, 0, z0 - 1), (0, 0, 1), mm(p.clip_groove_w) + 2)))
    # thermocouple bore, open at the stem end; blind under the heating surface, or through to the field
    top = -mm(p.tc_bore_top) if p.tc_bore_top is not None else 1.0
    tools.append(cyl(mm(p.tc_bore_d) / 2, (0, 0, z_end - 1), (0, 0, 1), top - z_end + 1))
    s = s.cut(*tools)   # every tool in one general cut: they overlap, and the general cut handles that
    return s.clean()


def lead_geometry(p: Params, sx: int) -> tuple[float, float]:
    """(length below the back face, x offset of the end) of the lead on side sx (mm)."""
    i = 0 if sx < 0 else 1
    L = mm(p.lead_len_pm[i]) if p.lead_len_pm else mm(p.lead_len)
    return L, mm(p.lead_end_dx[i])


def leads(dash: str = "-01", p: Params | None = None, detail: str = "full") -> cq.Shape:
    """Two power leads: a straight core wrapped with a close-wound wire coil (a helix swept with the coil
    wire's section; detail="light" draws the coil as its envelope), bare for the last 0.075 in. The core
    runs up the lead hole to where the element wire takes over."""
    d, p = spec(dash, p)
    t = mm(d.body_t)
    L, Lc = mm(p.lead_len), mm(p.lead_len - p.lead_bare_end)
    rc = mm(p.lead_core_d) / 2
    rw = (mm(p.lead_coil_od) - mm(p.lead_core_d)) / 4          # coil wire radius
    sols = []
    for sx in (1, -1):
        x, y = sx * mm(p.lead_x), mm(p.lead_y)
        Li, dx = lead_geometry(p, sx)
        top = cq.Vector(x, y, -t + 0.2)
        end = cq.Vector(x + dx, y, -t - Li)
        ax = (top - end).normalized()
        sols.append(cq.Solid.makeCylinder(rc, (top - end).Length, end, ax))
        Lc_i = (Li - mm(p.lead_bare_end)) / abs(ax.z)          # coil length along the (bent) lead
        c0 = end + ax * (mm(p.lead_bare_end) / abs(ax.z))       # where the coil starts, measured along z like D1
        if detail == "light":
            env = cq.Solid.makeCylinder(mm(p.lead_coil_od) / 2, Lc_i - 0.05, c0, ax)
            sols.append(env.cut(cq.Solid.makeCylinder(rc, Lc_i + 2, c0 - ax, ax)))
            continue
        helix = cq.Wire.makeHelix(mm(p.lead_coil_pitch), Lc_i - 0.05 - 2 * rw, rc + rw * 0.995, center=c0 + ax * rw, dir=ax)
        prof = cq.Wire.makeCircle(rw, helix.startPoint(), helix.tangentAt(0))
        sols.append(cq.Solid.sweep(prof, [], helix, makeSolid=True, isFrenet=True))
    return cq.Compound.makeCompound(sols)


def heater(dash: str = "-01", p: Params | None = None, detail: str = "full") -> dict:
    """Named parts of the heater, each with material and color, in the part frame. detail="full" has the
    wire's hidden path and channels and the helical lead coils; "light" has the exposed runs and the
    coils' envelopes (quicker to build and mesh: for assemblies and checks)."""
    return {
        "heater_body": dict(shape=W(body(dash, p, detail)), material="alumina", color="#f2efe6"),
        "heater_element": dict(shape=W(element(dash, p, detail)), material="Pt/Rh", color="#c9c3b6"),
        "heater_leads": dict(shape=W(leads(dash, p, detail)), material="Pt/Rh (assumed)", color="#b9b2a4"),
    }


def heater_solid(dash: str = "-01", p: Params | None = None) -> cq.Workplane:
    """One solid for checks and simple assemblies: body + exposed runs + leads with the coils as envelopes."""
    s = body(dash, p, "light").fuse(element(dash, p, "light")).fuse(leads(dash, p, "light"))
    return W(s.clean())


def datums(dash: str = "-01", p: Params | None = None) -> dict:
    """Named mating datums in the part frame (mm). Points are [x, y, z]; directions are unit vectors."""
    d, p = spec(dash, p)
    t, L = mm(d.body_t), mm(d.stem_len)
    z_end = -t - L
    zg0 = z_end + mm(d.groove_to_end)
    out = {
        "heating_surface": dict(point=[0, 0, 0], normal=[0, 0, 1],
                                note="top of the alumina rim; a carrier or sample rests here"),
        "element_field": dict(point=[0, 0, round(-mm(p.recess_depth), 3)], normal=[0, 0, 1],
                              diameter=round(mm(p.rim_id), 3), note="floor of the recess holding the exposed runs"),
        "button_od": dict(diameter=round(mm(p.od), 3), z=[round(-t, 3), 0]),
        "back_face": dict(point=[0, 0, round(-t, 3)], normal=[0, 0, -1]),
        "stem_axis": dict(point=[0, 0, 0], direction=[0, 0, -1], diameter=round(mm(p.stem_d), 3)),
        "stem_end": dict(point=[0, 0, round(z_end, 3)], normal=[0, 0, -1]),
    }
    if p.clip_groove:
        out["clip_groove"] = dict(z=[round(zg0, 3), round(zg0 + mm(p.clip_groove_w), 3)],
                                  bottom_diameter=round(mm(p.stem_d - 2 * p.clip_groove_d), 3),
                                  note="mounting point: the stage clamps the stem here")
    out["tc_bore"] = dict(entry=[0, 0, round(z_end, 3)], direction=[0, 0, 1], diameter=round(mm(p.tc_bore_d), 3),
                          top_z=round(-mm(p.tc_bore_top), 3) if p.tc_bore_top is not None else round(-mm(p.recess_depth), 3))
    out.update({
        "lead_exit_+x": dict(point=[round(mm(p.lead_x), 3), round(mm(p.lead_y), 3), round(-t, 3)], direction=[0, 0, -1]),
        "lead_exit_-x": dict(point=[round(-mm(p.lead_x), 3), round(mm(p.lead_y), 3), round(-t, 3)], direction=[0, 0, -1]),
        "lead_end_+x": dict(point=[round(mm(p.lead_x) + lead_geometry(p, 1)[1], 3), round(mm(p.lead_y), 3),
                                   round(-t - lead_geometry(p, 1)[0], 3)]),
        "lead_end_-x": dict(point=[round(-mm(p.lead_x) + lead_geometry(p, -1)[1], 3), round(mm(p.lead_y), 3),
                                   round(-t - lead_geometry(p, -1)[0], 3)]),
    })
    return out


def build(source: str = "auto", dash: str = "-01"):
    """The parts library's API (cad/library/libcad.py): (Workplane, source used). HeatWave publishes no
    CAD for this heater, so the reconstruction is the only source and "vendor" raises."""
    if source == "vendor":
        raise FileNotFoundError("HeatWave publishes no CAD for the 102746; build.py's reconstruction is the source")
    if source not in ("auto", "drawing"):
        raise ValueError(source)
    return heater_solid(dash), "drawing"


def _libcad_datums(dash: str = "-01") -> dict:
    """datums() in the library's DATUMS form: 'point' becomes 'origin', lists become tuples."""
    out = {}
    for k, v in datums(dash).items():
        out[k] = {("origin" if kk == "point" else kk): (tuple(vv) if isinstance(vv, list) else vv) for kk, vv in v.items()}
    return out


def placed(shape: cq.Workplane, origin=(0.0, 0.0, 0.0), rot_z_deg: float = 0.0) -> cq.Workplane:
    """Put a part-frame shape into a subsystem frame: rotate about +Z, then move the heating surface's
    center to `origin`. The growth cell uses origin (0, 0, -12) and no rotation (leads toward the front, -Y)."""
    s = shape.rotate((0, 0, 0), (0, 0, 1), rot_z_deg) if rot_z_deg else shape
    return s.translate(cq.Vector(*origin))


DATUMS = _libcad_datums("-01")   # the library's form, for the default dash; datums(dash) for either


# ------------------------------------------------------------------------------- thermocouple 101689
# Drawing 101689 rev A, Table A: insulator "L1" in., outside diameter "D" in., insulator part, wire.
TC_DASHES = {"-01": (1.50, 0.094), "-02": (6.00, 0.094), "-03": (0.50, 0.094), "-04": (0.75, 0.125), "-06": (2.60, 0.094)}
TC_BORE = 0.025     # double-bore insulator ADB-094025: two 0.025 in. bores (part code on the drawing; medium)
TC_WIRE = 0.020     # TC-NONE-K24X60-STR: Type K, 24 AWG (0.0201 in.) bare wire, 60 in. (code read as AWG; medium)


def thermocouple(dash: str = "-01", wire_tail: float = 20.0) -> dict:
    """101689: Type K, junction potted at the insulator tip (flush or 0.015 +- 0.010 in. below it). Part
    frame: tip at the origin, insulator along -Z. `wire_tail` mm of the two wires drawn past the insulator."""
    L1, D = TC_DASHES[dash]
    ins = cyl(mm(D) / 2, (0, 0, -mm(L1)), (0, 0, 1), mm(L1))
    off = mm(D) / 4
    for sx in (1, -1):
        ins = ins.cut(cyl(mm(TC_BORE) / 2, (sx * off, 0, -mm(L1) - 1), (0, 0, 1), mm(L1) - mm(0.015) + 1))
    wires = []
    for sx in (1, -1):
        wires.append(cyl(mm(TC_WIRE) / 2, (sx * off, 0, -mm(L1) - wire_tail), (0, 0, 1), wire_tail + mm(L1) - mm(0.015)))
    return {
        "tc_insulator": dict(shape=W(ins.clean()), material="alumina", color="#ffffff"),
        "tc_wires": dict(shape=W(cq.Compound.makeCompound(wires)), material="chromel/alumel", color="#8a8f99"),
    }


# ----------------------------------------------------------------- 101470 inline power connection
# Accessories page 7.1.1 table: "A" length, "B" bore, "C" outside diameter (in.), maximum current (A).
INLINE = {"-01": (0.50, 0.041, 0.125, 10), "-02": (0.50, 0.058, 0.188, 15), "-03": (0.50, 0.072, 0.188, 20),
          "-04": (0.56, 0.120, 0.250, 25), "-05": (0.63, 0.134, 0.250, 30), "-06": (1.00, 0.260, 0.500, 100)}


def inline_connector(dash: str = "-03") -> cq.Workplane:
    """BeCu sleeve with a through bore and two slotted screws (drawn as their heads). Part frame: axis on
    Z, centered at the origin, screws on +X. Screw size and spacing read from the sketch (low)."""
    A, B, C, _ = INLINE[dash]
    s = cyl(mm(C) / 2, (0, 0, -mm(A) / 2), (0, 0, 1), mm(A)).cut(cyl(mm(B) / 2, (0, 0, -mm(A)), (0, 0, 1), 2 * mm(A)))
    head_d = 0.55 * mm(C) + 0.6
    for zs in (-0.25, 0.25):
        z = zs * mm(A)
        s = s.fuse(cyl(head_d / 2, (mm(C) / 2 - 0.2, 0, z), (1, 0, 0), 0.9))
    return W(s.clean())


# ------------------------------------------------------------------------- 101471 fish-spine bead
BEADS = {"-01": (0.110, 0.100, 0.053), "-02": (0.170, 0.156, 0.068), "-03": (0.185, 0.183, 0.087),
         "-07": (0.125, 0.125, 0.056)}   # page 7.1.1: "L", OD, ID in inches


def bead_string(p0, p1, dash: str = "-01") -> cq.Shape:
    """Fish-spine beads (95 % alumina, 450 C) strung from p0 to p1, drawn as the beads' envelope with
    one ring per bead so they read as beads."""
    Lb, OD, ID = (mm(v) for v in BEADS[dash])
    v = cq.Vector(*p1) - cq.Vector(*p0)
    n = max(1, int(v.Length // Lb))
    u = v.normalized()
    sols = []
    for i in range(n):
        a = cq.Vector(*p0) + u * (i * Lb)
        b = cyl(OD / 2, a.toTuple(), u.toTuple(), Lb * 0.92)
        sols.append(b.cut(cyl(ID / 2, (a - u).toTuple(), u.toTuple(), Lb + 2)))
    return cq.Compound.makeCompound(sols)


# ------------------------------------------------------------------------------------ self-check
RHO_1200C = (0.44e-3, 0.52e-3)   # ohm mm: Pt and Pt/Rh at 1200 C, approximate handbook range (low)
D1_HOT_OHM = 9.3 / 9.5           # D1 note 1: 9.3 V, 9.5 A at 1200 C


def _interference(a: cq.Shape, b: cq.Shape) -> float:
    try:
        return abs(a.intersect(b).Volume())
    except Exception:  # noqa: BLE001
        return float("nan")


def check(p: Params | None = None) -> list[tuple[str, bool, str]]:
    """Fidelity and sanity checks: every dimension HeatWave puts on its drawings, measured on the model,
    against the drawing (limit 0.1 %: published dimensions are built exactly); the photo
    variant against its measurements (recon/results/p1_mc.json); the element as one wire from lead to
    lead, clear of the alumina; and the datums in part.yaml against the code."""
    R = []
    for dash, d in DASHES.items():
        _, pp = spec(dash, p)
        b = body(dash, pp)
        bb = b.BoundingBox()
        t, L = mm(d.body_t), mm(d.stem_len)
        meas = {
            "button OD (drawing 1.00)": (bb.xlen, mm(pp.od)),
            "button + stem length (101275 'C')": (bb.zlen, t + L),
        }
        # stem OD and groove read off the solid with sections
        sec = b.intersect(cq.Solid.makeBox(20, 20, 0.05, cq.Vector(-10, -10, -t - 2)))
        meas["stem OD (drawing .25)"] = (sec.BoundingBox().xlen, mm(pp.stem_d))
        zg = -t - L + mm(d.groove_to_end) + mm(pp.clip_groove_w) / 2
        sec = b.intersect(cq.Solid.makeBox(20, 20, 0.05, cq.Vector(-10, -10, zg)))
        meas["clip groove bottom (drawing .25 - 2 x .02)"] = (sec.BoundingBox().xlen, mm(pp.stem_d - 2 * pp.clip_groove_d))
        sec = b.intersect(cq.Solid.makeBox(20, 20, 0.05, cq.Vector(-10, -10, -t - L + 0.5)))
        hole = math.sqrt(max(0.0, (math.pi * (mm(pp.stem_d) / 2) ** 2 - sec.Volume() / 0.05) / math.pi)) * 2
        meas["thermocouple bore (drawing .11)"] = (hole, mm(pp.tc_bore_d))
        lb = leads(dash, pp, "light").BoundingBox()
        meas["lead length below the button (drawing 1.25)"] = (-t - lb.zmin, mm(pp.lead_len))
        # thickness "A" and stem length "L" on their own: a section through the rim, outside the field and
        # inside the OD's edge break, runs from the heating surface to the button's back face
        rim = b.intersect(cq.Solid.makeBox(1.2, 1.0, t + 2, cq.Vector(11.0, -0.5, -t - 1))).BoundingBox()
        meas[f"button thickness (Table A 'A' {d.body_t:.2f})"] = (rim.zmax - rim.zmin, t)
        meas[f"stem length (Table A 'L' {d.stem_len:.2f})"] = (rim.zmin - bb.zmin, L)
        if pp.clip_groove:
            # the groove's two bottom circles: its width, and "B" from the stem end to its near edge (D1's side view)
            rg = mm(pp.stem_d) / 2 - mm(pp.clip_groove_d)
            zs = sorted(e_.Center().z for e_ in W(b).edges("%CIRCLE").vals() if abs(e_.radius() - rg) < 1e-3)
            meas["clip groove width (drawing .03)"] = (zs[-1] - zs[0], mm(pp.clip_groove_w))
            meas[f"clip groove position (Table A 'B' {d.groove_to_end:.2f})"] = (zs[0] - bb.zmin, mm(d.groove_to_end))
        # wire diameter, from a cut across the middle run clear of the bore
        xm = min(run_x(pp), key=abs)
        wc = element(dash, pp).intersect(cq.Solid.makeBox(2.0, 0.05, 8.0, cq.Vector(xm - 1.0, 3.0, -6.0))).BoundingBox()
        meas["element wire diameter (drawing .020)"] = (wc.xlen, mm(pp.wire_d))
        for k, (m_, ref) in meas.items():
            err = abs(m_ - ref) / ref * 100
            R.append((f"{dash} {k}", err <= 0.1, f"model {m_:.3f} mm, drawing {ref:.3f} mm, {err:.2f} % (limit 0.1 %: exact)"))
        v = b.Volume()
        R.append((f"{dash} body volume is positive and one solid", v > 0 and len(W(b).solids().vals()) == 1 and b.isValid(),
                  f"{v / 1000:.3f} cm3, alumina 3.9 g/cm3 -> {v / 1000 * 3.9:.1f} g"))
    for dash in list(DASHES) + list(VARIANTS):
        R += _element_checks(dash, None if dash in VARIANTS else p)
    R += _photo_checks()
    # the thermocouple fits the bore
    gap = (mm((p or P).tc_bore_d) - mm(TC_DASHES['-01'][1])) / 2
    R.append(("101689 insulator fits the 0.11 in. bore", gap > 0, f"radial gap {gap:.3f} mm"))
    # datums in part.yaml match the code
    R += check_yaml(p)
    return R


def _element_checks(dash: str, p: Params | None) -> list[tuple[str, bool, str]]:
    d, p = spec(dash, p)
    R = []
    b, e, l_ = body(dash, p), element(dash, p), leads(dash, p)
    z = levels(dash, p)
    # the element sits below the heating surface, so a flat carrier touches only the rim
    eb = element(dash, p, "light").BoundingBox()
    R.append((f"{dash} element below the heating surface", eb.zmax < 0, f"top of the runs {eb.zmax:.3f} mm"))
    rf = mm(p.rim_id) / 2
    xr = max(abs(x) for x in run_x(p)) + mm(p.run_groove_w) / 2
    R.append((f"{dash} {p.n_runs} runs fit the field", xr < rf, f"outer groove edge {xr:.2f} mm, field radius {rf:.2f} mm"))
    # one wire from lead hole to lead hole: consecutive pieces meet
    pcs = element_pieces(dash, p)
    ends = []
    for pc in pcs:
        a, bb = (pc[1], pc[2]) if pc[0] == "line" else (pc[1], pc[3]) if pc[0] == "arc" else (pc[1], pc[1])
        ends.append((a, bb))
    gaps = [(ends[i][1] - ends[i + 1][0]).Length for i in range(len(ends) - 1)]
    p0, p1 = ends[0][0], ends[-1][1]
    at_leads = (abs(p0.x + mm(p.lead_x)) < 1e-6 and abs(p1.x - mm(p.lead_x)) < 1e-6 and abs(p0.y - mm(p.lead_y)) < 1e-6)
    R.append((f"{dash} element is one wire from the -x lead to the +x lead", max(gaps) < 1e-6 and at_leads,
              f"{len(pcs)} pieces, largest gap {max(gaps):.1e} mm"))
    bends = [cq.Edge.makeThreePointArc(pc[1], pc[2], pc[3]) for pc in pcs if pc[0] == "arc"]
    rmin = min(_arc_radius(pc) for pc in pcs if pc[0] == "arc")
    R.append((f"{dash} wire bends no tighter than 1.1 wire radii", rmin >= 1.1 * mm(p.wire_d) / 2 - 1e-9,
              f"{len(bends)} bends, tightest {rmin:.3f} mm (wire radius {mm(p.wire_d) / 2:.3f} mm)"))
    # the wire is clear of the alumina everywhere (it lies in its grooves, holes and channels)
    vi = _interference(b, e)
    R.append((f"{dash} element clear of the alumina", vi < 1e-3, f"overlap {vi:.4f} mm3 of {e.Volume():.2f} mm3"))
    vl = _interference(b, l_)
    R.append((f"{dash} leads clear of the alumina", vl < 1e-3, f"overlap {vl:.4f} mm3"))
    # hot resistance from the wire length, against D1's 9.3 V / 9.5 A at 1200 C (approximate: resistivity band)
    wl = wire_length(dash, p)
    A = math.pi * (mm(p.wire_d) / 2) ** 2
    lo, hi = (rho * wl["element_mm"] / A for rho in RHO_1200C)
    lo2, hi2 = (rho * (wl["element_mm"] + wl["leads_mm"]) / A for rho in RHO_1200C)
    ok = lo < D1_HOT_OHM * 1.5 and hi2 > D1_HOT_OHM / 1.5
    R.append((f"{dash} wire length agrees with D1's hot resistance (within 1.5x)", ok,
              f"element {wl['element_mm']:.0f} mm ({wl['exposed_runs_mm']:.0f} exposed) -> {lo:.2f}-{hi:.2f} ohm; with the "
              f"lead cores {lo2:.2f}-{hi2:.2f} ohm; D1 {D1_HOT_OHM:.2f} ohm"))
    return R


def _arc_radius(pc) -> float:
    a, m, b = pc[1], pc[2], pc[3]
    ab, am, mb = (b - a).Length, (m - a).Length, (b - m).Length
    s = (ab + am + mb) / 2
    area = math.sqrt(max(s * (s - ab) * (s - am) * (s - mb), 1e-300))
    return ab * am * mb / (4 * area)


def _photo_checks() -> list[tuple[str, bool, str]]:
    """The photo-2000 variant reproduces what recon/ measured on P1 (median of the 40 refits), within 2 %
    or half the refits' 16-84 % range, whichever is wider."""
    import json
    f = Path(__file__).with_name("recon") / "results" / "p1_mc.json"
    if not f.exists():
        return [("photo-2000 against recon/results/p1_mc.json", False, "missing")]
    st = json.loads(f.read_text())["stats"]
    d, p = spec("photo-2000")
    pairs = {
        "button thickness": (mm(d.body_t), "t", 1.0),
        "stem diameter": (mm(p.stem_d), "rs", 2.0),
        "stem length": (mm(d.stem_len), "ls", 1.0),
        "field diameter": (mm(p.rim_id), "rf", 2.0),
        "run pitch": (mm(p.run_pitch), "pitch_mm", 1.0),
        "lead x": (mm(p.lead_x), "xl", 1.0),
        "lead coil OD": (mm(p.lead_coil_od), "rl", 2.0),
        "recess depth": (mm(p.recess_depth), "far_wall_corner_depth_mm", 1.0),
    }
    R = []
    for k, (model, key, scale) in pairs.items():
        s = st[key]
        med, lo, hi = (s[q] * scale for q in ("median", "p16", "p84"))
        tol = max(0.02 * abs(med), (hi - lo) / 2)
        R.append((f"photo-2000 {k} matches P1", abs(model - med) <= tol,
                  f"model {model:.3f} mm, P1 {med:.3f} mm (16-84 %: {lo:.3f}-{hi:.3f}), limit +-{tol:.3f}"))
    R.append(("photo-2000 run count matches P1", p.n_runs == int(st["n_runs"]["median"]),
              f"model {p.n_runs}, P1 {int(st['n_runs']['median'])}"))
    return R


def check_yaml(p: Params | None = None) -> list[tuple[str, bool, str]]:
    import yaml
    f = Path(__file__).with_name("part.yaml")
    if not f.exists():
        return [("part.yaml present", False, "missing")]
    y = yaml.safe_load(f.read_text())
    R = []
    for dash in list(DASHES) + list(VARIANTS):
        want = datums(dash, None if dash in VARIANTS else p)
        got = (y.get("datums") or {}).get(dash) or {}
        bad = []
        for k, v in want.items():
            g = got.get(k)
            if g is None:
                bad.append(f"{k} missing")
                continue
            for kk, vv in v.items():
                if kk == "note":
                    continue
                if g.get(kk) != vv:
                    bad.append(f"{k}.{kk}: yaml {g.get(kk)} vs code {vv}")
        R.append((f"part.yaml datums match the code ({dash})", not bad, "match" if not bad else "; ".join(bad[:4])))
    return R


def export(out: Path, stl: bool = False, detail: str = "full") -> None:
    """STEP of each dash number and variant (body, element, leads as named solids); STL of the merged
    solid with stl=True."""
    out.mkdir(parents=True, exist_ok=True)
    for dash in list(DASHES) + list(VARIANTS):
        assy = cq.Assembly(name=f"heatwave_102746{dash if dash.startswith('-') else '_' + dash}")
        for n, d in heater(dash, detail=detail).items():
            assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
        stem = f"heatwave_102746{dash if dash.startswith('-') else '_' + dash}"
        assy.export(str(out / f"{stem}.step"))
        if stl:
            cq.exporters.export(heater_solid(dash), str(out / f"{stem}.stl"), tolerance=0.02, angularTolerance=0.1)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--export", type=Path, help="write a STEP of each dash number and variant here")
    ap.add_argument("--stl", action="store_true", help="with --export, also write an STL of each")
    ap.add_argument("--datums", action="store_true", help="print the datums as YAML (to paste into part.yaml)")
    a = ap.parse_args()
    if a.datums:
        import yaml
        print(yaml.safe_dump({"datums": {k: datums(k) for k in list(DASHES) + list(VARIANTS)}}, sort_keys=False,
                             default_flow_style=None))
        return 0
    res = check()
    for c, ok, m in res:
        print(f"{'pass' if ok else 'FAIL'}  {c}: {m}")
    if a.export:
        export(a.export, stl=a.stl)
        print(f"wrote STEP{' and STL' if a.stl else ''} to {a.export}")
    return 0 if all(ok for _, ok, _ in res) else 1


if __name__ == "__main__":
    sys.exit(main())

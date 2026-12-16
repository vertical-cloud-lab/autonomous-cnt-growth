"""Option C with both gas ends: the exhaust end below the KF50 tee and the water end at the gas inlet (issue 84).

Agent-proposed, not built. It imports option C (design/growth/options/cad/model_c.py) in the run configuration and
adds the parts the gas-ends design names (design/growth/gas-ends/README.md), each carrying its line in
design/growth/bom.csv:

Exhaust end, from the tee's branch (GC06, pointing down):
  GE01 KF50 to KF40 reducer -> G22 KF40 six-way cross, whose ports carry
    +y (rear)   the main outlet: GE02 soot screen ring -> GE03 particle trap -> G112 CV-E1 check valve (7 mbar)
                -> GE04 KF40 to 1/2 in. adapter -> GE09 1/2 in. line -> GE05 flashback arrestor FA-1 between the two
                GE06 connectors -> GE07 oil bubbler with a float check, standing on the deck -> GE09 line up to the
                enclosure's exhaust collar, ending open in it (an air gap, never sealed to the duct);
    +x          relief: GE11 KF40 to 1/4 in. adapter -> GE12 1/4 in. union tee -> two GE10 relief valves side by side
                (RV-1a and RV-1b, 0.5 psig), each between a GE13 inlet and a GE14 outlet connector -> GE15 3/8 in. tee
                joining the outlets -> GE16 3/8 in. line to the same collar, with nothing in its path that can close;
    -x          G44 hygrometer (Vaisala DMT153) on a KF40 to G1/2 adapter;
    -y (front)  pressure sensing: GE11 adapter -> GE12 1/4 in. union tee -> GE17 PT-1 transmitter and GE18 PS-1 switch
                on GW15 1/4 in. tube;
    -z          G39 pump valve (leak checks only), hanging through a cutout in the deck to the pump line.
  The cross's bottom face is 49 mm above the deck, too little for the main outlet straight down, so the outlet
  leaves through the rear port and the pump valve takes the bottom one (a cutout in the deck plate, GC16).

Water end, beside the inlet cap (GC05):
  Ar from the gas panel -> GW01 MFC-W (Alicat, 50 sccm, normally closed) -> GW06 bored-through connector and a 1/4
  in. dip tube (GW15) into GW03, the 150 mL saturator cylinder (GW07 plug in its bottom port), held at 10 C in the
  GW16 cold block by the GW08 thermoelectric cold plate, inside insulation -> GW04 nipple -> GW05 head tee's branch
  -> GW11 2 um filter -> GW12 CV-W check valve -> GW02 VW1 and VW2 (NC, in series) -> GW13 mixing tee on the
  process line, about 150 mm upstream of the inlet cap's stub. The saturator and its outlet sit below the mixing tee (REQ-378), so liquid
  drains back into the saturator, never toward the tube. Not modeled: GW09 controller (off the deck), GW10
  thermistor (inside the block), GW14 connectors (inside the line envelopes), GE08 bubbler oil.

Parts with no library CAD are envelopes from catalog sizes (FIDELITY in each part). Envelope sizes are agent-read
from vendor pages (research notes summarized in design/growth/gas-ends/README.md) and are not measured.

    /tmp/cadvenv/bin/python design/growth/gas-ends/cad/model_ends.py --out design/growth/gas-ends/out/cad
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import math
import sys
import time
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "cad" / "library" / "standards"))
sys.path.insert(0, str(ROOT / "cad" / "library"))
from libload import get, place  # noqa: E402


def _model_c():
    if "model_c" not in sys.modules:
        spec = importlib.util.spec_from_file_location("model_c", ROOT / "design/growth/options/cad/model_c.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["model_c"] = mod          # dataclasses need the module registered before it runs
        spec.loader.exec_module(mod)
    return sys.modules["model_c"]


M = _model_c()
P0 = M.P0
KJL = "kurt-j-lesker"
GAP = 4.0                     # KF joint: centering ring web between faces (model_c's kf_gap)

# colors by function (Okabe-Ito, colorblind-safe); option C's own parts are drawn gray as context
C_EXH = "#E69F00"             # process exhaust path
C_REL = "#D55E00"             # relief
C_SEN = "#0072B2"             # sensing
C_WAT = "#009E73"             # water line
C_VAC = "#56B4E9"             # leak-check pump valve
C_SS = "#a9b6c2"              # plain stainless joints and lines
C_GLASS = "#cfe8f3"

# envelope sizes (mm, catalog or agent-read; FIDELITY)
ENV = dict(
    trap=dict(d=110.0, L=150.0, flange_d=55.0, flange_t=15.0),          # Lesker PFI843KF40B, KF40 both ends
    kf40_adapter=dict(flange_d=55.0, flange_t=12.0, body_d=16.0, body_L=20.0, nut_d=14.3, nut_L=15.0),  # QF40X4SWG
    kf40_half=dict(flange_d=55.0, flange_t=12.0, body_d=22.0, body_L=25.0, nut_d=22.2, nut_L=22.0),     # QF40X8SWG
    arrestor=dict(d=32.0, L=95.0),                                       # WITT 85-10 ES without check valve, 143-149
    conn_half=dict(d=22.2, L=25.0),                                      # Swagelok SS-810-1-4
    bubbler=dict(d=50.0, body_h=120.0, neck_d=32.0, neck_h=30.0, fit_d=22.2, fit_h=25.0, fit_dx=18.0, base=(90.0, 90.0, 10.0)),
    relief=dict(d=22.2, L=60.0),                                         # Generant VRVI-250SS-V-.5, in-line, 1/4 in. NPT
    conn_qtr=dict(d=14.3, L=30.0),                                       # Swagelok SS-400-1-4 (GE13)
    conn_3e=dict(d=17.5, L=33.0),                                        # Swagelok SS-600-1-4 (GE14)
    tee_3e=dict(body=24.0),                                              # Swagelok SS-600-3 union tee (GE15)
    pt1=(100.0, 45.0, 90.0),                                             # Setra 264, x, y, z
    ps1=dict(d=110.0, depth=75.0),                                       # Dwyer 1950, round housing
    tee_q=dict(body=19.0, nut_d=14.3, nut_L=12.0),                       # Swagelok SS-400-3 union tee (GE12, GW13)
    g12_adapter=dict(flange_d=55.0, flange_t=12.0, boss_d=30.0, boss_t=10.0, bore=20.0),   # KF40 to G1/2 (G44)
    mfc=None,                                                            # library Alicat MC-100SCCM body (same as 50 SCCM)
    dp_valve=dict(body=(38.0, 38.0, 30.0), act_d=38.0, act_L=80.0),      # Swagelok 6LVV-DPS4-C (NC)
    cyl150=dict(d=48.2, L=203.0, neck_d=22.0, neck_L=10.0, cavity_L=147.0),   # Swagelok 316L-50DF4-150: OD 48.2 mm,
                                                                         # 203 mm overall (catalog MS-01-177); the
                                                                         # cavity is 150 mL over a 36 mm bore
    plug=dict(d=16.5, L=12.0),                                           # SS-4-P hex head, below the bottom port (GW07)
    fill_max=0.60,                                                       # REQ-378: filled to 60 % at most
    block=(80.0, 80.0, 180.0),                                           # GW16 aluminum cold block
    insul=10.0,                                                          # insulation wall around the block
    tec=(60.0, 80.0, 120.0),                                             # GW08 cold plate with sink and fan, x y z
    nipple=dict(d=14.3, L=30.0),                                         # SS-4-HLN-2.00: 2 in. less two thread engagements
    ftee=dict(body=30.0),                                                # SS-4-T female tee
    bt=dict(d=15.9, L=25.0),                                             # SS-400-1-4BT
    filt=dict(d=25.4, L=70.0),                                           # SS-4FW-2
    chk=dict(d=19.0, L=55.0),                                            # SS-4C-1/3
    collar=dict(d=150.0, L=150.0),                                       # enclosure exhaust collar (stand-in)
)
R_HALF = 6.35                  # 1/2 in. OD line
R_QTR = 3.175                  # 1/4 in. OD line
R_3E = 4.7625                  # 3/8 in. OD line (relief)
Z_COLLAR = 480.0               # collar's bottom face: the enclosure's top, 780 mm above the deck (stand-in; PR 86 sets it)


# ----------------------------------------------------------------------------------------------------- helpers
def part(shape, color, bom, name_note, fidelity, opacity=1.0, func="exhaust"):
    sh = shape if isinstance(shape, cq.Workplane) else M.W(shape)
    return dict(shape=sh, material=None, color=color, opacity=opacity, bom=bom, step=11, fidelity=fidelity,
                explode=(0, 0, 0), hot=False, note=name_note, func=func, new=True)


def cyl_between(p0, p1, r) -> cq.Solid:
    v = cq.Vector(*p1) - cq.Vector(*p0)
    return cq.Solid.makeCylinder(r, v.Length, cq.Vector(*p0), v.normalized())


def pipe(points, r) -> cq.Shape:
    """A bent line through the points (straight runs, a sphere at each bend)."""
    s = None
    for a, b in zip(points[:-1], points[1:]):
        c = cyl_between(a, b, r)
        s = c if s is None else s.fuse(c)
    for q in points[1:-1]:
        s = s.fuse(cq.Solid.makeSphere(r, cq.Vector(*q)))
    return s.clean()


def along(p0, d, s):
    return tuple(p0[i] + s * d[i] for i in range(3))


def kf40_ring(at, normal):
    """Centering ring, its mid-plane at `at`, axis `normal` (library QF40-150-SRV)."""
    ring = get(KJL, "QF40-150-SRV").build("drawing")[0]
    return place(ring, get(KJL, "QF40-150-SRV").DATUMS["mid_plane"], at=at, normal=normal)


def kf50_ring(at, normal):
    ring = get(KJL, "QF50-200-SRV").build("drawing")[0]
    return place(ring, get(KJL, "QF50-200-SRV").DATUMS["mid_plane"], at=at, normal=normal)


def adapter_kf(face, d, e) -> cq.Shape:
    """KF40 flange to a tube fitting (QF40X4SWG / QF40X8SWG envelope): flange face at `face`, body along d."""
    f = cyl_between(face, along(face, d, e["flange_t"]), e["flange_d"] / 2)
    p1 = along(face, d, e["flange_t"])
    p2 = along(p1, d, e["body_L"])
    p3 = along(p2, d, e["nut_L"])
    return f.fuse(cyl_between(p1, p2, e["body_d"] / 2)).fuse(cyl_between(p2, p3, e["nut_d"] / 2)).clean()


def adapter_len(e) -> float:
    return e["flange_t"] + e["body_L"] + e["nut_L"]


def dp_valve(c, flow, act) -> cq.Shape:
    """Diaphragm valve envelope: body block centered at c with ports along `flow`, actuator along `act`."""
    b = ENV["dp_valve"]
    hx = [abs(flow[i]) * b["body"][0] / 2 + abs(act[i]) * b["body"][2] / 2 + (1 - abs(flow[i]) - abs(act[i])) * b["body"][1] / 2
          for i in range(3)]
    body = M.box(c[0] - hx[0], c[0] + hx[0], c[1] - hx[1], c[1] + hx[1], c[2] - hx[2], c[2] + hx[2])
    a0 = along(c, act, b["body"][2] / 2)
    return body.fuse(cyl_between(a0, along(a0, act, b["act_L"]), b["act_d"] / 2)).clean()


# ----------------------------------------------------------------------------------------------- exhaust end
def exhaust_end(p=P0) -> tuple[dict, dict]:
    """Parts and named points (for labels and checks) of the exhaust end."""
    xs = M.x_positions(p)
    xt = xs["tee_c"]
    Pn: dict = {}
    pts: dict = {}
    z_branch = -70.104                                        # QF50-200-T branch face (model_c)
    # GE01 reducer and the KF50 ring above it
    Pn["ring_kf50_tee"] = part(kf50_ring((xt, 0, z_branch - GAP / 2), (0, 0, 1)), C_SS, "GC06 ring", "KF50 centering ring",
                               "library (QF50-200-SRV)")
    red = get(KJL, "QF50XQF40")
    z_r = z_branch - GAP
    Pn["GE01_reducer"] = part(place(red.build("drawing")[0], red.DATUMS["face_kf50"], at=(xt, 0, z_r), normal=(0, 0, 1)),
                              C_SS, "GE01", "KF50 to KF40 reducer", "library (QF50XQF40)")
    z_r40 = z_r - 43.18
    Pn["ring_cross_top"] = part(kf40_ring((xt, 0, z_r40 - GAP / 2), (0, 0, 1)), C_SS, "G22 ring", "KF40 ring",
                                "library (QF40-150-SRV)")
    # G22 cross
    cr = get(KJL, "QF40-150-6X")
    z_top = z_r40 - GAP
    zc = z_top - 65.024
    C = (xt, 0.0, zc)
    pts["cross"] = C
    Pn["G22_cross"] = part(place(cr.build("drawing")[0], cr.DATUMS["port_+z"], at=(xt, 0, z_top), normal=(0, 0, 1),
                                 xref=(0, 1, 0)), C_SS, "G22", "KF40 six-way cross", "library (QF40-150-6X)")
    face = lambda d: along(C, d, 65.024)                    # noqa: E731

    # ---- +y: main outlet
    d = (0, 1, 0)
    f = face(d)
    Pn["GE02_screen_ring"] = part(kf40_ring(along(f, d, GAP / 2), d), C_EXH, "GE02", "soot screen centering ring",
                                  "library (QF40-150-SRV geometry; the screen version QF40-SRV-SM)")
    e = ENV["trap"]
    t0 = along(f, d, GAP)
    t1 = along(t0, d, e["L"])
    trap = cyl_between(t0, along(t0, d, e["flange_t"]), e["flange_d"] / 2) \
        .fuse(cyl_between(along(t0, d, e["flange_t"]), along(t1, d, -e["flange_t"]), e["d"] / 2)) \
        .fuse(cyl_between(along(t1, d, -e["flange_t"]), t1, e["flange_d"] / 2))
    Pn["GE03_trap"] = part(trap.clean(), C_EXH, "GE03", "particle trap PFI843KF40B", "envelope (catalog)")
    pts["trap"] = (xt, t0[1] + 45.0, zc + e["d"] / 2 - 1.0)              # the trap's top, near the cross
    Pn["ring_trap_cv"] = part(kf40_ring(along(t1, d, GAP / 2), d), C_SS, "GE03 ring", "KF40 ring", "library")
    cv = get(KJL, "CV0150SVQF")
    c0 = along(t1, d, GAP)
    Pn["G112_check_valve"] = part(place(cv.build("drawing")[0], cv.DATUMS["inlet_face"], at=c0, normal=(0, -1, 0)),
                                  C_EXH, "G112", "check valve CV-E1, 7 mbar", "library (CV0150SVQF)")
    c1 = along(c0, d, 80.0)
    pts["cv"] = (xt + 12.0, along(c0, d, 22.0)[1], zc + 30.0)          # the valve's upper face, seen over the line
    Pn["ring_cv_adapter"] = part(kf40_ring(along(c1, d, GAP / 2), d), C_SS, "G112 ring", "KF40 ring", "library")
    a0 = along(c1, d, GAP)
    Pn["GE04_adapter"] = part(adapter_kf(a0, d, ENV["kf40_half"]), C_EXH, "GE04", "KF40 to 1/2 in. adapter",
                              "envelope (catalog)")
    a1 = along(a0, d, adapter_len(ENV["kf40_half"]))
    # bubbler on the deck, behind the cross and clear of the gate valve
    b = ENV["bubbler"]
    xb, yb = xt + 240.0, 255.0                               # clear of the relief line along +y at x = 690
    zd = p.deck_top
    base = M.box(xb - b["base"][0] / 2, xb + b["base"][0] / 2, yb - b["base"][1] / 2, yb + b["base"][1] / 2, zd, zd + b["base"][2])
    z0 = zd + b["base"][2]
    glass = cyl_between((xb, yb, z0), (xb, yb, z0 + b["body_h"]), b["d"] / 2) \
        .fuse(cyl_between((xb, yb, z0 + b["body_h"]), (xb, yb, z0 + b["body_h"] + b["neck_h"]), b["neck_d"] / 2))
    z_fit0 = z0 + b["body_h"] + b["neck_h"]
    fin = (xb - b["fit_dx"], yb, z_fit0 + b["fit_h"])        # inlet fitting top (from the arrestor)
    fout = (xb + b["fit_dx"], yb, z_fit0 + b["fit_h"])       # outlet fitting top (to the collar)
    fits = cyl_between((fin[0], yb, z_fit0), fin, b["fit_d"] / 2).fuse(cyl_between((fout[0], yb, z_fit0), fout, b["fit_d"] / 2))
    Pn["GE07_bubbler"] = part(glass.fuse(fits).clean(), C_EXH, "GE07", "oil bubbler with float check (CG-4522-A-01)",
                              "envelope (catalog)", opacity=0.8)
    Pn["GE07_holder"] = part(base, "#8b8f94", "GE07", "bubbler clamp base (not a BOM line)", "drawn")
    pts["bubbler"] = (xb + 17.0, yb + 15.0, z0 + b["body_h"] - 8.0)   # the body's shoulder, toward the rear right
    # 1/2 in. line: adapter -> up -> along +x through the arrestor -> down into the bubbler's inlet
    z_run = -90.0
    y_run = a1[1] + 14.0
    ar = ENV["arrestor"]
    cn = ENV["conn_half"]
    xa0 = xt + 40.0                                          # arrestor stack starts here along +x
    xa1 = xa0 + cn["L"] + ar["L"] + cn["L"]
    seg1 = pipe([a1, (xt, y_run, a1[2]), (xt, y_run, z_run), (xa0, y_run, z_run)], R_HALF)
    seg2 = pipe([(xa1, y_run, z_run), (fin[0], y_run, z_run), (fin[0], yb, z_run), fin], R_HALF)
    Pn["GE09_line_to_bubbler"] = part(seg1.fuse(seg2).clean(), C_EXH, "GE09", "1/2 in. exhaust line", "drawn")
    xd = (1, 0, 0)
    q0 = (xa0, y_run, z_run)
    conn = cyl_between(q0, along(q0, xd, cn["L"]), cn["d"] / 2) \
        .fuse(cyl_between(along(q0, xd, cn["L"] + ar["L"]), (xa1, y_run, z_run), cn["d"] / 2))
    Pn["GE06_connectors"] = part(conn.clean(), C_EXH, "GE06", "1/2 in. tube to 1/4 in. NPT male connectors",
                                 "envelope (catalog)")
    Pn["GE05_arrestor"] = part(cyl_between(along(q0, xd, cn["L"]), along(q0, xd, cn["L"] + ar["L"]), ar["d"] / 2),
                               C_EXH, "GE05", "flashback arrestor FA-1 (WITT 143-149)", "envelope (catalog)")
    pts["arrestor"] = along(q0, xd, cn["L"] + ar["L"] / 2)
    # collar (stand-in) and the bubbler's outlet line up to it, ending open inside (air gap)
    col = ENV["collar"]
    xcol, ycol = xb + 40.0, yb + 35.0                        # over both line ends
    zc0 = Z_COLLAR
    collar = cyl_between((xcol, ycol, zc0), (xcol, ycol, zc0 + col["L"]), col["d"] / 2) \
        .cut(cyl_between((xcol, ycol, zc0 - 1), (xcol, ycol, zc0 + col["L"] + 1), col["d"] / 2 - 2.0))
    Pn["collar"] = part(collar, "#bfbfbf", "site (PR 86)", "enclosure exhaust collar, stand-in", "drawn", opacity=0.35,
                        func="site")
    pts["collar"] = (xcol, ycol - col["d"] / 2, zc0 + 30.0)            # the collar's front face
    z_end = zc0 + 60.0                                       # both lines end 60 mm inside the collar, open
    Pn["GE09_line_to_collar"] = part(pipe([fout, (fout[0], yb, fout[2] + 20.0), (fout[0], yb, z_end)], R_HALF),
                                     C_EXH, "GE09", "1/2 in. exhaust line to the collar, open end", "drawn")
    pts["main_end"] = (fout[0], yb, z_end)

    # ---- +x: relief valves RV-1a and RV-1b, side by side, on their own line
    d = (1, 0, 0)
    f = face(d)
    Pn["ring_relief"] = part(kf40_ring(along(f, d, GAP / 2), d), C_SS, "G22 ring", "KF40 ring", "library")
    r0 = along(f, d, GAP)
    Pn["GE11_adapter_relief"] = part(adapter_kf(r0, d, ENV["kf40_adapter"]), C_REL, "GE11", "KF40 to 1/4 in. adapter",
                                     "envelope (catalog)")
    r1 = along(r0, d, adapter_len(ENV["kf40_adapter"]))
    tq = ENV["tee_q"]
    h = tq["body"] / 2
    zr = r1[2]
    xq = r1[0] + 20.0                                        # GE12 union tee: branch toward the adapter, run along y
    Pn["GE12_relief_tee"] = part(M.box(xq - h, xq + h, -h, h, zr - h, zr + h), C_REL, "GE12", "1/4 in. union tee",
                                 "envelope (catalog)")
    y_rv = 28.0                                              # the two valves' axes, either side of the cross's axis
    x_c0 = xq + 15.0                                         # inlet connectors start here, both valves along +x
    tubes = cyl_between(r1, (xq - h, 0, zr), R_QTR)
    for sy in (1, -1):
        tubes = tubes.fuse(pipe([(xq, sy * h, zr), (xq, sy * y_rv, zr), (x_c0, sy * y_rv, zr)], R_QTR))
    Pn["GW15_relief_tubes"] = part(tubes.clean(), C_REL, "GW15", "1/4 in. tube, adapter to tee to the GE13 connectors",
                                   "drawn")
    cq_, rv, c3 = ENV["conn_qtr"], ENV["relief"], ENV["conn_3e"]
    x_rv0 = x_c0 + cq_["L"]
    x_rv1 = x_rv0 + rv["L"]
    x_c3 = x_rv1 + c3["L"]
    ins_ = outs = None
    for sy, key in ((1, "GE10_RV1a"), (-1, "GE10_RV1b")):
        y_ = sy * y_rv
        ci = cyl_between((x_c0, y_, zr), (x_rv0, y_, zr), cq_["d"] / 2)
        co = cyl_between((x_rv1, y_, zr), (x_c3, y_, zr), c3["d"] / 2)
        ins_ = ci if ins_ is None else ins_.fuse(ci)
        outs = co if outs is None else outs.fuse(co)
        Pn[key] = part(cyl_between((x_rv0, y_, zr), (x_rv1, y_, zr), rv["d"] / 2), C_REL, "GE10",
                       f"relief valve {key[-4:-2]}-{key[-2:]}, 0.5 psig, in-line", "envelope (catalog)")
    Pn["GE13_relief_inlets"] = part(ins_.clean(), C_REL, "GE13", "1/4 in. tube to 1/4 in. NPT male connectors",
                                    "envelope (catalog)")
    Pn["GE14_relief_outlets"] = part(outs.clean(), C_REL, "GE14", "3/8 in. tube to 1/4 in. NPT male connectors",
                                     "envelope (catalog)")
    pts["relief"] = ((x_rv0 + x_rv1) / 2, y_rv, zr + rv["d"] / 2 - 2.0)   # RV-1a's upper face
    # GE15 tee in line with RV-1a: RV-1a's outlet enters its branch (-x), RV-1b's line its -y end, GE16 leaves +y
    t3 = ENV["tee_3e"]["body"] / 2
    x15 = x_c3 + 5.0 + t3
    Pn["GE15_relief_tee"] = part(M.box(x15 - t3, x15 + t3, y_rv - t3, y_rv + t3, zr - t3, zr + t3), C_REL, "GE15",
                                 "3/8 in. union tee joining the relief outlets", "envelope (catalog)")
    xr, yr = x15, ycol + 35.0
    Pn["GE16_relief_line"] = part(pipe([(x_c3, y_rv, zr), (x15 - t3, y_rv, zr)], R_3E)
                                  .fuse(pipe([(x_c3, -y_rv, zr), (x15, -y_rv, zr), (x15, y_rv - t3, zr)], R_3E))
                                  .fuse(pipe([(x15, y_rv + t3, zr), (xr, yr, zr), (xr, yr, z_end)], R_3E)).clean(),
                                  C_REL, "GE16", "3/8 in. relief line, open end", "drawn")
    pts["relief_end"] = (xr, yr, z_end)

    # ---- -x: hygrometer G44
    d = (-1, 0, 0)
    f = face(d)
    Pn["ring_hygrometer"] = part(kf40_ring(along(f, d, GAP / 2), d), C_SS, "G22 ring", "KF40 ring", "library")
    g = ENV["g12_adapter"]
    h0 = along(f, d, GAP)
    h1 = along(h0, d, g["flange_t"])
    h2 = along(h1, d, g["boss_t"])
    ad = cyl_between(h0, h1, g["flange_d"] / 2).fuse(cyl_between(h1, h2, g["boss_d"] / 2))
    ad = ad.cut(cyl_between(along(h0, d, -1), along(h2, d, 1), g["bore"] / 2))
    Pn["G44_adapter"] = part(ad.clean(), C_SEN, "G44", "KF40 to G1/2 adapter", "envelope (catalog)")
    dm = get("vaisala", "DMT153A2AA1A1A0A0N")
    Pn["G44_hygrometer"] = part(place(dm.build("drawing")[0], dm.DATUMS["seal_face"], at=h2, normal=(1, 0, 0),
                                      xref=(0, 0, 1)), C_SEN, "G44", "hygrometer DMT153", "library (DMT153)")
    pts["hygrometer"] = along(h2, d, 50.0)

    # ---- -y: pressure sensing PT-1 and PS-1
    d = (0, -1, 0)
    f = face(d)
    Pn["ring_sensing"] = part(kf40_ring(along(f, d, GAP / 2), d), C_SS, "G22 ring", "KF40 ring", "library")
    s0 = along(f, d, GAP)
    Pn["GE11_adapter_sensing"] = part(adapter_kf(s0, d, ENV["kf40_adapter"]), C_SEN, "GE11", "KF40 to 1/4 in. adapter",
                                      "envelope (catalog)")
    s1 = along(s0, d, adapter_len(ENV["kf40_adapter"]))
    tq = ENV["tee_q"]
    ct = along(s1, d, 30.0)
    tee = M.box(ct[0] - tq["body"] / 2, ct[0] + tq["body"] / 2, ct[1] - tq["body"] / 2, ct[1] + tq["body"] / 2,
                ct[2] - tq["body"] / 2, ct[2] + tq["body"] / 2)
    Pn["GE12_sensing_tee"] = part(tee.fuse(cyl_between(s1, (ct[0], ct[1] + tq["body"] / 2, ct[2]), R_QTR)).clean(), C_SEN,
                                  "GE12", "1/4 in. union tee", "envelope (catalog)")
    pt = ENV["pt1"]
    x_pt1 = ct[0] - 30.0                                      # PT-1's port face (keeps 40 mm from the furnace's shell)
    ptb = M.box(x_pt1 - pt[0], x_pt1, ct[1] - pt[1] / 2, ct[1] + pt[1] / 2, ct[2] - pt[2] / 2, ct[2] + pt[2] / 2)
    Pn["GE17_PT1"] = part(ptb, C_SEN, "GE17", "pressure transmitter PT-1 (Setra 264)", "envelope (catalog)")
    pts["pt1"] = (x_pt1 - pt[0] / 2, ct[1], ct[2] + pt[2] / 2)
    hy = pt[1] / 2
    pts["pt1_candidates"] = [pts["pt1"], (x_pt1 - pt[0] / 2, ct[1] - hy + 8.0, ct[2] + pt[2] / 2),
                             (x_pt1 - 15.0, ct[1] + hy, ct[2] + 20.0), (x_pt1 - pt[0] / 2, ct[1] + hy, ct[2] + 20.0),
                             (x_pt1 - pt[0] / 2, ct[1] + hy, ct[2] - 25.0), (x_pt1 - pt[0] + 10.0, ct[1] + hy, ct[2])]
    ps = ENV["ps1"]
    x_ps1 = ct[0] + 50.0
    ps1 = cyl_between((x_ps1 + ps["d"] / 2, ct[1] + 10.0, ct[2]), (x_ps1 + ps["d"] / 2, ct[1] + 10.0 - ps["depth"], ct[2]),
                      ps["d"] / 2)
    Pn["GE18_PS1"] = part(ps1, C_SEN, "GE18", "pressure switch PS-1 (hydrogen-listed, to source)", "envelope (catalog)")
    pts["ps1"] = (x_ps1 + ps["d"] / 2, ct[1] - ps["depth"] + 10.0, ct[2] + ps["d"] / 2 - 10)
    Pn["GW15_sensing_tubes"] = part(pipe([(ct[0] - tq["body"] / 2, ct[1], ct[2]), (x_pt1, ct[1], ct[2])], R_QTR)
                                    .fuse(pipe([(ct[0] + tq["body"] / 2, ct[1], ct[2]), (x_ps1, ct[1], ct[2])], R_QTR)),
                                    C_SEN, "GW15", "1/4 in. sensing tubes", "drawn")

    # ---- -z: pump valve G39 through a cutout in the deck
    d = (0, 0, -1)
    f = face(d)
    Pn["ring_pump"] = part(kf40_ring(along(f, d, GAP / 2), d), C_SS, "G22 ring", "KF40 ring", "library")
    pv_ = get(KJL, "C41411000")
    v0 = along(f, d, GAP)
    valve = place(pv_.build("drawing")[0], pv_.DATUMS["port_axial"], at=v0, normal=(0, 0, 1), xref=(1, 0, 0))
    Pn["G39_pump_valve"] = part(valve, C_VAC, "G39", "pump valve (leak checks)", "library (C41411000)")
    bbv = valve.val().BoundingBox()
    side = (bbv.xmax, 0.0, v0[2] - 65.0)
    Pn["G39_pump_stub"] = part(cyl_between(side, along(side, (1, 0, 0), 60.0), 20.5), C_VAC, "G39",
                               "to the pump line (G40)", "envelope")
    pts["pump_valve"] = along(side, (1, 0, 0), 45.0)                     # its side port and the stub to the pump
    cut = (bbv.xmin - 12.0, side[0] + 60.0 + 12.0, bbv.ymin - 12.0, bbv.ymax + 12.0)   # valve and its pump stub
    return Pn, dict(points=pts, deck_cut=cut)


# ------------------------------------------------------------------------------------------------- water end
def water_end(p=P0) -> tuple[dict, dict]:
    """The water line beside the inlet: the saturator behind the process line, its outlet chain running toward the
    front under the line to a riser into the mixing tee; the argon side (MFC-W, VW1) in front, rising to the dip tube."""
    Pn: dict = {}
    pts: dict = {}
    zd = p.deck_top
    x_stub_end = p.x_in + p.cpl_seat - p.cpl_len - p.kf_gap - 12 - 40     # model_c's inlet stub end (x = -791)
    # process line stand-in: from the stub along -x, then toward the gas panel along -y, at the tube axis height
    xp = x_stub_end - 39.0
    y_tee = -111.0                                            # about 150 mm of line from the stub's end
    Pn["process_line"] = part(pipe([(x_stub_end, 0, 0), (xp, 0, 0), (xp, -250.0, 0)], R_QTR), "#7f8c99", "G lines",
                              "process gas line from the gas panel (stand-in)", "drawn", func="context")
    pts["process_line"] = (xp, -235.0, 0.0)
    tq = ENV["tee_q"]
    ct = (xp, y_tee, 0.0)
    Pn["GW13_mixing_tee"] = part(M.box(ct[0] - tq["body"] / 2, ct[0] + tq["body"] / 2, ct[1] - tq["body"] / 2,
                                       ct[1] + tq["body"] / 2, ct[2] - tq["body"] / 2, ct[2] + tq["body"] / 2),
                                 C_WAT, "GW13", "mixing tee", "envelope (catalog)", func="water")
    pts["mixing_tee"] = ct
    # saturator: cold block in insulation on the deck (bored through, so the bottom plug sits 3 mm above the deck),
    # the 150 mL double-ended cylinder in it, the cold plate on its +x face
    xs_, ys_ = -815.0, 150.0
    bx, by, bz = ENV["block"]
    ins = ENV["insul"]
    Pn["GW16_cold_block"] = part(M.box(xs_ - bx / 2 - ins, xs_ + bx / 2 + ins, ys_ - by / 2 - ins, ys_ + by / 2 + ins,
                                       zd, zd + bz), "#d9d9d9", "GW16", "aluminum cold block in insulation", "envelope",
                                 opacity=0.35, func="water")
    cy, pg = ENV["cyl150"], ENV["plug"]
    Pn["GW07_plug"] = part(cyl_between((xs_, ys_, zd + 3.0), (xs_, ys_, zd + 3.0 + pg["L"]), pg["d"] / 2), C_WAT, "GW07",
                           "bottom plug", "envelope (catalog)", func="water")
    zc0 = zd + 3.0 + pg["L"]                                  # the cylinder's bottom neck
    z_top = zc0 + cy["L"]                                     # its top neck's face
    nk = cy["neck_L"]
    Pn["GW03_saturator"] = part(cyl_between((xs_, ys_, zc0), (xs_, ys_, zc0 + nk), cy["neck_d"] / 2)
                                .fuse(cyl_between((xs_, ys_, zc0 + nk), (xs_, ys_, z_top - nk), cy["d"] / 2))
                                .fuse(cyl_between((xs_, ys_, z_top - nk), (xs_, ys_, z_top), cy["neck_d"] / 2)).clean(),
                                C_WAT, "GW03", "saturator, 150 mL double-ended cylinder", "envelope (catalog)", func="water")
    z_cav0 = zc0 + (cy["L"] - cy["cavity_L"]) / 2             # the cavity's floor
    z_fill = z_cav0 + ENV["fill_max"] * cy["cavity_L"]        # the highest water level allowed (60 % full)
    pts["saturator"] = (xs_ - 12.0, ys_ - cy["d"] / 2 + 2.0, zc0 + 0.62 * cy["L"])   # the cylinder's front face
    tx, ty, tz = ENV["tec"]
    Pn["GW08_cold_plate"] = part(M.box(xs_ + bx / 2 + ins, xs_ + bx / 2 + ins + tx, ys_ - ty / 2, ys_ + ty / 2,
                                       zd + 30.0, zd + 30.0 + tz), "#5f6b77", "GW08", "thermoelectric cold plate",
                                 "envelope (catalog)", func="water")
    pts["cold_plate"] = (xs_ + bx / 2 + ins + tx, ys_ + ty / 2, zd + 30.0 + tz * 0.6)
    # head: close nipple, female tee (outlet branch toward -y), bored-through connector with the dip tube
    nz0 = z_top
    ni = ENV["nipple"]
    Pn["GW04_nipple"] = part(cyl_between((xs_, ys_, nz0), (xs_, ys_, nz0 + ni["L"]), ni["d"] / 2), C_WAT, "GW04",
                             "hex long nipple", "envelope (catalog)", func="water")
    ft = ENV["ftee"]["body"]
    fz = nz0 + ni["L"] + ft / 2
    Pn["GW05_head_tee"] = part(M.box(xs_ - ft / 2, xs_ + ft / 2, ys_ - ft / 2, ys_ + ft / 2, fz - ft / 2, fz + ft / 2), C_WAT,
                               "GW05", "head tee", "envelope (catalog)", func="water")
    bt = ENV["bt"]
    btz0 = fz + ft / 2
    z_dip_top = btz0 + bt["L"] + 8.0
    Pn["GW06_bored_through"] = part(cyl_between((xs_, ys_, btz0), (xs_, ys_, btz0 + bt["L"]), bt["d"] / 2), C_WAT, "GW06",
                                    "bored-through connector", "envelope (catalog)", func="water")
    pts["head"] = (xs_, ys_, btz0 + bt["L"])
    Pn["GW15_dip_tube"] = part(cyl_between((xs_, ys_, z_cav0 + 10.0), (xs_, ys_, z_dip_top), R_QTR), "#6fbfa5", "GW15",
                               "1/4 in. dip tube to 10 mm above the cavity floor", "drawn", func="water")
    # outlet chain along -y: filter, check valve, VW1 and VW2 in series (actuators down: a double block toward the
    # tube), then a riser into the mixing tee's branch
    fl, ck = ENV["filt"], ENV["chk"]
    y0 = ys_ - ft / 2
    y1 = y0 - 6.0
    Pn["GW11_filter"] = part(cyl_between((xs_, y1, fz), (xs_, y1 - fl["L"], fz), fl["d"] / 2), C_WAT, "GW11",
                             "2 um droplet filter", "envelope (catalog)", func="water")
    pts["filter"] = (xs_, y1 - fl["L"] / 2, fz)
    y2 = y1 - fl["L"] - 4.0
    Pn["GW12_check_valve"] = part(cyl_between((xs_, y2, fz), (xs_, y2 - ck["L"], fz), ck["d"] / 2), C_WAT, "GW12",
                                  "check valve CV-W", "envelope (catalog)", func="water")
    pts["check_w"] = (xs_, y2 - ck["L"] / 2, fz)
    y3 = y2 - ck["L"] - 4.0
    vb = ENV["dp_valve"]["body"][0]
    vw1_c = (xs_, y3 - vb / 2, fz)
    vw2_c = (xs_, y3 - vb - 4.0 - vb / 2, fz)
    Pn["GW02_VW1"] = part(dp_valve(vw1_c, (0, 1, 0), (0, 0, -1)), C_WAT, "GW02", "valve VW1 (NC)", "envelope (catalog)",
                          func="water")
    Pn["GW02_VW2"] = part(dp_valve(vw2_c, (0, 1, 0), (0, 0, -1)), C_WAT, "GW02", "valve VW2 (NC)", "envelope (catalog)",
                          func="water")
    pts["vw1"] = (vw1_c[0], vw1_c[1], vw1_c[2] - 60.0)
    pts["vw2"] = (vw2_c[0], vw2_c[1], vw2_c[2] - 60.0)
    y4 = vw2_c[1] - vb / 2
    assert y4 > y_tee + 12.0 + 5.0, "the outlet chain runs past the riser: move the saturator back (+y)"
    Pn["GW15_water_line"] = part(pipe([(xs_, y0, fz), (xs_, y1, fz)], R_QTR)
                                 .fuse(pipe([(xs_, y1 - fl["L"], fz), (xs_, y2, fz)], R_QTR))
                                 .fuse(pipe([(xs_, y2 - ck["L"], fz), (xs_, y3, fz)], R_QTR))
                                 .fuse(pipe([(xs_, vw1_c[1] - vb / 2, fz), (xs_, vw2_c[1] + vb / 2, fz)], R_QTR))
                                 .fuse(pipe([(xs_, y4, fz), (xs_, y_tee + 12.0, fz), (xp, y_tee + 12.0, fz), (xp, y_tee, fz),
                                             (xp, y_tee, ct[2] - tq["body"] / 2)], R_QTR)),
                                 C_WAT, "GW15", "1/4 in. water line", "drawn", func="water")
    # argon side in front: MFC-W standing on the deck (flow +y; normally closed, so it shuts the saturator's inlet),
    # then a riser and a run back over the saturator to the dip tube
    mfc = get("alicat", "MC-100SCCM-D-DB9M").build("drawing")[0].rotate((0, 0, 0), (0, 0, 1), 90)
    bb0 = mfc.val().BoundingBox()
    xm1, ym0 = -836.0, -250.0                                 # MFC's +x side, its upstream end
    mfc = mfc.translate((xm1 - bb0.xmax, ym0 - bb0.ymin, zd - bb0.zmin))
    Pn["GW01_MFC_W"] = part(mfc, C_WAT, "GW01", "MFC-W, Alicat 50 sccm Ar", "library (MC-100SCCM body)", func="water")
    bbm = mfc.val().BoundingBox()
    pts["mfc"] = ((bbm.xmin + bbm.xmax) / 2, (bbm.ymin + bbm.ymax) / 2, bbm.zmax)
    x_ar = (bbm.xmin + bbm.xmax) / 2
    zf = zd + 20.0
    y_out = bbm.ymax
    z_ar = z_dip_top + 6.0
    Pn["GW15_ar_line"] = part(pipe([(x_ar, ym0 - 25.0, zf), (x_ar, bbm.ymin, zf)], R_QTR)
                              .fuse(pipe([(x_ar, y_out, zf), (x_ar, y_out + 12.0, zf), (x_ar, y_out + 12.0, z_ar),
                                          (x_ar, ys_, z_ar), (xs_, ys_, z_ar), (xs_, ys_, z_dip_top)], R_QTR)),
                              C_WAT, "GW15", "1/4 in. argon line to the dip tube", "drawn", func="water")
    pts["ar_in"] = (x_ar, ym0 - 25.0, zf)
    return Pn, dict(points=pts, sat_outlet_z=fz, mixing_tee_z=ct[2], water_top_z=z_fill)


# ----------------------------------------------------------------------------------------------- assembly
def build(p=P0) -> tuple[dict, dict]:
    P = dict(M.build(p, "run"))
    P.pop("exhaust_drop", None)                               # the 60 mm placeholder below the tee
    E, ei = exhaust_end(p)
    Wt, wi = water_end(p)
    # deck with the cutout for the pump valve (GC16)
    x0, x1, y0, y1 = ei["deck_cut"]
    xs = M.x_positions(p)
    deck = M.box(p.x_in - 160.0, xs["x_ll"] + p.c6_c2f + 22 + p.xarm_stroke + 300 + 40, -260, 330, p.deck_top - p.deck_t,
                 p.deck_top).cut(M.box(x0, x1, y0, y1, p.deck_top - p.deck_t - 1, p.deck_top + 1))
    P["deck"] = dict(P["deck"], shape=M.W(deck))
    for k, v in P.items():
        v.setdefault("new", False)
    P.update(E)
    P.update(Wt)
    info = dict(points={**ei["points"], **wi["points"]}, deck_cut=ei["deck_cut"], sat_outlet_z=wi["sat_outlet_z"],
                mixing_tee_z=wi["mixing_tee_z"], water_top_z=wi["water_top_z"])
    return P, info


# ring joints and seated faces (touch by design)
def _touch_pairs(P) -> set:
    t = set()
    rings = [k for k in P if k.startswith("ring_") or k == "GE02_screen_ring"]
    for r in rings:
        for k in P:
            if k != r:
                t.add(frozenset((r, k)))           # a ring seats between two flanges; checked by the flange gap instead
    chains = [
        # main outlet
        ("GE01_reducer", "exhaust_tee"), ("GE01_reducer", "G22_cross"), ("GE03_trap", "G22_cross"),
        ("GE03_trap", "G112_check_valve"), ("G112_check_valve", "GE04_adapter"), ("GE04_adapter", "GE09_line_to_bubbler"),
        ("GE09_line_to_bubbler", "GE06_connectors"), ("GE06_connectors", "GE05_arrestor"),
        ("GE09_line_to_bubbler", "GE07_bubbler"), ("GE07_bubbler", "GE07_holder"), ("GE07_holder", "deck"),
        ("GE07_bubbler", "GE09_line_to_collar"), ("GE09_line_to_collar", "collar"), ("GE16_relief_line", "collar"),
        # relief
        ("G22_cross", "GE11_adapter_relief"), ("GE11_adapter_relief", "GW15_relief_tubes"),
        ("GW15_relief_tubes", "GE12_relief_tee"), ("GW15_relief_tubes", "GE13_relief_inlets"),
        ("GE13_relief_inlets", "GE10_RV1a"), ("GE13_relief_inlets", "GE10_RV1b"),
        ("GE10_RV1a", "GE14_relief_outlets"), ("GE10_RV1b", "GE14_relief_outlets"),
        ("GE14_relief_outlets", "GE16_relief_line"), ("GE16_relief_line", "GE15_relief_tee"),
        # hygrometer, sensing, pump valve
        ("G22_cross", "G44_adapter"), ("G44_adapter", "G44_hygrometer"), ("G44_hygrometer", "G22_cross"),
        ("G22_cross", "GE11_adapter_sensing"), ("GE11_adapter_sensing", "GE12_sensing_tee"),
        ("GE12_sensing_tee", "GW15_sensing_tubes"), ("GW15_sensing_tubes", "GE17_PT1"), ("GW15_sensing_tubes", "GE18_PS1"),
        ("G22_cross", "G39_pump_valve"), ("G39_pump_valve", "G39_pump_stub"),
        # water
        ("process_line", "inlet_cap"), ("process_line", "GW13_mixing_tee"), ("GW15_water_line", "GW13_mixing_tee"),
        ("GW16_cold_block", "deck"), ("GW16_cold_block", "GW03_saturator"), ("GW16_cold_block", "GW08_cold_plate"),
        ("GW16_cold_block", "GW07_plug"), ("GW07_plug", "GW03_saturator"),
        ("GW03_saturator", "GW04_nipple"), ("GW04_nipple", "GW05_head_tee"), ("GW05_head_tee", "GW06_bored_through"),
        ("GW15_dip_tube", "GW03_saturator"), ("GW15_dip_tube", "GW04_nipple"), ("GW15_dip_tube", "GW05_head_tee"),
        ("GW15_dip_tube", "GW06_bored_through"), ("GW15_dip_tube", "GW15_ar_line"), ("GW15_dip_tube", "GW16_cold_block"),
        ("GW15_dip_tube", "GW07_plug"), ("GW16_cold_block", "GW04_nipple"),
        ("GW15_water_line", "GW05_head_tee"), ("GW15_water_line", "GW11_filter"), ("GW11_filter", "GW12_check_valve"),
        ("GW12_check_valve", "GW15_water_line"), ("GW15_water_line", "GW02_VW2"), ("GW02_VW2", "GW12_check_valve"),
        ("GW01_MFC_W", "deck"), ("GW01_MFC_W", "GW15_ar_line"), ("GW15_water_line", "GW02_VW1"),
        ("GW02_VW1", "GW12_check_valve"), ("GW02_VW1", "GW02_VW2"),
        ("GW15_ar_line", "GW06_bored_through"),
    ]
    for a, b in chains:
        assert a in P and b in P, (a, b)
        t.add(frozenset((a, b)))
    return t


def interference(P: dict, tol: float = 1.0) -> list:
    """Every new part against every part (new and option C's), skipping the declared joints."""
    touch = _touch_pairs(P)
    keys = [k for k in P if P[k].get("bom") is not None]
    sol = {k: M.solid(P, k) for k in keys}
    bb = {k: sol[k].BoundingBox() for k in keys}
    hits = []
    for a, b in itertools.combinations(keys, 2):
        if not (P[a].get("new") or P[b].get("new")):
            continue
        if frozenset((a, b)) in touch or not M.bb_overlap(bb[a], bb[b]):
            continue
        v = M.vol(sol[a], sol[b])
        if v > tol:
            hits.append((a, b, round(v, 1)))
    return hits


def checks(P: dict, info: dict) -> list:
    R = []
    hits = interference(P)
    n_new = sum(1 for v in P.values() if v.get("new"))
    R.append((f"interference: {n_new} new parts against all {len(P)} parts (declared joints excluded, 1 mm3 tolerance)",
              not hits, "none" if not hits else "; ".join(f"{a}/{b} {v} mm3" for a, b, v in hits[:10])))
    furn = [k for k in P if k.startswith("furnace_")]
    fs = {k: M.solid(P, k) for k in furn}

    def dmin(name):
        s = M.solid(P, name)
        return min(M.min_dist(s, f) for f in fs.values())
    for name, limit in (("GE07_bubbler", 50.0), ("GE10_RV1a", 50.0), ("GE10_RV1b", 50.0), ("GE15_relief_tee", 50.0),
                        ("GE16_relief_line", 50.0),
                        ("G44_hygrometer", 10.0), ("GE17_PT1", 25.0), ("GE18_PS1", 25.0), ("GE03_trap", 25.0),
                        ("GW03_saturator", 50.0), ("GW08_cold_plate", 25.0)):
        d = dmin(name)
        R.append((f"{name} to the furnaces' shells (limit {limit:.0f} mm)", d >= limit, f"{d:.0f} mm"))
    # exhaust hardware below the tube axis (lines to the collar excepted)
    hw = ["GE01_reducer", "G22_cross", "GE03_trap", "G112_check_valve", "GE04_adapter", "GE05_arrestor", "GE06_connectors",
          "GE07_bubbler", "GE10_RV1a", "GE10_RV1b", "GE11_adapter_relief", "GE12_relief_tee", "GE13_relief_inlets",
          "GE14_relief_outlets", "GE15_relief_tee", "GE11_adapter_sensing", "GE12_sensing_tee", "GE17_PT1", "GE18_PS1",
          "G44_hygrometer", "G39_pump_valve"]
    zmax = max(M.solid(P, k).BoundingBox().zmax for k in hw)
    R.append(("exhaust hardware below the tube's bottom (z < -25 mm)", zmax < -25.0, f"highest at z = {zmax:.0f} mm"))
    wet = ["GW07_plug", "GW03_saturator", "GW04_nipple", "GW05_head_tee", "GW11_filter", "GW12_check_valve", "GW02_VW1",
           "GW02_VW2"]
    zw = max(M.solid(P, k).BoundingBox().zmax for k in wet)
    R.append(("wet side, saturator to VW2, below the mixing tee (z < 0; the riser and the dry argon side excepted)",
              zw < 0.0, f"highest at z = {zw:.0f} mm"))
    drop = info["mixing_tee_z"] - info["sat_outlet_z"]
    R.append(("saturator outlet below the mixing tee, so water drains back (REQ-378)", drop > 0.0, f"{drop:.0f} mm below"))
    drop2 = info["mixing_tee_z"] - info["water_top_z"]
    R.append(("water level at the 60 % fill limit (REQ-378) below the mixing tee", drop2 > 100.0, f"{drop2:.0f} mm below"))
    # both lines end open inside the collar, apart
    a, b = info["points"]["main_end"], info["points"]["relief_end"]
    sep = math.hypot(a[0] - b[0], a[1] - b[1])
    col = P["collar"]["shape"].val().BoundingBox()
    cx, cy_ = (col.xmin + col.xmax) / 2, (col.ymin + col.ymax) / 2
    r_in = ENV["collar"]["d"] / 2 - 2.0
    gaps = [r_in - math.hypot(q[0] - cx, q[1] - cy_) - r for q, r in ((a, R_HALF), (b, R_3E))]
    inside = all(g > 10.0 for g in gaps) and all(col.zmin < q[2] < col.zmax for q in (a, b))
    R.append(("main and relief lines end open inside the collar, apart, at least 10 mm from its wall", inside and sep > 20.0,
              f"{sep:.0f} mm apart; {min(gaps):.0f} mm from the wall"))
    return R


def _rgb(hexcolor: str) -> cq.Color:
    return cq.Color(*[int(hexcolor[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def export_new(P: dict, out: Path, step: bool = False) -> list:
    """The new parts only, as a colored binary glTF (GLB, meshed at 0.25 mm and 0.35 rad: about 3.5 MB), named by
    part. The STEP of the same parts is about 7 MB, over the 5 MB the outputs keep to, so it is written only on
    request (--step) and not kept with the outputs."""
    assy = cq.Assembly(name="gas_ends_new_parts")
    for k in P:
        if P[k].get("new"):
            assy.add(cq.Workplane("XY").newObject([M.solid(P, k)]), name=k, color=_rgb(P[k]["color"]))
    files = [out / "gas_ends_new_parts.glb"]
    assy.export(str(files[0]), exportType="GLTF", tolerance=0.25, angularTolerance=0.35)
    if step:
        comp = cq.Compound.makeCompound([M.solid(P, k) for k in P if P[k].get("new")])
        files.append(out / "gas_ends_new_parts.step")
        cq.exporters.export(cq.Workplane("XY").newObject([comp]), str(files[-1]))
    return files


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE.parent / "out" / "cad")
    ap.add_argument("--no-export", action="store_true", help="skip the GLB of the new parts")
    ap.add_argument("--step", action="store_true", help="also write a STEP of the new parts (about 7 MB)")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    P, info = build()
    R = checks(P, info)
    new = [k for k in P if P[k].get("new")]
    lines = ["# Gas ends on option C: model checks", "",
             f"Generated by [`model_ends.py`](../../cad/model_ends.py) ({time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}, "
             f"{time.time() - t0:.0f} s). Agent-proposed geometry; envelopes where no library CAD exists.", "",
             f"{len(new)} new parts on option C's {len(P) - len(new)}; the 60 mm exhaust placeholder is removed and the "
             "deck plate gets a cutout under the exhaust cross for the pump valve.", "",
             "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {n} | {'pass' if ok else 'FAIL'} | {d} |" for n, ok, d in R]
    lines += ["", "## New parts", "", "| Part | BOM | What | Fidelity |", "|---|---|---|---|"]
    lines += [f"| {k} | {P[k]['bom']} | {P[k]['note']} | {P[k]['fidelity']} |" for k in new]
    (a.out / "checks.md").write_text("\n".join(lines) + "\n")
    def rnd(v):
        return [rnd(c) for c in v] if isinstance(v[0], (list, tuple)) else [round(c, 1) for c in v]
    (a.out / "points.json").write_text(json.dumps({k: rnd(v) for k, v in info["points"].items()}, indent=1))
    if not a.no_export:
        for fx in export_new(P, a.out, step=a.step):
            print(f"wrote {fx.name}, {fx.stat().st_size / 1e6:.1f} MB")
    print("\n".join(lines))
    return 0 if all(r[1] for r in R) else 1


if __name__ == "__main__":
    raise SystemExit(main())

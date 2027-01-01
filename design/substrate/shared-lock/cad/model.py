#!/usr/bin/env python3
"""Shared load lock between the sputter chamber and option C's growth tube (DEC-214, option B): CadQuery model and
its fit and motion checks (issue 119, 2027-01-01).

Rob and Sterling agreed on the shared lock (Sterling, 2027-01-01: "we both agreed on the shared load lock design that
allows us to perform growth without exposing the iron to air"). The layout here is agent-proposed (CONCEPT.md); Rob's
proposals from his comment of 2027-01-01 are marked proposed (Rob).

What it is (growth frame of design/growth/options/cad/model_c.py: x along the gas flow, x = 0 at the growth zone's
center; y from the front, where the robot is, to the rear; z up, z = 0 on the tube axis, 1,066.6 mm above the floor):

- the **lock** is option C's 6 in. CF six-way cross at the tube's downstream end. On -x: option C's stack to the tube
  (adapter, 4 in. inner gate, reducer, exhaust tee, coupling), unchanged. On +x: the **tube arm** (36 in.), unchanged.
  On +y: the **sputter gate** (4 in., actuator turned toward +x), a spool, a 10 to 6 in. reducer and the sputter
  module's 10 in. cross. On -y: a viewport. On +z: an O-ring top flange and a **powered hinged lid**, the robot's way
  in. On -z: a 6 to 4.5 in. reducer and a 4.5 in. six-way cross carrying the lock's pump port, gauge, argon vent and
  the **bypass valve** to the sputter chamber, with the **lift** (a bellows linear feedthrough) under it;
- **two sleds**: option C's quartz **tube sled** never leaves the tube side, held by the tube arm's key whenever it is
  in the lock; the 6061 **sputter sled** never leaves the sputter side and runs on rails 11 mm above the tube axis,
  over the tube sled's post and the tube arm's rod, so the two can stand over each other in the lock;
- the **lift's fork**: four 3 x 3 mm prongs rising through the tube sled's finger reliefs and the sputter sled's slots
  move the carrier from one sled to the other and raise it above the top flange, where the robot takes it in air;
- the **sputter arm** (about 24 in. stroke, on the sputter cross's far multiport) pushes the sputter sled from the
  sputter position to the lock and back. Its rod runs on the chamber's axis (z = 0), under the mask.

Parts from the two existing models are imported, not copied: option C's tube, furnaces, stack, cross, camera and
deck (model_c.build_static), its sled, carrier and coupon (model_c.sled_solids); the sputter module's cross, gun,
nipple, chimney, ellipsometer end flanges, windows, heads and snouts, aperture plate and mask (sputter model.build,
with its coupon face set to z = +20 mm, turned 90 degrees and moved onto the lock's +y line). Catalog parts with no
reconstruction are envelopes from catalog dimensions and say so (FIDELITY in each part). No vendor file is read.

    CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python design/substrate/shared-lock/cad/model.py            # checks, report
    CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python design/substrate/shared-lock/cad/model.py --fault F1 # a planted fault
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import math
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("CNT_VENDOR_CAD", "off")
import cadquery as cq  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"


def _load(path: Path, name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


MC = _load(ROOT / "design" / "growth" / "options" / "cad" / "model_c.py", "shared_lock_model_c")
SM = _load(ROOT / "design" / "substrate" / "sputter-module" / "cad" / "model.py", "shared_lock_sputter_model")
PC = MC.P0
XS = MC.x_positions(PC)

# --------------------------------------------------------------------------- parameters, each with its source
P = {
    # lock (option C's GC10; model_c.Params)
    "x_ll": (XS["x_ll"], "option C's load-lock center (model_c.x_positions)"),
    "c6_c2f": (PC.c6_c2f, "Lesker C6-0600, 5.00 in. center to face (model_c)"),
    "c6_tube_od": (PC.c6_tube_od, "4 in. OD tube (model_c)"),
    "c6_wall": (PC.c6_wall, "tube wall (model_c)"),
    "c6_flange_od": (PC.c6_flange_od, "6 in. CF flange OD"),
    "c6_flange_t": (PC.c6_flange_t, "6 in. CF flange thickness (model_c)"),
    # top: O-ring flange and lid (agent-proposed, priced as the sputter module's SB48 lid)
    "top_t": (22.0, "custom 6 in. CF top flange with a flat O-ring face, 22 mm (agent-proposed)"),
    "lid": ((170.0, 19.05), "6061 lid, square side and thickness (3/4 in., as SB48)"),
    "lid_open_deg": (100.0, "the lid swings 100 degrees toward +y on a pneumatic cylinder (as SB48)"),
    "hinge_y": (85.0, "hinge axis along x at the lid's +y edge"),
    # -y: viewport
    "vp_t": (20.0, "6 in. CF zero-length viewport, about 20 mm (ESTIMATE)"),
    # -z: lower cross (Lesker C6-0450, cad/library) and reducers
    "red6_45_t": (19.8, "6 to 4.5 in. CF zero-length reducer, taken as thick as a 6 in. CF flange (ESTIMATE)"),
    "c45_c2f": (104.775, "Lesker C6-0450, 4.125 in. center to face (cad/library/kurt-j-lesker/C6-0450)"),
    "c45_tube": ((63.5, 1.65), "2.5 in. OD tube, 0.065 in. wall (cad/library C6-0450)"),
    "c45_flange": ((114.3, 17.5), "4.5 in. CF flange OD and thickness (ESTIMATE from the library's DN63CF)"),
    "red45_275_t": (17.5, "4.5 to 2.75 in. CF zero-length reducer (Lesker RF450X275; thickness ESTIMATE)"),
    # lift (agent-proposed: bellows linear feedthrough, 2.75 in. CF, 200 mm stroke)
    "lift_stroke": (200.0, "bellows linear feedthrough stroke (agent-proposed; needs about 186 mm)"),
    "lift_body": ((90.0, 470.0), "drive envelope below its flange: diameter and length (ESTIMATE for 200 mm stroke)"),
    "lift_rod_d": (12.0, "lift rod (ESTIMATE)"),
    "head": ((24.0, 36.0, 6.0), "fork head plate x, y, z: fits the 4.5 in. cross's 60 mm bore (agent-proposed)"),
    "prong": ((3.0, 2.5, 50.0), "prong x, y and height above the head (agent-proposed)"),
    "prong_xy": ((5.5, 13.2), "prong centers at x = +-5.5, y = +-13.2 from the carrier's center: inside the tube "
                              "sled's finger reliefs (|x| < 8, body +-11.2 below them), clear of the carrier's V-notches "
                              "(|x| < 3) and 1.55 mm inside the robot's finger blades (faces at |y| = 16, 24 mm wide)"),
    # sleds
    "aside": (45.0, "tube sled moved this far toward +x while the lift rises through the center (agent-proposed)"),
    "xkey_park": (45.0, "tube arm's key parked this far +x of the lock's center when the sled is in the tube (inside "
                        "the 36 in. stroke, whose end is 88 mm +x of the center; clear of the fork at |x| < 12)"),
    "ssled": ((80.0, 200.0, 8.0), "sputter sled x (across), y (along), thickness: 80 wide so it rides on the rails at "
                                  "|x| 31.5 to 41.5 mm (agent-proposed; SB49's 60 mm sled did not reach them)"),
    "ssled_z": (12.0, "sputter sled's underside: 4 mm over the tube arm's rod (top at z = +8; the 3 mm limit plus 1 mm "
                      "for the rod's straightness) and 8 mm over the tube sled's post (top at z = +4)"),
    "ssled_pocket": (40.0, "carrier center 40 mm from the sputter sled's -y end"),
    "seat": ((48.0, 36.0, 0.8), "carrier seat: 2 mm a side larger than the carrier (option C's seat gap), 0.8 deep"),
    "slot": ((3.0, 8.0), "slots for the prongs at |x| 3 to 8 mm, open at the sled's -y end"),
    "slot_end": (16.7, "slots run to 16.7 mm past the carrier's center (prong edges at 14.45, plus 2.25)"),
    "rail": ((31.5, 10.0, 6.0), "rails' inner edge from the axis, width, height (sputter module's P, rail_y and rail_w)"),
    "rail_lock_y0": (20.0, "rails in the lock start at y = +20, clear of the tube sled (|y| <= 15)"),
    "bracket": ((30.0, 10.0), "drive bracket at the sputter sled's +y end: width x, thickness y; from z = -8 to the sled"),
    "srod_d": (12.0, "sputter arm's rod on the chamber's axis (z = 0)"),
    "bypass_r": (9.525, "bypass line, 3/4 in. OD (process/README.md: 3/8 in. throttles the flow below about 1 mbar)"),
    "rack_room": ((150.0, -1066.6), "room kept for a later 10-sample rack: +-150 mm around the lock's axis from the "
                                    "lock's bottom flange to the floor, where only the lower cross and the lift stand"),
    "sarm_stroke": (609.6, "sputter arm stroke, 24 in. (agent-proposed: the pocket travels 468 mm; 18 in. is short)"),
    "sarm_body": ((88.1, 824.0), "arm OD and air-side length: PR 114's 0.67 m for 18 in. plus the extra 6 in. (ESTIMATE)"),
    # sputter chain (sputter module's P)
    "gv_ff": (SM.V["gv_ff"], "Lesker SG0400PVCF face to face"),
    "gv_w": (SM.V["gv_w"], "SG0400PVCF body width"),
    "gv_h": (SM.V["gv_h"], "SG0400PVCF height with actuator"),
    "gv_below": (SM.V["gv_below"], "body below the bore axis (UNCONFIRMED, sputter model)"),
    "spool_len": (SM.V["spool_len"], "6 in. CF spool (SB07)"),
    "cf10_t": (SM.V["cf10_t"], "10 in. CF flange thickness"),
    "cross_cf": (SM.V["cross_cf"], "Lesker C6-1000, 7.50 in. center to face"),
    "z_face": (21.0, "coupon face in the sputter cross: the sputter sled's seat floor 19.2, carrier 1.6, pocket 0.3, "
                     "coupon 0.5 (the sputter module had 11.8 on its lower sled)"),
    "far_ports": ({"arm": (0.0, 0.0), "shutter": (0.0, 80.0), "qcm": (69.3, 40.0), "capman": (-69.3, 40.0),
                   "gauge": (-69.3, -40.0), "argon": (69.3, -40.0), "bypass": (0.0, -80.0)},
                  "far multiport: 2.75 in. CF ports at (x from the axis, z), one on the axis and six on an 80 mm "
                  "circle, as the sputter module's SB03 spaces them (agent-proposed layout)"),
    # pumps (proposed (Rob)); envelopes, no public dimensions read
    "hicube": ((350.0, 450.0, 260.0), "HiCube 300 Neo base under the turbo: x, y, z (ESTIMATE, no drawing read)"),
    "turbo": ((SM.V["turbo_d"], SM.V["turbo_l"]), "HiPace 300 housing diameter and length (Pfeiffer manual, sputter model)"),
    "lock_pump": ((181.0, 358.0, 181.0), "lock pump envelope: G40's IDP-3, 181 x 140 x 358 mm (growth BOM notes), long "
                  "axis along y, both short sides taken as 181"),
    # enclosure (agent-proposed): the lock and the sputter module stand outside the growth enclosure
    "encl_x": ((680.0, 400.0, 280.0), "enclosure east wall at x = 680 (through the adapter) for y < 280 and x = 400 "
                                      "behind it, where the sputter cross's -x ellipsometer arm stands"),
    "encl_front": (-345.0, "enclosure face (option C's face_gap; model_c.y_positions)"),
    # limits
    "clear": (3.0, "moving sled, carrier, rod or lid to anything fixed (option C's REQ-309 value)"),
    "prong_clear": (0.75, "prong to the tube sled's relief walls and the sputter sled's slot walls: the arm's 0.5 mm "
                          "placing error plus 0.25 (agent-proposed)"),
    "mask_clear": (0.2, "coupon face under the fixed mask while the sled moves (sputter module's mask_clear)"),
}
V = {k: v[0] for k, v in P.items()}
XLL = V["x_ll"]
L6 = V["c6_c2f"]
Y_GV0 = L6                                        # sputter gate's lock-side face
Y_GV1 = Y_GV0 + V["gv_ff"]
Y_SP1 = Y_GV1 + V["spool_len"]
Y_RED1 = Y_SP1 + V["cf10_t"]
YC = Y_RED1 + V["cross_cf"]                        # sputter cross center
Y_FAR = YC + V["cross_cf"]                         # far port's face
FAULT = {"F1": "sputter sled 5 mm lower (underside at z = +6)", "F2": "sputter arm of 18 in. (457 mm)",
         "F3": "prongs at x = +-8.5 mm (outside the tube sled's reliefs)", "F4": "tube sled moved 75 mm aside",
         "F5": "sputter gate's actuator turned up instead of toward +x"}

COL = dict(ss="#b8c4ce", al="#d5dbe0", dark="#4d5a66", pump="#5b6770", quartz="#e8f4f8", si="#3a4a8a",
           accent="#0072B2", lid="#c9d3dc", wall="#f0e6c8")


def W(s) -> cq.Workplane:
    if isinstance(s, cq.Workplane):
        return s
    return cq.Workplane("XY").newObject([s])


def box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cyl(r, p0, d, h) -> cq.Workplane:
    return W(cq.Solid.makeCylinder(r, h, cq.Vector(*p0), cq.Vector(*d)))


def tube(ro, ri, p0, d, h) -> cq.Workplane:
    s = cyl(ro, p0, d, h)
    return s.cut(cyl(ri, tuple(p0[i] - d[i] for i in range(3)), d, h + 2)) if ri > 0 else s


def pipe(points, r) -> cq.Workplane:
    """A tube line through the points: straight cylinders, each carried 1.05 r past its corners so that no two
    surfaces meet tangentially (OCC's booleans fail on tangent cylinders)."""
    out = None
    for a, b in zip(points[:-1], points[1:]):
        d = np.subtract(b, a)
        L = float(np.linalg.norm(d))
        u = d / L
        e = 1.05 * r
        c = cyl(r, tuple(np.array(a) - u * e), tuple(u), L + 2 * e)
        out = c if out is None else out.union(c)
    return out


def solid(wp) -> cq.Shape:
    if isinstance(wp, cq.Shape):
        return wp
    vals = [v for v in wp.vals() if isinstance(v, cq.Shape)]
    return vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)


def to_growth(wp) -> cq.Workplane:
    """Sputter-module frame (x along its sled's travel, +x toward its load lock) to the growth frame: +x_s -> -y,
    +y_s -> +x, origin at the sputter cross's center (XLL, YC, 0)."""
    return W(solid(wp).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -90).translate(cq.Vector(XLL, YC, 0)))


# --------------------------------------------------------------------------- positions
def carrier_z_on(where: str) -> float:
    """z of the carrier's bottom on the tube sled or the sputter sled."""
    if where == "tube":
        return PC.carrier_top_z - PC.carrier_t                     # -7.6
    if where == "sputter":
        return V["ssled_z"] + V["ssled"][2] - V["seat"][2]         # 18.2
    raise ValueError(where)


LIFT = {}


def lift_positions() -> dict:
    """Head-top z for each named lift position (the prongs' tips carry the carrier's bottom)."""
    ph = V["prong"][2]
    t_tube = carrier_z_on("tube")
    t_sput = carrier_z_on("sputter")
    top_face = L6 + V["top_t"]
    return {"down": -22.0 - 4.0 - ph,                  # tips 4 mm under the tube sled's runners
            "tube": t_tube - ph,                       # tips at the carrier's bottom on the tube sled
            "clear": (4.0 + 3.0) - ph,                 # carrier 3 mm over the tube sled's post
            "sputter": t_sput - ph,                    # tips at the carrier's bottom on the sputter sled
            "over": t_sput + 3.0 - ph,                 # carrier 3 mm over the sputter sled's seat
            "present": top_face + 11.0 - ph}           # carrier 11 mm over the top flange's face


def ssled_y(where) -> float:
    """y of the sputter sled's carrier pocket."""
    if where == "sputter":
        return YC
    if where == "exchange":
        return 0.0
    return float(where)


def tsled_x(where) -> float:
    """x of the tube sled's carrier center."""
    if where == "run":
        return 0.0
    if where == "lock":
        return XLL
    if where == "aside":
        return XLL + V["aside"]
    return float(where)


# --------------------------------------------------------------------------- the parts
_STATIC: dict = {}


def static_parts(fault: str | None = None) -> dict:
    key = fault or "-"
    if key in _STATIC:
        return _STATIC[key]
    P_: dict = {}

    def add(name, shape, material, color, bom, fidelity, opacity=1.0, group="lock"):
        P_[name] = dict(shape=W(shape), material=material, color=color, bom=bom, fidelity=fidelity,
                        opacity=opacity, group=group)

    # ---- option C's tube side (model_c.build_static), without the robot door, y arm, shelf, top blank, pump port
    drop = {"gate_door", "adapter_door", "shelf", "shelf_bracket", "ll_top_blank", "ll_pump_port"}
    for k, v in MC.build_static(PC).items():
        if k in drop:
            continue
        sh = v["shape"]
        if k == "deck":            # holes under the lock (lower cross, lift), for the lock pump's hose, and notches for
            sh = W(solid(sh)).cut(box(XLL - 140, XLL + 140, -140, 140, -400, -200))      # the sputter frame's legs
            sh = sh.cut(cyl(28.0, (XLL + V["c45_c2f"] + 210.0, 0, -400), (0, 0, 1), 200))
            for sx in (1, -1):
                sh = sh.cut(box(XLL + sx * 200 - 25, XLL + sx * 200 + 25, YC - 145 - 25, YC - 145 + 25, -400, -200))
        grp = "growth" if k not in ("load_lock",) else "lock"
        add(k, sh, v["material"], v["color"], v["bom"], v["fidelity"], v.get("opacity", 1.0), grp)

    # ---- lock: top flange and lid are configuration parts (lid angle); viewport on -y
    add("viewport_ny", cyl(V["c6_flange_od"] / 2, (XLL, -L6 - V["vp_t"], 0), (0, 1, 0), V["vp_t"])
        .cut(cyl(45.0, (XLL, -L6 - V["vp_t"] - 1, 0), (0, 1, 0), 5.0)), "stainless and glass", COL["ss"], "SL10",
        "envelope (catalog class)")
    add("top_flange", tube(V["c6_flange_od"] / 2, PC.c6_tube_od / 2 - PC.c6_wall, (XLL, 0, L6), (0, 0, 1), V["top_t"]),
        "stainless 304", COL["ss"], "SL01", "drawn (custom)")

    # ---- -z: reducer, lower 4.5 in. cross, its ports, the lift's drive
    z0 = -L6 - V["red6_45_t"]
    c45 = V["c45_c2f"]
    zc45 = z0 - c45
    ro45, w45 = V["c45_tube"][0] / 2, V["c45_tube"][1]
    ri45 = ro45 - w45
    fo, ft = V["c45_flange"]
    add("reducer_6_45", tube(V["c6_flange_od"] / 2, ri45, (XLL, 0, z0), (0, 0, 1), V["red6_45_t"]), "stainless 304",
        COL["ss"], "SL03", "envelope (catalog class)")
    cr = None
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        a = cyl(ro45, (XLL - c45 * d[0], -c45 * d[1], zc45 - c45 * d[2]), d, 2 * c45)
        cr = a if cr is None else cr.union(a)
        for sg in (1, -1):
            dd = tuple(sg * c for c in d)
            p0 = (XLL + (c45 - ft) * dd[0], (c45 - ft) * dd[1], zc45 + (c45 - ft) * dd[2])
            cr = cr.union(cyl(fo / 2, p0, dd, ft))
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        cr = cr.cut(cyl(ri45, (XLL - (c45 + 1) * d[0], -(c45 + 1) * d[1], zc45 - (c45 + 1) * d[2]), d, 2 * c45 + 2))
    add("lower_cross", cr, "stainless 304", COL["ss"], "SL02", "envelope (cad/library C6-0450 dimensions)")
    # +x: KF40 adapter, soft-start valve, hose down to the lock pump; -x: gauge; -y: vent; +y: bypass valve
    xa = XLL + c45
    add("pump_adapter", cyl(19.0, (xa, 0, zc45), (1, 0, 0), 49.5).union(cyl(27.5, (xa + 49.5 - 12, 0, zc45), (1, 0, 0), 12)),
        "stainless 304", COL["ss"], "SL04", "envelope (Lesker F0450XQF40, library)")
    add("softstart_valve", box(xa + 50, xa + 150, -35, 35, zc45 - 45, zc45 + 45), "aluminum", COL["dark"], "G39",
        "envelope (Lesker C41411000 class, KF40 pneumatic valve already in the growth BOM)")
    lp = V["lock_pump"]
    zf = -1066.6
    zpt = zf + lp[2]
    xh = xa + 210.0                  # hose and pump axis: the pump stays outside the +-150 mm kept for a rack
    hose = cyl(20.0, (xa + 150, 0, zc45), (1, 0, 0), xh - xa - 150 + 20).union(cyl(20.0, (xh, 0, zpt), (0, 0, 1), zc45 + 20 - zpt))
    add("pump_hose", hose, "stainless", "#9aa7b2", "SL06", "drawn (KF40 bellows hose through the deck)")
    add("lock_pump", box(xh - lp[0] / 2, xh + lp[0] / 2, -lp[1] / 2, lp[1] / 2, zf, zpt),
        "pump", COL["pump"], "G40",
        "envelope (the IDP-3 already in the growth BOM, kept for the lock (DEC-216); Rob proposed a small oil-free pump)")
    add("lock_gauge", cyl(30.0, (XLL, -c45 - 110, zc45), (0, 1, 0), 110), "stainless", COL["dark"], "SB40",
        "envelope (PKR 361, as the sputter model)")
    vent = cyl(14.0, (XLL - c45 - 25, 0, zc45), (1, 0, 0), 25).union(cyl(14.0, (XLL - c45 - 25, 0, zc45 - 14), (0, 0, 1), 74))
    add("lock_vent", vent, "stainless", COL["dark"], "SB44",
        "envelope (argon vent valve on an elbow, pointing up: the -x side faces the enclosure wall)")
    byp = cyl(14.0, (XLL, c45, zc45), (0, 1, 0), 70)
    add("bypass_valve", byp, "stainless", COL["dark"], "SL08", "envelope (proposed (Rob): small bypass valve)")
    # bypass line, 3/4 in. (process/README.md: 3/8 in. limits the flow below 1 mbar): from the valve along +y under the
    # gate, +x clear of the sputter frame's legs, +y past the turbo and the HiCube, back under the sputter arm, up
    # into the far multiport's lower port (0, -80), which the sputter module's layout left spare
    yb = c45 + 70
    xb = XLL + 255.0
    rb = V["bypass_r"]
    fp_b = V["far_ports"]["bypass"]
    yfar = Y_FAR + V["cf10_t"] + 30.0
    yturn = yfar + 30.0
    zp = fp_b[1]
    line = pipe([(XLL, yb + 1.05 * rb, zc45), (XLL, 260.0, zc45), (xb, 260.0, zc45), (xb, yturn, zc45),
                 (XLL, yturn, zc45), (XLL, yturn, zp), (XLL, yfar + 1.05 * rb, zp)], rb)
    add("bypass_line", line, "stainless", "#9aa7b2", "SL08", "drawn (3/4 in. tube to the far multiport's lower port; "
        "routing agent-proposed)")
    # lift drive under the lower cross's bottom port
    zb = zc45 - c45 - V["red45_275_t"]
    add("lift_reducer", tube(fo / 2, 20.0, (XLL, 0, zb), (0, 0, 1), V["red45_275_t"]), "stainless 304", COL["ss"], "SL09",
        "envelope (Lesker RF450X275 class)")
    bd, bl = V["lift_body"]
    add("lift_drive", cyl(bd / 2, (XLL, 0, zb - bl), (0, 0, 1), bl), "stainless", COL["dark"], "SL09",
        "envelope (bellows linear feedthrough with stepper; ESTIMATE)")

    # ---- +y: sputter gate (actuator toward +x), spool, reducer
    gv = box(XLL - V["gv_below"], XLL - V["gv_below"] + V["gv_h"], Y_GV0, Y_GV1, -V["gv_w"] / 2, V["gv_w"] / 2)
    gv = gv.cut(cyl(SM.V["gv_bore"] / 2, (XLL, Y_GV0 - 1, 0), (0, 1, 0), V["gv_ff"] + 2))
    if fault == "F5":
        gv = box(XLL - V["gv_w"] / 2, XLL + V["gv_w"] / 2, Y_GV0, Y_GV1, -V["gv_below"], -V["gv_below"] + V["gv_h"]) \
            .cut(cyl(SM.V["gv_bore"] / 2, (XLL, Y_GV0 - 1, 0), (0, 1, 0), V["gv_ff"] + 2))
    add("sputter_gate", gv, "stainless", "#8e9aa5", "SB33", "envelope (Lesker SG0400PVCF drawing, as the sputter model)",
        group="sputter")
    rs = SM.V["cf6_tube_od"] / 2 - SM.V["cf6_wall"]
    sp = tube(SM.V["cf6_tube_od"] / 2, rs, (XLL, Y_GV1, 0), (0, 1, 0), V["spool_len"])
    sp = sp.union(tube(SM.V["cf6_od"] / 2, rs, (XLL, Y_GV1, 0), (0, 1, 0), SM.V["cf6_t"])) \
        .union(tube(SM.V["cf6_od"] / 2, rs, (XLL, Y_SP1 - SM.V["cf6_t"], 0), (0, 1, 0), SM.V["cf6_t"]))
    add("spool", sp, "stainless", COL["ss"], "SB07", "drawn (Lesker flange dimensions)", group="sputter")
    add("gv_reducer", tube(SM.V["cf10_od"] / 2, SM.V["red10_6_bore"] / 2, (XLL, Y_SP1, 0), (0, 1, 0), V["cf10_t"]),
        "stainless", COL["ss"], "SB05", "drawn (Lesker RF1000X600 drawing)", group="sputter")

    # ---- the sputter module's chamber parts, coupon face at z = +20, turned onto the lock's +y line
    SM.V["z_face"] = V["z_face"]
    SM.FACE = V["z_face"]
    SM.SPOT = np.array([SM.V["beam_x"], 0.0, V["z_face"]])
    sp_parts = SM.build(sled_x=None, gate_open=True, shutter_open=True)
    keep = ["cross", "gun_reducer", "gun_nipple", "gun_mount", "gun", "target", "chimney", "turbo_reducer",
            "end_flange_ny", "end_flange_py", "se_window_ny", "se_window_py", "se_head_ny", "se_head_py",
            "se_snout_ny", "se_snout_py", "vent_valve", "aperture_plate", "mask"]
    for k in keep:
        v = sp_parts[k]
        add("sp_" + k, to_growth(v["shape"]), v["material"], v["color"], v["bom"], "sputter model (drawn from drawings)",
            v.get("opacity", 1.0), group="sputter")
    # pumps under the sputter cross: HiPace 300 hanging from the reducer, HiCube base under it (proposed (Rob))
    zt0 = -V["cross_cf"] - V["cf10_t"]
    td, tl = V["turbo"]
    add("sp_turbo", cyl(td / 2, (XLL, YC, zt0 - tl), (0, 0, 1), tl), "pump", COL["pump"], "SL20",
        "envelope (HiPace 300, Pfeiffer manual)", group="sputter")
    hx, hy, hz = V["hicube"]
    add("sp_hicube", box(XLL - hx / 2, XLL + hx / 2, YC - hy / 2, YC + hy / 2, zt0 - tl - hz - 5, zt0 - tl - 5), "pump",
        COL["pump"], "SL20", "envelope (proposed (Rob): HiCube 300 Neo base; ESTIMATE, no drawing read)", group="sputter")
    # frame: two saddles under the cross's main tube (between its bottom flange and its side flanges), two crossbars,
    # four legs, a shelf under the HiCube (agent-proposed, 40 mm T-slot and 12 mm plate)
    fr = None
    zcb0, zcb1 = -190.0, -170.0
    for sy in (1, -1):
        y0, y1 = sorted((YC + sy * 130.0, YC + sy * 160.0))
        s_ = box(XLL - 60, XLL + 60, y0, y1, zcb1, -101.6).union(box(XLL - 220, XLL + 220, y0, y1, zcb0, zcb1))
        fr = s_ if fr is None else fr.union(s_)
        for sx in (1, -1):
            fr = fr.union(box(XLL + sx * 200 - 20, XLL + sx * 200 + 20, YC + sy * 145 - 20, YC + sy * 145 + 20, zf, zcb0))
    zs1 = zt0 - tl - hz - 5
    fr = fr.union(box(XLL - 180, XLL + 180, YC - 240, YC + 240, zs1 - 12, zs1))
    add("sputter_frame", fr, "aluminum", "#a8b3bd", "SB53", "drawn (agent-proposed T-slot frame)", group="sputter")
    # far multiport with the arm, shutter drive, crystal monitor, gauges, argon
    yf = Y_FAR
    mp = cyl(SM.V["cf10_od"] / 2, (XLL, yf, 0), (0, 1, 0), V["cf10_t"])
    fp = V["far_ports"]
    for nm, (px, pz) in fp.items():
        mp = mp.union(cyl(SM.V["cf275_od"] / 2, (XLL + px, yf + V["cf10_t"], pz), (0, 1, 0), 30.0))
    add("sp_far_flange", mp, "stainless", COL["ss"], "SB03", "drawn (custom port layout, agent-proposed)", 0.6, "sputter")
    yo = yf + V["cf10_t"] + 30.0
    add("sp_shutter_drive", cyl(25.0, (XLL + fp["shutter"][0], yo, fp["shutter"][1]), (0, 1, 0), 160.0), "stainless",
        COL["dark"], "SP17", "envelope (pneumatic linear feedthrough, 80 mm stroke)", group="sputter")
    add("sp_gauge", cyl(30.0, (XLL + fp["gauge"][0], yo, fp["gauge"][1]), (0, 1, 0), 110.0), "stainless", COL["dark"],
        "SB40", "envelope (PKR 361)", group="sputter")
    add("sp_capman", cyl(32.0, (XLL + fp["capman"][0], yo, fp["capman"][1]), (0, 1, 0), 90.0), "stainless", COL["dark"],
        "SP05", "envelope (capacitance manometer)", group="sputter")
    add("sp_argon", cyl(10.0, (XLL + fp["argon"][0], yo, fp["argon"][1]), (0, 1, 0), 60.0), "stainless", COL["dark"],
        "SP08", "envelope (argon inlet)", group="sputter")
    # crystal monitor: head facing up at (x + 38, y - 35... in the growth frame), tube from the 30-degree port
    (qx, qy, qh), (bx, by, bz) = SM.V["qcm_c"], SM.V["qcm_box"]
    hxg, hyg, qz = XLL + qy, YC - qx, V["z_face"] + qh
    head = box(hxg - by / 2, hxg + by / 2, hyg - bx / 2, hyg + bx / 2, qz - bz / 2, qz + bz / 2)
    tr = SM.V["qcm_tube_r"]
    px, pz = fp["qcm"]
    t1 = cyl(tr, (XLL + px, yf + 1.0, pz), (0, -1, 0), yf + 1.0 - hyg)
    t2 = cyl(tr, (XLL + px + tr, hyg, pz), (-1, 0, 0), XLL + px + tr - (hxg + by / 2 - 1.0))
    add("sp_qcm", head.union(t1).union(t2), "stainless", "#e5b80b", "SB30", "drawn (head envelope, sputter model)",
        group="sputter")
    # shutter: rod from the far flange's upper port, a drop link and the 50 mm disk 40 mm over the coupon; drawn open
    # (retracted 80 mm toward +y, as the sputter module's SP17 stroke)
    yd = YC - SM.V["beam_x"] + SM.V["shutter_stroke"]
    zd = V["z_face"] + SM.V["shutter_h"]
    sh = cyl(3.0, (XLL, Y_FAR + V["cf10_t"] + 30.0, fp["shutter"][1]), (0, -1, 0), Y_FAR + V["cf10_t"] + 30.0 - (yd + 20))
    sh = sh.union(box(XLL - 3, XLL + 3, yd + 17, yd + 23, zd, fp["shutter"][1] + 3))
    sh = sh.union(cyl(SM.V["shutter_d"] / 2, (XLL, yd, zd), (0, 0, 1), SM.V["shutter_t"]))
    add("sp_shutter", sh, "stainless", "#c3ccd4", "SP09", "drawn (disk and link; agent-proposed)", group="sputter")
    # argon to the sputter chamber enters at the argon port; gun cooling water and the DC cable run above (not drawn)
    # ---- rails: in the lock from y = +20 to its face, then from the gate's far face through the spool and cross
    (ry, rw, rh) = V["rail"]
    zr1 = V["ssled_z"] - (5.0 if fault == "F1" else 0.0)
    rails = []
    for sg in (1, -1):
        x0, x1 = sorted((XLL + sg * ry, XLL + sg * (ry + rw)))
        rails.append(box(x0, x1, V["rail_lock_y0"], Y_GV0 - 1.0, zr1 - rh, zr1))
        rails.append(box(x0, x1, Y_GV1 + 1.0, YC + 170.0, zr1 - rh, zr1))
    add("rails", rails[0].union(rails[1]).union(rails[2]).union(rails[3]), "stainless", "#9aa7b2", "SB49",
        "drawn (agent-proposed)", group="sputter")
    # sputter arm on the far multiport's axis port
    ad, al = V["sarm_body"]
    if fault == "F2":
        al = al - 152.4
    add("sputter_arm", cyl(SM.V["cf275_od"] / 2, (XLL, yo, 0), (0, 1, 0), SM.V["cf275_t"])
        .union(cyl(ad / 2, (XLL, yo + SM.V["cf275_t"], 0), (0, 1, 0), al)), "stainless", "#6c7a86", "SB32",
        "envelope (UHV Design LPP40 class, 24 in.; ESTIMATE)", group="sputter")

    # ---- enclosure walls of the growth module (transparent in renders), agent-proposed
    ex0, ex1, ey = V["encl_x"]
    yfr = V["encl_front"]
    wall = box(ex0, ex0 + 6, yfr, ey, -300 - 12.7, 1100.0).union(box(ex1, ex0 + 6, ey, ey + 6, -300 - 12.7, 1100.0)) \
        .union(box(ex1, ex1 + 6, ey, 1000.0, -300 - 12.7, 1100.0))
    wall = wall.cut(cyl(70.0, (ex0 - 5, 0, 0), (1, 0, 0), 20))           # pass-through for the adapter, with a boot
    add("enclosure_east_wall", wall, "polycarbonate on T-slot", COL["wall"], None, "drawn (agent-proposed)", 0.18,
        "growth")
    _STATIC[key] = P_
    return P_


def tube_sled_parts(x: float, carrier_on_tube: bool, key_holds: bool) -> dict:
    S = MC.sled_solids(PC)
    mv = cq.Vector(x, 0, PC.carrier_top_z)
    out = {"tube_sled": dict(shape=W(S["sled"].translate(mv)), material="fused quartz", color="#e8f4f8",
                             bom="GC17", fidelity="option C model", opacity=0.7, group="moving"),
           "tube_sled_post": dict(shape=W(S["sled_post"].translate(mv)), material="alumina", color="#f2efe6",
                                  bom="GC17", fidelity="option C model", opacity=1.0, group="moving")}
    if carrier_on_tube:
        out["carrier"] = dict(shape=W(S["carrier"].translate(mv)), material="fused quartz", color="#dfeff6", bom="G30",
                              fidelity="option C model", opacity=0.6, group="moving")
        out["coupon"] = dict(shape=W(S["coupon"].translate(mv)), material="silicon", color="#3a4a8a", bom="G31",
                             fidelity="option C model", opacity=1.0, group="moving")
    return out


def carrier_at(x: float, y: float, z_bottom: float) -> dict:
    S = MC.sled_solids(PC)
    mv = cq.Vector(x, y, z_bottom + PC.carrier_t)
    return {"carrier": dict(shape=W(S["carrier"].translate(mv)), material="fused quartz", color="#dfeff6", bom="G30",
                            fidelity="option C model", opacity=0.6, group="moving"),
            "coupon": dict(shape=W(S["coupon"].translate(mv)), material="silicon", color="#3a4a8a", bom="G31",
                           fidelity="option C model", opacity=1.0, group="moving")}


def x_arm_parts(key_tip: float) -> dict:
    """Tube arm (option C's x arm envelope): mount on a 6 to 2.75 in. reducer, housing, carriage, motor, rod, key."""
    f0 = XLL + L6
    st = PC.xarm_stroke
    red = tube(PC.c6_flange_od / 2, 12.0, (f0, 0, 0), (1, 0, 0), 22.0)
    hous = tube(PC.arm_tube_od / 2, PC.arm_tube_od / 2 - 1.6, (f0 + 22, 0, 0), (1, 0, 0), st + 160)
    car_x = min(max(key_tip + st - 60, f0 + 30), f0 + 22 + st + 40)
    car = tube(PC.arm_carriage[0] / 2, PC.arm_tube_od / 2 + 1, (car_x, 0, 0), (1, 0, 0), PC.arm_carriage[1])
    mot = box(f0 + 22 + st + 160, f0 + 22 + st + 300, -45, 45, -45, 45)
    rod = cyl(PC.rod_od / 2, (key_tip + 30, 0, 0), (1, 0, 0), car_x + PC.arm_carriage[1] / 2 - key_tip - 30)
    key = cyl(PC.key_od / 2, (key_tip, 0, 0), (1, 0, 0), 30.0)
    g = "moving"
    return {"x_arm": dict(shape=red.union(hous).union(mot), material="stainless", color="#9aa7b4", bom="GC12; GC13; GC14",
                          fidelity="envelope (catalog)", opacity=1.0, group="lock"),
            "x_arm_carriage": dict(shape=car, material="aluminum", color="#6b7a88", bom="GC12", fidelity="envelope",
                                   opacity=1.0, group=g),
            "x_arm_rod": dict(shape=rod, material="stainless", color="#c7ced6", bom="GC12", fidelity="envelope",
                              opacity=1.0, group=g),
            "x_arm_key": dict(shape=key, material="alumina", color="#f2efe6", bom="GC15", fidelity="drawn", opacity=1.0,
                              group=g)}


def sputter_sled_parts(y_pocket: float, fault: str | None = None) -> dict:
    sw, sl, st = V["ssled"]
    z0 = V["ssled_z"] - (5.0 if fault == "F1" else 0.0)
    y0 = y_pocket - V["ssled_pocket"]
    s = box(XLL - sw / 2, XLL + sw / 2, y0, y0 + sl, z0, z0 + st)
    ax, ay, ad = V["seat"]
    s = s.cut(box(XLL - ax / 2, XLL + ax / 2, y_pocket - ay / 2, y_pocket + ay / 2, z0 + st - ad, z0 + st + 1))
    a, b = V["slot"]
    for sg in (1, -1):
        x0, x1 = sorted((XLL + sg * a, XLL + sg * b))
        s = s.cut(box(x0, x1, y0 - 1, y_pocket + V["slot_end"], z0 - 1, z0 + st + 1))
    bw, bt = V["bracket"]
    y1 = y0 + sl
    br = box(XLL - bw / 2, XLL + bw / 2, y1, y1 + bt, -8.0, z0 + st - 2.0)
    rod_len = (Y_FAR + V["cf10_t"] + 30.0) - (y1 + bt)
    rod = cyl(V["srod_d"] / 2, (XLL, y1 + bt, 0), (0, 1, 0), max(rod_len, 1.0))
    g = "moving"
    return {"sputter_sled": dict(shape=s.union(br), material="aluminum 6061", color="#c9d3dc", bom="SB49",
                                 fidelity="drawn (agent-proposed)", opacity=0.9, group=g),
            "sputter_rod": dict(shape=rod, material="stainless", color="#6c7a86", bom="SB32", fidelity="envelope",
                                opacity=1.0, group=g)}


def lift_parts(z_head_top: float, fault: str | None = None) -> dict:
    hx, hy, hz = V["head"]
    px, py, ph = V["prong"]
    cx, cy = V["prong_xy"]
    if fault == "F3":
        cx = 8.5
    head = box(XLL - hx / 2, XLL + hx / 2, -hy / 2, hy / 2, z_head_top - hz, z_head_top)
    pr = None
    for sx in (1, -1):
        for sy in (1, -1):
            p = box(XLL + sx * cx - px / 2, XLL + sx * cx + px / 2, sy * cy - py / 2, sy * cy + py / 2, z_head_top,
                    z_head_top + ph)
            pr = p if pr is None else pr.union(p)
    zb = -L6 - V["red6_45_t"] - 2 * V["c45_c2f"] - V["red45_275_t"]
    rod = cyl(V["lift_rod_d"] / 2, (XLL, 0, zb), (0, 0, 1), z_head_top - hz - zb)
    g = "moving"
    return {"lift_fork": dict(shape=head.union(pr), material="stainless 304", color="#E69F00", bom="SL09",
                              fidelity="drawn (agent-proposed)", opacity=1.0, group=g),
            "lift_rod": dict(shape=rod, material="stainless 304", color="#c7ced6", bom="SL09", fidelity="drawn",
                             opacity=1.0, group=g)}


def lid_parts(angle_deg: float) -> dict:
    s, t = V["lid"]
    z1 = L6 + V["top_t"]
    lid = box(XLL - s / 2, XLL + s / 2, -s / 2, s / 2, z1, z1 + t)
    hy = V["hinge_y"]
    if angle_deg:
        lid = lid.rotate((XLL, hy, z1), (XLL + 1, hy, z1), -angle_deg)
    cylb = box(XLL - s / 2 - 34, XLL - s / 2 - 4, 40.0, 118.0, z1 - 60.0, z1 + 10.0)   # pneumatic cylinder on the -x side
    return {"lid": dict(shape=lid, material="aluminum 6061", color=COL["lid"], bom="SL01", fidelity="drawn (custom)",
                        opacity=0.8, group="moving"),
            "lid_actuator": dict(shape=cylb, material="aluminum", color=COL["dark"], bom="SL01",
                                 fidelity="envelope (pneumatic cylinder, ESTIMATE)", opacity=1.0, group="lock")}


def build(cfg: dict | None = None, fault: str | None = None) -> dict:
    """Named parts for one configuration. cfg keys: tube ('run', 'lock', 'aside' or an x), carrier ('tube',
    'sputter', 'lift', None), sputter ('sputter', 'exchange' or a pocket y), lift (a LIFT name or a head-top z),
    lid (degrees open), key ('hold' or 'park')."""
    c = dict(tube="run", carrier="sputter", sputter="sputter", lift="down", lid=0.0, key="park")
    c.update(cfg or {})
    if fault == "F4" and c["tube"] == "aside":
        c["tube"] = XLL + 75.0
    parts = dict(static_parts(fault))
    tx = tsled_x(c["tube"])
    parts.update(tube_sled_parts(tx, c["carrier"] == "tube", c["key"] == "hold"))
    x_post_face = tx + PC.carrier_wx / 2 + PC.seat_gap + PC.post_l
    key_tip = x_post_face if c["key"] == "hold" else XLL + V["xkey_park"] + PC.carrier_wx / 2 + PC.seat_gap + PC.post_l
    parts.update(x_arm_parts(key_tip))
    yp = ssled_y(c["sputter"])
    parts.update(sputter_sled_parts(yp, fault))
    lz = lift_positions()[c["lift"]] if isinstance(c["lift"], str) else float(c["lift"])
    parts.update(lift_parts(lz, fault))
    if c["carrier"] == "sputter":
        parts.update(carrier_at(XLL, yp, carrier_z_on("sputter") - (5.0 if fault == "F1" else 0.0)))
    elif c["carrier"] == "lift":
        parts.update(carrier_at(XLL, 0.0, lz + V["prong"][2]))
    parts.update(lid_parts(c["lid"]))
    return parts


# --------------------------------------------------------------------------- checks
TOUCH = {("tube_sled", "tube_sled_post"), ("tube_sled", "carrier"), ("carrier", "coupon"), ("x_arm_rod", "x_arm_key"),
         ("x_arm_key", "tube_sled_post"), ("sputter_sled", "rails"), ("sputter_sled", "sputter_rod"),
         ("sputter_sled", "carrier"), ("lift_fork", "lift_rod"), ("lift_fork", "carrier"), ("x_arm", "x_arm_carriage"),
         ("x_arm_carriage", "x_arm_rod"), ("load_lock", "x_arm"), ("load_lock", "top_flange"), ("load_lock", "viewport_ny"),
         ("load_lock", "reducer_6_45"), ("reducer_6_45", "lower_cross"), ("lower_cross", "pump_adapter"),
         ("pump_adapter", "softstart_valve"), ("softstart_valve", "pump_hose"), ("pump_hose", "lock_pump"),
         ("lower_cross", "lock_gauge"), ("lower_cross", "lock_vent"), ("lower_cross", "bypass_valve"),
         ("bypass_valve", "bypass_line"), ("lower_cross", "lift_reducer"), ("lift_reducer", "lift_drive"),
         ("lift_rod", "lift_reducer"), ("lift_rod", "lift_drive"), ("load_lock", "sputter_gate"),
         ("sputter_gate", "spool"), ("spool", "gv_reducer"), ("gv_reducer", "sp_cross"), ("sp_cross", "sp_far_flange"),
         ("sp_far_flange", "sp_shutter_drive"), ("sp_far_flange", "sp_gauge"), ("sp_far_flange", "sp_capman"),
         ("sp_far_flange", "sp_argon"), ("sp_far_flange", "sp_shutter"), ("sp_shutter_drive", "sp_shutter"), ("sp_far_flange", "sputter_arm"), ("sp_far_flange", "sp_qcm"),
         ("sputter_arm", "sputter_rod"), ("sp_far_flange", "sputter_rod"), ("rails", "load_lock"), ("rails", "spool"),
         ("rails", "gv_reducer"), ("rails", "sp_cross"), ("sp_turbo", "sp_turbo_reducer"), ("sp_turbo", "sp_hicube"),
         ("sp_turbo_reducer", "sp_cross"), ("bypass_line", "sp_far_flange"), ("sputter_frame", "sp_cross"), ("sputter_frame", "sp_hicube"),
         ("top_flange", "lid"), ("top_flange", "lid_actuator"), ("lid", "lid_actuator"), ("adapter_inner", "load_lock"),
         ("enclosure_east_wall", "adapter_inner"), ("enclosure_east_wall", "deck"), ("lower_cross", "deck"),
         ("tube", "tube_sled"), ("coupling_out", "exhaust_tee"), ("lift_rod", "lower_cross"), ("lift_rod", "reducer_6_45")}


def touching(a, b) -> bool:
    if (a, b) in TOUCH or (b, a) in TOUCH:
        return True
    if a.startswith("sp_") and b.startswith("sp_"):
        return True                           # the sputter model's own joints are its own checks' business
    if a.startswith("furnace") or b.startswith("furnace") or a.startswith(("platform", "shims")) \
            or b.startswith(("platform", "shims")):
        return True                           # option C's furnace stack: model_c's checks
    return False


def bbo(A, B, pad=0.0) -> bool:
    return not (A.xmax + pad < B.xmin or B.xmax + pad < A.xmin or A.ymax + pad < B.ymin or B.ymax + pad < A.ymin
                or A.zmax + pad < B.zmin or B.zmax + pad < A.zmin)


def min_dist(a: cq.Shape, b: cq.Shape) -> float:
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value() if d.IsDone() else 0.0


def sol(parts, k):
    """The part's solid, cached in its own entry (static entries are shared between configurations, moving ones are
    rebuilt each time, so the cache can never return another configuration's solid)."""
    e = parts[k]
    if "_solid" not in e:
        e["_solid"] = solid(e["shape"])
    return e["_solid"]


def interference(parts, tol=1.0) -> list:
    keys = [k for k in parts if parts[k]["bom"] is not None or k == "enclosure_east_wall"]
    bb = {k: sol(parts, k).BoundingBox() for k in keys}
    hits = []
    for a, b in itertools.combinations(keys, 2):
        if touching(a, b) or not bbo(bb[a], bb[b]):
            continue
        v = sol(parts, a).intersect(sol(parts, b)).Volume()
        if v > tol:
            hits.append((a, b, round(v, 1)))
    return hits


def closest(parts, movers, skip=(), pad=20.0):
    """Smallest distance from any part in movers to any other part not in movers or skip; (d, a, b)."""
    best = (1e9, "", "")
    for m in movers:
        A = sol(parts, m)
        Ab = A.BoundingBox()
        for k in parts:
            if k in movers or k in skip or touching(m, k):
                continue
            B = sol(parts, k)
            if not bbo(Ab, B.BoundingBox(), pad):
                continue
            d = min_dist(A, B)
            if d < best[0]:
                best = (d, m, k)
    return best


CONFIGS = {
    "growth": dict(tube="run", carrier="tube", sputter="sputter", lift="down", key="park"),
    "forest_in_lock": dict(tube="lock", carrier="tube", sputter="sputter", lift="down", key="hold"),
    "forest_lifted": dict(tube="lock", carrier="lift", sputter="sputter", lift="clear", key="hold"),
    "present": dict(tube="aside", carrier="lift", sputter="sputter", lift="present", key="hold", lid=V["lid_open_deg"]),
    "exchange_over": dict(tube="lock", carrier="sputter", sputter="exchange", lift="down", key="hold"),
    "exchange_lifted": dict(tube="lock", carrier="lift", sputter="exchange", lift="over", key="hold"),
    "exchange_down": dict(tube="lock", carrier="tube", sputter="sputter", lift="down", key="hold"),
    "load_present": dict(tube="run", carrier="lift", sputter="sputter", lift="present", key="park", lid=V["lid_open_deg"]),
    "load_onto_sputter": dict(tube="run", carrier="sputter", sputter="exchange", lift="sputter", key="park"),
}


def check(fault: str | None = None, quick: bool = False) -> list:
    R = []
    LP = lift_positions()
    n = 5 if quick else 9

    # 0. every part a valid solid in every configuration (an invalid union can hide a collision: the bypass line's
    #    first draft intersected the whole turbo)
    bad = set()
    for name, cfg in CONFIGS.items():
        parts = build(cfg, fault)
        bad |= {k for k in parts if (parts[k]["bom"] is not None or k == "enclosure_east_wall")
                and not sol(parts, k).isValid()}
    R.append(("every part a valid solid in every configuration", not bad, "all valid" if not bad else ", ".join(sorted(bad))))
    # 1. interference in every configuration of the sequence
    for name, cfg in CONFIGS.items():
        parts = build(cfg, fault)
        hits = [h for h in interference(parts) if not (h[0] == "enclosure_east_wall" and h[1] == "enclosure_east_wall")]
        R.append((f"no interference: {name}", not hits, "none" if not hits else "; ".join(f"{a}/{b} {v} mm3"
                                                                                           for a, b, v in hits[:5])))

    # 2. the tube sled from the inner gate to the lock and aside, with the sputter sled parked over the lock (the
    #    stronger case: the design lets it stand there) and the lift down; carrier on the tube sled
    #    (option C's own check covers the tube, couplings, tee and reducer; as there, the runners are left out)
    worst = (1e9, "", "")
    S0 = MC.sled_solids(PC)
    x_a = XS["gv1"] + 30.0
    for x in np.linspace(x_a, tsled_x("aside") if fault != "F4" else XLL + 75.0, n):
        parts = build(dict(tube=float(x), carrier="tube", sputter="exchange", lift="down", key="hold"), fault)
        body = S0["sled"].cut(solid(box(-100, 100, -100, 100, S0["z_floor"] - 1, S0["z_floor"] + PC.runner_h)))
        parts["tube_sled"] = dict(parts["tube_sled"], shape=W(body.translate(cq.Vector(float(x), 0, PC.carrier_top_z))))
        parts["tube_sled"].pop("_solid", None)
        d = closest(parts, ["tube_sled", "tube_sled_post", "carrier", "coupon", "x_arm_key", "x_arm_rod"],
                    skip=("tube", "x_arm_carriage", "x_arm"))
        if d[0] < worst[0]:
            worst = (d[0], d[1], d[2] + f" at x = {x:.0f}")
    R.append(("tube sled, adapter to the lock and 45 mm aside, under the parked sputter sled (limit 3.0 mm)",
              worst[0] >= V["clear"], f"{worst[0]:.2f} mm, {worst[1]} to {worst[2]}"))

    # 3. the sputter sled from the sputter position to the exchange, over the tube sled; carrier on the sputter sled
    worst, worst_m = (1e9, "", ""), (1e9, "", "")
    for y in np.linspace(YC, 0.0, n + 4):
        parts = build(dict(tube="lock", carrier="sputter", sputter=float(y), lift="down", key="hold"), fault)
        d = closest(parts, ["sputter_sled", "sputter_rod", "carrier", "coupon"],
                    skip=("rails", "sp_mask", "sp_aperture_plate", "sputter_arm", "sp_far_flange"))
        if d[0] < worst[0]:
            worst = (d[0], d[1], d[2] + f" at y = {y:.0f}")
        # the coupon and carrier under the fixed mask and plate, and the rod under them
        for mv in ("coupon", "carrier", "sputter_rod", "sputter_sled"):
            for fx in ("sp_mask", "sp_aperture_plate"):
                A, B = sol(parts, mv), sol(parts, fx)
                if bbo(A.BoundingBox(), B.BoundingBox(), 5.0):
                    dd = min_dist(A, B)
                    if dd < worst_m[0]:
                        worst_m = (dd, mv, fx + f" at y = {y:.0f}")
    R.append(("sputter sled, sputter position to the lock, over the tube sled (limit 3.0 mm)", worst[0] >= V["clear"],
              f"{worst[0]:.2f} mm, {worst[1]} to {worst[2]}"))
    R.append(("coupon, carrier, sled and rod under the fixed mask and aperture plate (limit 0.2 mm)",
              worst_m[0] >= V["mask_clear"], f"{worst_m[0]:.2f} mm, {worst_m[1]} to {worst_m[2]}"))

    # 4. the lift: (a) forest off the tube sled; (b) up to the lid with the tube sled aside; (c) off the sputter sled
    #    over the tube sled; (d) down onto the tube sled. Prongs against the reliefs and slots (limit 0.75 mm), the
    #    carrier against everything (3.0 mm)
    moves = [("a: forest off the tube sled", dict(tube="lock", sputter="sputter", key="hold"), LP["tube"], LP["clear"]),
             ("b: forest up to the lid, tube sled aside", dict(tube="aside", sputter="sputter", key="hold", lid=V["lid_open_deg"]),
              LP["clear"], LP["present"]),
             ("c: coated coupon off the sputter sled", dict(tube="lock", sputter="exchange", key="hold"), LP["sputter"],
              LP["over"]),
             ("d: coated coupon down onto the tube sled", dict(tube="lock", sputter="sputter", key="hold"), LP["over"],
              LP["tube"]),
             ("e: fork down, clear of both sleds", dict(tube="lock", sputter="exchange", key="hold", carrier="sputter"),
              LP["tube"], LP["down"])]
    for label, base, z_from, z_to in moves:
        wp, wc = (1e9, "", ""), (1e9, "", "")
        for z in np.linspace(z_from, z_to, n):
            cfg = dict(base, lift=float(z))
            cfg.setdefault("carrier", "lift")
            parts = build(cfg, fault)
            d = closest(parts, ["lift_fork"], skip=("carrier", "coupon", "lift_rod"), pad=5.0)
            if d[0] < wp[0]:
                wp = (d[0], d[1], d[2] + f" at z = {z:.0f}")
            if cfg["carrier"] == "lift":
                d2 = closest(parts, ["carrier", "coupon"], skip=("lift_fork", "lift_rod", "tube_sled", "tube_sled_post",
                                                                  "sputter_sled"), pad=5.0)
                if d2[0] < wc[0]:
                    wc = (d2[0], d2[1], d2[2] + f" at z = {z:.0f}")
                for sl in ("tube_sled", "tube_sled_post", "sputter_sled"):
                    for cc in ("carrier", "coupon"):
                        A, B = sol(parts, cc), sol(parts, sl)
                        if bbo(A.BoundingBox(), B.BoundingBox()) and A.intersect(B).Volume() > 0.01:
                            wc = (0.0, cc, sl + f" (overlap) at z = {z:.0f}")
        R.append((f"lift {label}: fork (limit 0.75 mm)", wp[0] >= V["prong_clear"], f"{wp[0]:.2f} mm, to {wp[2]}"))
        if wc[0] < 1e8:
            R.append((f"lift {label}: carrier clear of everything but the sleds it leaves and joins (limit 3.0 mm), "
                      "and of those no overlap", wc[0] >= V["clear"], f"{wc[0]:.2f} mm, {wc[1]} to {wc[2]}"))

    # 5. the lid's swing with the carrier presented
    #    (interlock: the lift rises above the top flange's face only with the lid fully open, and the lid closes only
    #    with the lift below it)
    wl = (1e9, "", "")
    for a in np.linspace(V["lid_open_deg"] / 5, V["lid_open_deg"], 5):
        parts = build(dict(tube="aside", carrier="lift", sputter="sputter", lift="clear", key="hold", lid=float(a)), fault)
        d = closest(parts, ["lid"], skip=("top_flange", "lid_actuator"), pad=60.0)
        if d[0] < wl[0]:
            wl = (d[0], d[1], d[2] + f" at {a:.0f} deg")
    R.append(("lid swing 0 to 100 degrees, forest on the fork under the flange (limit 3.0 mm)", wl[0] >= V["clear"],
              f"{wl[0]:.2f} mm, to {wl[2]}"))
    parts = build(CONFIGS["present"], fault)
    d = closest(parts, ["carrier", "coupon", "lift_fork"], skip=("lift_rod",), pad=10.0)
    R.append(("carrier and fork presented above the flange, lid open (limit 3.0 mm)", d[0] >= V["clear"],
              f"{d[0]:.2f} mm, {d[1]} to {d[2]}"))

    # 6. the gates close: their gate planes are clear of every part in the configurations where they close
    def plane_clear(parts, axis, c0, r, skip):
        slab = box(c0 - 6, c0 + 6, -r, r, -r, r) if axis == "x" else box(XLL - r, XLL + r, c0 - 6, c0 + 6, -r, r)
        slab = slab.intersect(cyl(r, (c0 - 6, 0, 0), (1, 0, 0), 12) if axis == "x" else cyl(r, (XLL, c0 - 6, 0), (0, 1, 0), 12))
        S = solid(slab)
        bad = []
        for k in parts:
            if k in skip or parts[k]["group"] != "moving":
                continue
            A = sol(parts, k)
            if bbo(A.BoundingBox(), S.BoundingBox()) and A.intersect(S).Volume() > 0.01:
                bad.append(k)
        return bad
    gx = XS["gv0"] + PC.gv4_f2f / 2
    gy = Y_GV0 + V["gv_ff"] / 2
    for name in ("growth", "forest_in_lock", "exchange_down"):
        b = plane_clear(build(CONFIGS[name], fault), "x", gx, PC.gv4_bore / 2, ())
        R.append((f"inner gate can close ({name})", not b, "clear" if not b else ", ".join(b)))
    for name in ("growth", "forest_in_lock", "present", "exchange_down", "load_present"):
        b = plane_clear(build(CONFIGS[name], fault), "y", gy, SM.V["gv_bore"] / 2, ())
        R.append((f"sputter gate can close ({name})", not b, "clear" if not b else ", ".join(b)))

    # 7. strokes
    x_run = PC.carrier_wx / 2 + PC.seat_gap + PC.post_l
    x_aside = tsled_x("aside") + x_run
    if fault == "F4":
        x_aside = XLL + 75.0 + x_run
    need_x = x_aside - x_run
    R.append(("tube arm stroke covers the growth zone to 45 mm aside in the lock", need_x <= PC.xarm_stroke,
              f"needs {need_x:.0f} mm of {PC.xarm_stroke:.0f} (option C's own move needed 893)"))
    stroke = V["sarm_stroke"] - (152.4 if fault == "F2" else 0.0)
    need_y = YC - 0.0
    R.append(("sputter arm stroke covers the sputter position to the lock's center", need_y <= stroke,
              f"needs {need_y:.0f} mm of {stroke:.0f}"))
    lift_need = LP["present"] - LP["down"]
    R.append(("lift stroke covers below the tube sled to above the top flange", lift_need <= V["lift_stroke"],
              f"needs {lift_need:.0f} mm of {V['lift_stroke']:.0f}"))

    # 8. far multiport: the seven 2.75 in. CF ports clear of each other (2 mm) and inside the 10 in. flange's bolt
    #    circle less a bolt head (110 mm)
    fp = list(V["far_ports"].items())
    dmin = min(math.dist(a[1], b[1]) for a, b in itertools.combinations(fp, 2))
    rmax = max(math.hypot(*p) for _, p in fp) + SM.V["cf275_od"] / 2
    R.append(("far multiport: ports 71.9 mm or more apart and within 116 mm of the center", dmin >= 71.85 and rmax <= 116.0,
              f"closest pair {dmin:.1f} mm apart, outermost port edge {rmax:.1f} mm from the center"))

    # 9. the sputter hardware stands outside the growth enclosure, the flammable-gas parts inside
    #    (the enclosure: west of its east wall, above the deck, below 1,100 mm over the tube axis)
    parts = build(CONFIGS["growth"], fault)
    ex0, ex1, ey = V["encl_x"]
    yfr = V["encl_front"]
    inside = solid(box(-2000, ex0, yfr, ey, -300.0, 1100.0).union(box(-2000, ex1, ey, 3000, -300.0, 1100.0)))
    outside = solid(box(ex0 + 6, 4000, yfr - 2000, ey, -300.0, 1100.0).union(box(ex1 + 6, 4000, ey + 6, 3000, -300.0, 1100.0)))
    inside_bad, outside_bad = [], []
    for k in ("tube", "coupling_out", "exhaust_tee", "reducer", "gate_inner"):
        if sol(parts, k).intersect(outside).Volume() > 0.01:
            inside_bad.append(k)
    for k, v in parts.items():
        if v["group"] in ("sputter", "lock") and k not in ("load_lock",):
            A = sol(parts, k)
            if bbo(A.BoundingBox(), inside.BoundingBox()) and A.intersect(inside).Volume() > 0.01:
                outside_bad.append(k)
    R.append(("flammable-gas parts inside the growth enclosure; lock, gun, sputter chamber and pumps outside it",
              not inside_bad and not outside_bad,
              "as intended (the adapter passes through the wall in a boot)" if not (inside_bad or outside_bad)
              else f"inside wrongly: {outside_bad}; outside wrongly: {inside_bad}"))
    # 10. room for a later 10-sample rack under the lock: nothing but the lower cross and the lift (which a rack
    #     chamber would replace) within +-150 mm of the lock's axis below its bottom flange
    rr, zfl = V["rack_room"]
    keep = solid(box(XLL - rr, XLL + rr, -rr, rr, zfl, -L6 - 0.5))
    allowed = {"reducer_6_45", "lower_cross", "pump_adapter", "lock_gauge", "lock_vent", "bypass_valve", "lift_reducer",
               "lift_drive", "lift_rod", "lift_fork", "deck", "softstart_valve", "bypass_line"}
    intr = []
    for k in parts:
        if k in allowed or parts[k]["bom"] is None:
            continue
        A = sol(parts, k)
        if bbo(A.BoundingBox(), keep.BoundingBox()) and A.intersect(keep).Volume() > 0.01:
            intr.append(k)
    R.append(("room kept under the lock for a later 10-sample rack (only the lower cross and lift there)", not intr,
              "clear" if not intr else ", ".join(intr)))
    return R


def info() -> dict:
    parts = build(CONFIGS["growth"])
    allbb = None
    for k, v in parts.items():
        if v["bom"] is None:
            continue
        b = sol(parts, k).BoundingBox()
        allbb = b if allbb is None else allbb.add(b)
    LP = lift_positions()
    # plan boxes for the lab fit: every part's plan-view box, in the growth frame
    boxes = {}
    for k, v in parts.items():
        if v["bom"] is None:
            continue
        b = sol(parts, k).BoundingBox()
        boxes[k] = [round(b.xmin, 1), round(b.xmax, 1), round(b.ymin, 1), round(b.ymax, 1), round(b.zmin, 1),
                    round(b.zmax, 1)]
    lock_vol = lock_volume_l()
    return dict(x_ll=round(XLL, 1), y_sputter_center=round(YC, 1), y_far_face=round(Y_FAR, 1),
                sputter_cross_center_above_floor_mm=1066.6, lift_positions_head_top_z=dict((k, round(v, 1)) for k, v in LP.items()),
                carrier_present_above_floor_mm=round(1066.6 + LP["present"] + V["prong"][2], 1),
                lid_face_above_floor_mm=round(1066.6 + L6 + V["top_t"], 1),
                module_extent_mm=dict(x=(round(allbb.xmin), round(allbb.xmax)), y=(round(allbb.ymin), round(allbb.ymax)),
                                      z=(round(allbb.zmin), round(allbb.zmax))),
                gun_top_above_floor_mm=round(1066.6 + sol(parts, "sp_gun").BoundingBox().zmax, 1),
                lock_volume_l=lock_vol, plan_boxes=boxes)


def lock_volume_l() -> dict:
    """Gas volume of the lock: the 6 in. cross, the top flange's bore, the 6 to 4.5 in. reducer and the lower cross,
    computed from solids (inner bores), plus the adapter to the inner gate and the two gates' cavities (estimates)."""
    ri6 = PC.c6_tube_od / 2 - PC.c6_wall
    u = None
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        a = cyl(ri6, (-L6 * d[0], -L6 * d[1], -L6 * d[2]), d, 2 * L6)
        u = a if u is None else u.union(a)
    v6 = solid(u).Volume() / 1e6
    ri45 = V["c45_tube"][0] / 2 - V["c45_tube"][1]
    c45 = V["c45_c2f"]
    u2 = None
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        a = cyl(ri45, (-c45 * d[0], -c45 * d[1], -c45 * d[2]), d, 2 * c45)
        u2 = a if u2 is None else u2.union(a)
    v45 = solid(u2).Volume() / 1e6
    v_top = math.pi * ri6 ** 2 * V["top_t"] / 1e6
    v_red = math.pi * ri45 ** 2 * V["red6_45_t"] / 1e6
    v_adapter = math.pi * 50.8 ** 2 * PC.ad100_len / 1e6
    v_gates = 0.35 + 0.35                              # half of each 4 in. gate's body cavity (ESTIMATE)
    tot = v6 + v45 + v_top + v_red + v_adapter + v_gates
    return dict(cross_6in=round(v6, 2), lower_cross_4p5in=round(v45, 2), top_flange=round(v_top, 2),
                reducer=round(v_red, 2), adapter_to_inner_gate=round(v_adapter, 2), gate_cavities_estimate=v_gates,
                total=round(tot, 2))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--fault", choices=sorted(FAULT), default=None)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--no-step", action="store_true")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    R = check(a.fault, a.quick)
    ok = all(r[1] for r in R)
    if a.fault:
        rec = dict(fault=a.fault, what=FAULT[a.fault], failed=[n for n, r, d in R if not r], caught=not ok,
                   when=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        fpath = a.out / "faults.json"
        allf = json.loads(fpath.read_text()) if fpath.exists() else {}
        allf[a.fault] = rec
        fpath.write_text(json.dumps(allf, indent=1))
        print(json.dumps(rec, indent=1))
        return 0 if not ok else 1                 # a planted fault must fail
    I = info()
    (a.out / "plan_boxes.json").write_text(json.dumps(dict(frame="option C's growth frame (model_c.py), mm; growth "
                                                           "configuration", boxes=I.pop("plan_boxes")), indent=1))
    lines = ["# Shared load lock: model checks", "",
             f"Generated by [`model.py`](../model.py) ({time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}, "
             f"{time.time() - t0:.0f} s). Agent-proposed geometry; envelopes where no vendor drawing was read (FIDELITY "
             "in each part). No vendor file read.", "", "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {n} | {'pass' if r else 'FAIL'} | {d} |" for n, r, d in R]
    lines += ["", f"**{sum(1 for r in R if r[1])} of {len(R)} pass.**", "", "## Planted faults", ""]
    fpath = a.out / "faults.json"
    if fpath.exists():
        for k, rec in sorted(json.loads(fpath.read_text()).items()):
            lines.append(f"- {k} ({rec['what']}): {'caught' if rec['caught'] else 'NOT caught'} by "
                         f"{', '.join(rec['failed'][:4]) or 'nothing'}")
    else:
        lines.append("- not run yet")
    lines += ["", "## Layout", "", "```json", json.dumps(I, indent=1), "```"]
    (a.out / "report.md").write_text("\n".join(lines) + "\n")
    # the parts this model adds and prices in its own BOM (design/substrate/shared-lock/bom.csv): bom_check.py's
    # --model-parts list, so every SL line's cad_part is drawn and every drawn SL part has a line
    own = sorted(k for k, v in build(CONFIGS["growth"]).items() if str(v["bom"] or "").startswith("SL"))
    (a.out / "parts.txt").write_text("\n".join(own) + "\n")
    (a.out / "checks.json").write_text(json.dumps(dict(checks=[dict(name=n, ok=r, detail=d) for n, r, d in R], **I), indent=1))
    if not a.no_step:
        parts = build(CONFIGS["growth"])
        comp = cq.Compound.makeCompound([sol(parts, k) for k in parts if parts[k]["bom"] is not None])
        p = a.out / "shared_lock_revA.step"
        cq.exporters.export(W(comp), str(p))
        import gzip
        import shutil
        with open(p, "rb") as fi, gzip.open(str(p) + ".gz", "wb") as fo:
            shutil.copyfileobj(fi, fo)
        p.unlink()
    print("\n".join(lines[:len(R) + 8]))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

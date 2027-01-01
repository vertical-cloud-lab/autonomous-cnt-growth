#!/usr/bin/env python3
"""Sputter module for Fe on cleanroom Al2O3 (DEC-210): CadQuery model and its fit checks (issue 119).

Agent-proposed layout around Rob's choices (DEC-205 to DEC-209: a 3 in. Lesker gun, in-chamber ellipsometry before
air, plain twins). Catalog parts are drawn from their makers' dimensioned drawings and part pages (sources in P);
where a dimension is not published it says so. Vendor STEP files are never used to draw or render anything here:
when Lesker's VacuCAD files are in the private cache (cad/vendor-cache/, CLAUDE.md "Vendor CAD"), `check()` reads
the dimensions that set the fits from them and compares; otherwise it says the drawing was used.

How it works (README.md section 2 has the reasoning):

- The robot sets one growth carrier, turned 90 degrees (its 44 mm axis across the tray), in the pocket at the -x end
  of a **sled** in the **load lock**. The pocket holds a patterned sample and its plain twin, two 7 x 15 mm pieces
  either side of a 1 mm **rib**, or one 15 mm blanket coupon.
- The load lock pumps down, the gate valve opens and the **transfer arm** pushes the sled along two rails into the
  **process cross** (10 in. CF), until the pocket is under the gun. The sled is 180 mm long so that it always rests on
  rails, across the gap at the gate valve.
- Above, the **3 in. magnetron** (TORUS Mag Keeper 3, axial stem) sits in a **6 in. CF nipple** on the top port, its
  target 200 mm above the coupon (150 to 250 mm by sliding the stem). A **chimney** on the gun keeps iron off the
  windows, the gate valve and the load lock.
- A fixed **aperture plate** with a 0.1 mm **mask** under it, 0.3 mm above the coupon, lets iron through two 6 x 14 mm
  openings only. A **shutter** disk 40 mm above the coupon slides along x on a pneumatic linear drive; a **crystal
  monitor** beside the flux reads the rate.
- The **ellipsometer** (Film Sense FS-8, MTR1) looks at the twin from both y arms, 70 degrees from the normal, in the
  plane x = +4 mm, through tilted ports on two custom end flanges; a **snout** in front of each window keeps iron off it.
- The turbo pump hangs under the cross; the -x arm carries a multiport flange (shutter drive, crystal monitor,
  gauges, argon).

Frame: x along the sled's travel (+x toward the load lock), z up, origin at the cross's center, 1,000 mm above the
floor (P["z_center"]). Millimeters.

    CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python design/substrate/sputter-module/cad/model.py --out design/substrate/sputter-module/cad/out
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
IN = 25.4

# --------------------------------------------------------------------------- parameters, each with its source
P = {
    # chamber: Lesker part pages and drawings read 2026-12-31 (plain fetch); the e-beam model's values where the same
    "cf10_od": (254.0, "10 in. CF flange OD"),
    "cf10_t": (24.64, "10 in. CF flange thickness, 0.97 in. (Lesker RF1000X600 drawing)"),
    "cf10_tube_od": (203.2, "8 in. OD tube (Lesker C6-1000 page)"),
    "cf10_wall": (3.05, "tube wall 0.120 in. (inferred: Lesker gives the OD only)"),
    "cross_cf": (190.5, "Lesker C6-1000 drawing: 7.50 in. center to face, all three axes"),
    "cf6_od": (152.4, "6 in. CF flange OD (Lesker FN-0600 page: DN100CF, 6.00 in.)"),
    "cf6_t": (19.81, "6 in. CF flange thickness, 0.78 in. (Lesker RF600X275 drawing)"),
    "cf6_tube_od": (101.6, "4 in. OD tube (Lesker FN-0600 page)"),
    "cf6_wall": (2.11, "nipple tube wall 0.083 in., bore 97.4 mm (INFERRED: Lesker's page gives the OD and length only; "
                       "the VacuCAD file is the check when cached)"),
    "red10_6_bore": (101.6, "RF1000X600 small-side bore, 4.00 in. (Lesker drawing)"),
    "nipple_len": (269.75, "Lesker FN-0600, 6 in. CF full nipple, 10.62 in. overall (page)"),
    "mount_t": (19.81, "Lesker RF600X275 zero-length reducer, 6 in. to 2.75 in. CF, 0.78 in. (drawing)"),
    "mount_bore": (39.88, "RF600X275 small-side bore, 1.57 in. (drawing)"),
    "coupler": ((38.0, 45.0), "quick coupler for the 3/4 in. stem on the 2.75 in. side: diameter and height "
                              "(ESTIMATE; part in SP07)"),
    "cf275_od": (69.85, "2.75 in. CF flange OD"),
    "cf275_t": (12.7, "2.75 in. CF flange thickness"),
    "cf275_tube": (38.1, "1.5 in. OD port tube of a 2.75 in. CF port"),
    # gun: Lesker TORUS Mag Keeper 3, axial stem mount (drawings Dwg-ID-TORUSMagKeeper and _03, read 2026-12-31)
    "gun_body_d": (85.09, "TORUS 3 body, 3.35 in. (drawing)"),
    "gun_pin_d": (89.66, "over its pins, 3.53 in., 'fits thru a 4\" tube' (drawing)"),
    "gun_front_l": (44.5, "front body at 3.35 in. diameter: 1.75 in., scaled from the axial-stem drawing (ESTIMATE)"),
    "gun_mid": ((78.7, 34.9), "flange and bolt section: 3.1 in. by 1.37 in., scaled from the drawing (ESTIMATE)"),
    "gun_back_d": (50.8, "back body, 2.00 in. (drawing)"),
    "gun_head_l": (116.1, "target face to stem, 4.57 in. (axial-stem drawing; drawn with a 0.25 in. target)"),
    "gun_stem_d": (19.05, "stem 3/4 in. (scaled from the drawing; ESTIMATE)"),
    "gun_total_l": (571.8, "target face to connector end with the 14 in. stem: 18.51 in. for the 10 in. stem (drawing) "
                           "plus 4 in."),
    "gun_block": ((42.0, 117.6), "air-side block and connectors: about 1.65 in. by 4.63 in. (scaled; ESTIMATE)"),
    "target_d": (76.2, "3 in. iron target"),
    "target_t": (2.29, "0.090 in. iron target (Lesker EJTFEXX353A.09, DEC-209)"),
    "throw": (200.0, "target to coupon (DEC-209); the stem slides for 150 to 250 mm"),
    "throws": ((150.0, 200.0, 250.0), "the settings the checks cover (README section 2)"),
    # chimney and shutter (agent-proposed)
    "chim_od": (89.0, "chimney on the gun's front body, no wider than its pins so it lifts out through the nipple"),
    "chim_wall": (1.0, "304 sheet"),
    "chim_below": (102.0, "chimney reaches this far below the target face, so at the 150 mm setting it ends 48 mm "
                          "above the coupon, clear of the shutter"),
    "shutter_d": (50.0, "PR 114: a 50 mm disk 40 mm above the coupon hides the target from the opening"),
    "shutter_h": (40.0, "disk underside above the coupon face"),
    "shutter_t": (1.5, "304 disk"),
    "shutter_stroke": (80.0, "pneumatic linear drive along -x from the -x flange (agent-proposed; replaces the "
                             "rotary drive SB23, whose swing hits the chimney or the sled)"),
    # crystal monitor: INFICON SL-A0E48 class head (the e-beam model's note: 27 x 61.47 x 17.53 mm)
    "qcm_c": ((-35.0, 38.0, 20.0), "head center x, y and height above the coupon (agent-proposed)"),
    "qcm_box": ((27.0, 61.5, 17.5), "sensor head, x by y by z (e-beam model's source note)"),
    "qcm_tube_r": (4.8, "water and signal tube radius, 3/8 in. (ESTIMATE; INFICON's bent feedthrough tubes)"),
    # coupons, carrier, mask (DEC-201, DEC-208, REQ-206)
    "carrier": ((44.0, 32.0, 1.6), "growth carrier, fused quartz (DEC-201); turned 90 deg: 44 along y, 32 along x"),
    "pocket": ((15.6, 0.3), "pocket side and depth (DEC-201)"),
    "rib_w": (1.0, "PR 114: a 1 mm rib down the pocket holds each piece to about 0.3 mm (DEC-208)"),
    "piece": ((7.0, 15.0, 0.5), "sample and twin pieces, x by y by thickness (REQ-206; 525 um wafers drawn 0.5)"),
    "piece_x": (4.0, "piece centers at x = +-4 mm (1 mm between them)"),
    "mask_open": ((6.0, 14.0), "mask openings, x by y, centered on each piece (agent-proposed: 14 mm along y, not "
                               "PR 114's 13, so that a mask 0.3 mm above the coupon does not cut the 11 mm spot)"),
    "mask_strip": (2.0, "strip over the gap between the pieces (PR 114)"),
    "mask_t": (0.1, "304 sheet (PR 114)"),
    "mask_gap": (0.3, "mask underside above the coupon face: fixed in the chamber, the coupon slides under it"),
    "plate": ((1.0, 2.5, 24.0, 36.0), "aperture plate: thickness, underside above the coupon, opening x and y (the beam's lowest ray is 4.5 mm up at the opening's y edge, 1 mm over the plate)"),
    "z_face": (11.8, "coupon face: the carrier's seat floor at z = 10 (sled top 10.8), carrier 1.6, pocket 0.3, piece 0.5"),
    # sled, rails, load lock, gate valve, transfer (agent-proposed sizes; vendor parts as in the e-beam model)
    "sled": ((200.0, 60.0, 8.0), "sled length x, width y, thickness: its center stays over the rails across the "
                                 "79 mm gap at the gate valve, with 10 mm on the far rails"),
    "pocket_x": (-60.0, "carrier center from the sled's center (toward -x, the chamber end)"),
    "seat_d": (0.8, "carrier seat in the sled's top: depth; 1 mm a side larger than the carrier (agent-proposed)"),
    "relief": ((5.0, 16.0), "finger reliefs beside the carrier's x sides: from 5 mm inside to 16 mm outside its edges, "
                            "|y| < 14, floor 2 mm above the sled's underside (fit/reach.py: at 4 and 14 the open Hand-E "
                            "blades come within 0.45 mm of the relief walls at release; at 5 and 16, 2.0 mm)"),
    "rail_y": (31.5, "rails' inner edge from the axis"),
    "rail_w": (10.0, "rail width"),
    "spool_len": (50.8, "6 in. CF spool, 2.0 in. (e-beam model, SB07)"),
    "gv_ff": (75.4, "Lesker SG0400PVCF face to face (e-beam model)"),
    "gv_w": (143.5, "SG0400PVCF body width (e-beam model)"),
    "gv_h": (459.0, "SG0400PVCF height with actuator (e-beam model)"),
    "gv_below": (76.2, "valve body below the bore axis (UNCONFIRMED, e-beam model)"),
    "gv_bore": (100.0, "4 in. gate valve bore (101.6 nominal, taken smaller)"),
    "ll_in": ((232.0, 110.0, 34.0), "load-lock cavity x, y, z: the sled plus 16 mm at each end (agent-proposed); 34 mm "
                                    "tall, not 40: at 40 the wrist camera (D405) hits the -y wall as the hand comes "
                                    "down to the pocket (fit/reach.py; 36 or less clears it)"),
    "ll_wall": (16.0, "6061 wall"),
    "ll_lid_t": (19.05, "3/4 in. 6061 lid"),
    "arm_stroke": (457.2, "transfer arm stroke, 18 in. (SB32; PR 114)"),
    "arm_body": ((88.1, 671.0), "arm OD and air-side length (PR 114: 0.67 m, scaled from another maker's drawing)"),
    "turbo_d": (144.0, "HiPace 300 housing diameter (Pfeiffer manual)"),
    "turbo_l": (207.0, "HiPace 300 DN100CF-F, base to inlet (Pfeiffer manual)"),
    # ellipsometer (Film Sense in situ page: <1 kg heads, adapters for 2.75 in. CF; no public dimensions)
    "aoi": (70.0, "angle of incidence (DEC-206)"),
    "beam_x": (4.0, "plane of incidence at x = +4 mm, on the twin (DEC-208)"),
    "beam_d": (4.0, "Film Sense standard beam, 4 mm across (4 x 9 mm spot at 65 deg; README section 5)"),
    "spot_l": (11.0, "spot length along y at 70 deg (README section 5)"),
    "port_out": (60.0, "tilted port tube beyond the flange's outer face, along the beam (agent-proposed)"),
    "head": ((45.0, 110.0), "FS-8 head envelope, diameter and length (ESTIMATE, as metrology/cad/station.py)"),
    "adapter_l": (35.0, "head adapter and tilt stage on the window (ESTIMATE)"),
    "snout": ((14.0, 10.0, 100.0), "window snout OD, ID and inner end's distance from the spot (agent-proposed)"),
    # room
    "z_center": (1000.0, "cross axis above the floor (PR 114 and the e-beam model)"),
    "ceiling": (2438.4, "8 ft ceiling (PR 114's case; the room is not chosen)"),
    # limits
    "min_clear": (2.0, "agent-proposed: moving parts against anything fixed"),
    "mask_clear": (0.2, "agent-proposed: coupon face under the fixed mask while the sled moves"),
    "gun_clear": (2.0, "agent-proposed: gun to the nipple and reducer bores (pins and tube straightness)"),
    "head_room": (150.0, "agent-proposed: hands and the gun's top below the ceiling during a target change"),
}
V = {k: v[0] for k, v in P.items()}

COLORS = {"stainless": "#b8c4ce", "aluminum": "#d5dbe0", "copper": "#c8763c", "silicon": "#3a4a8a",
          "quartz": "#e8f1f5", "pump": "#5b6770", "glass": "#cfe8f3", "dark": "#2f3640", "iron": "#6d6f73",
          "accent": "#0072B2", "orange": "#E69F00", "alumina": "#9db4c8"}
DENSITY = {"stainless": 8.0, "aluminum": 2.7, "silicon": 2.33, "quartz": 2.2, "iron": 7.87}

FACE = V["z_face"]


def z_target(throw=None):
    return FACE + (V["throw"] if throw is None else throw)


# --------------------------------------------------------------------------- primitives
def _cyl(r, h, axis="z", c=(0, 0, 0)):
    wp = {"z": cq.Workplane("XY"), "x": cq.Workplane("YZ"), "y": cq.Workplane("XZ")}[axis]
    s = wp.circle(r).extrude(h)
    if axis == "y":
        s = s.translate((0, h, 0))
    return s.translate(c)


def _tube(ro, ri, h, axis, c):
    return _cyl(ro, h, axis, c).cut(_cyl(ri, h, axis, c))


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def _cyl_between(p0, p1, r):
    """Solid cylinder of radius r from point p0 to p1."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    ln = float(np.linalg.norm(d))
    s = cq.Workplane("XY").circle(r).extrude(ln)
    dn = d / ln
    ax = np.cross([0, 0, 1], dn)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, dn[2]))))
    if np.linalg.norm(ax) > 1e-9:
        s = s.rotate((0, 0, 0), tuple(ax), ang)
    elif dn[2] < 0:
        s = s.rotate((0, 0, 0), (1, 0, 0), 180)
    return s.translate(tuple(p0))


def flange(axis, face, sign, od, t, bore):
    """A CF flange whose sealing face is at `face` along `axis`, its body toward -sign."""
    c = [0.0, 0.0, 0.0]
    i = "xyz".index(axis)
    c[i] = face - (t if sign > 0 else 0.0)
    return _cyl(od / 2, t, axis, tuple(c)).cut(_cyl(bore / 2, t, axis, tuple(c)))


def cross_shell():
    """10 in. CF six-way cross (Lesker C6-1000): three through-tubes, inside cleared, six flanges."""
    L = V["cross_cf"]
    ro, ri = V["cf10_tube_od"] / 2, V["cf10_tube_od"] / 2 - V["cf10_wall"]
    outer = _cyl(ro, 2 * L, "x", (-L, 0, 0)).union(_cyl(ro, 2 * L, "y", (0, -L, 0))).union(_cyl(ro, 2 * L, "z", (0, 0, -L)))
    inner = _cyl(ri, 2 * L, "x", (-L, 0, 0)).union(_cyl(ri, 2 * L, "y", (0, -L, 0))).union(_cyl(ri, 2 * L, "z", (0, 0, -L)))
    s = outer.cut(inner)
    for ax in "xyz":
        for sg in (1, -1):
            s = s.union(flange(ax, sg * L, sg, V["cf10_od"], V["cf10_t"], 2 * ri))
    return s


# --------------------------------------------------------------------------- the gun and its mount
def gun_profile(zt):
    """(z0, z1, diameter) sections of the gun, target face at zt, upward."""
    fl, (md, ml), bd = V["gun_front_l"], V["gun_mid"], V["gun_back_d"]
    z1 = zt + V["target_t"]
    z2 = z1 + fl
    z3 = z2 + ml
    z4 = zt + V["gun_head_l"]
    bkd, bkl = V["gun_block"]
    z6 = zt + V["gun_total_l"]
    z5 = z6 - bkl
    return [(zt, z1, V["target_d"]), (z1, z2, V["gun_body_d"]), (z2, z3, md), (z3, z4, bd),
            (z4, z5, V["gun_stem_d"]), (z5, z6, bkd)]


def gun_shape(zt, envelope=False):
    """The gun with its target face at zt. envelope=True draws the front body at the pin diameter (for fits)."""
    s = None
    for k, (z0, z1, d) in enumerate(gun_profile(zt)):
        if k == 0:
            continue                         # the target is its own part
        if k == 1 and envelope:
            d = V["gun_pin_d"]
        c = _cyl(d / 2, z1 - z0, "z", (0, 0, z0))
        s = c if s is None else s.union(c)
    if not envelope:                         # the pins: four 3 mm studs on the front body
        for a in range(4):
            ang = math.radians(45 + 90 * a)
            r = (V["gun_pin_d"] - 3.0) / 2
            z1 = zt + V["target_t"]
            s = s.union(_cyl(1.5, 10.0, "z", (r * math.cos(ang), r * math.sin(ang), z1 + 12.0)))
    return s


def chimney_shape(zt):
    """Chimney clamped on the gun's front body, from 10 mm above the target face to chim_below under it."""
    ro = V["chim_od"] / 2
    return _tube(ro, ro - V["chim_wall"], V["chim_below"] + 10.0, "z", (0, 0, zt - V["chim_below"]))


def gun_mount_z():
    """z of: the top reducer's top face, the nipple's top face, the mount reducer's top face."""
    L = V["cross_cf"]
    z_red = L + V["cf10_t"]
    z_nip = z_red + V["nipple_len"]
    return z_red, z_nip, z_nip + V["mount_t"]


def gun_mount_parts(lift=0.0):
    """Reducer on the cross, the nipple, and the mount (6 to 2.75 in. reducer with the stem coupler), raised by lift."""
    L = V["cross_cf"]
    z_red, z_nip, z_top = gun_mount_z()
    red = _cyl(V["cf10_od"] / 2, V["cf10_t"], "z", (0, 0, L)).cut(_cyl(V["red10_6_bore"] / 2, V["cf10_t"], "z", (0, 0, L)))
    ro = V["cf6_tube_od"] / 2
    ri = ro - V["cf6_wall"]
    nip = _tube(ro, ri, V["nipple_len"], "z", (0, 0, z_red))
    nip = nip.union(flange("z", z_red, -1, V["cf6_od"], V["cf6_t"], 2 * ri)).union(
        flange("z", z_nip, 1, V["cf6_od"], V["cf6_t"], 2 * ri))
    cd, ch = V["coupler"]
    mount = _cyl(V["cf6_od"] / 2, V["mount_t"], "z", (0, 0, z_nip)).cut(
        _cyl(V["mount_bore"] / 2, V["mount_t"], "z", (0, 0, z_nip)))
    mount = mount.union(_tube(cd / 2, V["gun_stem_d"] / 2 + 0.5, ch, "z", (0, 0, z_top)))
    return red, nip, mount.translate((0, 0, lift))


# --------------------------------------------------------------------------- ellipsometer geometry
def beam_axis(side):
    """Unit vector from the spot toward the head on side -1 (source, -y) or +1 (detector, +y)."""
    a = math.radians(V["aoi"])
    return np.array([0.0, side * math.sin(a), math.cos(a)])


SPOT = np.array([V["beam_x"], 0.0, FACE])


def port_frame(side):
    """Where the beam axis crosses the end flange's inner and outer faces, and the port flange's face."""
    L = V["cross_cf"]
    u = beam_axis(side)
    s_in = L / u[1] * side                        # along the axis from the spot to the flange's inner face
    s_out = (L + V["cf10_t"]) / u[1] * side
    s_port = s_out + V["port_out"]
    return u, s_in, s_out, s_port


def end_flange_y(side):
    """Custom 10 in. CF end flange on the +-y arm with a tilted 2.75 in. CF port on the beam axis (SP12)."""
    L = V["cross_cf"]
    y0 = L if side > 0 else -L - V["cf10_t"]
    plate = _cyl(V["cf10_od"] / 2, V["cf10_t"], "y", (0, y0, 0))
    u, s_in, s_out, s_port = port_frame(side)
    p_in, p_port = SPOT + u * (s_in - 15.0), SPOT + u * s_port
    tube_o = _cyl_between(p_in, p_port, V["cf275_tube"] / 2)
    tube_i = _cyl_between(SPOT + u * (s_in - 20.0), SPOT + u * (s_port + 1.0), V["cf275_tube"] / 2 - 1.65)
    fl = _cyl_between(SPOT + u * (s_port - V["cf275_t"]), SPOT + u * s_port, V["cf275_od"] / 2)
    s = plate.union(tube_o).union(fl).cut(tube_i)
    if side > 0:                                  # a 1.33 in. CF port for the chamber's vent valve, low on +y
        vent = _tube(9.5, 8.0, 40.0, "y", (0, L + V["cf10_t"], -60.0)).union(_cyl(16.9, 7.0, "y", (0, L + V["cf10_t"] + 33.0, -60.0)))
        s = s.union(vent).cut(_cyl(8.0, V["cf10_t"] + 2, "y", (0, y0 - 1, -60.0)))
    return s


def window_and_head(side):
    u, s_in, s_out, s_port = port_frame(side)
    win = _cyl_between(SPOT + u * s_port, SPOT + u * (s_port + 12.7), V["cf275_od"] / 2)
    hd, hl = V["head"]
    s1 = s_port + 12.7
    adp = _cyl_between(SPOT + u * s1, SPOT + u * (s1 + V["adapter_l"]), 38.0)
    head = _cyl_between(SPOT + u * (s1 + V["adapter_l"]), SPOT + u * (s1 + V["adapter_l"] + hl), hd / 2)
    return win, adp, head


def snout(side):
    """Window shield: a tube on the beam axis from the flange's inner face to snout[2] from the spot (SP14)."""
    od, idd, s0 = V["snout"]
    u, s_in, _, _ = port_frame(side)
    return _cyl_between(SPOT + u * s0, SPOT + u * (s_in + 2.0), od / 2).cut(
        _cyl_between(SPOT + u * (s0 - 1), SPOT + u * (s_in + 3.0), idd / 2))


# --------------------------------------------------------------------------- carrier, sled, mask
def carrier_shape(cx):
    """Growth carrier turned 90 deg: 32 mm along x, 44 along y, with the 15.6 mm pocket and the rib; V-notches on its
    +-x sides (the long sides), where the Hand-E grips it."""
    (cl, cw, ct), (pk, pd) = V["carrier"], V["pocket"]
    zb = FACE - V["piece"][2] - (ct - pd)
    s = _box(cx - cw / 2, cx + cw / 2, -cl / 2, cl / 2, zb, zb + ct)
    s = s.cut(_box(cx - pk / 2, cx + pk / 2, -pk / 2, pk / 2, zb + ct - pd, zb + ct + 1))
    s = s.union(_box(cx - V["rib_w"] / 2, cx + V["rib_w"] / 2, -pk / 2, pk / 2, zb + ct - pd, zb + ct))
    for sx in (1, -1):                            # 90 deg V-notches, 3 mm deep, centered on the long sides
        v = (cq.Workplane("XY").polyline([(sx * (cw / 2 + 0.01), -3.0), (sx * (cw / 2 - 3.0), 0.0), (sx * (cw / 2 + 0.01), 3.0)])
             .close().extrude(ct).translate((cx, 0, zb)))
        s = s.cut(v)
    return s, zb


def pieces(cx, dx=(0.0, 0.0)):
    """Sample (-x) and twin (+x) pieces in the pocket; dx shifts each along x within its slack."""
    w, l, t = V["piece"]
    out = []
    for k, sx in enumerate((-1, 1)):
        x = cx + sx * V["piece_x"] + dx[k]
        out.append(_box(x - w / 2, x + w / 2, -l / 2, l / 2, FACE - t, FACE))
    return out


def sled_shape(sx):
    """Sled centered at sx: 200 x 60 x 8 mm 6061 plate, a pocket seat for the carrier at its -x end with finger reliefs
    along x, PEEK pads under it (drawn as part of the plate)."""
    L, W, T = V["sled"]
    cl, cw, ct = V["carrier"]
    sd, (r_in, r_out) = V["seat_d"], V["relief"]
    top = FACE - V["piece"][2] - (ct - V["pocket"][1]) + sd    # the carrier rests on the seat's floor
    s = _box(sx - L / 2, sx + L / 2, -W / 2, W / 2, top - T, top)
    px = sx + V["pocket_x"]
    s = s.cut(_box(px - cw / 2 - 1.0, px + cw / 2 + 1.0, -cl / 2 - 1.0, cl / 2 + 1.0, top - sd, top + 1))
    for sg in (1, -1):                            # finger reliefs: the blades come down beside the carrier's x sides
        x0, x1 = sorted((px + sg * (cw / 2 - r_in), px + sg * (cw / 2 + r_out)))
        s = s.cut(_box(x0, x1, -14.0, 14.0, top - T + 2.0, top + 1))
    return s, top


def mask_and_plate():
    """Aperture plate (SP15) with the 0.1 mm mask (SP10) hung under its opening, both fixed in the cross."""
    t, zu, ox, oy = V["plate"]
    ri = V["cf10_tube_od"] / 2 - V["cf10_wall"]
    z0 = FACE + zu
    pl = _cyl(ri - 3.0, t, "z", (0, 0, z0)).cut(_box(-ox / 2, ox / 2, -oy / 2, oy / 2, z0 - 1, z0 + t + 1))
    pl = pl.cut(_box(-ri, ri, -ri, -ri + 25.0, z0 - 1, z0 + t + 1))      # flats for the y-arm snouts' sight lines
    pl = pl.cut(_box(-ri, ri, ri - 25.0, ri, z0 - 1, z0 + t + 1))
    zm = FACE + V["mask_gap"]
    mx, my = V["mask_open"]
    m = _box(-ox / 2 - 2.0, ox / 2 + 2.0, -oy / 2 - 2.0, oy / 2 + 2.0, zm, zm + V["mask_t"])
    for sx in (-1, 1):
        x = sx * V["piece_x"]
        m = m.cut(_box(x - mx / 2, x + mx / 2, -my / 2, my / 2, zm - 1, zm + 1))
    # two spacer strips along x at the opening's +-y ends hold the sheet under the plate (outside the beam's band)
    for sy in (1, -1):
        y0, y1 = sorted((sy * (oy / 2 - 0.5), sy * (oy / 2 + 2.0)))
        m = m.union(_box(-ox / 2 - 2.0, ox / 2 + 2.0, y0, y1, zm + V["mask_t"], z0))
    return pl, m


def rails():
    """Rails in the cross, carried on through the reducer and the spool to 2 mm short of the gate valve, so that the
    only gap is the valve itself (75.4 mm, under half the sled's length)."""
    _, top = sled_shape(0.0)
    zr1 = top - V["sled"][2]
    x1 = x_gate() - 2.0
    out = []
    for sy in (1, -1):
        y0, y1 = sorted((sy * V["rail_y"], sy * (V["rail_y"] + V["rail_w"])))
        out.append(_box(-60.0, x1, y0, y1, zr1 - 6.0, zr1))
    return out, (-60.0, x1)


def x_gate():
    """x of the gate valve's chamber-side face."""
    return V["cross_cf"] + V["cf10_t"] + V["spool_len"]


def x_loadlock():
    """x of the load lock's face on the gate valve."""
    return V["cross_cf"] + V["cf10_t"] + V["spool_len"] + V["gv_ff"]


def sled_positions():
    """Sled center x for loading (pocket in the load lock's opening) and depositing (pocket under the gun)."""
    lx, ly, lz = V["ll_in"]
    xl0 = x_loadlock() + V["ll_wall"]
    load = xl0 + lx / 2
    return load, -V["pocket_x"]


# --------------------------------------------------------------------------- the assembly
def build(sled_x=None, lid_open=False, gate_open=True, throw=None, shutter_open=True, gun_lift=0.0,
          piece_dx=(0.0, 0.0)) -> dict[str, dict]:
    """Named parts. sled_x: the sled's center (default: depositing); throw: target to coupon, mm."""
    load, dep = sled_positions()
    sled_x = dep if sled_x is None else sled_x
    L = V["cross_cf"]
    zt = z_target(throw) + gun_lift
    parts: dict[str, dict] = {}

    def add(name, shape, material, color, bom, label, opacity=1.0, moving=False, made=False):
        parts[name] = dict(shape=shape, material=material, color=color, bom=bom, label=label, opacity=opacity,
                           moving=moving, made=made)

    add("cross", cross_shell(), "stainless", COLORS["stainless"], "SB01", "10 in. CF six-way cross (Lesker C6-1000)", opacity=0.3)
    red, nip, mount = gun_mount_parts(gun_lift if gun_lift > 0 else 0.0)
    add("gun_reducer", red, "stainless", COLORS["stainless"], "SP07", "10 to 6 in. CF reducer (Lesker RF1000X600)", opacity=0.5)
    add("gun_nipple", nip, "stainless", COLORS["stainless"], "SP07", "6 in. CF nipple, 10.62 in. (Lesker FN-0600)", opacity=0.35)
    add("gun_mount", mount, "stainless", "#9aa7b2", "SP07", "6 to 2.75 in. CF reducer with the stem coupler")
    add("gun", gun_shape(zt), "stainless", "#7a8590", "SP01", "3 in. magnetron, TORUS Mag Keeper 3, 14 in. stem")
    add("target", _cyl(V["target_d"] / 2, V["target_t"], "z", (0, 0, zt)), "iron", COLORS["iron"], "SP03",
        "Iron target, 3 in., 0.090 in.")
    add("chimney", chimney_shape(zt), "stainless", "#c3ccd4", "SP09", "Chimney shield on the gun", opacity=0.5, made=True)
    # bottom: reducer and turbo
    redb = _cyl(V["cf10_od"] / 2, V["cf10_t"], "z", (0, 0, -L - V["cf10_t"])).cut(
        _cyl(V["red10_6_bore"] / 2, V["cf10_t"], "z", (0, 0, -L - V["cf10_t"])))
    add("turbo_reducer", redb, "stainless", COLORS["stainless"], "SB05", "10 to 6 in. CF reducer (turbo)")
    zt0 = -L - V["cf10_t"]
    add("turbo", _cyl(V["turbo_d"] / 2, V["turbo_l"], "z", (0, 0, zt0 - V["turbo_l"])), "pump", COLORS["pump"], "SB34",
        "Turbo pump, Pfeiffer HiPace 300")
    # -x: multiport flange with the shutter drive, QCM feedthrough, gauges and argon
    xf = -L - V["cf10_t"]
    mp = _cyl(V["cf10_od"] / 2, V["cf10_t"], "x", (xf, 0, 0))
    zs = FACE + V["shutter_h"] + V["shutter_t"] / 2
    # the QCM feeds from an upper port so that its tube runs above the aperture plate (a lower port's riser would
    # have to pierce the plate, and passed 0.7 mm from the north rail); the argon inlet takes the lower port
    ports = {"shutter": (0.0, zs), "qcm": (76.1, 24.7), "gauge": (-47.0, -64.7), "capman": (-76.1, 24.7),
             "argon": (47.0, -64.7)}
    for nm, (py, pz) in ports.items():
        mp = mp.union(_cyl(V["cf275_od"] / 2, 30.0, "x", (xf - 30.0, py, pz)))
    add("end_flange_nx", mp, "stainless", COLORS["stainless"], "SB03", "10 in. CF multiport (shutter, QCM, gauges, Ar)", opacity=0.6)
    xo = xf - 30.0
    add("shutter_drive", _cyl(25.0, 160.0, "x", (xo - 160.0, 0.0, zs)), "stainless", COLORS["dark"], "SP17",
        "Shutter drive: pneumatic linear feedthrough, 80 mm stroke")
    add("gauge_pkr", _cyl(30.0, 110.0, "x", (xo - 110.0, -47.0, -64.7)), "stainless", "#4d5a66", "SB40",
        "Full-range gauge (PKR 361)")
    add("capman", _cyl(32.0, 90.0, "x", (xo - 90.0, -76.1, 24.7)), "stainless", "#4d5a66", "SP05",
        "Capacitance manometer, 0.1 Torr")
    add("argon_inlet", _cyl(10.0, 60.0, "x", (xo - 60.0, *ports["argon"])), "stainless", "#4d5a66", "SP08", "Argon inlet")
    # shutter: disk and rod along x
    sh_x = 0.0 if not shutter_open else -V["shutter_stroke"]
    disk = _cyl(V["shutter_d"] / 2, V["shutter_t"], "z", (sh_x, 0, FACE + V["shutter_h"]))
    rod = _cyl(3.0, sh_x - (xf + 1.0), "x", (xf + 1.0, 0, zs))
    add("shutter", disk.union(rod), "stainless", COLORS["stainless"], "SP09", "Shutter disk on its rod",
        moving=False, made=True)
    # QCM: head facing up, on a bent water-cooled tube from the -x flange's upper port: along x above the aperture
    # plate, then along -y into the head's +y side
    (qx, qy, qh), (bx, by, bz) = V["qcm_c"], V["qcm_box"]
    qz = FACE + qh
    (tpy, tpz), tr = ports["qcm"], V["qcm_tube_r"]
    head = _box(qx - bx / 2, qx + bx / 2, qy - by / 2, qy + by / 2, qz - bz / 2, qz + bz / 2)
    y_in = qy + by / 2 - 1.0                      # 1 mm into the head
    tube = _cyl(tr, qx - (xf + 1.0), "x", (xf + 1.0, tpy, tpz)).union(
        _cyl(tr, tpy + tr - y_in, "y", (qx, y_in, tpz)))
    add("qcm_head", head.union(tube), "stainless", "#e5b80b", "SB30", "Crystal monitor head and its tube")
    # +-y: custom end flanges, windows, heads, snouts
    for side, tag in ((-1, "ny"), (1, "py")):
        add(f"end_flange_{tag}", end_flange_y(side), "stainless", COLORS["stainless"], "SP12",
            "Custom 10 in. CF end flange, tilted 2.75 in. port" + (" and vent port" if side > 0 else ""), opacity=0.6)
        win, adp, head = window_and_head(side)
        add(f"se_window_{tag}", win.union(adp), "glass", COLORS["glass"], "SP13", "Low-strain window and head adapter")
        add(f"se_head_{tag}", head, "stainless", "#4d4d4d", "MTR1",
            "FS-8 " + ("source" if side < 0 else "detector") + " head (envelope)")
        add(f"se_snout_{tag}", snout(side), "stainless", "#9aa7b2", "SP14", "Window snout", made=True)
    add("vent_valve", _cyl(14.0, 70.0, "y", (0, L + V["cf10_t"] + 40.0, -60.0)), "stainless", COLORS["dark"], "SB44",
        "Vent valve, chamber")
    # plate and mask
    pl, mk = mask_and_plate()
    add("aperture_plate", pl, "stainless", "#9aa7b2", "SP15",
        f"Aperture plate ({V['plate'][2]:g} x {V['plate'][3]:g} mm opening)", made=True)
    add("mask", mk, "stainless", "#5b6770", "SP10", "Mask, 0.1 mm, two 6 x 14 mm openings", made=True)
    # rails
    rl, _ = rails()
    for k, r in enumerate(rl):
        add(f"rail_{'n' if k == 0 else 's'}", r, "stainless", "#9aa7b2", "SB49", "Rail in the cross", made=True)
    # +x: reducer, spool, gate valve, load lock, transfer arm
    xr = L
    red2 = _cyl(V["cf10_od"] / 2, V["cf10_t"], "x", (xr, 0, 0)).cut(_cyl(V["red10_6_bore"] / 2, V["cf10_t"], "x", (xr, 0, 0)))
    add("gv_reducer", red2, "stainless", COLORS["stainless"], "SB05", "10 to 6 in. CF reducer (gate valve)")
    xs = xr + V["cf10_t"]
    rs = V["cf6_tube_od"] / 2 - V["cf6_wall"]
    sp = _tube(V["cf6_tube_od"] / 2, rs, V["spool_len"], "x", (xs, 0, 0))
    sp = sp.union(flange("x", xs, -1, V["cf6_od"], V["cf6_t"], 2 * rs)).union(
        flange("x", xs + V["spool_len"], 1, V["cf6_od"], V["cf6_t"], 2 * rs))
    add("gv_spool", sp, "stainless", COLORS["stainless"], "SB07", "6 in. CF spool")
    xg = xs + V["spool_len"]
    gv = _box(xg, xg + V["gv_ff"], -V["gv_w"] / 2, V["gv_w"] / 2, -V["gv_below"], -V["gv_below"] + V["gv_h"])
    gv = gv.cut(_cyl(V["gv_bore"] / 2, V["gv_ff"], "x", (xg, 0, 0)))
    if not gate_open:
        gv = gv.union(_box(xg + V["gv_ff"] / 2 - 6, xg + V["gv_ff"] / 2 + 6, -V["gv_bore"] / 2, V["gv_bore"] / 2,
                           -V["gv_bore"] / 2, V["gv_bore"] / 2))
    add("gate_valve", gv, "stainless", "#8e9aa5", "SB33", "4 in. gate valve, pneumatic (Lesker SG0400PVCF)")
    xl0 = xg + V["gv_ff"]
    (lx, ly, lh), t = V["ll_in"], V["ll_wall"]
    _, top = sled_shape(0.0)
    z_in0 = top - V["sled"][2] - 8.0
    z_in1 = z_in0 + lh
    box_o = _box(xl0, xl0 + lx + 2 * t, -ly / 2 - t, ly / 2 + t, z_in0 - t, z_in1)
    box_i = _box(xl0 + t, xl0 + t + lx, -ly / 2, ly / 2, z_in0, z_in1 + 1)
    z_rod = top - V["sled"][2] / 2
    ll = box_o.cut(box_i).cut(_box(xl0 - 1, xl0 + t + 1, -38, 38, z_in0, top + 6))
    ll = ll.cut(_cyl(12.0, t + 2, "x", (xl0 + lx + t - 1, 0, z_rod)))
    zr1 = top - V["sled"][2]
    for sy in (1, -1):
        y0, y1 = sorted((sy * V["rail_y"], sy * (V["rail_y"] + V["rail_w"])))
        add(f"rail_ll_{'n' if sy > 0 else 's'}", _box(xl0 + 2.0, xl0 + t + lx, y0, y1, z_in0, zr1), "aluminum", "#9aa7b2",
            "SB47", "Load-lock rail", made=True)
    add("load_lock", ll, "aluminum", COLORS["aluminum"], "SB47", "Load lock (6061 box, O-ring lid)", opacity=0.45, made=True)
    lid = _box(xl0, xl0 + lx + 2 * t, -ly / 2 - t, ly / 2 + t, z_in1, z_in1 + V["ll_lid_t"])
    if lid_open:
        lid = lid.rotate((0, ly / 2 + t, z_in1), (1, ly / 2 + t, z_in1), -100)
    add("ll_lid", lid, "aluminum", COLORS["aluminum"], "SB48", "Load-lock lid (pneumatic hinge)", opacity=0.55, made=True)
    xa = xl0 + lx + 2 * t
    ad, al = V["arm_body"]
    armb = _cyl(V["cf275_od"] / 2, V["cf275_t"], "x", (xa, 0, z_rod)).union(_cyl(ad / 2, al, "x", (xa + V["cf275_t"], 0, z_rod)))
    add("transfer_arm", armb, "stainless", "#6c7a86", "SB32", "Magnetically coupled transfer arm, 18 in., stepper")
    # sled, push rod, carrier, pieces
    sled, _ = sled_shape(sled_x)
    add("sled", sled, "aluminum", "#c9d3dc", "SB49", "Sled, one carrier turned 90 deg", moving=True, made=True)
    x_rod0 = sled_x + V["sled"][0] / 2
    add("push_rod", _cyl(6.0, max(xa - x_rod0, 1.0), "x", (x_rod0, 0, z_rod)), "stainless", "#6c7a86", "SB32",
        "Transfer arm rod", moving=True)
    cx = sled_x + V["pocket_x"]
    car, _ = carrier_shape(cx)
    add("carrier", car, "quartz", COLORS["quartz"], "SP19", "Growth carrier, turned 90 deg, with the rib", moving=True,
        opacity=0.7)
    pc = pieces(cx, piece_dx)
    add("piece_sample", pc[0], "silicon", COLORS["alumina"], "SP11", "Patterned sample, 7 x 15 mm", moving=True)
    add("piece_twin", pc[1], "silicon", COLORS["silicon"], "SP11", "Plain twin, 7 x 15 mm", moving=True)
    # frame under the module (SB53): a table top under the cross and load lock, with a hole for the turbo
    zf = -L - V["cf10_t"] - 12.0
    frame = _box(-L - V["cf10_t"] - 60.0, xl0 + lx + 2 * t + 40.0, -170.0, 170.0, zf - 25.0, zf).cut(
        _cyl(V["turbo_d"] / 2 + 15.0, 40.0, "z", (0, 0, zf - 30.0)))
    for x in (-L - V["cf10_t"] - 40.0, xl0 + lx + 2 * t + 20.0):
        for y in (-150.0, 150.0):
            frame = frame.union(_box(x - 20, x + 20, y - 20, y + 20, -V["z_center"], zf - 25.0))
    add("frame", frame, "aluminum", "#8a949c", "SB53", "Module frame (T-slot table)", made=True, opacity=0.8)
    return parts


# --------------------------------------------------------------------------- mesh helpers for rays and distances
_MESH_CACHE: dict[str, object] = {}


def to_mesh(shape, key=None, tol=0.05):
    """Triangles of a shape as an (n, 3, 3) array (no extra packages: the ray test below is plain numpy)."""
    if key and key in _MESH_CACHE:
        return _MESH_CACHE[key]
    tris = []
    for sol in shape.vals():
        v, f = sol.tessellate(tol, 0.2)
        P_ = np.array([(p.x, p.y, p.z) for p in v])
        tris.append(P_[np.array(f)])
    m = np.concatenate(tris)
    if key:
        _MESH_CACHE[key] = m
    return m


def rays_hit(tris, origins, ends, chunk=64):
    """For each segment origin -> end, True if it crosses a triangle strictly between its ends (Moller-Trumbore)."""
    o = np.asarray(origins, float)
    e = np.asarray(ends, float)
    out = np.zeros(len(o), bool)
    lo_t, hi_t = tris.min(axis=1), tris.max(axis=1)
    v0, e1, e2 = tris[:, 0], tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    for i0 in range(0, len(o), chunk):
        oo, ee = o[i0:i0 + chunk], e[i0:i0 + chunk]
        lo_r, hi_r = np.minimum(oo, ee).min(axis=0), np.maximum(oo, ee).max(axis=0)
        keep = np.all((hi_t >= lo_r - 1e-6) & (lo_t <= hi_r + 1e-6), axis=1)
        if not keep.any():
            continue
        a0, a1, a2 = v0[keep], e1[keep], e2[keep]
        d = ee - oo                                          # (r, 3), t in (0, 1)
        h = np.cross(d[:, None, :], a2[None, :, :])          # (r, t, 3)
        det = np.einsum("tk,rtk->rt", a1, h)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        sv = oo[:, None, :] - a0[None, :, :]
        u = np.einsum("rtk,rtk->rt", sv, h) * inv
        q = np.cross(sv, a1[None, :, :])
        w = np.einsum("rk,rtk->rt", d, q) * inv
        t = np.einsum("tk,rtk->rt", a2, q) * inv
        L = np.linalg.norm(d, axis=1)[:, None]
        eps = 1e-3 / L
        hit = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > eps) & (t < 1 - eps)
        out[i0:i0 + chunk] = hit.any(axis=1)
    return out


def vol(wp) -> float:
    return sum(s.Volume() for s in wp.vals())


def bb_gap(a, b) -> float:
    A, B = a.val().BoundingBox(), b.val().BoundingBox()
    dx = max(A.xmin - B.xmax, B.xmin - A.xmax, 0)
    dy = max(A.ymin - B.ymax, B.ymin - A.ymax, 0)
    dz = max(A.zmin - B.zmax, B.zmin - A.zmax, 0)
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def dist(a, b) -> float:
    if bb_gap(a, b) > 60:
        return bb_gap(a, b)
    return min(sa.distance(sb) for sa in a.vals() for sb in b.vals())


TOUCH = {frozenset(p) for p in [
    ("cross", "gun_reducer"), ("gun_reducer", "gun_nipple"), ("gun_nipple", "gun_mount"), ("gun_mount", "gun"),
    ("gun", "target"), ("gun", "chimney"), ("cross", "turbo_reducer"), ("turbo_reducer", "turbo"),
    ("cross", "end_flange_nx"), ("end_flange_nx", "shutter_drive"), ("end_flange_nx", "gauge_pkr"),
    ("end_flange_nx", "capman"), ("end_flange_nx", "argon_inlet"), ("end_flange_nx", "shutter"),
    ("end_flange_nx", "qcm_head"), ("cross", "end_flange_ny"), ("cross", "end_flange_py"),
    ("end_flange_ny", "se_window_ny"), ("end_flange_py", "se_window_py"), ("se_window_ny", "se_head_ny"),
    ("se_window_py", "se_head_py"), ("end_flange_ny", "se_snout_ny"), ("end_flange_py", "se_snout_py"),
    ("end_flange_py", "vent_valve"), ("cross", "aperture_plate"), ("aperture_plate", "mask"), ("cross", "rail_n"),
    ("cross", "rail_s"), ("cross", "gv_reducer"), ("gv_reducer", "gv_spool"), ("gv_spool", "gate_valve"),
    ("gate_valve", "load_lock"), ("load_lock", "ll_lid"), ("load_lock", "transfer_arm"), ("load_lock", "rail_ll_n"),
    ("load_lock", "rail_ll_s"), ("sled", "push_rod"), ("sled", "carrier"), ("carrier", "piece_sample"),
    ("carrier", "piece_twin"), ("frame", "turbo_reducer"), ("frame", "cross"), ("frame", "end_flange_nx"),
    ("frame", "gv_reducer"), ("frame", "load_lock"), ("sled", "rail_n"), ("sled", "rail_s"), ("sled", "rail_ll_n"),
    ("sled", "rail_ll_s"), ("push_rod", "transfer_arm"), ("push_rod", "load_lock"), ("gun_reducer", "chimney"),
    ("frame", "gauge_pkr"), ("frame", "turbo"), ("frame", "gate_valve")]}


def interference(parts):
    bad, n = [], 0
    for a, b in itertools.combinations(list(parts), 2):
        if bb_gap(parts[a]["shape"], parts[b]["shape"]) > 0.01:
            continue
        n += 1
        if frozenset((a, b)) in TOUCH:
            continue
        v = vol(parts[a]["shape"].intersect(parts[b]["shape"]))
        if v > 1e-3:
            bad.append((a, b, round(v, 3)))
    return bad, n


# --------------------------------------------------------------------------- vendor CAD (private cache, check only)
VENDOR = ROOT / "cad" / "vendor-cache" / "kurt-j-lesker"


def vendor_dims(part: str):
    """Measure a cached Lesker STEP (private cache; never drawn, exported or rendered): its overall size along z and the
    free bore at mid-length, found by growing a 0.5 mm disk on the axis until it touches the part. None if the file is
    not cached or CNT_VENDOR_CAD=off. Lesker's files put the axis on z through x = y = 0 and hold sub-assemblies as
    extra roots; the top-level assembly is the root with the most solids."""
    if os.environ.get("CNT_VENDOR_CAD", "on") == "off":
        return None
    d = VENDOR / part.upper()
    files = sorted(list(d.glob("*.stp")) + list(d.glob("*.step"))) if d.exists() else []
    if not files:
        return None
    roots = cq.importers.importStep(str(files[0])).vals()
    root = max(roots, key=lambda r: len(r.Solids()))
    bb = root.BoundingBox()
    zm = (bb.zmin + bb.zmax) / 2
    lo, hi = 1.0, 150.0
    for _ in range(22):
        r = (lo + hi) / 2
        disk = cq.Solid.makeCylinder(r, 0.5, cq.Vector(0, 0, zm - 0.25), cq.Vector(0, 0, 1))
        if root.intersect(disk).Volume() > 1e-6:
            hi = r
        else:
            lo = r
    return dict(file=files[0].name, sha256=hashlib.sha256(files[0].read_bytes()).hexdigest(), bore_mm=round(2 * lo, 2),
                length_mm=round(bb.zlen, 2), od_mm=round(max(bb.xlen, bb.ylen), 2))


# --------------------------------------------------------------------------- checks
def target_points(zt, n=16):
    r = V["target_d"] / 2 - 1.0
    pts = [(0.0, 0.0, zt)] + [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), zt) for k in range(n)]
    pts += [(0.5 * r * math.cos(2 * math.pi * k / 8), 0.5 * r * math.sin(2 * math.pi * k / 8), zt) for k in range(8)]
    return pts


def opening_points():
    """Corners and centers of the two mask openings, on the coupon face, pulled 0.2 mm inside."""
    mx, my = V["mask_open"]
    out = []
    for sx in (-1, 1):
        x = sx * V["piece_x"]
        out.append((x, 0.0, FACE + 0.01))
        for cx_, cy_ in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            out.append((x + cx_ * (mx / 2 - 0.2), cy_ * (my / 2 - 0.2), FACE + 0.01))
    return out


def beam_rays(side, n_across=5, n_along=9):
    """Rays of the beam on one side: from points on the spot (4 x 11 mm footprint) out along the beam axis to the
    head's face. Returns (starts, ends)."""
    u, s_in, s_out, s_port = port_frame(side)
    w = V["beam_d"] / 2
    starts, ends = [], []
    for a in np.linspace(-w * 0.95, w * 0.95, n_across):
        for b in np.linspace(-V["spot_l"] / 2 * 0.98, V["spot_l"] / 2 * 0.98, n_along):
            p = SPOT + np.array([a, b, 0.0])
            starts.append(p + u * 0.02)
            ends.append(p + u * (s_port + 12.7 + V["adapter_l"] - 1.0))
    return np.array(starts), np.array(ends)


def check(out: Path | None = None) -> list[tuple[str, bool, str]]:
    R = []
    load, dep = sled_positions()
    t0 = time.time()
    # 1. interference: depositing (gate open), loading (lid open, gate shut), and the gun at 150 and 250 mm
    for tag, kw in (("depositing at 200 mm, shutter open", dict()),
                    ("depositing, shutter closed", dict(shutter_open=False)),
                    ("loading (lid open, gate shut)", dict(sled_x=load, lid_open=True, gate_open=False)),
                    ("gun at 150 mm", dict(throw=150.0)), ("gun at 250 mm", dict(throw=250.0))):
        parts = build(**kw)
        bad, n = interference(parts)
        # a part whose pieces were unioned into an invalid solid can drop a piece silently (the QCM's tube did, while
        # one of its cylinders had a negative length), so every part must be a valid solid before it is checked
        invalid = [k for k, v in parts.items() if not all(x.isValid() for x in v["shape"].vals())]
        R.append((f"interference, {tag}", not bad and not invalid,
                  f"{len(parts)} parts, " + ("all valid solids" if not invalid else "INVALID: " + ", ".join(invalid))
                  + f"; {n} touching pairs checked; " +
                  ("no overlap" if not bad else "; ".join(f"{a}/{b} {v} mm3" for a, b, v in bad))))
    # 2. the gun in the nipple and the reducer: radial clearance at every setting, from the drawing
    ri_nip = V["cf6_tube_od"] / 2 - V["cf6_wall"]
    gap_nip = ri_nip - V["gun_pin_d"] / 2
    gap_red = V["red10_6_bore"] / 2 - V["gun_pin_d"] / 2
    vb = vendor_dims("FN-0600")
    vr = vendor_dims("RF1000X600")
    src = "the drawings and the inferred 0.083 in. wall: Lesker's VacuCAD files not in the cache or CNT_VENDOR_CAD=off"
    if vb:
        gap_nip = vb["bore_mm"] / 2 - V["gun_pin_d"] / 2
        src = (f"bores measured on Lesker's VacuCAD files in the private cache: FN-0600 {vb['bore_mm']} mm over "
               f"{vb['length_mm']} mm (sha256 {vb['sha256'][:12]})")
    if vr:
        gap_red = vr["bore_mm"] / 2 - V["gun_pin_d"] / 2
        src += f", RF1000X600 {vr['bore_mm']} mm (sha256 {vr['sha256'][:12]})"
    parts = build()
    g = parts["gun"]["shape"].union(_cyl(V["gun_pin_d"] / 2, V["gun_front_l"], "z", (0, 0, z_target() + V["target_t"])))
    d_cad = min(dist(g, parts["gun_nipple"]["shape"]), dist(g, parts["gun_reducer"]["shape"]))
    worst = min(gap_nip, gap_red)
    R.append(("gun fits the 6 in. nipple and the reducer (pins at 3.53 in.)", worst >= V["gun_clear"],
              f"radial gap {gap_nip:.2f} mm in the nipple, {gap_red:.2f} mm in the reducer's bore ({src}); CAD distance "
              f"at 200 mm {d_cad:.2f} mm; limit {V['gun_clear']} mm"))
    # 3. the three gun settings: target in the reducer or nipple, chimney clear of the shutter, stem in its coupler
    z_red, z_nip, z_top = gun_mount_z()
    msgs, ok = [], True
    for th in V["throws"]:
        zt = z_target(th)
        z_chim = zt - V["chim_below"]
        head_top = zt + V["gun_head_l"]
        block_bot = zt + V["gun_total_l"] - V["gun_block"][1]
        c1 = z_chim - (FACE + V["shutter_h"] + V["shutter_t"])
        c2 = z_nip - head_top
        c3 = block_bot - (z_top + V["coupler"][1])
        ok &= c1 >= V["min_clear"] and c2 >= V["min_clear"] and c3 >= V["min_clear"]
        msgs.append(f"{th:.0f} mm: chimney {c1:.1f} above the shutter, head {c2:.1f} below the nipple top, "
                    f"stem block {c3:.1f} above the coupler")
    R.append(("gun settings 150, 200 and 250 mm: chimney, head and stem fit", ok, "; ".join(msgs)))
    # 4. lifting the gun out for a target change: the mount and gun rise together until the target clears the nipple
    lift = z_nip + 20.0 - z_target()
    worst, steps = 1e9, 0
    for lz in np.linspace(0.0, lift, 9):
        pp = build(gun_lift=lz)
        gg = pp["gun"]["shape"].union(pp["chimney"]["shape"])
        dd = min(dist(gg, pp["gun_nipple"]["shape"]), dist(gg, pp["gun_reducer"]["shape"]))
        worst = min(worst, dd)
        steps += 1
    top_lift = V["z_center"] + z_target() + lift + V["gun_total_l"]
    top_alt = V["z_center"] + z_red + 20.0 + V["gun_total_l"]
    top_run = V["z_center"] + z_target(max(V["throws"])) + V["gun_total_l"]
    ok = worst >= 1.0 and top_lift <= V["ceiling"] - V["head_room"]
    R.append(("target change: gun and mount lift straight out of the nipple", ok,
              f"lift {lift:.0f} mm in {steps} steps, closest {worst:.2f} mm to the nipple or reducer (chimney "
              f"included; limit 1 mm while guided by hand); top of the gun {top_lift / 1000:.2f} m above the floor "
              f"(ceiling {V['ceiling'] / 1000:.2f} m, {V['head_room']:.0f} mm kept for hands); lifting the nipple with "
              f"it instead: {top_alt / 1000:.2f} m; running at 250 mm: {top_run / 1000:.2f} m"))
    # 5. the shutter: closed hides the target from both openings; open blocks nothing; its stroke clears everything
    tm = {}
    for th in V["throws"]:
        zt = z_target(th)
        closed = build(throw=th, shutter_open=False)
        opened = build(throw=th, shutter_open=True)
        T = target_points(zt)
        O = opening_points()
        o = np.array([p for p in T for _ in O])
        e = np.array([q for _ in T for q in O])
        m_closed = to_mesh(closed["shutter"]["shape"], key=f"shut_c_{th}")
        blk = to_mesh(opened["shutter"]["shape"].union(opened["qcm_head"]["shape"]).union(opened["chimney"]["shape"]),
                      key=f"open_blk_{th}")
        hid = rays_hit(m_closed, o, e).mean()
        seen_blocked = rays_hit(blk, o, e).mean()
        tm[th] = (hid, seen_blocked)
    ok = all(h == 1.0 and b == 0.0 for h, b in tm.values())
    R.append(("shutter: closed hides the whole target from both openings, open blocks none of it", ok,
              "; ".join(f"{th:.0f} mm: closed hides {100 * h:.0f} % of {len(target_points(0)) * len(opening_points())} "
                        f"target-to-opening lines, open (with the QCM and chimney) blocks {100 * b:.0f} %"
                        for th, (h, b) in tm.items())))
    sw = []
    for th in (150.0, 250.0):
        base = build(throw=th, shutter_open=False)
        fixed = ["chimney", "qcm_head", "aperture_plate", "mask", "cross", "se_snout_ny", "se_snout_py", "end_flange_nx"]
        for xs in np.linspace(0.0, -V["shutter_stroke"], 5):
            disk = _cyl(V["shutter_d"] / 2, V["shutter_t"], "z", (xs, 0, FACE + V["shutter_h"]))
            d = min(dist(disk, base[f]["shape"]) for f in fixed)
            sw.append(d)
    R.append(("shutter stroke clears the chimney, QCM, plate, snouts and walls", min(sw) >= V["min_clear"],
              f"disk swept 0 to -{V['shutter_stroke']:.0f} mm at the 150 and 250 mm gun settings: closest {min(sw):.1f} mm "
              f"(limit {V['min_clear']} mm)"))
    # 6. the beam: rays over the spot to both heads cross nothing; spot inside the twin's mask opening
    parts = build(shutter_open=True)
    names = [k for k in parts if not k.startswith("se_head") and not k.startswith("se_window")]
    hits = {}
    for side in (-1, 1):
        S, E = beam_rays(side)
        for k in names:
            if parts[k]["material"] == "glass":
                continue
            m = to_mesh(parts[k]["shape"], key=f"beam_{k}")
            h = rays_hit(m, S, E)
            if h.any():
                hits.setdefault(k, 0)
                hits[k] += int(h.sum())
    mx, my = V["mask_open"]
    m_y = my / 2 - V["spot_l"] / 2
    m_x = mx / 2 - V["beam_d"] / 2
    R.append(("ellipsometer beam at 70 deg reaches the twin and both heads (90 rays)", not hits,
              ("clear of every part, including the mask, plate, snouts, shutter (open) and chimney" if not hits else
               f"blocked: {hits}") + f"; spot inside the 6 x 14 mm opening with {m_x:.1f} mm a side across and "
              f"{m_y:.1f} mm at each end"))
    # mask shadow on the beam: the ray landing at the spot's end must pass over the sheet's edge
    tan = math.tan(math.radians(90 - V["aoi"]))
    h_edge = (my / 2 - V["spot_l"] / 2) * tan
    top_sheet = V["mask_gap"] + V["mask_t"]
    R.append(("0.1 mm mask does not cut the beam at the opening's ends", h_edge >= top_sheet,
              f"the outermost ray is {h_edge:.2f} mm above the coupon at the opening's edge; the sheet's top is "
              f"{top_sheet:.2f} mm (a 13 mm opening would give {(13 / 2 - V['spot_l'] / 2) * tan:.2f} mm)"))
    # 7. windows: the target does not see them (chimney and snouts), at every gun setting
    seen = {}
    for th in V["throws"]:
        pp = build(throw=th)
        T = target_points(z_target(th))
        blockers = to_mesh(pp["chimney"]["shape"].union(pp["se_snout_ny"]["shape"]).union(pp["se_snout_py"]["shape"])
                           .union(pp["gun_reducer"]["shape"]).union(pp["gun_nipple"]["shape"]), key=f"winblk_{th}")
        n_open = 0
        tot = 0
        for side in (-1, 1):
            u, s_in, s_out, s_port = port_frame(side)
            wc = SPOT + u * (s_port + 0.5)
            ring = [wc + np.array([dx, 0, dz]) for dx in (-8, 0, 8) for dz in (-8, 0, 8)]
            o = np.array([p for p in T for _ in ring])
            e = np.array([q for _ in T for q in ring])
            h = rays_hit(blockers, o, e)
            n_open += int((~h).sum())
            tot += len(h)
        seen[th] = (n_open, tot)
    ok = all(n == 0 for n, _ in seen.values())
    R.append(("windows out of the target's sight (chimney and snouts)", ok,
              "; ".join(f"{th:.0f} mm: {n} of {t} target-to-window lines open" for th, (n, t) in seen.items())))
    # 8. iron kept off the gate valve and out of the load lock: target to the gate valve's bore
    gx = V["cross_cf"] + V["cf10_t"] + V["spool_len"]
    gpts = [(gx, y, z) for y in np.linspace(-45, 45, 7) for z in np.linspace(-45, 45, 7) if y * y + z * z <= 47 ** 2]
    op = {}
    for th in V["throws"]:
        pp = build(throw=th)
        blk = to_mesh(pp["chimney"]["shape"].union(pp["aperture_plate"]["shape"]).union(pp["gun_reducer"]["shape"])
                      .union(pp["gun_nipple"]["shape"]), key=f"gvblk_{th}")
        T = target_points(z_target(th))
        o = np.array([p for p in T for _ in gpts])
        e = np.array([q for _ in T for q in gpts])
        op[th] = int((~rays_hit(blk, o, e)).sum())
    R.append(("gate valve out of the target's sight", all(v == 0 for v in op.values()),
              "; ".join(f"{th:.0f} mm: {v} of {len(target_points(0)) * len(gpts)} lines open" for th, v in op.items())))
    # 9. the sled's travel: clear of everything fixed, under the mask by mask_clear, on two rails at every step
    worst = (1e9, None, None, None)
    worst_mask = 1e9
    rails_cross, (r0, r1) = rails()
    xl_r0 = x_loadlock() + 2.0
    xl_r1 = x_loadlock() + V["ll_wall"] + V["ll_in"][0]
    sup_bad = []
    xs = list(np.arange(load, dep - 1e-6, -12.0)) + [dep]
    for sxp in xs:
        pp = build(sled_x=sxp, gate_open=True)
        movers = ["sled", "carrier", "piece_sample", "piece_twin", "push_rod"]
        fixed = [k for k in pp if k not in movers and not k.startswith("rail") and k != "frame"
                 and k not in ("transfer_arm", "load_lock", "mask")]
        for a in movers:
            if a == "push_rod":
                continue
            for b in fixed:
                if bb_gap(pp[a]["shape"], pp[b]["shape"]) > 30:
                    continue
                d = dist(pp[a]["shape"], pp[b]["shape"])
                if d < worst[0]:
                    worst = (d, a, b, sxp)
        for a in ("piece_sample", "piece_twin", "carrier"):
            if bb_gap(pp[a]["shape"], pp["mask"]["shape"]) < 5:
                worst_mask = min(worst_mask, dist(pp[a]["shape"], pp["mask"]["shape"]))
        s0, s1 = sxp - V["sled"][0] / 2, sxp + V["sled"][0] / 2
        con = [(max(s0, r0), min(s1, r1)), (max(s0, xl_r0), min(s1, xl_r1))]
        con = [c for c in con if c[1] - c[0] >= 10.0]
        if not con or not (min(c[0] for c in con) + 5.0 <= sxp <= max(c[1] for c in con) - 5.0):
            sup_bad.append(round(sxp))
    R.append(("sled travel clears everything fixed", worst[0] >= V["min_clear"],
              f"{len(xs)} positions from the load lock to the gun, closest {worst[0]:.1f} mm ({worst[1]} to {worst[2]} "
              f"at sled x {worst[3]:.0f}); limit {V['min_clear']} mm"))
    R.append(("coupon passes under the fixed mask", worst_mask >= V["mask_clear"],
              f"closest {worst_mask:.2f} mm (limit {V['mask_clear']} mm; the mask hangs {V['mask_gap']} mm above the "
              "coupon face)"))
    R.append(("sled's center stays over its rails across the gate valve", not sup_bad,
              f"rails from the cross through the spool end at x {r1:.0f}, the load lock's start at x {xl_r0:.0f} (gap "
              f"{xl_r0 - r1:.0f} mm, the valve); sled {V['sled'][0]:.0f} mm long; {len(xs)} positions, the center at least "
              "5 mm inside its contact with the rails" + ("" if not sup_bad else f"; tips at sled x {sup_bad}")))
    # sled cross-section through the 4 in. gate valve and the spool
    _, top = sled_shape(0.0)
    zr = top - V["sled"][2] / 2
    corner = math.hypot(V["sled"][1] / 2, top + V["piece"][2] + 0.5)
    corner_b = math.hypot(V["sled"][1] / 2, top - V["sled"][2] - 6.0)
    bore = min(V["gv_bore"] / 2, V["cf6_tube_od"] / 2 - V["cf6_wall"])
    R.append(("sled, carrier and rails pass the spool and the 4 in. gate valve", max(corner, corner_b) <= bore - 3,
              f"farthest corner {max(corner, corner_b):.1f} mm from the axis; smallest bore radius {bore:.1f} mm; "
              f"limit {bore - 3:.1f} mm"))
    travel = load - dep
    R.append(("transfer arm stroke covers the travel", travel <= V["arm_stroke"] - 10.0,
              f"travel {travel:.0f} mm, stroke {V['arm_stroke']:.0f} mm (10 mm in reserve)"))
    # 10. the carrier turned 90 deg: the robot's blades in the open load lock; the rib holds each piece
    (lx, ly, lh) = V["ll_in"]
    cx = load + V["pocket_x"]
    (cl, cw, ct), (pk, pd) = V["carrier"], V["pocket"]
    blade_x = (cw / 2 - 3.0, cw / 2 + 13.0)       # V-insert apex 3 mm inside the side, blade 16 mm thick behind it
    in_x = min(cx - blade_x[1] - xl_r0, xl_r1 - (cx + blade_x[1]))
    in_y = ly / 2 - 12.0
    R.append(("robot blades reach the turned carrier through the open lid", in_x >= 3.0 and in_y >= 3.0,
              f"blades (24 mm wide, gripping the carrier's x sides) at least {in_x:.1f} mm from the cavity's end walls "
              f"and {in_y:.1f} mm from its side walls (limit 3 mm); carrier center {cx - xl_r0:.0f} mm from the gate-side "
              "wall"))
    slack = (pk - V["rib_w"]) / 2 - V["piece"][0]
    beam_margin = mx / 2 - V["beam_d"] / 2
    piece_margin = (V["piece"][0] - mx) / 2 - slack
    R.append(("pocket rib holds each 7 mm piece; mask opening stays on the piece", slack <= 0.3 + 1e-9 and piece_margin >= 0.0,
              f"slack {slack:.2f} mm a piece (PR 114: about 0.3); mask opening {mx:.0f} mm on a {V['piece'][0]:.0f} mm "
              f"piece leaves {piece_margin:.2f} mm of border at the worst placement; the beam has {beam_margin:.1f} mm "
              "a side inside the opening, which is fixed to the chamber, not the carrier"))
    # 11. heights
    zt_floor = V["z_center"] - V["cross_cf"] - V["cf10_t"] - V["turbo_l"]
    R.append(("heights: turbo above the floor, gun top under the ceiling", zt_floor >= 300 and top_run <= V["ceiling"],
              f"turbo ends {zt_floor:.0f} mm above the floor; gun top at the 250 mm setting {top_run:.0f} mm; "
              f"ceiling {V['ceiling']:.0f} mm"))
    # 12. assembly through the -x arm, in order: the aperture plate with the mask hung under it, then the -x multiport
    #     with the shutter (open) and the crystal monitor already on it, each slid in along +x. In place first: the
    #     cross, the rails, the +-y flanges' snouts and the gun (the plate's supports are not drawn)
    pp = build()
    xf = -V["cross_cf"] - V["cf10_t"]

    def slide(moving, fixed, steps=13):
        """Closest approach of the moving parts to the fixed ones from just outside the -x flange's face to home."""
        mv = moving[0].union(moving[1]) if len(moving) > 1 else moving[0]
        x_max = mv.val().BoundingBox().xmax
        out, near = 1e9, ""
        for f in np.linspace(1.0, 0.0, steps):
            m = mv.translate((-(x_max - xf + 5.0) * f, 0, 0))
            for k in fixed:
                d = dist(m, pp[k]["shape"])
                if d < out:
                    out, near = d, k
        return out, near

    fixed_a = ["cross", "rail_n", "rail_s", "se_snout_ny", "se_snout_py", "gun", "chimney"]
    d_pl, n_pl = slide([pp["aperture_plate"]["shape"], pp["mask"]["shape"]], fixed_a)
    d_mp, n_mp = slide([pp["shutter"]["shape"], pp["qcm_head"]["shape"]], fixed_a + ["aperture_plate", "mask"])
    R.append(("assembly: plate and mask, then the -x multiport with the shutter and QCM, slide in along +x",
              min(d_pl, d_mp) >= V["min_clear"],
              f"plate and mask: closest {d_pl:.1f} mm ({n_pl}); multiport's shutter and QCM: closest {d_mp:.1f} mm "
              f"({n_mp}), 13 positions each from outside the flange to home; limit {V['min_clear']} mm. Not drawn: "
              f"the plate's supports and the QCM's water lines outside"))
    R.append(("(time)", True, f"{time.time() - t0:.0f} s"))
    return R


# --------------------------------------------------------------------------- export and report
def export(parts, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    assy = cq.Assembly(name="sputter_module")
    for n, d in parts.items():
        assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
    step = out / "sputter_module_revA.step"
    assy.export(str(step))
    import gzip
    import shutil
    with open(step, "rb") as fi, gzip.open(str(step) + ".gz", "wb", compresslevel=9) as fo:
        shutil.copyfileobj(fi, fo)
    step.unlink()
    (out / "parts.txt").write_text("\n".join(sorted(parts)) + "\n")


def mesh_out(parts, out: Path):
    d = out / "stl"
    d.mkdir(parents=True, exist_ok=True)
    for n, p in parts.items():
        cq.exporters.export(p["shape"], str(d / f"{n}.stl"), tolerance=0.1, angularTolerance=0.3)


def plan_boxes(parts) -> dict:
    """Plan and height boxes of every part (for the lab fit)."""
    out = {}
    for k, v in parts.items():
        b = v["shape"].val().BoundingBox() if len(v["shape"].vals()) == 1 else cq.Compound.makeCompound(v["shape"].vals()).BoundingBox()
        out[k] = [round(b.xmin, 2), round(b.xmax, 2), round(b.ymin, 2), round(b.ymax, 2), round(b.zmin, 2), round(b.zmax, 2)]
    return out


def report(results, out: Path):
    try:
        commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                                cwd=HERE, check=True).stdout.strip()
    except Exception:
        commit = "unknown"
    lines = ["# Sputter module: model checks", "",
             f"Built from commit `{commit}` by `design/substrate/sputter-module/cad/model.py`. Agent-proposed layout; "
             "catalog parts drawn from their makers' drawings and pages (sources below), made parts as drawn. "
             "**Render** and calculation, nothing built.", "",
             "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {c} | {'pass' if ok else 'FAIL'} | {m} |" for c, ok, m in results if c != "(time)"]
    lines += ["", "## Parameters", "", "| Name | Value | Source |", "|---|---|---|"]
    lines += [f"| {k} | {v[0]} | {v[1]} |" for k, v in P.items()]
    (out / "report.md").write_text("\n".join(lines) + "\n")
    (out / "checks.json").write_text(json.dumps([dict(check=c, ok=ok, detail=m) for c, ok, m in results if c != "(time)"],
                                                indent=1) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--no-export", action="store_true")
    ap.add_argument("--stl", action="store_true", help="also write an STL per part (not committed)")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    results = check(a.out)
    load, dep = sled_positions()
    parts = build()
    if not a.no_export:
        export(parts, a.out)
        if a.stl:
            mesh_out(build(sled_x=load, lid_open=True, gate_open=False, shutter_open=False), a.out / "loading")
            mesh_out(parts, a.out / "depositing")
        (a.out / "plan_boxes.json").write_text(json.dumps(dict(
            config="depositing at 200 mm, gate open; loading boxes for the sled and lid in 'loading'",
            frame="x along the sled's travel (+x toward the load lock), z up, origin at the cross's center",
            z_center_above_floor=V["z_center"], sled_load_x=round(load, 2), sled_dep_x=round(dep, 2),
            pocket_x_load=round(load + V["pocket_x"], 2), carrier_bottom_z=round(FACE - V["piece"][2] - (V["carrier"][2] - V["pocket"][1]), 2),
            parts=plan_boxes(parts),
            loading=plan_boxes(build(sled_x=load, lid_open=True, gate_open=False))), indent=1) + "\n")
    else:
        (a.out / "parts.txt").write_text("\n".join(sorted(parts)) + "\n")
    report(results, a.out)
    for c, ok, m in results:
        print(f"{'pass' if ok else 'FAIL'}  {c}: {m}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())

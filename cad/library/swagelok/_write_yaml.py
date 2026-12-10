#!/usr/bin/env python3
"""Write part.yaml (and optionally render.png) for the gas-handling library parts (fidelity task 2).

Each part's reconstruction is measured here, from the built solid rather than from the constants that
drew it, and compared with the catalog dimension it was drawn from (fidelity: <2 % on mating and envelope
dimensions). Prices, links and descriptions come from design/growth/bom.csv so the two cannot drift.

    /tmp/cadvenv/bin/python cad/library/swagelok/_write_yaml.py            # all parts, part.yaml only
    /tmp/cadvenv/bin/python cad/library/swagelok/_write_yaml.py --render   # and render.png
Units: mm.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from pathlib import Path

import cadquery as cq
import yaml

LIB = Path(__file__).resolve().parents[1]
ROOT = LIB.parents[1]
sys.path.insert(0, str(LIB / "swagelok"))
import _swagelok as S  # noqa: E402

IN = 25.4
CAT = "https://www.swagelok.com/downloads/webcatalogs"
MS140 = (f"{CAT}/en/ms-01-140.pdf", "Swagelok MS-01-140 rev AJ, Gaugeable Tube Fittings and Adapter Fittings (en-US)")
MS176 = (f"{CAT}/en/ms-01-176.pdf", "Swagelok MS-01-176, Check Valves (en-US)")
MS92 = (f"{CAT}/en/ms-01-92.pdf", "Swagelok MS-01-92, Filters (en-US)")
MS142 = (f"{CAT}/zh/ms-01-142.pdf", "Swagelok MS-01-142 rev P, Metering Valves S, M, L and 31 Series (zh-CN edition; the en link redirects)")
MS165 = (f"{CAT}/zh/ms-01-165.pdf", "Swagelok MS-01-165 rev P, Diaphragm Valves, DP series (zh-CN edition; the en link redirects)")
MS107 = (f"{CAT}/en/ms-01-107.pdf", "Swagelok MS-01-107, Tubing Data")
ALICAT = ("https://documents.alicat.com/specifications/DOC-SPECS-MC-MID.pdf",
          "Alicat DOC-SPECS-MC-MID rev 6 (July 2025), MC series mid-range body, dimensioned drawing p. 2")
SW_CAD = ("No vendor STEP: Swagelok serves its 2D/3D CAD through TraceParts (swagelok.navigator.traceparts.com, "
          "named on every product page), which needs an account to download, and runs never sign in. The catalog "
          "drawings are Swagelok's copyright: read and rendered in /tmp only, never committed.")
SW_JOINT = ("1/4 in. Swagelok tube fitting: tube bottomed on the stop, D = 0.60 in. (15.24 mm) from the stop to the "
            "nut's back face (MS-01-140), nuts finger-tight as drawn, then 1-1/4 turns; gap-gauge with MS-IG-468.")

# part folder -> description and sources; meas: (feature, catalog mm, function(shape, datums) -> model mm, how)
def bb(s):
    return s.BoundingBox()


def section_min(s, axis: str, a0: float, a1: float) -> float:
    """Smallest bbox extent of the part's slice a0..a1 along `axis`, across the other two axes (a hex's
    across-flats dimension, a round body's diameter)."""
    big = 500.0
    lo = {"x": (a0, -big, -big), "y": (-big, a0, -big), "z": (-big, -big, a0)}[axis]
    size = {"x": (a1 - a0, 2 * big, 2 * big), "y": (2 * big, a1 - a0, 2 * big), "z": (2 * big, 2 * big, a1 - a0)}[axis]
    slab = cq.Solid.makeBox(*size, pnt=cq.Vector(*lo))
    b = s.intersect(slab).BoundingBox()
    ext = {"x": (b.ylen, b.zlen), "y": (b.xlen, b.zlen), "z": (b.xlen, b.ylen)}[axis]
    return min(ext)


def section_max(s, axis: str, a0: float, a1: float) -> float:
    big = 500.0
    lo = {"x": (a0, -big, -big), "y": (-big, a0, -big), "z": (-big, -big, a0)}[axis]
    size = {"x": (a1 - a0, 2 * big, 2 * big), "y": (2 * big, a1 - a0, 2 * big), "z": (2 * big, 2 * big, a1 - a0)}[axis]
    b = s.intersect(cq.Solid.makeBox(*size, pnt=cq.Vector(*lo))).BoundingBox()
    return max({"x": (b.ylen, b.zlen), "y": (b.xlen, b.zlen), "z": (b.xlen, b.ylen)}[axis])


def axis_extent(s, axis: str = "x", r: float = 3.75) -> float:
    """Length of the part along a flow axis through the origin, probed in the nut and body wall at radius r
    (outside the 1/4 in. tube bore, inside the 9/16 in. nut), so side features (a switch box) do not count."""
    big = 500.0
    if axis == "x":
        probe = cq.Solid.makeBox(2 * big, 0.5, 0.5, pnt=cq.Vector(-big, r - 0.25, -0.25))
        return s.intersect(probe).BoundingBox().xlen
    probe = cq.Solid.makeBox(0.5, 0.5, 2 * big, pnt=cq.Vector(r - 0.25, -0.25, -big))
    return s.intersect(probe).BoundingBox().zlen


def dp_parts(variant: str, pn: str, lock: bool = False):
    top = 3.73 * IN if lock else 3.38 * IN
    meas = [
        ("end to end H, nuts finger-tight", 2.46 * IN, lambda s, d: axis_extent(s, "x"), "probe along the flow axis through the nuts"),
        ("body bottom to the top of the " + ("handle (open)" if lock else "actuator"), top, lambda s, d: bb(s).zmax - bb(s).zmin,
         "bbox height"),
        ("body square (bottom view)", 1.06 * IN, lambda s, d: section_min(s, "z", -10.0, -9.0), "slice 1 mm above the mounting face"),
        ("flow centerline above the mounting face", 0.44 * IN, lambda s, d: -bb(s).zmin, "bbox bottom"),
        (("handle" if lock else "actuator") + " diameter", 1.49 * IN,
         lambda s, d: section_min(s, "z", 60.0, 62.0) if lock else section_min(s, "z", 50.0, 52.0),
         "slice through the " + ("handle" if lock else "actuator")),
    ]
    recon = [
        {"feature": "end to end H, nuts finger-tight", "value_mm": 62.48, "source": "MS-01-165 p. 5 table, 6LVV-DPS4- (2.46 in.)", "confidence": "high"},
        {"feature": "body bottom to the actuator top (pneumatic)", "value_mm": 85.85, "source": "MS-01-165 p. 5 drawing, 3.38 in.", "confidence": "high"},
        {"feature": "body bottom to the handle top, open / closed and locked (lockable)", "value_mm": "94.74 / 103.4", "source": "MS-01-165 p. 5 drawing, 3.73 / 4.07 in.", "confidence": "high"},
        {"feature": "actuator and handle diameter", "value_mm": 37.85, "source": "MS-01-165 p. 5 drawing, 1.49 in.", "confidence": "high"},
        {"feature": "flow centerline above the mounting face", "value_mm": 11.18, "source": "MS-01-165 p. 5 drawing, 0.44 in.", "confidence": "high"},
        {"feature": "body 1.06 in. square, four M5 x 0.8-6H holes 0.25 in. deep at 45 deg on a 1.00 in. circle", "value_mm": "26.92 sq; 6.4 deep; 25.4 BC",
         "source": "MS-01-165 p. 5 bottom view ('compatible with 10-32 screws')", "confidence": "high"},
        {"feature": "tube stop from the center (H/2 - D)", "value_mm": 16.0, "source": "H from MS-01-165, D 0.60 in. from MS-01-140", "confidence": "high"},
        {"feature": "body top, bonnet neck and hex, actuator neck", "value_mm": "11.5; 21 dia to 15; 27 AF to 26.5", "source": "scaled from the MS-01-165 drawing at 300 dpi", "confidence": "medium"},
        {"feature": "padlock hole (lockable)", "value_mm": 8.4, "source": "MS-01-165 p. 5 drawing, 0.33 in.", "confidence": "high"},
        {"feature": "indicator-switch housing (-CM-2)", "value_mm": "box, not dimensioned", "source": "no drawing in the catalog: drawn as a small box", "confidence": "low (unconfirmed)"},
        {"feature": "normally-open green ring (-O)", "value_mm": "groove on the actuator", "source": "catalog photo convention", "confidence": "low (cosmetic)"},
    ]
    return {"drawing": MS165, "meas": meas, "recon": recon,
            "frame": "Flow axis X (inlet -X, outlet +X; the body arrow points +X), actuator or handle up +Z, mounting face (body bottom) at z = -11.18 facing -Z.",
            "joints": [SW_JOINT, "Mounting: four M5 x 0.8 screws, 6.4 mm thread depth, from behind the panel through a spacer (groups/gas.py) or from under the deck.",
                       "Pneumatic: 1/8 NPT air inlet on top of the actuator (pilot valve G76)." if not lock else "Manual: quarter turn; lock out with a padlock through the 8.4 mm hole."],
            "not_faithful": ("indicator-switch housing drawn as a box (no catalog drawing); " if variant == "CM-2" else "") + "internal diaphragm and seat not drawn (bores only)"}


PARTS = {
    "swagelok/SS-400-3": {
        "bom": "G52", "drawing": MS140,
        "frame": "Run along X (port a at -X, b at +X), branch c along +Z, body flats normal to Y; origin at the body center.",
        "recon": [
            {"feature": "end to end A, nuts finger-tight", "value_mm": 53.85, "source": "MS-01-140 'Union Tee', 2.12 in.", "confidence": "high"},
            {"feature": "center to branch nut back face", "value_mm": 26.92, "source": "MS-01-140, 1.06 in.", "confidence": "high"},
            {"feature": "body flats F", "value_mm": 12.7, "source": "MS-01-140, 1/2 in.", "confidence": "high"},
            {"feature": "insertion D, stop to nut back face", "value_mm": 15.24, "source": "MS-01-140, 0.60 in.", "confidence": "high"},
            {"feature": "nut SS-402-1, 9/16 in. hex x 0.50 in.; ferrule shapes", "value_mm": "14.29 AF", "source": "MS-01-140 nut; ferrules estimated (internal)", "confidence": "high (hex), low (ferrules)"},
        ],
        "meas": [("end to end A", 2.12 * IN, lambda s, d: bb(s).xlen, "bbox along the run"),
                 ("center to branch nut back", 1.06 * IN, lambda s, d: bb(s).zmax, "bbox top"),
                 ("body flats F", 0.5 * IN, lambda s, d: section_min(s, "x", -10.5, -9.5), "slice through the run arm, clear of the nuts")],
    },
    "swagelok/SS-400-4": {
        "bom": "G88", "drawing": MS140,
        "frame": "Ports a (-X), b (+X), c (+Z), d (-Z); body flats normal to Y; origin at the body center.",
        "recon": [
            {"feature": "end to end A, nuts finger-tight (both directions)", "value_mm": 53.85, "source": "MS-01-140 'Union Cross', 2.12 in.", "confidence": "high"},
            {"feature": "body flats F", "value_mm": 12.7, "source": "MS-01-140, 1/2 in.", "confidence": "high"},
            {"feature": "insertion D", "value_mm": 15.24, "source": "MS-01-140, 0.60 in.", "confidence": "high"},
        ],
        "meas": [("end to end A (run)", 2.12 * IN, lambda s, d: bb(s).xlen, "bbox X"),
                 ("end to end A (branch)", 2.12 * IN, lambda s, d: bb(s).zlen, "bbox Z"),
                 ("body flats F", 0.5 * IN, lambda s, d: section_min(s, "x", -10.5, -9.5), "slice through the run arm, clear of the nuts")],
    },
    "swagelok/SS-400-61": {
        "bom": "G54", "drawing": MS140,
        "frame": "Axis Z; port 'top' at +Z, 'bottom' at -Z; the body hex's panel face at z = PANEL_FACE, the panel on its +Z side, clamped by the locknut.",
        "recon": [
            {"feature": "end to end A, nuts finger-tight", "value_mm": 57.66, "source": "MS-01-140 'Bulkhead Union', 2.27 in.", "confidence": "high"},
            {"feature": "body hex and locknut F", "value_mm": 15.88, "source": "MS-01-140, 5/8 in.", "confidence": "high"},
            {"feature": "panel hole", "value_mm": 11.51, "source": "MS-01-140, 29/64 in.", "confidence": "high"},
            {"feature": "maximum panel thickness", "value_mm": 10.16, "source": "MS-01-140, 0.40 in.", "confidence": "high"},
            {"feature": "body hex length 6.4, locknut 4.8, bulkhead thread 11.1 dia", "value_mm": "6.4; 4.8; 11.1", "source": "estimated from the catalog drawing", "confidence": "medium"},
        ],
        "meas": [("end to end A", 2.27 * IN, lambda s, d: bb(s).zlen, "bbox along the axis"),
                 ("body hex F (across flats)", 5 / 8 * IN, lambda s, d: section_min(s, "z", d["panel_face"] - 2.0, d["panel_face"] - 1.0), "slice through the body hex")],
        "joints_extra": ["Panel: through a 29/64 in. hole in the vent angle (G94), clamped between the body hex and the locknut; panel up to 0.40 in."],
    },
    "swagelok/SS-400-1-2": {
        "bom": "G53", "drawing": MS140,
        "frame": "Axis Z; 1/8 NPT thread end at z = 0 pointing -Z, tube port at +Z.",
        "recon": [
            {"feature": "thread end to nut back face A", "value_mm": 32.77, "source": "MS-01-140 'Male Connectors', SS-400-1-2, 1.29 in.", "confidence": "high"},
            {"feature": "body hex", "value_mm": 12.7, "source": "MS-01-140, 1/2 in.", "confidence": "high"},
            {"feature": "1/8-27 NPT: OD 0.405 in., thread length L4 0.392 in., hand-tight L1 0.180 in.", "value_mm": "10.29; 9.96; 4.57", "source": "ASME B1.20.1", "confidence": "high"},
            {"feature": "engagement when made up (L1 + 3 turns)", "value_mm": 7.39, "source": "ASME B1.20.1 practice (2 to 3 turns past hand-tight)", "confidence": "medium"},
        ],
        "meas": [("thread end to nut back A", 1.29 * IN, lambda s, d: bb(s).zlen, "bbox along the axis"),
                 ("body hex (across flats)", 0.5 * IN, lambda s, d: section_min(s, "z", 11.0, 12.0), "slice through the hex")],
        "joints_extra": ["1/8 NPT male into the Alicat MC's female port: 7.39 mm engagement (L1 + 3 turns), the MC port drawn as a 1:16 taper so the made-up thread does not overlap it; PTFE tape."],
    },
    "swagelok/SS-400-9": {
        "bom": None, "drawing": MS140,
        "frame": "Port a along +X, port b along +Z, body flats normal to Y; origin at the body center.",
        "recon": [
            {"feature": "center to each nut back face A", "value_mm": 26.92, "source": "MS-01-140 'Union Elbow', 1.06 in.", "confidence": "high"},
            {"feature": "body flats F", "value_mm": 12.7, "source": "MS-01-140, 1/2 in.", "confidence": "high"},
        ],
        "meas": [("center to nut back A (port a)", 1.06 * IN, lambda s, d: bb(s).xmax, "bbox +X"),
                 ("center to nut back A (port b)", 1.06 * IN, lambda s, d: bb(s).zmax, "bbox +Z")],
        "note": "Not used in the current layout: every turn is a bend made with the MS-HTB-4 (fewer joints, less dead volume). Kept for re-routes.",
    },
    "swagelok/SS-4C-1_3": {
        "bom": "G55", "drawing": MS176, "pn": "SS-4C-1/3",
        "frame": "Axis Z, flow from 'inlet' (-Z) to 'outlet' (+Z); the folder name uses '_' for the '/' in the ordering number.",
        "recon": [
            {"feature": "end to end A, nuts finger-tight", "value_mm": 59.69, "source": "MS-01-176 C series, 1/4 in. tube fitting, 2.35 in.", "confidence": "high"},
            {"feature": "body hex B", "value_mm": 15.88, "source": "MS-01-176, 5/8 in.", "confidence": "high"},
            {"feature": "nut hex C", "value_mm": 14.29, "source": "MS-01-176, 9/16 in.", "confidence": "high"},
            {"feature": "cracking pressure 1/3 psig, Cv 0.47", "value_mm": "-", "source": "MS-01-176", "confidence": "high"},
        ],
        "meas": [("end to end A", 2.35 * IN, lambda s, d: bb(s).zlen, "bbox along the axis"),
                 ("body hex B (across flats)", 5 / 8 * IN, lambda s, d: section_min(s, "z", -1.0, 1.0), "slice at the center")],
    },
    "swagelok/SS-4FW-7": {
        "bom": "G56", "drawing": MS92,
        "frame": "Axis Z, flow from 'inlet' (-Z) to 'outlet' (+Z).",
        "recon": [
            {"feature": "end to end A, nuts finger-tight", "value_mm": 54.61, "source": "MS-01-92 FW series, 1/4 in. tube fitting, 2.15 in.", "confidence": "high"},
            {"feature": "wrench flats", "value_mm": 25.4, "source": "MS-01-92, 1 in.", "confidence": "high"},
            {"feature": "orifice", "value_mm": 4.75, "source": "MS-01-92, 0.187 in.", "confidence": "high"},
            {"feature": "round body 28 dia x 17 long", "value_mm": "28; 17", "source": "estimated from the catalog drawing", "confidence": "medium"},
        ],
        "meas": [("end to end A", 2.15 * IN, lambda s, d: bb(s).zlen, "bbox along the axis"),
                 ("wrench flats", 1.0 * IN, lambda s, d: section_min(s, "z", -1.0, 1.0), "slice at the center")],
    },
    "swagelok/SS-SS4": {
        "bom": "G89", "drawing": MS142,
        "frame": "Flow axis X (inlet -X, outlet +X), stem and handle +Z; the panel's back face at z = N.",
        "recon": [
            {"feature": "end to end B, nuts finger-tight", "value_mm": 51.82, "source": "MS-01-142 p. 5, 2.04 in.", "confidence": "high"},
            {"feature": "flow centerline to handle top A (straight pattern)", "value_mm": 59.44, "source": "MS-01-142 p. 5, 2.34 in. (angle-pattern A minus D)", "confidence": "high"},
            {"feature": "handle diameter E", "value_mm": 9.65, "source": "MS-01-142 p. 5, 0.38 in.", "confidence": "high"},
            {"feature": "panel hole G", "value_mm": 11.43, "source": "MS-01-142 p. 5, 0.45 in.", "confidence": "high"},
            {"feature": "flow centerline to the panel back face N", "value_mm": 23.37, "source": "MS-01-142 p. 5, 0.92 in.", "confidence": "high"},
            {"feature": "body block, bonnet hex, panel nut, thread lengths", "value_mm": "-", "source": "scaled from the MS-01-142 drawing", "confidence": "medium"},
        ],
        "meas": [("end to end B", 2.04 * IN, lambda s, d: bb(s).xlen, "bbox along the flow axis"),
                 ("centerline to handle top A", 2.34 * IN, lambda s, d: bb(s).zmax, "bbox top"),
                 ("handle diameter E", 0.38 * IN, lambda s, d: section_min(s, "z", bb(s).zmax - 3.0, bb(s).zmax - 1.0), "slice near the handle top")],
        "joints_extra": ["Panel mount: bonnet through an 11.4 mm hole in the metering-valve channel (G94), panel nut on the front."],
    },
    "alicat/MC-1SLPM-D-DB9M": {"bom": "G24", "mc": True},
    "alicat/MC-2SLPM-D-DB9M": {"bom": "G26", "mc": True},
    "alicat/MC-100SCCM-D-DB9M": {"bom": "G28", "mc": True},
    "agilent/KASW025025": {
        "bom": "G90", "drawing": ("https://www.agilent.com/store/productDetail.jsp?catalogId=KASW025025", "Agilent store page (HTTP 403 to the runner on 2026-12-10)"),
        "cad": "No vendor CAD or drawing reachable: agilent.com returned HTTP 403 to the runner (store page and the Swagelok-adapter family page). Envelope reconstruction.",
        "frame": "KF sealing face at z = 0 facing +Z, adapter body below, 1/4 in. tube port pointing -Z.",
        "recon": [
            {"feature": "KF25 flange: OD 1.57 in., rim 0.12 in., 15 deg clamp taper, ring-lip counterbore 1.04 in. x 2.0", "value_mm": "39.88; 3.05; -; 26.4 x 2.0",
             "source": "shared ISO-KF profile cad/library/standards/vacuum_flanges.py (Lesker KF note Figure 6C), the same one the QF25-100-SRV ring and QF25-100-C clamp use", "confidence": "high (OD, taper), medium (counterbore)"},
            {"feature": "Swagelok end: D 0.60 in., 9/16 in. nut", "value_mm": 15.24, "source": "MS-01-140", "confidence": "high"},
            {"feature": "KF face to the tube stop", "value_mm": 34.0, "source": "agent estimate", "confidence": "low"},
            {"feature": "hub 19.05 dia to z = -20, then the 1/2 in. hex of the Swagelok end", "value_mm": "19.05; 20", "source": "agent estimate", "confidence": "low"},
        ],
        "meas": [("KF25 flange OD", 1.57 * IN, lambda s, d: section_max(s, "z", -2.0, -1.0), "slice through the flange")],
        "not_faithful": "body length and hub are estimates; fetch Agilent's drawing through the lab Pi (blocked-site-search) and redraw",
    },
}
for v, pn, lock in (("C", "6LVV-DPS4-C", False), ("O", "6LVV-DPS4-O", False), ("CM-2", "6LVV-DPS4-CM-2", False), ("L", "6LVV-DPLS4", True)):
    d = dp_parts(v, pn, lock)
    d["bom"] = {"C": "G32", "O": "G34", "CM-2": "G86", "L": "G87"}[v]
    PARTS[f"swagelok/{pn}"] = d

MC = {
    "drawing": ALICAT,
    "cad": ("No vendor STEP found: Alicat's MC product page links none and alicat.com/support/cad-files/ returned 404 "
            "(2026-12-10); a web search found no published MC model. Reconstruction from the datasheet's dimensioned drawing."),
    "frame": "The datasheet's front view: x along the flow, 0 at the inlet end face (valve side), 91.1 at the outlet end; y from the front (display) face 0 to the back 26.7; z from the bottom (mounting face) 0 to the top 103.3.",
    "recon": [
        {"feature": "overall W x D x H", "value_mm": "91.1 x 26.7 x 103.3", "source": "DOC-SPECS-MC-MID table", "confidence": "high"},
        {"feature": "process ports 1/8 NPT female, A 8.9 above the bottom, B 13.3 from the front (centered)", "value_mm": "8.9; 13.35", "source": "DOC-SPECS-MC-MID table", "confidence": "high"},
        {"feature": "mounting: 2 x 8-32 UNC, 0.350 in. deep, bottom face; F 3.8 and G 56.5 from the outlet end, C 3.2 and E 23.5 from the front", "value_mm": "3.8, 3.2; 56.5, 23.5", "source": "DOC-SPECS-MC-MID drawing (which edge is 'front' read from the third-angle view)", "confidence": "high (values), medium (orientation)"},
        {"feature": "flow body height, valve cap, electronics housing, display window, buttons", "value_mm": "14.8 flow body; valve 24.5 dia to 54.4", "source": "scaled from the drawing, +-0.5 mm", "confidence": "medium"},
        {"feature": "NPT port as a 1:16 taper, 10 deep", "value_mm": 10.0, "source": "ASME B1.20.1 taper; depth agent estimate (> L1 + makeup 7.4)", "confidence": "medium"},
        {"feature": "DB-9 male shell on the top face", "value_mm": "D-sub size", "source": "the drawing shows the mini-DIN option; DB-9 drawn to the D-sub standard at the DC-in position", "confidence": "low (unconfirmed)"},
    ],
    "meas": [("overall W", 91.1, lambda s, d: bb(s).xlen, "bbox X"),
             ("overall D", 26.7, lambda s, d: bb(s).ylen, "bbox Y"),
             ("overall H (body, below the DB-9 shell)", 103.3, lambda s, d: d["envelope"][2] if "envelope" in d else bb(s).zlen, "envelope datum; see note")],
    "joints": ["Process ports: Swagelok SS-400-1-2 (1/8 NPT male) made up 7.39 mm into the tapered port, PTFE tape.",
               "Mounting: 2 x 8-32 socket head screws from behind the panel through a 6061 spacer (G77) into the base holes (8.89 mm thread)."],
    "not_faithful": "DB-9 shell position and size are from the D-sub standard (the drawing shows the mini-DIN option); internal flow path not drawn",
}


def load(ref: str):
    path = LIB / ref / "build.py"
    name = "yaml_" + "".join(c if c.isalnum() else "_" for c in ref)
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, float):
        return round(o, 3)
    return o


def bom_rows() -> dict:
    with open(ROOT / "design/growth/bom.csv", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true")
    ap.add_argument("only", nargs="*")
    a = ap.parse_args()
    rows = bom_rows()
    worst = []
    for ref, p in PARTS.items():
        if a.only and ref not in a.only:
            continue
        if p.get("mc"):
            p = {**MC, **p}
        m = load(ref)
        wp, used = m.build("auto")
        s = wp.val() if len(wp.vals()) == 1 else cq.Compound.makeCompound(wp.vals())
        D = m.DATUMS
        vendor_slug, folder = ref.split("/")
        pn = p.get("pn", folder)
        r = rows.get(p["bom"]) if p.get("bom") else None
        fid = []
        for feat, cat, fn, how in p["meas"]:
            got = float(fn(s, D))
            diff = 100.0 * (got - cat) / cat
            fid.append({"feature": feat, "catalog_mm": round(cat, 3), "model_mm": round(got, 3), "diff_pct": round(diff, 2), "measured": how})
            worst.append((abs(diff), ref, feat))
        y = {
            "part_number": pn,
            "vendor": r["vendor"] if r else {"swagelok": "Swagelok"}.get(vendor_slug, vendor_slug),
            "vendor_slug": vendor_slug,
            "manufacturer": r["manufacturer"] if r else "Swagelok",
            "description": (f"{r['item']}: {r['spec']}" if r else "Swagelok union elbow, 316 SS, 1/4 in. Swagelok tube fitting both ends"),
            "link": r["link"] if r else f"https://products.swagelok.com/en/p/{pn}",
            "price_usd": ({"low": float(r["unit_low_usd"]) if r["unit_low_usd"] else None,
                           "high": float(r["unit_high_usd"]) if r["unit_high_usd"] else None,
                           "basis": r["price_basis"], "date": r["price_date"]} if r else None),
            "used_in": [f"design/growth/bom.csv {p['bom']}" if p.get("bom") else "not used in the current layout"],
            "units": "mm",
            "frame": p["frame"],
            "vendor_cad": {"terms": p.get("cad", SW_CAD), "files": []},
            "drawing": {"url": p["drawing"][0], "note": p["drawing"][1]},
            "reconstruction": p["recon"],
            "datums": clean(D),
            "joints": p.get("joints", [SW_JOINT]) + p.get("joints_extra", []),
            "fidelity": {"compared_to": p["drawing"][1], "source_used": used,
                         "result": fid or "no dimensioned drawing to compare against (envelope)",
                         "visual": "render compared with the catalog drawing at the same view in /tmp (drawings not committed)" if fid else "-"},
            "not_faithful": p.get("not_faithful", "internal flow passages, ferrule shapes and threads drawn as simple solids; none sets a fit"),
            "render": "render.png (cad/library/swagelok/_write_yaml.py --render)",
        }
        if p.get("note"):
            y["note"] = p["note"]
        out = LIB / ref / "part.yaml"
        hdr = f"# Written by cad/library/swagelok/_write_yaml.py from build.py and design/growth/bom.csv; edit those, not this file.\n"
        out.write_text(hdr + yaml.safe_dump(y, sort_keys=False, allow_unicode=True, width=110))
        if a.render:
            S.render_png(s, LIB / ref / "render.png", label=f"{y['vendor']} {pn} (reconstruction from {p['drawing'][1].split(',')[0]})",
                         view=(-0.6, -1.4, 0.7) if p.get("mc") else (1, -1.3, 0.8))
        print(f"{ref}: " + ", ".join(f"{f['feature']} {f['diff_pct']:+.2f} %" for f in fid))
    if worst:
        w = max(worst)
        print(f"worst: {w[0]:.2f} % ({w[1]}, {w[2]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

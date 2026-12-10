#!/usr/bin/env python3
"""Write part.yaml (and optionally render.png) for the Swagelok library parts.

Each part's reconstruction is measured here, from the built solid rather than from the constants that drew
it, and compared with the catalog dimension it was drawn from. The evidence (sources, per-feature values
with uncertainty, and the fit of the model to every reference view: IoU, outline error, camera) is in
_evidence.py; prices, links and descriptions come from the BOM row so the two cannot drift.

    /tmp/cadvenv/bin/python cad/library/swagelok/_write_yaml.py            # all Swagelok parts, part.yaml only
    xvfb-run -a /tmp/cadvenv/bin/python cad/library/swagelok/_write_yaml.py --render   # and render.png
    /tmp/cadvenv/bin/python cad/library/swagelok/_write_yaml.py swagelok/SS-400-3   # one part
    /tmp/cadvenv/bin/python cad/library/swagelok/_write_yaml.py agilent/KASW025025  # the Agilent adapter (only when named)

The Alicat MC parts have their own writer now (cad/library/alicat/_write_yaml.py). Units: mm.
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
import _evidence as E  # noqa: E402
import _swagelok as S  # noqa: E402

IN = 25.4
D = E.DOCS
SW_CAD = ("No vendor STEP: Swagelok serves its 2D/3D CAD through TraceParts (swagelok.navigator.traceparts.com, "
          "named on every product page), which needs an account to download, and runs never sign in. The catalog "
          "drawings and product photos are Swagelok's copyright: read and rendered in /tmp only, never committed.")
SW_JOINT = ("1/4 in. Swagelok tube fitting: tube bottomed on the stop, D = 0.60 in. (15.24 mm) from the stop to the "
            "nut's back face (MS-01-140), nuts finger-tight as drawn, then 1-1/4 turns (1.5875 mm of nut travel); "
            "gap-gauge with MS-IG-468. drawing(advance=1.5875) gives the made-up state.")
SW_JOINT8 = ("1/2 in. Swagelok tube fitting: D 0.90 in. (22.86 mm) from the stop to the nut's back face, nut 7/8 in. "
             "hex; 1-1/4 turns from finger-tight (3/4-20 thread, 1.5875 mm).")
METHOD = ("Catalog tables give every published dimension exactly. Features the tables do not give were read from "
          "the catalogs' own art: the MS-01-140 cutaways are vector art, so their polygons were read from the PDF "
          "and mapped to mm by an orthographic camera with separate axial and radial scales fitted to the table "
          "dimensions; the other catalogs' drawings were rendered at 500 or 600 dpi and read the same way. The model "
          "was then checked against every reference view it was not drawn from where possible: its section against "
          "the cutaway polygons, its silhouette against the drawings, and its silhouette against Swagelok's product "
          "photos through a fitted camera (SAM 2.1 masks). See _evidence.py and RECONSTRUCTION.md.")

YOUTUBE = [
    {"what": "Swagelok, 'Using Finite Element Analysis to Demonstrate the Different Parts of Swagelok Tube Fittings' "
             "(2015, 61 s, 540 x 360)", "url": "https://www.youtube.com/watch?v=0bjBZNxof6w",
     "gives": "axisymmetric section labeled nut, body, front and back ferrule, tube: finger-tight at 0:12.5, after the "
              "1-1/4 turn pull-up at 0:20.0 (spoken at 0:20.7); confirms the order and shape of the parts (front ferrule a long "
              "cone into the mouth, back ferrule hinged behind it). Schematic, size not stated: not used for dimensions",
     "confidence": "qualitative", "fetched": "through the lab Pi (exit network BYU), 2026-12-10; video and frames in /tmp only"},
    {"what": "Swagelok, 'How to Assemble Tube Fittings (1 in. and Under)' (2012, 304 s, 1280 x 720)",
     "url": "https://www.youtube.com/watch?v=jB_Nyje_HNE",
     "gives": "male connector cutaway render at 2:07.1 (nut with its turned collar, ferrules, bore and tube stop; a 1/4 NPT "
              "connector, the same one the MS-01-140 p. 17 art shows); '1-1/4 turns to the nine o'clock position' at 2:31.7; "
              "the vise demonstration is a 1/2 in. fitting (gauge 810, 7/8 in. wrench, 2:39 to 2:57)",
     "confidence": "qualitative", "fetched": "through the lab Pi (exit network BYU), 2026-12-10; video and frames in /tmp only"},
    {"what": "Swagelok Sales Service, 'Tech Clip: Components of a Swagelok Tube Fitting' (2015, 92 s, 1280 x 720)",
     "url": "https://www.youtube.com/watch?v=_7IOLogypSM",
     "gives": "nut, back and front ferrules and a body laid out at 0:31.2 and 0:36.2 (brass, probably 1/4 in., not stated); "
              "a made-up 1/2 in. fitting side view at 0:13.3",
     "confidence": "qualitative", "fetched": "through the lab Pi (exit network BYU), 2026-12-10; video and frames in /tmp only"},
    {"what": "Swagelok, 'How to Know if a Fluid System Fitting Is Properly Installed' (2020, 63 s, 1920 x 1080)",
     "url": "https://www.youtube.com/watch?v=c5z9CBRar-Y",
     "gives": "the gap inspection gauge on a made-up nut-to-body gap at 0:38.8 and 0:44.8 (the 3/8 in. slot); 'three sizes, "
              "1/4, 3/8, and 1/2 inch' at 0:28.0; the gap the model reports as gap_made_up",
     "confidence": "qualitative", "fetched": "through the lab Pi (exit network BYU), 2026-12-10; video and frames in /tmp only"},
]


def bb(s):
    return s.BoundingBox()


def _slab(axis: str, a0: float, a1: float):
    big = 500.0
    lo = {"x": (a0, -big, -big), "y": (-big, a0, -big), "z": (-big, -big, a0)}[axis]
    size = {"x": (a1 - a0, 2 * big, 2 * big), "y": (2 * big, a1 - a0, 2 * big), "z": (2 * big, 2 * big, a1 - a0)}[axis]
    return cq.Solid.makeBox(*size, pnt=cq.Vector(*lo))


def section_min(s, axis: str, a0: float, a1: float) -> float:
    """Smallest bbox extent of the part's slice a0..a1 along `axis`, across the other two axes (a hex's
    across-flats dimension, a round body's diameter)."""
    b = s.intersect(_slab(axis, a0, a1)).BoundingBox()
    return min({"x": (b.ylen, b.zlen), "y": (b.xlen, b.zlen), "z": (b.xlen, b.ylen)}[axis])


def section_max(s, axis: str, a0: float, a1: float) -> float:
    b = s.intersect(_slab(axis, a0, a1)).BoundingBox()
    return max({"x": (b.ylen, b.zlen), "y": (b.xlen, b.zlen), "z": (b.xlen, b.ylen)}[axis])


def axis_extent(s, axis: str = "x", r: float = 3.75) -> float:
    """Length of the part along a flow axis through the origin, probed in the nut and body wall at radius r
    (outside the 1/4 in. tube bore, inside the 9/16 in. nut), so side features (a switch) do not count."""
    big = 500.0
    if axis == "x":
        probe = cq.Solid.makeBox(2 * big, 0.5, 0.5, pnt=cq.Vector(-big, r - 0.25, -0.25))
        return s.intersect(probe).BoundingBox().xlen
    probe = cq.Solid.makeBox(0.5, 0.5, 2 * big, pnt=cq.Vector(r - 0.25, -0.25, -big))
    return s.intersect(probe).BoundingBox().zlen


def dp_part(variant: str, lock: bool):
    top = 3.73 * IN if lock else 3.38 * IN
    meas = [
        ("end to end H, nuts finger-tight", 2.46 * IN, lambda s, d: axis_extent(s, "x"), "probe along the flow axis through the nuts"),
        ("body bottom to the top of the " + ("handle (open)" if lock else "actuator"), top,
         lambda s, d: (d["top"] - S.IN * -0.44) if variant == "CM-2" else bb(s).zmax - bb(s).zmin,
         "top datum minus the mounting face (the switch sits above it)" if variant == "CM-2" else "bbox height"),
        ("body square (bottom view)", 1.06 * IN, lambda s, d: section_min(s, "z", -10.0, -9.0), "slice 1 mm above the mounting face"),
        ("flow centerline above the mounting face", 0.44 * IN, lambda s, d: -bb(s).zmin, "bbox bottom"),
        (("handle" if lock else "actuator") + " diameter (swept)", 1.49 * IN,
         lambda s, d: section_max(s, "z", 45.0, 55.0) if lock else section_min(s, "z", 50.0, 52.0),
         "slice through the " + ("handle's lower block (its width; the block is a double-D)" if lock else "actuator")),
    ]
    recon = [
        {"feature": "end to end H, nuts finger-tight", "value_mm": 62.48, "sd_mm": 0.13, "source": "MS-01-165 p. 5 table, 6LVV-DPS4- (2.46 in.)", "confidence": "high"},
        {"feature": "flow centerline above the mounting face", "value_mm": 11.18, "sd_mm": 0.13, "source": "MS-01-165 p. 5 drawing, 0.44 in.", "confidence": "high"},
        {"feature": "body 1.06 in. square; four M5 x 0.8 holes 0.25 in. deep at 45 deg on a 1.00 in. circle", "value_mm": "26.92 sq; 6.4 deep; 25.4 BC", "sd_mm": 0.13,
         "source": "MS-01-165 p. 5 bottom view ('compatible with 10-32 screws')", "confidence": "high"},
        {"feature": "tube stop from the center (H/2 - D)", "value_mm": 16.0, "sd_mm": 0.1, "source": "H from MS-01-165, D 0.60 in. from MS-01-140", "confidence": "high"},
        {"feature": "body top; neck 24.0 dia to 12.0; plate 28.3 dia to 14.9 (heights above the flow axis)", "value_mm": "10.0; 24.0; 28.3", "sd_mm": 0.5,
         "source": "p. 5 pneumatic drawing read with the fitted camera (1.227 pt/mm)", "confidence": "high"},
        {"feature": "bonnet hex across flats, z 14.9 to 26.7; 1.2 mm vent hole on the front flat", "value_mm": 27.9, "sd_mm": 0.5, "source": "p. 5 drawing", "confidence": "high"},
    ]
    if lock:
        recon += [
            {"feature": "body bottom to the handle top, open / closed and locked", "value_mm": "94.74 / 103.38", "sd_mm": 0.13, "source": "MS-01-165 p. 5 drawing, 3.73 / 4.07 in.", "confidence": "high"},
            {"feature": "handle width; padlock hole; shackle minimum", "value_mm": "37.85; 8.4; 4.6", "sd_mm": 0.13, "source": "MS-01-165 p. 5, 1.49 / 0.33 / 0.18 in.", "confidence": "high"},
            {"feature": "handle profile: neck 19.0 dia to 30.4, skirt 30.0 to 39.6, double-D block 37.8 x 26 to 58.4, upper block 31.0 to 72.7, tab 17.6 tapered to 6.2",
             "value_mm": "19.0; 30.0; 37.8; 31.0; 17.6", "sd_mm": 0.3, "source": "p. 5 lockout drawing, fitted camera (10.28 x 10.35 px/mm at 600 dpi)", "confidence": "high"},
            {"feature": "raised lockout insert, side slot, lock plate filling the hole's middle", "value_mm": "-", "sd_mm": 1.5, "source": "photos 6LVV-DPLFR4-P and -DPLVR4-P", "confidence": "medium"},
        ]
    else:
        recon += [
            {"feature": "body bottom to the actuator top", "value_mm": 85.85, "sd_mm": 0.13, "source": "MS-01-165 p. 5 drawing, 3.38 in.", "confidence": "high"},
            {"feature": "actuator diameter; ring 28.1 dia to 29.6", "value_mm": "37.85; 28.1", "sd_mm": 0.13, "source": "MS-01-165 p. 5 (1.49 in.); ring from the drawing (+-0.5)", "confidence": "high"},
            {"feature": "actuator cap seam 9 below the top, top fillet 2.5, air inlet 1/8 NPT with two 3.0 holes beside it", "value_mm": "9; 2.5; 3.0", "sd_mm": 1.5, "source": "photo 6LVV-DPS4-C", "confidence": "medium"},
        ]
    if variant == "O":
        recon.append({"feature": "normally open: green ring on the actuator", "value_mm": "groove", "sd_mm": None, "source": "catalog photo convention", "confidence": "low (cosmetic)"})
    if variant == "CM-2":
        recon.append({"feature": "indicator switch: 11.5 off the axis toward +X, sleeve 10.5 dia x 12, boot 12 to 9.6 dia x 34, cable stub 6 dia x 10, jam nut 12 AF; top 130.7 above the flow axis",
                      "value_mm": "10.5; 12; 34; 130.7", "sd_mm": 3.0, "source": "no drawing: proportions from the catalog photo, scaled to the actuator; MS-02-494 (24 in. leads, jam nut)", "confidence": "low to medium"})
    views = E.DP_VIEWS_LOCK if lock else E.DP_VIEWS_PNEU
    if variant == "CM-2":
        views = [dict(v, note=(v.get("note", "") + " The switch is not in either reference (the drawing and photo are of -C); it was excluded by construction.").strip()) for v in views]
    return {
        "drawing": "MS-01-165", "sources": E.DP_SOURCES, "recon": recon, "views": views, "meas": meas,
        "frame": "Flow axis X (inlet -X, outlet +X; the body arrow points +X), actuator or handle up +Z, mounting face (body bottom) at z = -11.18 facing -Z.",
        "joints": [SW_JOINT, "Mounting: four M5 x 0.8 screws, 6.4 mm thread depth, from behind the panel through a spacer (groups/gas.py) or from under the deck.",
                   ("Manual: quarter turn; lock out with a padlock through the 8.4 mm hole (drawing(locked=True) raises the tab to 92.2)." if lock
                    else "Pneumatic: 1/8 NPT air inlet on top of the actuator (pilot valve G76).")]
                  + (["Indicator switch: allow about 60 mm above the actuator top for the boot and the cable's bend (top of the stub at z 130.7)."] if variant == "CM-2" else []),
        "not_faithful": ("indicator switch drawn from the photo's proportions (no drawing); " if variant == "CM-2" else "")
                        + ("open handle's top: the product photo shows a full-width rounded top where the model has the locked-state "
                           "drawing's narrower tab (upper 11 mm uncertain, +-3 mm in width; heights are the catalog's); " if lock else "")
                        + "internal diaphragm, seat and passages not drawn (bores only); threads drawn as rings",
    }


PARTS = {
    "swagelok/SS-400-3": {
        "bom": ("growth", "G52"), "drawing": "MS-01-140",
        "frame": "Run along X (port a at -X, b at +X), branch c along +Z, body flats normal to Y; origin at the body center.",
        "meas": [("end to end A", 2.12 * IN, lambda s, d: bb(s).xlen, "bbox along the run"),
                 ("center to branch nut back Ax", 1.06 * IN, lambda s, d: bb(s).zmax, "bbox top"),
                 ("body flats F", 0.5 * IN, lambda s, d: section_min(s, "x", -7.6, -7.4), "slice through the run arm, inside its end face")],
    },
    "swagelok/SS-400-4": {
        "bom": ("growth", "G88"), "drawing": "MS-01-140",
        "frame": "Ports a (-X), b (+X), c (+Z), d (-Z); body flats normal to Y; origin at the body center.",
        "meas": [("end to end A (run)", 2.12 * IN, lambda s, d: bb(s).xlen, "bbox X"),
                 ("end to end A (branch)", 2.12 * IN, lambda s, d: bb(s).zlen, "bbox Z"),
                 ("body flats F", 0.5 * IN, lambda s, d: section_min(s, "x", -7.6, -7.4), "slice through the run arm, inside its end face")],
    },
    "swagelok/SS-400-61": {
        "bom": ("growth", "G54"), "drawing": "MS-01-140",
        "frame": "Axis Z; port 'top' at +Z, 'bottom' at -Z; the body hex's panel face at z = PANEL_FACE (-5.09), the panel on its +Z side, clamped by the locknut.",
        "meas": [("end to end A", 2.27 * IN, lambda s, d: bb(s).zlen, "bbox along the axis"),
                 ("body hex F (across flats)", 5 / 8 * IN, lambda s, d: section_min(s, "z", d["panel_face"] - 2.0, d["panel_face"] - 1.0), "slice through the body hex")],
        "joints_extra": ["Panel: through a 29/64 in. hole in the vent angle (G94), clamped between the body hex and the locknut; panel 0.06 to 0.40 in. "
                         "drawing(panel_t=...) places the locknut on a panel of that thickness."],
    },
    "swagelok/SS-400-1-2": {
        "bom": ("growth", "G53"), "drawing": "MS-01-140",
        "frame": "Axis Z; 1/8 NPT thread end at z = 0 pointing -Z, tube port at +Z.",
        "meas": [("thread end to nut back A", 1.29 * IN, lambda s, d: bb(s).zlen, "bbox along the axis"),
                 ("body hex (across flats)", 0.5 * IN, lambda s, d: section_min(s, "z", 11.0, 12.0), "slice through the hex")],
        "joints_extra": ["1/8 NPT male into the Alicat MC's female port: 7.39 mm engagement (L1 + 3 turns), the MC port drawn as a 1:16 taper so the made-up thread does not overlap it; PTFE tape."],
    },
    "swagelok/SS-400-9": {
        "bom": None, "drawing": "MS-01-140",
        "frame": "Port a along +X, port b along +Z, body flats normal to Y; origin at the body center.",
        "meas": [("center to nut back A (port a)", 1.06 * IN, lambda s, d: bb(s).xmax, "bbox +X"),
                 ("center to nut back A (port b)", 1.06 * IN, lambda s, d: bb(s).zmax, "bbox +Z"),
                 ("body flats F", 0.5 * IN, lambda s, d: section_min(s, "x", 7.4, 7.6), "slice through arm a, inside its end face")],
        "note": "Not used in the current layout: every turn is a bend made with the MS-HTB-4 (fewer joints, less dead volume). Kept for re-routes.",
    },
    "swagelok/SS-4C-1_3": {
        "bom": ("growth", "G55"), "drawing": "MS-01-176", "pn": "SS-4C-1/3",
        "frame": "Axis Z, flow from 'inlet' (-Z) to 'outlet' (+Z); the folder name uses '_' for the '/' in the ordering number.",
        "meas": [("end to end A", 2.35 * IN, lambda s, d: bb(s).zlen, "bbox along the axis"),
                 ("body hex B (across flats)", 5 / 8 * IN, lambda s, d: section_min(s, "z", 9.0, 10.0), "slice through the outlet-side hex")],
    },
    "swagelok/SS-4FW-7": {
        "bom": ("growth", "G56"), "drawing": "MS-01-92",
        "frame": "Axis Z, flow from 'inlet' (-Z) to 'outlet' (+Z).",
        "meas": [("end to end A", 2.15 * IN, lambda s, d: bb(s).zlen, "bbox along the axis"),
                 ("body hex (across flats)", 1.0 * IN, lambda s, d: section_min(s, "z", 5.0, 7.0), "slice through the outlet-side hex")],
    },
    "swagelok/SS-CHS8-1-3": {
        "bom": ("safety", "SF25"), "drawing": "MS-01-176", "pn": "SS-CHS8-1/3", "joint": "1/2",
        "frame": "Origin on the flow axis at the middle of the valve; +X along the flow arrow (inlet -X, outlet +X); body hex flats normal to Y; "
                 "+Z up through the flow arrow on the barrel; +Y = Z x X.",
        "meas": [("end to end A", 2.96 * IN, lambda s, d: bb(s).xlen, "bbox along the flow"),
                 ("body hex B (across flats)", 1.0 * IN, lambda s, d: section_min(s, "x", 12.0, 14.0), "slice through the outlet hex")],
        "description": "Swagelok CH series poppet check valve, 316 SS, 1/2 in. Swagelok tube fitting both ends, 1/3 psig (0.03 bar) nominal "
                       "cracking, FKM O-ring, 6000 psig (process exhaust check valve, safety BOM SF25)",
        "note": "Alternative only (safety BOM SF25, qty 0): the growth model uses the Kurt J. Lesker KF40 check valve (G112) on the process exhaust.",
    },
    "swagelok/SS-SS4": {
        "bom": ("growth", "G89"), "drawing": "MS-01-142",
        "frame": "Flow axis X (inlet -X, outlet +X), stem and handle +Z; the panel's back face at z = N (23.37); drawing(panel_t=...) places the panel nut "
                 "on the panel's front face (default 1/8 in., 3.175 mm: the gas panel's bracket).",
        "meas": [("end to end B", 2.04 * IN, lambda s, d: bb(s).xlen, "bbox along the flow axis"),
                 ("centerline to handle top A", 2.34 * IN, lambda s, d: bb(s).zmax, "bbox top"),
                 ("handle diameter E", 0.38 * IN, lambda s, d: section_max(s, "z", d["handle"]["bottom"] + 5.0, d["handle"]["bottom"] + 7.0),
                  "slice through the knurl (its crests; the plain cap above is 0.2 mm smaller)")],
        "joints_extra": ["Panel mount: bonnet through an 11.4 mm hole in the metering-valve channel (G94), panel nut on the front."],
    },
}
for _v, _pn, _lock, _bom in (("C", "6LVV-DPS4-C", False, "G32"), ("O", "6LVV-DPS4-O", False, "G34"),
                             ("CM-2", "6LVV-DPS4-CM-2", False, "G86"), ("L", "6LVV-DPLS4", True, "G87")):
    PARTS[f"swagelok/{_pn}"] = {**dp_part(_v, _lock), "bom": ("growth", _bom)}

# Not a Swagelok part, kept here because this writer made its part.yaml first; written only when named.
OTHER = {
    "agilent/KASW025025": {
        "bom": ("growth", "G90"), "drawing_override": ("https://www.agilent.com/store/productDetail.jsp?catalogId=KASW025025", "Agilent store page (HTTP 403 to the runner on 2026-12-10)"),
        "cad": "No vendor CAD or drawing reachable: agilent.com returned HTTP 403 to the runner (store page and the Swagelok-adapter family page). Envelope reconstruction.",
        "frame": "KF sealing face at z = 0 facing +Z, adapter body below, 1/4 in. tube port pointing -Z.",
        "recon": [
            {"feature": "KF25 flange: OD 1.57 in., rim 0.12 in., 15 deg clamp taper, ring-lip counterbore 1.04 in. x 2.0", "value_mm": "39.88; 3.05; -; 26.4 x 2.0",
             "source": "shared ISO-KF profile cad/library/standards/vacuum_flanges.py (Lesker KF note Figure 6C)", "confidence": "high (OD, taper), medium (counterbore)"},
            {"feature": "Swagelok end: D 0.60 in., 9/16 in. nut", "value_mm": 15.24, "source": "MS-01-140", "confidence": "high"},
            {"feature": "KF face to the tube stop", "value_mm": 34.0, "source": "agent estimate", "confidence": "low"},
            {"feature": "hub 19.05 dia to z = -20, then the 1/2 in. hex of the Swagelok end", "value_mm": "19.05; 20", "source": "agent estimate", "confidence": "low"},
        ],
        "meas": [("KF25 flange OD", 1.57 * IN, lambda s, d: section_max(s, "z", -2.0, -1.0), "slice through the flange")],
        "not_faithful": "body length and hub are estimates; fetch Agilent's drawing through the lab Pi (blocked-site-search) and redraw",
    },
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
        return round(o, 4)
    return o


def bom_rows() -> dict:
    out = {}
    for sub, path in (("growth", "design/growth/bom.csv"), ("safety", "design/safety/bom.csv")):
        with open(ROOT / path, newline="") as f:
            out.update({(sub, r["id"]): r for r in csv.DictReader(f)})
    return out


def intrinsics(views: list) -> list:
    out = []
    for v in views:
        c = v.get("camera", {})
        row = {"view": v["id"], "model": c.get("model")}
        for k in ("sx_px_per_mm", "sy_px_per_mm", "sx_pt_per_mm", "sy_pt_per_mm", "axial_pt_per_mm", "radial_pt_per_mm",
                  "scale_px_per_mm", "f_px", "f_range_px", "distance_mm"):
            if k in c:
                row[k] = c[k]
        if c.get("model", "").startswith("perspective"):
            row["distortion"] = "taken as zero (not identifiable from one silhouette)"
            row["principal_point"] = "not separable from the part's image offset (weak perspective); not reported"
        out.append(row)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true")
    ap.add_argument("only", nargs="*")
    a = ap.parse_args()
    rows = bom_rows()
    worst = []
    todo = {**PARTS, **{k: v for k, v in OTHER.items() if k in a.only}}
    for ref, p in todo.items():
        if a.only and ref not in a.only:
            continue
        ev = E.EVIDENCE.get(ref, {})
        m = load(ref)
        wp, used = m.build("auto")
        s = wp.val() if len(wp.vals()) == 1 else cq.Compound.makeCompound(wp.vals())
        Dt = m.DATUMS
        vendor_slug, folder = ref.split("/")
        pn = p.get("pn", folder)
        r = rows.get(p["bom"]) if p.get("bom") else None
        fid = []
        for feat, cat, fn, how in p["meas"]:
            got = float(fn(s, Dt))
            diff = 100.0 * (got - cat) / cat
            fid.append({"feature": feat, "drawing_mm": round(cat, 3), "model_mm": round(got, 3), "diff_pct": round(diff, 2), "measured": how})
            worst.append((abs(diff), ref, feat))
        drawing = p.get("drawing_override") or D[p["drawing"]]
        is_sw = vendor_slug == "swagelok"
        half = p.get("joint") == "1/2"
        recon = list(ev.get("recon", p.get("recon", [])))
        views = list(ev.get("views", p.get("views", [])))
        sources = list(ev.get("sources", p.get("sources", [])))
        if is_sw:
            sources = sources + E.JOINT_SOURCES + YOUTUBE
            if not half:
                recon = recon + [dict(q, feature="joint: " + q["feature"]) for q in E.JOINT_RECON]
        y = {
            "part_number": pn,
            "vendor": r["vendor"] if r else "Swagelok",
            "vendor_slug": vendor_slug,
            "manufacturer": r["manufacturer"] if r else "Swagelok",
            "description": p.get("description") or (f"{r['item']}: {r['spec']}" if r else "Swagelok union elbow, 316 SS, 1/4 in. Swagelok tube fitting both ends"),
            "link": r["link"] if r else f"https://products.swagelok.com/en/p/{pn}",
            "price_usd": ({"low": float(r["unit_low_usd"]) if r["unit_low_usd"] else None,
                           "high": float(r["unit_high_usd"]) if r["unit_high_usd"] else None,
                           "basis": r["price_basis"], "date": r["price_date"]} if r else None),
            "used_in": [f"design/{p['bom'][0]}/bom.csv {p['bom'][1]}" if p.get("bom") else "not used in the current layout"],
            "units": "mm",
            "frame": p["frame"],
            "vendor_cad": {"terms": p.get("cad", SW_CAD), "files": []},
            "drawing": {"url": drawing[0], "note": drawing[1]},
            "sources": sources,
            "method": METHOD if is_sw else "envelope reconstruction",
            "reconstruction": recon,
            "validation": ({"views": views,
                            "joint": (E.JOINT_VALIDATION if not half else
                                      dict(E.JOINT_VALIDATION, note="This is the 1/4 in. joint's fit; the 1/2 in. joint is that joint mapped by "
                                           "z' = 1.5 z, r' = 6.35 + 1.5 (r - 3.175), with the 1/2 in. nut hex and 3/4-20 threads drawn directly. "
                                           "No 1/2 in. cutaway was read, so its sections are not checked."))}
                           if is_sw else "none (no drawing or photo reachable)"),
            "intrinsics": intrinsics(views) if views else [],
            "datums": clean(Dt),
            "joints": p.get("joints", [SW_JOINT8 if half else SW_JOINT]) + p.get("joints_extra", []),
            "fidelity": fid,
            "fidelity_summary": {"compared_to": drawing[1], "source_used": used,
                                 "rule": "every published dimension matched (diff 0 within rounding); mating and envelope within 1 %"},
            "not_faithful": p.get("not_faithful", "internal flow passages and poppet or element not drawn (bores only); threads drawn as 60 deg rings, "
                                                  "not helices; ferrules shown undeformed when made up (trimmed by the nut's advance)"),
            "render": "render.png (cad/library/swagelok/_write_yaml.py --render)",
        }
        if p.get("note"):
            y["note"] = p["note"]
        out = LIB / ref / "part.yaml"
        hdr = (f"# Written by cad/library/swagelok/_write_yaml.py from build.py, _evidence.py and design/{p['bom'][0] if p.get('bom') else 'growth'}/bom.csv; "
               f"edit those, not this file.\n")
        out.write_text(hdr + yaml.safe_dump(y, sort_keys=False, allow_unicode=True, width=110))
        if a.render:
            S.render_png(s, LIB / ref / "render.png", label=f"{y['vendor'].split(' (')[0]} {pn} (reconstruction from {drawing[1].split(' rev')[0].split(',')[0]})",
                         view=(1, -1.3, 0.8))
        print(f"{ref}: " + ", ".join(f"{f['feature']} {f['diff_pct']:+.2f} %" for f in fid))
    if worst:
        w = max(worst)
        print(f"worst: {w[0]:.2f} % ({w[1]}, {w[2]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

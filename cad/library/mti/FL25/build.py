#!/usr/bin/env python3
"""MTI FL25 vacuum sealing assembly for 1 in. (25 to 26 mm OD) tubes: the flange pair that ships with the
OTF-1200X-S 1 in. option (spares in this design; the growth module has its own seals).

A reconstruction from MTI's two dimensioned drawings on the FL25 page (25fl-dimensions.jpg: the KF25 side;
25fl-dimension2.jpg: the barb side); see part.yaml. Units: mm.

Frame: origin on the tube axis at the open (inboard) end of the inner flange's sleeve, where the tube enters;
+X points outboard, away from the furnace; +Z up. The tube end stops against the outer flange's inboard face.

    build(source="auto", variant="kf")       -> (cadquery.Workplane, "drawing")
    parts(variant="kf", accessories=False)   -> {name: (Workplane, color, material)}
                                                accessories: False, True (the variant's usual set), "gauge"
                                                (tee block, gauge up, needle valve down) or "valve" (block,
                                                needle valve up)
    DATUMS / datums(variant)                 -> tube seat, sleeve bore, ports

    python build.py --variant kf --step /tmp/fl25kf.step
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent

# ---- dimensions read off MTI's drawings (high confidence unless noted)
OUTER_FLANGE_D = 59.5     # both drawings: outer flange and inner flange ring OD
SLEEVE_OD = 40.0          # inner flange sleeve OD
SLEEVE_BORE = 27.5        # sleeve bore (tube 25.5 max + O-rings)
TUBE_OD_MAX = 25.5        # drawing: the 1 in. tube drawn at 25.5
ORING_CS = 3.5            # silicone O-ring cross-section: scaled from the drawing (medium)
SCREW = "M6x20"           # 3 hex screws (drawing callout)
SCREW_L = 20.0            # length under the head (the callout's "x 20"; was drawn 16.5 to 2 mm into the ring, issue 48)
SCREW_BC = 50.0           # bolt circle: scaled from the drawing, between the 40 sleeve and the 59.5 rim (medium)
# KF25 side (drawing 1): overall 158, KF end to the flange joint 127, inner flange 28.5, side port 40 from the KF end
KF_OVERALL = 158.0
KF_TO_JOINT = 127.0
KF_INNER = 28.5
KF_PORT_FROM_KF_END = 40.0
KF_FLANGE_D = 40.0        # ISO KF25 flange OD (standard)
KF_LIP_T = 6.0            # KF flange collar length (ISO-KF: about 5 to 6 mm, medium)
KF_BODY_OD = 25.4         # body tube: drawn as about 1 in. OD (medium)
KF_BODY_ID = 22.0
# barb side (drawing 2): sleeve 23.5 from the joint, barb 47 from the outer flange's outer face, bore 6, hub 14
BARB_INNER = 23.5
BARB_LEN = 47.0
BARB_BORE = 6.0
BARB_HUB_D = 14.0
FLANGE_T = 8.0            # outer flange disc and inner flange ring thickness: scaled from the drawings (medium)
JOINT_GAP = 2.5           # 158 - 127 - 28.5: the gap left between the outer flange and the inner ring


def _cyl(r, x0, x1, y=0.0, z=0.0):
    return cq.Workplane("YZ", origin=(x0, y, z)).circle(r).extrude(x1 - x0)


def _tube(ro, ri, x0, x1):
    return cq.Workplane("YZ", origin=(x0, 0, 0)).circle(ro).circle(ri).extrude(x1 - x0)


def _barb(x0, length, axis="x", at=(0.0, 0.0, 0.0)):
    """1/4 in. hose barb: hub 14 mm, three ridges, bore 6 mm; built along +X from x0, then rotated if needed."""
    hub_L = 0.42 * length
    b = _tube(BARB_HUB_D / 2, BARB_BORE / 2, x0, x0 + hub_L)
    b = b.union(_tube(4.6, BARB_BORE / 2, x0 + hub_L, x0 + length))
    for k in range(3):                       # barb ridges (cones drawn as short rings)
        xr = x0 + hub_L + 6.0 + k * (length - hub_L - 8.0) / 3
        b = b.union(_tube(5.6, BARB_BORE / 2, xr, xr + 3.0))
    if axis == "-z":
        b = b.rotate((0, 0, 0), (0, 1, 0), 90)   # +X -> -Z
    return b.translate(at)


def parts(variant: str = "kf", accessories: bool = False) -> dict:
    """{name: (Workplane, color, material)} in the FL25 frame."""
    if variant not in ("kf", "barb"):
        raise ValueError(variant)
    out = {}
    sleeve_L = (KF_INNER if variant == "kf" else BARB_INNER) - FLANGE_T
    x_ring0, x_ring1 = sleeve_L, sleeve_L + FLANGE_T              # inner flange ring
    x_of0 = x_ring1 + JOINT_GAP                                     # outer flange disc
    x_of1 = x_of0 + FLANGE_T
    # inner flange: sleeve (OD 40, bore 27.5) with its ring (OD 59.5) and 3 tapped holes; bore steps to the tube seat
    inner = _tube(SLEEVE_OD / 2, SLEEVE_BORE / 2, 0.0, x_ring0)
    inner = inner.union(_tube(OUTER_FLANGE_D / 2, SLEEVE_BORE / 2, x_ring0, x_ring1))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        inner = inner.cut(_cyl(3.2, x_ring0 - 1, x_ring1 + 1, SCREW_BC / 2 * math.cos(a), SCREW_BC / 2 * math.sin(a)))
    out["inner_flange"] = (inner, "#c9ced3", "stainless steel 304")
    # two silicone O-rings and the stainless spacer ring between them, inside the sleeve (drawing)
    for k, xc in enumerate((0.28 * sleeve_L, 0.78 * sleeve_L)):
        o = cq.Solid.makeTorus((TUBE_OD_MAX + ORING_CS) / 2, ORING_CS / 2, cq.Vector(xc, 0, 0), cq.Vector(1, 0, 0))
        out[f"o_ring_{k + 1}"] = (cq.Workplane(o), "#b33a2a", "silicone (300 C max)")
    out["ss_ring"] = (_tube(SLEEVE_BORE / 2 - 0.1, TUBE_OD_MAX / 2 + 0.25, 0.28 * sleeve_L + ORING_CS / 2 + 0.3,
                            0.78 * sleeve_L - ORING_CS / 2 - 0.3), "#9aa3ab", "stainless steel")
    # outer flange disc with 3 clearance holes; the tube end stops on its inboard face
    of = _cyl(OUTER_FLANGE_D / 2, x_of0, x_of1)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        of = of.cut(_cyl(3.3, x_of0 - 1, x_of1 + 1, SCREW_BC / 2 * math.cos(a), SCREW_BC / 2 * math.sin(a)))
    if variant == "kf":
        x_kf = x_ring1 + JOINT_GAP + (KF_TO_JOINT)                    # KF flange face (outboard end)
        of = of.cut(_cyl(KF_BODY_ID / 2, x_of0 - 1, x_of1 + 1))
        body = _tube(KF_BODY_OD / 2, KF_BODY_ID / 2, x_of1, x_kf - KF_LIP_T)
        kf = _tube(KF_FLANGE_D / 2, KF_BODY_ID / 2, x_kf - KF_LIP_T, x_kf)
        # tapered back of the KF collar (ISO-KF clamp bevel)
        cone = cq.Workplane(cq.Solid.makeCone(KF_FLANGE_D / 2, KF_BODY_OD / 2, 3.0, cq.Vector(x_kf - KF_LIP_T, 0, 0),
                                              cq.Vector(-1, 0, 0)))
        body = body.union(kf).union(cone.cut(_cyl(KF_BODY_ID / 2, x_kf - KF_LIP_T - 4, x_kf)))
        x_port = x_kf - KF_PORT_FROM_KF_END
        body = body.cut(_cyl(BARB_BORE / 2, 0, 14).rotate((0, 0, 0), (0, 1, 0), 90).translate((x_port, 0, 0)))
        out["outer_flange"] = (of.union(body), "#c9ced3", "stainless steel 304")
        out["side_barb"] = (_barb(KF_BODY_OD / 2 - 1.0, 45.0, axis="-z", at=(x_port, 0, 0)), "#c9ced3", "stainless barb, 1/4 in. hose")
        tip = x_kf
    else:
        of = of.cut(_cyl(BARB_BORE / 2, x_of0 - 1, x_of1 + 1))
        out["outer_flange"] = (of, "#c9ced3", "stainless steel 304")
        out["axial_barb"] = (_barb(x_of1, BARB_LEN), "#c9ced3", "stainless barb, 1/4 in. hose")
        tip = x_of1 + BARB_LEN
    # three M6 x 20 hex-socket screws from the outer side, heads on the outer flange
    for k in range(3):
        a = math.radians(90 + 120 * k)
        y, z = SCREW_BC / 2 * math.cos(a), SCREW_BC / 2 * math.sin(a)
        scr = _cyl(5.0, x_of1, x_of1 + 6.0, y, z).union(_cyl(3.0, x_of1 - SCREW_L, x_of1, y, z))
        scr = scr.cut(cq.Workplane("YZ", origin=(x_of1 + 2.5, y, z)).polygon(6, 5.8).extrude(4.0))
        out[f"screw_{k + 1}"] = (scr, "#3b3f44", "M6 x 20 socket head, steel")
    if accessories:
        layout = accessories if isinstance(accessories, str) else ("gauge" if variant == "barb" else "valve")
        out.update(_accessories(layout, tip))
    return out


def _accessories(layout: str, tip: float) -> dict:
    """The shipped gauge and needle valves on a block at the port (FL25 product photo; positions and sizes low
    confidence). layout "gauge": tee block, gauge up, needle valve down; "valve": block with a needle valve up."""
    if layout not in ("gauge", "valve"):
        raise ValueError(layout)
    out = {}
    blk = cq.Workplane("XY").box(22, 22, 22).translate((tip + 30.0, 0, 0))
    stem = _tube(5.0, 2.0, tip, tip + 19.0)
    if layout == "gauge":    # one end as shipped: tee block, gauge up, needle valve down
        gauge_stem = cq.Workplane("XY", origin=(tip + 30.0, 0, 11)).circle(5.0).extrude(28)
        dial = cq.Workplane("XZ", origin=(tip + 30.0, 0, 11 + 28 + 33)).circle(33.0).extrude(-27).translate((0, 13.5, 0))
        valve = cq.Workplane("XY", origin=(tip + 30.0, 0, -11)).circle(7.0).extrude(-34)
        handle = cq.Workplane("YZ", origin=(tip + 30.0 - 25, 0, -11 - 40)).circle(4.0).extrude(50)
        out["tee_block"] = (blk.union(stem), "#c9ced3", "316 stainless block")
        out["gauge"] = (gauge_stem.union(dial), "#e8e8e8", "dial gauge -0.1 to 0.15 MPa")
        out["needle_valve"] = (valve.union(handle), "#c9ced3", "needle valve with T-handle")
    else:                    # the other end: block with a needle valve up
        valve = cq.Workplane("XY", origin=(tip + 30.0, 0, 11)).circle(7.0).extrude(34)
        handle = cq.Workplane("YZ", origin=(tip + 30.0 - 25, 0, 11 + 40)).circle(4.0).extrude(50)
        out["valve_block"] = (blk.union(stem), "#c9ced3", "316 stainless block")
        out["needle_valve"] = (valve.union(handle), "#c9ced3", "needle valve with T-handle")
    return out


def datums(variant: str = "kf") -> dict:
    sleeve_L = (KF_INNER if variant == "kf" else BARB_INNER) - FLANGE_T
    seat = sleeve_L + FLANGE_T + JOINT_GAP
    return {
        "axis": {"point": (0.0, 0.0, 0.0), "direction": (1.0, 0.0, 0.0)},
        "sleeve_open_end": {"point": (0.0, 0.0, 0.0), "normal": (-1.0, 0.0, 0.0), "bore_d": SLEEVE_BORE},
        "tube_seat": {"point": (seat, 0.0, 0.0), "note": "tube end stops on the outer flange's inboard face"},
        "tube_od_range": (25.0, 26.0),
        "overall_length": KF_OVERALL if variant == "kf" else BARB_INNER + JOINT_GAP + FLANGE_T + BARB_LEN,
        "port": ({"type": "ISO-KF25", "face_x": KF_OVERALL, "side_barb_x": KF_OVERALL - KF_PORT_FROM_KF_END} if variant == "kf"
                 else {"type": "1/4 in. hose barb", "tip_x": seat + FLANGE_T + BARB_LEN}),
    }


DATUMS = {"kf": datums("kf"), "barb": datums("barb")}


def build(source: str = "auto", variant: str = "kf", accessories: bool = False):
    if source not in ("auto", "vendor", "drawing"):
        raise ValueError(source)
    if source == "vendor":
        raise FileNotFoundError("MTI publishes no CAD for the FL25; use the reconstruction")
    ps = parts(variant, accessories)
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([v[0].val() for v in ps.values()])]), "drawing"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="kf", choices=("kf", "barb"))
    ap.add_argument("--accessories", nargs="?", const=True, default=False, choices=(True, "gauge", "valve"),
                    help="add the shipped gauge and valves; optionally the layout")
    ap.add_argument("--step", type=Path)
    a = ap.parse_args()
    wp, _ = build(variant=a.variant, accessories=a.accessories)
    bb = wp.val().BoundingBox()
    print(f"FL25 {a.variant}: x {bb.xmin:.1f}..{bb.xmax:.1f} (length {bb.xlen:.1f}), diameter {bb.zlen:.1f} mm")
    if a.step:
        cq.exporters.export(wp, str(a.step))

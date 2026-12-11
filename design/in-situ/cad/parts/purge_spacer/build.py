"""CF purge spacer (drawn part, C11): a double knife-edge ConFlat spacer that goes between a port flange
and its viewport and blows argon across the viewport's bore so growth gas and soot stay off the window.

Each side takes a standard copper gasket and its own flange's bolts: the spacer's holes are blind
tapped from each face, rotated half a pitch between the faces, so one stock bolt set per side does the
job (Lesker sells only 1-3/8 in. 1/4-28 bolt sets for 2.75 in. CF; checked 2026-12-10). Gas enters
through a 1/4 in. OD 316 tube stub (orbital-welded, for a Swagelok SS-400-6 union) to a radial
2.0 mm passage that feeds a groove cut in the bore next to the viewport face, so the gas leaves
all around the circumference and flows back into the chamber.

Part frame: +Z along the port axis toward the viewport (air side); origin at the center of the
port-side seal face; viewport-side seal face at z = T. Variants: "275" (2.75 in., for the cold-wall
placeholder's VPZL-275Q ports) and "450" (4.5 in., for the growth cross's G17 viewport; proposal
only). 304L, agent-proposed design. Both knife-edge faces are Kurt J. Lesker's fixed-flange knife and
recess (cad/library/kurt-j-lesker/_cf.py, reconstruction 11: tip 0.660 below the face, outer flank 20 deg
from the face, inner flank 20 deg from the axis), so a VZCUA38 gasket crushes as in Lesker's own joints.
A made-up joint has zero face gap (Lesker: tighten until the faces meet); HAND_TIGHT_GAP is the gap with
the knives just touching a free gasket.
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIBDIR = HERE.parents[4] / "cad" / "library"
sys.path.insert(0, str(LIBDIR))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

_s = importlib.util.spec_from_file_location("insitu_lesker_cf", LIBDIR / "kurt-j-lesker" / "_cf.py")
CF = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CF)

VARIANTS = {
    # od, id, bc, n holes per face, tap drill, tap depth, flange t (mating), bolt length, CF size, thickness
    "275": dict(od=69.85, id=38.0, bc=58.72, n=6, tap=5.41, major=6.35, depth=23.0, mate_t=12.7, bolt=34.93,
                size="DN40CF", t=25.4, thread="1/4-28 UNF"),
    "450": dict(od=114.3, id=63.5, bc=92.08, n=8, tap=6.53, major=7.94, depth=16.0, mate_t=17.5, bolt=31.75,
                size="DN63CF", t=25.4, thread="5/16-24 UNF"),
}
JOINT_GAP = CF.MADE_UP_GAP                     # made-up joint: the faces meet
HAND_TIGHT_GAP = {v: CF.joint(d["size"])["hand_tight_gap"] for v, d in VARIANTS.items()}   # 0.711 with a 2.032 gasket
TUBE_OD, TUBE_ID, TUBE_L, PASSAGE_D = 6.35, 4.57, 30.0, 2.0
GROOVE_W, GROOVE_DEPTH = 3.0, 1.5


def knife_of(v: str = "275") -> dict:
    """The knife-edge face geometry on both faces (Lesker fixed flange of this size, from _cf.py)."""
    return CF.knife(VARIANTS[v]["size"])


def datums(v: str = "275") -> dict:
    d = VARIANTS[v]
    return {
        "port_seal_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "holes": f"{d['n']} x {d['thread']} blind, {d['depth']} deep, first at 0 deg",
                           "joint_gap": JOINT_GAP, "hand_tight_gap": HAND_TIGHT_GAP[v], "knife": "kurt-j-lesker fixed " + d["size"]},
        "viewport_seal_face": {"origin": (0.0, 0.0, d["t"]), "normal": (0.0, 0.0, 1.0),
                               "holes": f"{d['n']} x {d['thread']} blind, {d['depth']} deep, first at {180 / d['n']:.1f} deg", "joint_gap": JOINT_GAP,
                               "hand_tight_gap": HAND_TIGHT_GAP[v], "knife": "kurt-j-lesker fixed " + d["size"]},
        "gas_inlet": {"origin": tuple(round(c, 3) for c in _inlet_xy(d)) + (d["t"] / 2,), "normal": (math.cos(_inlet_ang(d)), math.sin(_inlet_ang(d)), 0.0),
                      "note": "1/4 in. OD tube stub end"},
    }


def _inlet_ang(d: dict) -> float:
    return math.radians(90.0 / d["n"])          # midway between a port-side hole and the next viewport-side hole


def _inlet_xy(d: dict) -> tuple[float, float]:
    r = d["od"] / 2 + TUBE_L
    return r * math.cos(_inlet_ang(d)), r * math.sin(_inlet_ang(d))


def drawing(v: str = "275", bore: float | None = None):
    d = dict(VARIANTS[v])
    if bore:
        d["id"] = bore
    t = d["t"]
    k = knife_of(v)
    body = L.ring(d["od"] / 2, d["id"] / 2, 0.0, t)
    cutter = CF.recess_cutter(k, d["id"] / 2)                       # flange frame: face at z = 0, body toward -z
    body = body.cut(cutter.translate((0, 0, t))).cut(CF.flip(cutter, 0.0))   # viewport face (+z), port face (-z)
    for x, y in L.bolt_circle(d["n"], d["bc"], 0.0):                                  # port side
        body = body.cut(L.cyl(d["major"] / 2 + 0.01, -1.0, d["depth"], x, y))   # drawn at the major dia
    for x, y in L.bolt_circle(d["n"], d["bc"], 180.0 / d["n"]):                       # viewport side
        body = body.cut(L.cyl(d["major"] / 2 + 0.01, t - d["depth"], t + 1.0, x, y))
    zg = t - k["floor_z"] - 2.5 - GROOVE_W / 2                                       # groove next to the viewport face
    body = body.cut(L.ring(d["id"] / 2 + GROOVE_DEPTH, d["id"] / 2 - 1.0, zg - GROOVE_W / 2, zg + GROOVE_W / 2))
    a = math.degrees(_inlet_ang(d))
    passage = cq.Workplane("YZ").circle(PASSAGE_D / 2).extrude(d["od"] / 2 + 1.0).translate((0, 0, zg))
    body = body.cut(passage.rotate((0, 0, 0), (0, 0, 1), a))
    tube = (cq.Workplane("YZ").circle(TUBE_OD / 2).circle(TUBE_ID / 2).extrude(TUBE_L + 1.0)
            .translate((d["od"] / 2 - 1.0, 0, zg)).rotate((0, 0, 0), (0, 0, 1), a))
    return body.union(tube)


def build(source: str = "drawing", variant: str = "275", bore: float | None = None):
    return drawing(variant, bore), "drawing"


if __name__ == "__main__":
    for v in VARIANTS:
        s = drawing(v).val()
        bb = s.BoundingBox()
        print(f"purge_spacer {v}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm, {s.Volume():.0f} mm3, {s.Volume() * 7.9e-3:.0f} g (304L)")

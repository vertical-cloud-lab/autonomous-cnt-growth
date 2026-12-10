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
only). 304L, agent-proposed design; knife-edge geometry per ConFlat practice.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "cad" / "library"))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

VARIANTS = {
    # od, id, bc, n holes per face, tap drill, tap depth, flange t (mating), bolt length, gasket recess, knife d, thickness
    "275": dict(od=69.85, id=38.0, bc=58.72, n=6, tap=5.41, major=6.35, depth=23.0, mate_t=12.7, bolt=34.93,
                recess=48.4, knife=41.9, t=25.4, thread="1/4-28 UNF"),
    "450": dict(od=114.3, id=63.5, bc=92.08, n=8, tap=6.53, major=7.94, depth=16.0, mate_t=17.5, bolt=31.75,
                recess=82.8, knife=77.0, t=25.4, thread="5/16-24 UNF"),
}
RECESS_H, KNIFE_H, JOINT_GAP = 1.0, 0.25, 0.55
TUBE_OD, TUBE_ID, TUBE_L, PASSAGE_D = 6.35, 4.57, 30.0, 2.0
GROOVE_W, GROOVE_DEPTH = 3.0, 1.5


def datums(v: str = "275") -> dict:
    d = VARIANTS[v]
    return {
        "port_seal_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "holes": f"{d['n']} x {d['thread']} blind, {d['depth']} deep, first at 0 deg",
                           "joint_gap": JOINT_GAP},
        "viewport_seal_face": {"origin": (0.0, 0.0, d["t"]), "normal": (0.0, 0.0, 1.0),
                               "holes": f"{d['n']} x {d['thread']} blind, {d['depth']} deep, first at {180 / d['n']:.1f} deg", "joint_gap": JOINT_GAP},
        "gas_inlet": {"origin": tuple(round(c, 3) for c in _inlet_xy(d)) + (d["t"] / 2,), "normal": (math.cos(_inlet_ang(d)), math.sin(_inlet_ang(d)), 0.0),
                      "note": "1/4 in. OD tube stub end"},
    }


def _inlet_ang(d: dict) -> float:
    return math.radians(90.0 / d["n"])          # midway between a port-side hole and the next viewport-side hole


def _inlet_xy(d: dict) -> tuple[float, float]:
    r = d["od"] / 2 + TUBE_L
    return r * math.cos(_inlet_ang(d)), r * math.sin(_inlet_ang(d))


def knife(d: dict, z_face: float, sign: int) -> cq.Workplane:
    """Knife-edge ring at the bottom of a gasket recess; sign +1 for the face at z = 0, -1 for z = t."""
    zf = z_face + sign * RECESS_H
    return L.revolve_profile([(d["knife"] / 2, zf), (d["knife"] / 2 + 1.0, zf), (d["knife"] / 2, zf - sign * KNIFE_H)])


def drawing(v: str = "275", bore: float | None = None):
    d = dict(VARIANTS[v])
    if bore:
        d["id"] = bore
    t = d["t"]
    body = L.ring(d["od"] / 2, d["id"] / 2, 0.0, t)
    body = body.cut(L.cyl(d["recess"] / 2, -1.0, RECESS_H)).cut(L.cyl(d["recess"] / 2, t - RECESS_H, t + 1.0))
    body = body.union(knife(d, 0.0, +1)).union(knife(d, t, -1))
    for x, y in L.bolt_circle(d["n"], d["bc"], 0.0):                                  # port side
        body = body.cut(L.cyl(d["major"] / 2 + 0.01, -1.0, d["depth"], x, y))   # drawn at the major dia
    for x, y in L.bolt_circle(d["n"], d["bc"], 180.0 / d["n"]):                       # viewport side
        body = body.cut(L.cyl(d["major"] / 2 + 0.01, t - d["depth"], t + 1.0, x, y))
    zg = t - RECESS_H - 2.5 - GROOVE_W / 2                                           # groove next to the viewport face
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

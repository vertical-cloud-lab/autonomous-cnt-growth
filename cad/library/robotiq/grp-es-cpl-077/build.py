#!/usr/bin/env python3
"""Robotiq GRP-ES-CPL-077, the UR e-Series end-effector coupling for wrists with the female tool connector
(UR12e and later), part of the HND-ES-UR-KIT Hand-E kit.

Part frame = the UR tool flange frame (tool0): origin at the center of the ISO 9409-1-50-4-M6 face, +Z out of
the flange toward the tool, -Y toward the wrist's tool connector and the flange's Ø6 pin hole (0, -25). The
coupling's Ø63 x 3.0 recess sits over the flange boss, so its robot-side rim is at z = -3.0, its gripper seat
(the Ø71 F8 bore floor) at z = 11.0 and its gripper-side face at z = 13.9.

    build(source="auto")  -> (cadquery.Workplane, "vendor" | "drawing")
    screws()              -> the four M6 low-head cap screws into the flange, as solids (kit hardware)

Reconstruction from Robotiq's Hand-E manual (rev. 2026-07-12) Fig. 5-5: Ø75 x 16.9, Ø71 F8 bore 2.9 deep,
4 x Ø6.4 with Ø11.4 counterbores 7.5 deep on P.C.D. Ø50 at 45°, one Ø6 dowel; the robot-side Ø63 x 3.0 recess,
the gripper-side M5 pattern (54 x 32), the Ø4 dowel at 30.5 and the wrist plug come from Robotiq's STEP (cached,
not committed: no redistribution grant). Units mm.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

C = dict(
    od=75.0, rim_z=-3.0, top_z=13.9,           # 16.9 thick (Fig. 5-5); rim 3.0 below the flange face (STEP)
    robot_recess_d=63.0, robot_recess=3.0,     # over the UR flange's Ø63 boss (STEP)
    seat_d=71.0, seat_z=11.0,                  # Ø71 F8 bore, 2.9 deep (Fig. 5-5)
    pcd=50.0, hole_d=6.4, cbore_d=11.4, cbore=7.5,   # 4 x M6 low-head SHCS into the flange (Fig. 5-5)
    flange_pin=(0.0, -25.0), flange_pin_d=6.0,       # ISO 9409 Ø6 dowel (Fig. 5-5, STEP)
    m5=[(27.0, 16.0), (27.0, -16.0), (-27.0, 16.0), (-27.0, -16.0)], m5_drill=4.2, m5_depth=8.0,  # STEP
    grip_pin=(30.5, 0.0), grip_pin_d=4.0,            # Hand-E Ø4 N7 dowel (drawing D-A01, STEP)
    plug_x=(-6.5, 7.5), plug_y=(-48.6, -44.5), plug_z=(-31.3, -3.0),   # wrist plug housing (STEP extents)
    plug_axis_z=-25.3, plug_d=8.0, plug_r=(28.5, 45.9),                # radial M8 plug into the wrist (STEP)
)
DATUMS = {
    "robot_flange": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
                     "mates": "universal-robots/ur12e-1300 tool_flange (ISO 9409-1-50-4-M6, Ø6 pin at (0, -25))"},
    "gripper_seat": {"origin": (0.0, 0.0, C["seat_z"]), "normal": (0.0, 0.0, 1.0), "diameter": C["seat_d"],
                     "mates": "robotiq/hnd-grp base (Ø71 h8 pilot), 4 x M5 at (+/-27, +/-16), Ø4 pin at (30.5, 0)"},
    "wrist_plug": {"origin": (0.5, -45.9, C["plug_axis_z"]), "normal": (0.0, 1.0, 0.0),
                   "mates": "UR e-Series female tool connector (radial, into the wrist)"},
}


def bolt_points():
    r = C["pcd"] / 2
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]


def drawing() -> cq.Workplane:
    h = C["top_z"] - C["rim_z"]
    s = cq.Workplane("XY").circle(C["od"] / 2).extrude(h).translate((0, 0, C["rim_z"]))
    s = s.edges(">Z or <Z").chamfer(0.5)
    s = s.cut(L.cyl(C["robot_recess_d"] / 2, C["rim_z"] - 1, 0.0))
    s = s.cut(L.cyl(C["seat_d"] / 2, C["seat_z"], C["top_z"] + 1))
    cb_floor = C["seat_z"] - C["cbore"]
    for x, y in bolt_points():
        s = s.cut(L.cyl(C["hole_d"] / 2, C["rim_z"] - 1, C["seat_z"], x, y))
        s = s.cut(L.cyl(C["cbore_d"] / 2, cb_floor, C["seat_z"] + 0.1, x, y))
    s = s.cut(L.cyl(C["flange_pin_d"] / 2, -1.0, 6.0, *C["flange_pin"]))
    for x, y in C["m5"]:
        s = s.cut(L.cyl(C["m5_drill"] / 2, C["seat_z"] - C["m5_depth"], C["seat_z"] + 0.1, x, y))
    s = s.cut(L.cyl(C["grip_pin_d"] / 2, C["seat_z"] - 6.0, C["seat_z"] + 0.1, *C["grip_pin"]))
    plug = L.box(C["plug_x"][0], C["plug_x"][1], C["plug_y"][0], C["plug_y"][1], C["plug_z"][0], C["plug_z"][1] + 3.0)
    plug = plug.union(L.box(C["plug_x"][0], C["plug_x"][1], C["plug_y"][0], -36.0, C["rim_z"] - 0.0, 4.0))
    pin = (cq.Workplane("XZ").center(0.5, C["plug_axis_z"]).circle(C["plug_d"] / 2)
           .extrude(-(C["plug_r"][1] - C["plug_r"][0])).translate((0, -C["plug_r"][1], 0)))
    return s.union(plug).union(pin)


def screws() -> cq.Workplane:
    """4 x M6 x 10 low-head socket cap screws (DIN 7984 head Ø10 x 4), heads on the counterbore floors."""
    out = cq.Workplane("XY")
    floor = C["seat_z"] - C["cbore"]
    for x, y in bolt_points():
        out = out.union(L.cyl(5.0, floor, floor + 4.0, x, y)).union(L.cyl(3.0, floor - 10.0, floor, x, y))
    return out


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(v, 2) for v in L.bbox_dims(wp)])

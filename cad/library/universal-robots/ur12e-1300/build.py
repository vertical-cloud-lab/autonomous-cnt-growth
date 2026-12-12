#!/usr/bin/env python3
"""UR12e-1300 arm (Universal Robots): its two mating interfaces as CadQuery solids, and UR's own link meshes.

    build("flange")   wrist 3 with the ISO 9409-1-50-4-M6 tool flange, reconstructed from UR's drawing
    build("base")     the base with its mounting face and hole pattern, reconstructed from UR's drawing
    build("drawing")  both in one shape for the library's checks: the flange in tool0, the base coaxial below it
                      with its mounting face at z = -200 (DRAWING_BASE_Z); part.yaml dimension_checks measure this
    link_mesh(name)   UR's ROS 2 description mesh for one link (BSD-3-Clause), fetched once into
                      cad/vendor-cache/ with its SHA-256; None when offline (CAD_OFFLINE=1 or no network)

Units mm. Frames:
  flange  = UR's tool0: origin at the center of the flange face, +z out of the flange. The pin hole and the
            tool connector (Lumberg RKMW 8-354) sit toward -y; UR's wrist-3 mesh puts the connector at -90 deg
            in tool0, 35.67 mm behind the face (drawing: 35.65).
  base    = origin at the center of the mounting face, +z up. The pin hole and slot sit 10 mm toward -y.
            Their rotation about z relative to UR's base_link is not on the drawing (unconfirmed).

Every number is in part.yaml with its source and confidence. The UR12e is the UR10e renamed and mechanically
unchanged (UR FAQ); UR's description points config/ur12e at meshes/ur10e.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
CACHE = REPO / "cad" / "vendor-cache" / "universal-robots" / "ur12e-1300"
UR_DESC_COMMIT = "d2d53bb3dd80ff343852c01464474fd2aee18453"
UR_DESC = f"https://raw.githubusercontent.com/UniversalRobots/Universal_Robots_ROS2_Description/{UR_DESC_COMMIT}"

# Tool flange, UR10e User Manual 711-039-00 (SW 5.26), section 9.2, "Dimensions and hole pattern of the tool flange"
FLANGE = dict(
    wrist_od=90.0,          # Ø90 ±0.1
    wrist_len=48.75,        # section A-A, back of wrist 3 to the flange face
    boss_od=63.0,           # Ø63 h8
    boss_h=6.5,             # section A-A
    boss_chamfer=1.0,       # UR mesh: face ring r = 30.3 against 31.5 (not on the drawing)
    recess_d=31.5,          # Ø31.50 H7
    recess_depth=6.2,       # section A-A
    pcd=50.0,               # Ø50 ±0.1
    bolt="M6",              # 4 x M6-6H, thread depth 8, Ø5 drill depth 8
    bolt_depth=8.0,
    tap_drill=5.0,
    pin_d=6.0,              # Ø6 H7
    pin_depth=6.2,          # ↧ 6.20 ±0.20
    connector_z=-35.65,     # section A-A, Lumberg RKMW 8-354 axis behind the face
    bolt_torque_nm=8.0,     # section 9.2: M6 strength class 8.8, 8 Nm; bolts no longer than 8 mm into the flange
)
# Base, UR10e User Manual section 6.1, "Dimensions and hole pattern for mounting the robot"
BASE = dict(
    od=190.0,               # UR mesh base.stl: r = 94.98 (not on the drawing)
    pcd=170.0,              # Ø170
    hole_d=8.4,             # 4 x Ø8.4 at 45 deg
    seat_z=16.0,            # UR visual mesh: bolt seats at z = 16.0 (not on the drawing)
    pin_spacing=120.0,      # Ø8 FG8 hole and 8 FG8 x 13 slot, 120 apart
    pin_offset=10.0,        # 10 below the horizontal center line
    pin_d=8.019,            # Ø8 FG8 +0.030/+0.008: the midpoint (was 8.0, under the minimum; issue 48 dimension check)
    slot_w=8.015,           # 8 FG8 +0.024/+0.006 x 13: the midpoint (was pin_d, 8.0)
    slot_len=13.0,          # end to end
    pin_depth=8.5,          # ↧ 8.5 min (hole and slot in the base's underside, the drawing's bottom view)
    pin_protrusion=5.0,     # 2x 5 ±1 (ISO 2338 Ø8 h6 pins standing out of the plate)
    height=99.3,            # UR mesh base.stl z extent
    bolt_torque_nm=20.0,    # section 6.1: four 8.8 M8 bolts, 20 Nm
)
LINKS = ["base", "shoulder", "upperarm", "forearm", "wrist1", "wrist2", "wrist3"]
# visual_parameters.yaml mesh offsets for meshes/ur10e (x, y, z in m; roll, pitch, yaw in rad)
MESH_OFFSETS = {
    "base": (0, 0, 0, 0, 0, math.pi),
    "shoulder": (0, 0, 0, 0, 0, math.pi),
    "upperarm": (0, 0, 0.1762, math.pi / 2, 0, -math.pi / 2),
    "forearm": (0, 0, 0.0393, math.pi / 2, 0, -math.pi / 2),
    "wrist1": (0, 0, -0.135, math.pi / 2, 0, 0),
    "wrist2": (0, 0, -0.12, 0, 0, 0),
    "wrist3": (0, -0.0005, -0.1168, math.pi / 2, 0, 0),
}
SHA256: dict[str, str] = {}

DATUMS = {  # name: (point, axis) in the part frame named in the docstring
    "tool_flange_face": ((0, 0, 0), (0, 0, 1)),
    "tool_flange_pcd_50": ((0, 0, 0), (0, 0, 1)),
    "tool_flange_pin_6h7": ((0, -25.0, 0), (0, 0, 1)),
    "tool_connector_m8": ((0, -45.0, -35.65), (0, -1, 0)),
    "base_mount_face": ((0, 0, 0), (0, 0, -1)),
    "base_pin_8fg8": ((60.0, -10.0, 0), (0, 0, -1)),
    "base_slot_8fg8x13": ((-60.0, -10.0, 0), (0, 0, -1)),
}


def _offline() -> bool:
    return os.environ.get("CAD_OFFLINE", "") not in ("", "0")


def fetch(rel: str) -> Path | None:
    """Download one file of UR's description into the cache (once) and record its SHA-256."""
    p = CACHE / rel.replace("/", "__")
    if not p.exists():
        if _offline():
            return None
        try:
            CACHE.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(f"{UR_DESC}/{rel}", timeout=60) as r:
                p.write_bytes(r.read())
        except OSError:
            return None
    SHA256[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return p


def link_mesh(link: str, kind: str = "collision"):
    """UR's mesh for one link, in mm, in the URDF link frame (mesh offset applied); None if unavailable."""
    import numpy as np
    import trimesh

    ext = "stl" if kind == "collision" else "dae"
    p = fetch(f"meshes/ur10e/{kind}/{link}.{ext}")
    if p is None:
        return None
    m = trimesh.load(p, force="mesh", file_type=ext)
    m.apply_scale(1000.0)
    x, y, z, ro, pi_, ya = MESH_OFFSETS[link]
    cr, sr, cp, sp, cy, sy = math.cos(ro), math.sin(ro), math.cos(pi_), math.sin(pi_), math.cos(ya), math.sin(ya)
    rot = (np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
           @ np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]]))
    t = np.eye(4)
    t[:3, :3] = rot
    t[:3, 3] = (x * 1000.0, y * 1000.0, z * 1000.0)
    m.apply_transform(t)
    return m


def _pcd(n: int, d: float, start_deg: float):
    return [(d / 2 * math.cos(math.radians(start_deg + k * 360 / n)),
             d / 2 * math.sin(math.radians(start_deg + k * 360 / n))) for k in range(n)]


def build(which: str = "flange"):
    import cadquery as cq

    if which == "flange":
        f = FLANGE
        body = (cq.Workplane("XY").workplane(offset=-f["wrist_len"]).circle(f["wrist_od"] / 2)
                .extrude(f["wrist_len"] - f["boss_h"]))
        boss = (cq.Workplane("XY").workplane(offset=-f["boss_h"]).circle(f["boss_od"] / 2).extrude(f["boss_h"])
                .faces(">Z").edges().chamfer(f["boss_chamfer"]))
        s = body.union(boss)
        s = s.cut(cq.Workplane("XY").circle(f["recess_d"] / 2).extrude(-f["recess_depth"]))
        holes = cq.Workplane("XY").pushPoints(_pcd(4, f["pcd"], 45.0)).circle(f["tap_drill"] / 2).extrude(-f["bolt_depth"])
        pin = cq.Workplane("XY").center(0, -f["pcd"] / 2).circle(f["pin_d"] / 2).extrude(-f["pin_depth"])
        s = s.cut(holes).cut(pin)
        # tool connector (Lumberg RKMW 8-354, M8 x 1): boss on the wrist and the plug body
        con = (cq.Workplane("XZ", origin=(0, -f["wrist_od"] / 2 + 2, f["connector_z"])).circle(6.0).extrude(4.0)
               .faces("<Y").workplane().circle(4.0).extrude(4.5))  # UR mesh: r max 51.57
        return s.union(con)
    if which == "base":
        b = BASE
        # outer profile (r, z) read off UR's base mesh by sections: Ø190 to z = 16, a skirt tapering to Ø150 at z = 75
        prof = [(0, 0), (95.0, 0), (95.0, 16.0), (94.5, 20.0), (91.4, 30.0), (87.7, 40.0), (80.5, 60.0), (75.0, 75.0),
                (75.0, b["height"]), (0, b["height"])]
        s = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
        # four bolt pockets down to the seat (UR mesh: pocket floor at z = 16), Ø8.4 through below
        s = s.cut(cq.Workplane("XY").workplane(offset=b["seat_z"]).pushPoints(_pcd(4, b["pcd"], 45.0)).circle(9.0)
                  .extrude(b["height"]))
        s = s.cut(cq.Workplane("XY").pushPoints(_pcd(4, b["pcd"], 45.0)).circle(b["hole_d"] / 2).extrude(b["seat_z"]))
        s = s.cut(cq.Workplane("XY").center(b["pin_spacing"] / 2, -b["pin_offset"]).circle(b["pin_d"] / 2).extrude(b["pin_depth"]))
        s = s.cut(cq.Workplane("XY").center(-b["pin_spacing"] / 2, -b["pin_offset"])
                  .slot2D(b["slot_len"], b["slot_w"], 0).extrude(b["pin_depth"]))
        return s
    if which == "drawing":
        # both reconstructed interfaces in one shape for the library's checks (build("drawing") in check_dimensions.py):
        # the flange in tool0 and the base coaxial below it, its mounting face at z = DRAWING_BASE_Z
        return build("flange").union(build("base").translate((0, 0, DRAWING_BASE_Z)))
    raise ValueError(which)


DRAWING_BASE_Z = -200.0  # build("drawing") only: where the base's mounting face sits below tool0


def info() -> dict:
    return {"flange": FLANGE, "base": BASE, "datums": DATUMS, "ur_description_commit": UR_DESC_COMMIT,
            "sha256": dict(SHA256)}


if __name__ == "__main__":
    import cadquery as cq

    for w in ("flange", "base"):
        bb = build(w).val().BoundingBox()
        print(w, "bbox", round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2))
    print(json.dumps({k: v for k, v in info().items() if k != "datums"}, indent=1)[:600])

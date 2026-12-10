#!/usr/bin/env python3
"""MiR250 autonomous mobile robot (Mobile Industrial Robots): wheel geometry, reconstruction and mesh.

    build()          CadQuery reconstruction: 800 x 580 mm footprint with rounded corners, top at 300 mm,
                     the two drive wheels and four casters as solids (envelope fidelity; see part.yaml)
    vendor_mesh()    the MiR250 body mesh, drive wheels and casters from DFKI's mir_robot ROS description
                     (BSD-3-Clause), fetched once into cad/vendor-cache/ with SHA-256; None when offline
    contacts(worst)  floor contact points of the six wheels (mm, robot frame); with worst=True each caster's
                     contact is swung 38.2 mm (its trail) toward the robot center, the worst case for tipping

Units mm. Robot frame: origin on the floor under the center of the footprint, +x forward (DFKI's base_link
x), +z up. DFKI's base_link sits on the drive-wheel axle, 4.485 mm forward of the footprint center.
"""
from __future__ import annotations

import hashlib
import math
import os
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
CACHE = REPO / "cad" / "vendor-cache" / "mobile-industrial-robots" / "mir250"
DFKI_COMMIT = "0f32785392019e19dc8919e573f63ab3c85b5c0c"
DFKI = f"https://raw.githubusercontent.com/DFKI-NI/mir_robot/{DFKI_COMMIT}/mir_description"
FILES = {  # relative path: sha256 (checked on every load)
    "meshes/visual/mir_250_base.stl": "4c9979fdf96bf03157b417a5858394bfe6bc2aff6ecb465619c52711033c96a4",
    "meshes/collision/mir_250_base.stl": "7ebf7cf1b927fe4a5c476d469e8bb24511ccfe07c1333ded603dd41ab1844400",
    "meshes/visual/caster_wheel_base.stl": "59d8836ee92161648630d93b9827fd8d2a8b9337026b9b93a650af185612cf03",
}
# DFKI mir_description/urdf/include/mir_v1.urdf.xacro, mir_type == 'mir_250' (meters there, mm here)
W = dict(
    length=800.0, width=580.0, height=300.0,     # MiR250 specification page; DFKI mesh 800.3 x 580.3, top 303
    body_bottom=34.3,                            # DFKI mesh z min
    drive_r=100.0, drive_w=38.0, drive_y=201.5,  # mir_act_wheel_radius, _width, _dy
    act_dx=-4.485,                               # mir_act_wheel_dx: mesh origin relative to the drive axle
    caster_r=62.5, caster_w=32.0,                # mir_caster_wheel_radius, _width
    caster_front_x=303.7, caster_back_x=-296.0,  # mir_front/back_caster_wheel_base_dx (relative to the mesh origin)
    caster_y=188.0,                              # mir_caster_wheel_base_dy
    caster_trail=38.2,                           # -mir_caster_wheel_dx
    mass_kg=97.0,                                # DFKI mir_base_mass (MiR's sheet: see part.yaml)
)
DATUMS = {"floor_center": ((0, 0, 0), (0, 0, 1)), "top_surface": ((0, 0, W["height"]), (0, 0, 1))}


def contacts(worst: bool = True) -> list[tuple[float, float]]:
    dx = -W["act_dx"]  # drive axle is 4.485 mm forward of the footprint center
    pts = [(dx, W["drive_y"]), (dx, -W["drive_y"])]
    for cx in (W["caster_front_x"], W["caster_back_x"]):
        for cy in (W["caster_y"], -W["caster_y"]):
            if worst:  # swing the trailing contact toward the center (the side that shrinks the polygon)
                d = math.hypot(cx, cy)
                pts.append((cx - W["caster_trail"] * cx / d, cy - W["caster_trail"] * cy / d))
            else:
                pts.append((cx, cy))
    return pts


def _fetch(rel: str) -> Path | None:
    p = CACHE / rel.replace("/", "__")
    if not p.exists():
        if os.environ.get("CAD_OFFLINE", "") not in ("", "0"):
            return None
        try:
            CACHE.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(f"{DFKI}/{rel}", timeout=60) as r:
                p.write_bytes(r.read())
        except OSError:
            return None
    if hashlib.sha256(p.read_bytes()).hexdigest() != FILES[rel]:
        raise RuntimeError(f"{p} does not match the recorded SHA-256; delete it and re-fetch")
    return p


def vendor_mesh(kind: str = "visual"):
    """Body plus wheels in the robot frame (mm), or None offline."""
    import numpy as np
    import trimesh

    p = _fetch(f"meshes/{kind}/mir_250_base.stl")
    if p is None:
        return None
    body = trimesh.load(p, force="mesh")
    body.apply_scale(1000.0)
    parts = [body]
    for y in (W["drive_y"], -W["drive_y"]):
        wh = trimesh.creation.cylinder(radius=W["drive_r"], height=W["drive_w"], sections=48)
        wh.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, (1, 0, 0)))
        wh.apply_translation((-W["act_dx"], y, W["drive_r"]))
        parts.append(wh)
    cp = _fetch("meshes/visual/caster_wheel_base.stl") if kind == "visual" else None
    for cx in (W["caster_front_x"], W["caster_back_x"]):
        for cy in (W["caster_y"], -W["caster_y"]):
            wh = trimesh.creation.cylinder(radius=W["caster_r"], height=W["caster_w"], sections=32)
            wh.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, (1, 0, 0)))
            wh.apply_translation((cx - W["caster_trail"], cy, W["caster_r"]))
            parts.append(wh)
            if cp is not None:
                fork = trimesh.load(cp, force="mesh")
                fork.apply_scale(1000.0)
                fork.apply_translation((cx, cy, W["caster_r"] + 94.0))  # mir_caster_wheel_base_dz = r - dz
                parts.append(fork)
    return trimesh.util.concatenate(parts)


def build():
    import cadquery as cq

    L, Wd, H, z0 = W["length"], W["width"], W["height"], W["body_bottom"]
    # bands read off DFKI's mesh by sections (z from, z to, length, width): skirt, lower band, light-strip groove,
    # upper band, top lip, top plate
    bands = [(z0, 120.0, 746.0, 524.0), (120.0, 190.0, 780.0, 560.0), (190.0, 215.0, 686.0, 456.0),
             (215.0, 285.0, 780.0, 560.0), (285.0, 295.0, L, Wd), (295.0, H + 3.0, 780.0, 560.0)]
    body = None
    for za, zb, l, w in bands:
        b = cq.Workplane("XY").workplane(offset=za).rect(l, w).extrude(zb - za).edges("|Z").fillet(40.0)
        body = b if body is None else body.union(b)
    for y in (W["drive_y"], -W["drive_y"]):
        body = body.union(cq.Workplane("XZ", origin=(-W["act_dx"], y + W["drive_w"] / 2, W["drive_r"]))
                          .circle(W["drive_r"]).extrude(W["drive_w"]))
    for cx in (W["caster_front_x"], W["caster_back_x"]):
        for cy in (W["caster_y"], -W["caster_y"]):
            body = body.union(cq.Workplane("XZ", origin=(cx - W["caster_trail"], cy + W["caster_w"] / 2, W["caster_r"]))
                              .circle(W["caster_r"]).extrude(W["caster_w"]))
    return body


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("reconstruction bbox", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1))
    m = vendor_mesh()
    print("DFKI mesh bounds", None if m is None else m.bounds.round(1).tolist())
    print("contacts (worst case)", [(round(x, 1), round(y, 1)) for x, y in contacts(True)])

#!/usr/bin/env python3
"""Intel RealSense D405 depth camera (82635DSD405): reconstruction from Intel's own mesh, and the mesh itself.

    build()          CadQuery solid: 42 x 42 x 23 mm body, 2 x M3 holes in the back (20 mm apart), the 1/4-20
                     tripod hole underneath, the USB-C port with its two M2 locking-screw holes on the +x side
                     (build("drawing") gives the same: the library's build(source) call; this part has no
                     vendor solid to choose)
    vendor_mesh()    Intel's d405.stl from IntelRealSense/realsense-ros (Apache-2.0), fetched once into
                     cad/vendor-cache/ with its SHA-256; None when offline (CAD_OFFLINE=1 or no network)

Units mm. Part frame = the mesh's frame: origin at the center of the front glass, +z out of the lens (the
optical axis), body from z = -23 to 0, -y is the underside (tripod hole), the USB-C port is on +x.
"""
from __future__ import annotations

import hashlib
import os
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
CACHE = REPO / "cad" / "vendor-cache" / "intel-realsense" / "82635dsd405"
RS_COMMIT = "960306819f45006ca3f903aa046bed32c509679a"
MESH_URL = f"https://raw.githubusercontent.com/IntelRealSense/realsense-ros/{RS_COMMIT}/realsense2_description/meshes/d405.stl"
MESH_SHA256 = "a248f41149d12b28311829feecbe7a80cf1481fd05e0f5df2c4c7ecd556edd48"

D = dict(w=42.0, h=42.0, d=23.0,          # Intel mesh 42.09 x 42.0 x 23.0; URDF d405_cam_width/height/depth
         m3_spacing=20.0, m3_drill=2.5,     # Intel mesh: two Ø2.49 holes at x = ±10.0 in the back face
         m3_depth=4.0,                      # Intel mesh: holes open at z = -19 (at least 4 deep)
         tripod_z=-14.65,                   # URDF d405_cam_mount_from_center_offset; mesh hole centered at z = -14.65
         tripod_d=6.35,                     # 1/4-20 UNC (mesh hole Ø6.3)
         usb_w=13.9, usb_h=3.6, usb_z=-16.2,  # mesh: slot on +x, 13.9 x 3.6, centered at z = -16.2
         usb_screw_spacing=18.0,            # mesh: two Ø1.6 holes at y = ±9.0; datasheet Fig 10-14: 2X M2x0.4, (18.00)
         usb_screw_drill=1.6, usb_screw_depth=3.0,  # mesh Ø1.6; Fig 10-14: maximum insert 3 mm
         mass_g=58.0)                       # datasheet 337029-017 Table 3-54: 58 g (+/-10 %); was a 60 g estimate
DATUMS = {"optical_axis": ((0, 0, 0), (0, 0, 1)),
          "back_m3_pair": ((0, 0, -23.0), (0, 0, -1)),
          "tripod_quarter_20": ((0, -21.0, -14.65), (0, -1, 0)),
          "usb_c": ((21.0, 0, -16.2), (1, 0, 0))}


def vendor_mesh():
    import trimesh

    p = CACHE / "d405.stl"
    if not p.exists():
        if os.environ.get("CAD_OFFLINE", "") not in ("", "0"):
            return None
        try:
            CACHE.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(MESH_URL, timeout=60) as r:
                p.write_bytes(r.read())
        except OSError:
            return None
    if hashlib.sha256(p.read_bytes()).hexdigest() != MESH_SHA256:
        raise RuntimeError(f"{p} does not match the recorded SHA-256; delete it and re-fetch")
    m = trimesh.load(p, force="mesh")
    m.fix_normals()
    return m


def build(source: str = "drawing"):
    import cadquery as cq

    s = (cq.Workplane("XY").workplane(offset=-D["d"]).rect(D["w"], D["h"]).extrude(D["d"])
         .edges("|Z").fillet(3.0).faces("<Z").edges().fillet(4.0))  # Intel mesh: back corners rounded (section area)
    s = s.cut(cq.Workplane("XY").workplane(offset=-D["d"]).pushPoints([(-D["m3_spacing"] / 2, 0), (D["m3_spacing"] / 2, 0)])
              .circle(D["m3_drill"] / 2).extrude(D["m3_depth"]))
    s = s.cut(cq.Workplane("XZ", origin=(0, -D["h"] / 2, 0)).center(0, D["tripod_z"]).circle(D["tripod_d"] / 2).extrude(-6.0))
    s = s.cut(cq.Workplane("YZ", origin=(D["w"] / 2, 0, 0)).center(0, D["usb_z"]).slot2D(D["usb_w"], D["usb_h"]).extrude(-7.0))
    s = s.cut(cq.Workplane("YZ", origin=(D["w"] / 2, 0, 0))                         # M2 locking-screw holes beside it
              .pushPoints([(-D["usb_screw_spacing"] / 2, D["usb_z"]), (D["usb_screw_spacing"] / 2, D["usb_z"])])
              .circle(D["usb_screw_drill"] / 2).extrude(-D["usb_screw_depth"]))
    return s


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("reconstruction bbox", round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2))
    m = vendor_mesh()
    print("vendor mesh extents", None if m is None else m.extents.round(2).tolist())

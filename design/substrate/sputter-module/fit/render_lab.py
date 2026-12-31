#!/usr/bin/env python3
"""The lab with the sputter module in place: a 3-D render of fit.py's smallest room (issue 119).

The sputter module (cad/model.py, loading pose) and option C's growth module (design/growth/options/cad/out/
option_c_revA.step.gz, the repo's own CAD) are drawn from CAD at the positions fit.py found; every other fixture is a
box of its plan outline and height, and the robot's docks are outlines on the floor. No vendor file is read.

    CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/substrate/sputter-module/fit/render_lab.py

Writes out/lab_render.png (1920 x 1080, the e-beam clip's bands: 64 px title, 48 px bottom lines, the RENDER tag).
"""
from __future__ import annotations

import gzip
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
spec = importlib.util.spec_from_file_location("sputter_fit", HERE / "fit.py")      # not "fit": that is the e-beam's
SF = importlib.util.module_from_spec(spec)
sys.modules["sputter_fit"] = SF
spec.loader.exec_module(SF)
spec = importlib.util.spec_from_file_location("sputter_model", HERE.parent / "cad" / "model.py")
M = importlib.util.module_from_spec(spec)
sys.modules["sputter_model"] = M
spec.loader.exec_module(M)
spec = importlib.util.spec_from_file_location("sputter_render", HERE.parent / "cad" / "render.py")
RN = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RN)
import cadquery as cq  # noqa: E402

pv.OFF_SCREEN = True
W_, H_, TOP, BOT = RN.W, RN.H, RN.TOP, RN.BOT
SKIP = {"vl_", "marker"}


def mesh_of(shape) -> pv.PolyData:
    return RN.to_mesh(shape)


def extrude(poly, z0, z1) -> pv.PolyData:
    geoms = list(poly.geoms) if hasattr(poly, "geoms") else [poly]
    out = None
    for g in geoms:
        pts = np.array(g.exterior.coords)[:-1]
        base = pv.PolyData(np.c_[pts, np.full(len(pts), z0)], faces=np.r_[len(pts), np.arange(len(pts))])
        m = base.extrude((0, 0, z1 - z0), capping=True).triangulate()
        out = m if out is None else out.merge(m)
    return out


def main() -> int:
    fitj = json.loads((HERE / "out" / "fit.json").read_text())
    L, W = fitj["arrangement"]["L"], fitj["arrangement"]["W"]
    p = SF.south_mid(L, W)
    pl = SF.FT.build_fit(p)
    note = [n for n in pl.notes if "evap_origin" in n][0]
    X0, Y0 = note["evap_origin"]
    wall = p["evap_wall"]
    commit = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
    plot = pv.Plotter(off_screen=True, window_size=(W_, H_ - TOP - BOT))
    plot.set_background("white")
    plot.enable_anti_aliasing("ssaa")
    plot.add_mesh(pv.Box((0, L, 0, W, -20, 0)), color="#eeeeee")
    for x0, x1, y0, y1 in ((0, L, W, W + 100), (-100, 0, 0, W + 100)):        # north and west walls, low
        plot.add_mesh(pv.Box((x0, x1, y0, y1, 0, 2438)), color="#d9d9d9", opacity=0.35)
    # fixtures as boxes (not the two modules drawn from CAD)
    for n, f in pl.fixtures.items():
        if n in ("evap_hardware", "growth_enclosure") or n.startswith("vl_"):
            continue
        z0, z1 = f.z if f.z[1] > f.z[0] else (0.0, 900.0)
        col = "#f3b88a" if n in ("evap_rack", "evap_chiller") else "#e6e9ec"
        plot.add_mesh(extrude(f.poly, z0, z1), color=col, opacity=0.75, smooth_shading=False, ambient=0.35)
    for n, d in pl.docks.items():
        fp = SF.FT.LY.footprint(*d)
        plot.add_mesh(extrude(fp, 0, 6), color="#56B4E9" if n == "evaporator" else "#9ecae1")
    # the sputter module from its CAD, loading pose, on the south wall (rotated 180 deg)
    load, dep = M.sled_positions()
    parts = M.build(sled_x=load, lid_open=True, gate_open=False, shutter_open=False)
    ang = 180.0 if wall == "S" else 0.0
    for n, d in parts.items():
        m = mesh_of(d["shape"]).rotate_z(ang, point=(0, 0, 0), inplace=False).translate((X0, Y0, M.V["z_center"]),
                                                                                       inplace=False)
        plot.add_mesh(m, color=d["color"], opacity=min(1.0, d["opacity"] + 0.3), smooth_shading=True, specular=0.3)
    # option C from its STEP (the repo's own CAD)
    info = json.loads((ROOT / "design/growth/options/cad/out/info_c.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        step = Path(tmp) / "c.step"
        step.write_bytes(gzip.decompress((ROOT / "design/growth/options/cad/out/option_c_revA.step.gz").read_bytes()))
        shp = cq.importers.importStep(str(step))
        vals = shp.vals()
        comp = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
        verts, tris = comp.tessellate(0.5, 0.5)
    pts = np.array([(v.x, v.y, v.z) for v in verts])
    cface = [n for n in pl.notes if "c_face" in n][0]["c_face"]
    dx = p["xg"] - info["x_positions"]["x_ll"]
    dy = cface - info["y_positions"]["face"]
    dz = info["tube_axis_above_floor_mm"]
    pts = pts + np.array([dx, dy, dz])
    cm = pv.PolyData(pts, np.hstack([np.full((len(tris), 1), 3), np.array(tris)]).ravel())
    plot.add_mesh(cm.compute_normals(), color="#b8c4ce", smooth_shading=True, specular=0.3)
    plot.camera_position = [(L * 0.55, -3600, 4300), (L * 0.42, W * 0.40, 600), (0, 0, 1)]
    plot.camera.view_angle = 30.0
    plot.renderer.ResetCameraClippingRange()
    plot.render_window.Render()
    img3 = plot.screenshot(return_img=True)
    plot.close()
    img = Image.new("RGB", (W_, H_), (255, 255, 255))
    img.paste(Image.fromarray(img3), (0, TOP))
    RN.bands(img, f"The sputter module on the south wall, served by the mobile robot, in a {L / 1000:.1f} x "
                  f"{W / 1000:.1f} m room with option C",
             "Orange: its rack and chiller. Blue: the robot's docks.",
             f"Render. Modules from CAD, other fixtures as boxes. Commit {commit}")
    out = HERE / "out" / "lab_render.png"
    img.save(out)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

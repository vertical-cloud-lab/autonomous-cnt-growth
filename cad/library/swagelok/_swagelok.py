"""Shared geometry for the Swagelok parts in this folder (not a part itself).

Reconstructions from Swagelok's dimensioned catalogs, read 2026-12-10; no Swagelok STEP file is used
(Swagelok's CAD downloads sit behind its product configurator and an account; see each part.yaml).
Units: mm. Every fitting is built in its own frame and returns its solid plus named port datums:

    port = {"stop": (x, y, z), "axis": (ax, ay, az), "kind": "swagelok-1/4"}

`stop` is where the tube end bottoms in the fitting; `axis` points out of the fitting along the tube.
The nut's back face sits INSERT_D along `axis` from `stop` (nuts finger-tight, as the catalogs
dimension them), so a tube between two ports runs stop to stop and its cut length is that centerline
length.

Catalogs (swagelok.com/downloads/webcatalogs/...):
  MS-01-140  Gaugeable Tube Fittings and Adapter Fittings (unions, tees, elbows, male connectors,
             bulkhead unions, nuts)
  MS-01-107  Tubing Data (required straight tube length before a bend)
  MS-01-176  Check Valves (C series)
  MS-01-92   Filters (FW series)
  MS-01-165  DP Series Diaphragm Valves (zh edition; the en URL redirect loops for the runner)
  MS-01-142  Metering Valves (S series; zh edition, same reason)
"""
from __future__ import annotations

import math

import sys

import cadquery as cq

IN = 25.4

# ---- 1/4 in. Swagelok tube fitting, MS-01-140 unless noted
TUBE_OD = 0.25 * IN            # 6.35
TUBE_WALL = 0.035 * IN         # 0.889, SS-T4-S-035 tubing
INSERT_D = 0.60 * IN           # "D": nut back face to tube stop, nuts finger-tight (15.24)
NUT_HEX = 9 / 16 * IN          # SS-402-1 "G" (14.29 across flats)
NUT_L = 0.50 * IN              # SS-402-1 "L" (12.7)
BORE = 0.19 * IN               # "E" minimum opening (4.83)
THREAD_D = 7 / 16 * IN         # 7/16-20 UNF body thread of 1/4 in. fittings (11.11): Swagelok standard
BODY_HEX = 0.50 * IN           # "F" body flats of 400-9 elbows and 400-3 tees, 400-1-2 hex (12.7)
STRAIGHT_MIN = 13 / 16 * IN    # MS-01-107 "L": required straight tube length for 1/4 in. tube (20.6)
BEND_R = 0.75 * IN             # Swagelok MS-HTB-4 hand bender, 1/4 in. tube, 3/4 in. bend radius (19.05)
CLR = 0.05                     # radial clearance so a tube in a bore does not register as overlap

# ---- port internals (not dimensioned in the catalogs: agent estimates from the catalog cutaway)
SOCKET_L = 8.0                 # body end face, measured from the tube stop
HEX_TOP = 2.2                  # body hex or block face, measured from the tube stop (nut front at 2.54)
NUT_FRONT = INSERT_D - NUT_L   # 2.54: nut front face from the tube stop
NUT_SHOULDER = 12.4            # nut's inner back wall from the tube stop


def hex_prism(af: float, z0: float, length: float) -> cq.Solid:
    """Hexagonal prism along +Z, flats parallel to Y (two flats face +-X... cosmetic)."""
    r = af / math.sqrt(3.0)
    pts = [(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)]
    w = cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(length)
    return w.val()


def zcyl(d: float, z0: float, length: float) -> cq.Solid:
    return cq.Solid.makeCylinder(d / 2, length, cq.Vector(0, 0, z0), cq.Vector(0, 0, 1))


def zcone(d0: float, d1: float, z0: float, length: float) -> cq.Solid:
    return cq.Solid.makeCone(d0 / 2, d1 / 2, length, cq.Vector(0, 0, z0), cq.Vector(0, 0, 1))


def box(x0, x1, y0, y1, z0, z1) -> cq.Solid:
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def fuse(shapes) -> cq.Shape:
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.clean()


def _rot_to(shape: cq.Shape, axis) -> cq.Shape:
    """Rotate a shape built along +Z so that +Z points along `axis` (one of the six signed axes)."""
    ax = tuple(round(a) for a in axis)
    rot = {(0, 0, 1): None, (0, 0, -1): ((1, 0, 0), 180), (1, 0, 0): ((0, 1, 0), 90),
           (-1, 0, 0): ((0, 1, 0), -90), (0, 1, 0): ((1, 0, 0), -90), (0, -1, 0): ((1, 0, 0), 90)}[ax]
    if rot is None:
        return shape
    return shape.rotate(cq.Vector(0, 0, 0), cq.Vector(*rot[0]), rot[1])


def port_body(s: float) -> cq.Shape:
    """The body side of a 1/4 in. tube port along +Z with its tube stop at z = s: the 7/16-20 thread stub
    (hex or block face at s + HEX_TOP, end face at s + SOCKET_L). Fuse it to the fitting body, then cut
    port_bore(s)."""
    return zcyl(THREAD_D, s + HEX_TOP - 0.5, SOCKET_L - HEX_TOP + 0.5)


def port_bore(s: float, depth_below: float = 30.0) -> cq.Shape:
    """Tube socket (tube OD + clearance) from the stop to the body end, the ferrule seat, and the
    flow bore below the stop."""
    sock = zcyl(TUBE_OD + 2 * CLR, s, SOCKET_L + 0.01)
    seat = zcone(TUBE_OD + 2 * CLR, 8.4, s + SOCKET_L - 1.2, 1.21)
    bore = zcyl(BORE, s - depth_below, depth_below + 0.01)
    return fuse([sock, seat, bore])


def nut_and_ferrules(s: float) -> cq.Shape:
    """SS-402-1 nut (9/16 hex x 0.50 in.) with its front and back ferrules, finger-tight, on a port
    along +Z whose tube stop is at z = s. Ferrule shapes are internal estimates."""
    nut = hex_prism(NUT_HEX, s + NUT_FRONT, NUT_L)
    nut = nut.cut(zcyl(THREAD_D + 0.25, s + NUT_FRONT - 0.01, NUT_SHOULDER - NUT_FRONT + 0.01))
    nut = nut.cut(zcyl(TUBE_OD + 2 * CLR, s + NUT_SHOULDER - 0.01, INSERT_D - NUT_SHOULDER + 0.02))
    # chamfer the hex corners like a real nut (cosmetic, 30 degree turned chamfer at the back face)
    ch = zcone(NUT_HEX * 1.155 + 2, NUT_HEX - 0.2, s + INSERT_D - 1.6, 1.6)
    ring = zcyl(NUT_HEX * 1.2, s + INSERT_D - 1.6, 1.6).cut(ch)
    nut = nut.cut(ring)
    tube_hole = zcyl(TUBE_OD + 2 * CLR, s - 1, 30)
    front = fuse([zcone(7.3, 8.1, s + SOCKET_L - 0.9, 0.9), zcyl(8.4, s + SOCKET_L, 2.4)]).cut(tube_hole)
    back = zcyl(9.2, s + SOCKET_L + 2.5, 1.8).cut(tube_hole)
    return fuse([nut, front, back])


def tube_port(s: float, axis=(0, 0, 1), origin=(0, 0, 0)):
    """(body stub, bore cut, nut+ferrules) for a port whose stop is `s` along `axis` from `origin`."""
    parts = [port_body(s), port_bore(s), nut_and_ferrules(s)]
    out = []
    for p in parts:
        q = _rot_to(p, axis)
        out.append(q.translate(cq.Vector(*origin)))
    return out


def port_datum(s: float, axis, origin=(0, 0, 0), kind: str = "swagelok-1/4") -> dict:
    stop = tuple(o + s * a for o, a in zip(origin, axis))
    return {"stop": stop, "axis": tuple(float(a) for a in axis), "kind": kind,
            "nut_back": tuple(o + (s + INSERT_D) * a for o, a in zip(origin, axis))}


def assemble(body: cq.Shape, ports: list) -> cq.Shape:
    """Fuse each port's thread stub to the body, cut every bore, then add the nuts and ferrules
    (kept as separate solids in one compound so the nut does not merge with the body)."""
    b = body
    for stub, _bore, _nut in ports:
        b = b.fuse(stub)
    for _stub, bore, _nut in ports:
        b = b.cut(bore)
    solids = [b.clean()] + [nut for _s, _b, nut in ports]
    return cq.Compound.makeCompound(solids)


def npt_male(length: float = 9.97, d_large: float = 10.29) -> cq.Shape:
    """1/8-27 NPT male thread envelope along -Z from z = 0 (ASME B1.20.1: OD 0.405 in., L4 0.392 in.),
    taper 1:16 on diameter. Threads drawn as a plain cone."""
    d_small = d_large - length / 16.0
    return zcone(d_small, d_large, -length, length)


def render_png(shape, path, color="#b9c2ca", size=(900, 700), view=(1, -1.3, 0.8), label: str = "",
               up=(0, 0, 1)) -> None:
    """Small still of one part (render, not a photo), labeled with PIL."""
    import tempfile
    from pathlib import Path

    import pyvista as pv
    from PIL import Image, ImageDraw
    with tempfile.TemporaryDirectory() as td:
        stl = Path(td) / "p.stl"
        cq.exporters.export(cq.Workplane().add(shape), str(stl), tolerance=0.03, angularTolerance=0.1)
        mesh = pv.read(str(stl))
        pl = pv.Plotter(off_screen=True, window_size=size)
        pl.set_background("white")
        pl.add_mesh(mesh, color=color, smooth_shading=True, split_sharp_edges=True, specular=0.5, specular_power=20)
        edges = mesh.extract_feature_edges(35)
        if edges.n_points:
            pl.add_mesh(edges, color="#4a5560", line_width=1)
        c = mesh.center
        L = max(mesh.bounds[1] - mesh.bounds[0], mesh.bounds[3] - mesh.bounds[2], mesh.bounds[5] - mesh.bounds[4])
        v = [x / math.sqrt(sum(y * y for y in view)) for x in view]
        pl.camera_position = [tuple(c[i] + 2.0 * L * v[i] for i in range(3)), tuple(c), up]
        pl.reset_camera()          # keep the view direction, fit the whole part in the frame
        pl.camera.zoom(0.92)
        pl.enable_anti_aliasing("ssaa")
        img = pl.screenshot(return_img=True)
        pl.close()
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    try:
        from PIL import ImageFont
        f1, f2 = ImageFont.load_default(size=17), ImageFont.load_default(size=14)
    except TypeError:          # Pillow < 10.1
        f1 = f2 = None
    d.text((12, 10), label, fill=(20, 20, 20), font=f1)
    d.text((12, size[1] - 24), "render from a reconstruction (not a photo, not vendor CAD); mm", fill=(90, 90, 90), font=f2)
    im.save(path)


def lib_build(here, drawing, source: str = "auto"):
    """The parts library's convention (cad/library/libcad.py): build(source) -> (cadquery.Workplane, source
    used). No vendor STEP is cached for these parts, so "auto" returns the reconstruction (`drawing`)."""
    from pathlib import Path as _P
    lib = str(_P(here).resolve().parents[1])
    if lib not in sys.path:
        sys.path.insert(0, lib)
    import libcad
    return libcad.choose(_P(here), drawing, source)


def cli(build_fn, label: str, datums_fn=None, view=(1, -1.3, 0.8)) -> None:
    """Command line shared by the build.py files: --step, --render, and a bounding-box print."""
    import argparse
    import json
    from pathlib import Path
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", type=Path)
    ap.add_argument("--render", type=Path)
    ap.add_argument("--datums", action="store_true", help="print the datums as JSON")
    a = ap.parse_args()
    w = build_fn()
    if a.step:
        cq.exporters.export(w, str(a.step))
    if a.render:
        render_png(w.val(), a.render, label=label, view=view)
    bb = w.val().BoundingBox()
    print(f"bbox x {bb.xmin:.2f}..{bb.xmax:.2f} y {bb.ymin:.2f}..{bb.ymax:.2f} z {bb.zmin:.2f}..{bb.zmax:.2f}; "
          f"volume {w.val().Volume():.0f} mm3")
    if a.datums and datums_fn:
        print(json.dumps(datums_fn(), indent=1, default=float))

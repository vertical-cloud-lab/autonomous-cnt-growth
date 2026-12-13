#!/usr/bin/env python3
"""MiR250 autonomous mobile robot (Mobile Industrial Robots): wheel geometry, reconstruction and mesh.

    build()          CadQuery reconstruction as one solid: banded body fitted to DFKI's sections and MiR's to-scale
                     drawings, corner bumpers, top cover with the 4 x M8 interface, nanoScan3 scanners in the slot
                     (front-left, rear-right), 3D cameras in the nose, signal and status lights, control panel,
                     foot guards, drive wheels and casters (feature fidelity; sources per feature in part.yaml)
    parts()          the same as named, colored solids for renders and checks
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
    mass_kg=94.0,                                # MiR250 specification page (DFKI mir_base_mass: 97)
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


# Feature geometry (mm, robot frame). Sources per feature are in part.yaml; "UG" is MiR's MiR250 User Guide 2.1,
# whose Figs 19.1/19.3/19.5 are to-scale side, front and top views on a 100 mm grid (2.8 mm per pixel as published).
F = dict(
    corner_r=52.0,                       # band corner radius: DFKI sections, max(|x|+|y|) = 639.4 at z 150 and 240
    hull=(34.3, 125.0),                  # lower hull z range (skirts, chassis, nose, rear block): DFKI and UG side view
    skirt=dict(x_bot=168.0, x_top=200.0, z_bot=31.0, y_in=242.0, y_out=263.0),  # UG side view; DFKI has 189/215
    chassis=(310.0, 88.0),               # inner chassis half-length, half-width (DFKI sections z 60 to 290)
    nose=dict(x_back=330.0, x_front_bot=374.0, x_front_top=348.6, z_bot=48.0, y_bot=76.0, y_mid=105.0, z_mid=125.0),
    rear=dict(x_front=-330.0, x_bot=-373.0, x_top=-384.0, y_bot=80.0, y_top=106.0),
    lower_band=(125.0, 173.0),           # 780 x 560, r 52 (DFKI z 128 to 173; UG front view 125 to 173)
    slot=(173.0, 209.0, -342.0, 346.0, 228.0, 92.0),  # scanner slot core z0, z1, x_rear, x_front, half-width, r
    upper_band=(209.0, 275.0),           # 780 x 560, r 52, rear-left corner cut 45 deg for the control panel
    panel_cut=618.1,                     # rear-left 45 deg face: -x + y = 618.1 (DFKI z 230 to 260; UG side view x -337 to -383)
    lip=(275.0, 293.0, 375.0, 270.0, 40.0),  # top lip between the corner bumpers (DFKI center strips x +/-370, y +/-270)
    bumper=dict(z0=209.0, z1=293.0, hx=400.0, hy=290.0, r=62.0, x_in=212.0, y_in=110.0),  # UG front and side views
    cover=(293.0, 300.0, 390.0, 280.0),  # top cover (UG top view: +/-275 face, +/-290 bumpers; DFKI z 297 +/-390 x +/-280)
    holes=dict(x=235.0, y=145.0, tap=6.8, depth=33.0),  # 4 x M8, 470 x 290, 18 Nm, 23 to 33 mm engagement (UG Fig 15.1)
    compartments=dict(x0=92.0, x1=215.0, y0=101.0, y1=168.0, z1=303.0),  # DFKI z 301 to 303; UG Fig 2.6 items 14, 15
    antenna=dict(x=150.0, y=135.0, d=10.0, h=150.0),  # UG Fig 2.6 item 12 (height read off the perspective: estimate)
    lights_front=dict(y=150.0, z=234.0, w=38.0, h=12.0),  # signal lights on front and rear faces (UG front view)
    lights_side=dict(x=262.0, z=229.0, w=38.0, h=12.0),   # signal lights on the side faces (UG side view)
    status_strip=(186.0, 196.0),         # status light band in the slot (UG Fig 2.6 item 7; height estimate)
    ports_front=dict(y=104.0, z=196.0, d=12.0),  # round ports in the slot, front and rear (UG front view)
    ports_side=dict(x=190.0, z=192.0, d=12.0),   # round ports in the slot, sides (UG side view)
    cameras=dict(y=65.0, z=115.0, w=20.0, h=95.0, lean=20.0),  # 3D depth cameras in the nose (UG front view)
    scanner=dict(x=315.0, y=205.0, z=191.4, w=106.6, d=117.5, h=80.0, head_d=86.0),  # DFKI xacro + SICK datasheet
    panel=dict(w=70.0, h=50.0, z=242.0),  # control panel on the rear-left 45 deg face (UG side view z 217 to 267)
    foot_guard=dict(y_in=248.0, y_out=268.0),  # caster foot guards (UG front and side views, +/-5 mm)
    charge_pads=dict(x0=195.0, x1=255.0, ys=(-58.0, -20.0, 20.0, 58.0), w=14.0),  # guessed: over all four charger
    # contacts when docked (robot x 190 to 261 over the short strips, 190 to 350 over the long; ../mir-charge-48v);
    # design/robotics/cell/dock.py docks the robot with these pads on the contacts (DEC-716)
)


def _rbox(x0, x1, y0, y1, z0, z1, r):
    import cadquery as cq
    b = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return b.edges("|Z").fillet(min(r, (x1 - x0) / 2 - 0.1, (y1 - y0) / 2 - 0.1)) if r > 0 else b


def _box(x0, x1, y0, y1, z0, z1):
    return _rbox(x0, x1, y0, y1, z0, z1, 0.0)


def _loft(z0, rect0, z1, rect1):
    """Ruled loft between two axis-aligned rectangles (x0, x1, y0, y1) at heights z0 and z1."""
    import cadquery as cq
    def wire(z, r):
        x0, x1, y0, y1 = r
        return cq.Wire.makePolygon([cq.Vector(x0, y0, z), cq.Vector(x1, y0, z), cq.Vector(x1, y1, z), cq.Vector(x0, y1, z)], close=True)
    return cq.Workplane("XY").add(cq.Solid.makeLoft([wire(z0, rect0), wire(z1, rect1)], True))


def _xz_prism(pts_xz, y0, y1):
    """Polygon in the x-z plane extruded from y0 to y1."""
    import cadquery as cq
    w = cq.Workplane("XZ", origin=(0, y1, 0)).polyline(pts_xz).close().extrude(y1 - y0)
    return w


def parts(antennas: bool = False, wheels: bool = True, markings: bool = False) -> dict:
    """Named solids for rendering and checks: {name: (cadquery Workplane, color)}. markings=True adds MiR's wordmark
    molded into the left (+y) skirt, 1 mm deep, with its floor as the named solid "logo" (LOGO)."""
    import cadquery as cq
    f = F
    out = {}
    gray, dark, black, light = "#4b4f54", "#2f3236", "#16181a", "#9aa0a6"
    z0, z1 = f["hull"]
    s = f["skirt"]
    sk = [(-s["x_bot"], s["z_bot"]), (s["x_bot"], s["z_bot"]), (s["x_top"], z1), (-s["x_top"], z1)]
    hull = _xz_prism(sk, s["y_in"], s["y_out"]).union(_xz_prism(sk, -s["y_out"], -s["y_in"]))
    hx, hy = f["chassis"]
    hull = hull.union(_box(-hx, hx, -hy, hy, z0 + 6.0, z1))
    n = f["nose"]
    hull = hull.union(_loft(n["z_bot"], (n["x_back"], n["x_front_bot"], -n["y_bot"], n["y_bot"]),
                            n["z_mid"], (n["x_back"], n["x_front_bot"] - (n["x_front_bot"] - n["x_front_top"]) * (n["z_mid"] - n["z_bot"]) / (173.0 - n["z_bot"]), -n["y_mid"], n["y_mid"])))
    r = f["rear"]
    hull = hull.union(_loft(z0, (r["x_bot"], r["x_front"], -r["y_bot"], r["y_bot"]), z1, (r["x_top"], r["x_front"], -r["y_top"], r["y_top"])))
    if markings:
        tool, floor = _logo()
        hull = hull.cut(tool)
        out["logo"] = (floor, LOGO["color"])
    out["lower_hull"] = (hull, dark)
    R = f["corner_r"]
    body = _rbox(-390, 390, -280, 280, *f["lower_band"], R)
    sz0, sz1, sxr, sxf, shy, sr = f["slot"]
    core = _rbox(sxr, sxf, -shy, shy, sz0, sz1, sr)
    sc = f["scanner"]
    for sx, sy in ((1, 1), (-1, -1)):  # scanner pockets in the front-left and rear-right corners
        pocket = _box(-70, 70, -70, 70, sz0 - 1, sz1 + 1).rotate((0, 0, 0), (0, 0, 1), 45).translate((sx * sc["x"], sy * sc["y"], 0))
        core = core.cut(pocket)
    body = body.union(core)
    ub = _rbox(-390, 390, -280, 280, *f["upper_band"], R)
    cutter = _box(-200, 200, -100, 0, 0, 400).rotate((0, 0, 0), (0, 0, 1), 45)  # half-space -x + y > cut
    cutter = cutter.translate((-f["panel_cut"] / 2, f["panel_cut"] / 2, 0)).rotate((-f["panel_cut"] / 2, f["panel_cut"] / 2, 0), (-f["panel_cut"] / 2, f["panel_cut"] / 2, 1), 180)
    ub = ub.cut(cutter)
    body = body.union(ub)
    lz0, lz1, lhx, lhy, lr = f["lip"]
    body = body.union(_rbox(-lhx, lhx, -lhy, lhy, lz0, lz1, lr))
    out["body"] = (body, gray)
    b = f["bumper"]
    big = _rbox(-b["hx"], b["hx"], -b["hy"], b["hy"], b["z0"], b["z1"], b["r"])
    for sx in (1, -1):
        for sy in (1, -1):
            q = _box(min(sx * b["x_in"], sx * (b["hx"] + 5)), max(sx * b["x_in"], sx * (b["hx"] + 5)),
                     min(sy * b["y_in"], sy * (b["hy"] + 5)), max(sy * b["y_in"], sy * (b["hy"] + 5)), b["z0"], b["z1"])
            bump = big.intersect(q)
            if sx < 0 and sy > 0:
                bump = bump.cut(cutter)
            out[f"bumper_{'f' if sx > 0 else 'r'}{'l' if sy > 0 else 'r'}"] = (bump, black)
    cz0, cz1, chx, chy = f["cover"]
    cover = _rbox(-chx, chx, -chy, chy, cz0, cz1, R).faces(">Z").edges().fillet(4.0)
    c = f["compartments"]
    for sy in (1, -1):
        cover = cover.union(_rbox(c["x0"], c["x1"], min(sy * c["y0"], sy * c["y1"]), max(sy * c["y0"], sy * c["y1"]), cz1 - 1.0, c["z1"], 10.0))
    h = f["holes"]
    for sx in (1, -1):
        for sy in (1, -1):
            tap = (cq.Workplane("XY").circle(h["tap"] / 2).extrude(h["depth"] + 1)
                   .translate((sx * h["x"], sy * h["y"], cz1 - h["depth"])))
            cover = cover.cut(tap)
            # the threads are in the chassis under the cover (UG p. 142): cut the body and the corner bumpers (solid
            # blocks over the corners) too, so the hole is 33 deep
            for k in ["body"] + [k for k in out if k.startswith("bumper_")]:
                out[k] = (out[k][0].cut(tap), out[k][1])
    out["top_cover"] = (cover, light)
    lf, ls = f["lights_front"], f["lights_side"]
    lights = None
    for sx in (1, -1):
        for sy in (1, -1):
            # flush with the bumper faces (x +/-400, y +/-290), 3 mm deep in a pocket of the bumper (issue 48: they stood
            # 1.5 mm proud, so the box was 803 x 583 against the 800 x 580 spec)
            a = _box(*sorted((sx * 397.0, sx * 400.0)), sy * lf["y"] - lf["w"] / 2, sy * lf["y"] + lf["w"] / 2, lf["z"] - lf["h"] / 2, lf["z"] + lf["h"] / 2)
            bb = _box(sx * ls["x"] - ls["w"] / 2, sx * ls["x"] + ls["w"] / 2, *sorted((sy * 287.0, sy * 290.0)), ls["z"] - ls["h"] / 2, ls["z"] + ls["h"] / 2)
            lights = a.union(bb) if lights is None else lights.union(a).union(bb)
    for k in [k for k in out if k.startswith("bumper_")]:
        out[k] = (out[k][0].cut(lights), out[k][1])
    out["signal_lights"] = (lights, "#f2f2f2")
    st0, st1 = f["status_strip"]
    ring = _rbox(sxr - 1.5, sxf + 1.5, -shy - 1.5, shy + 1.5, st0, st1, sr + 1.5).cut(_rbox(sxr + 0.5, sxf - 0.5, -shy + 0.5, shy - 0.5, st0 - 1, st1 + 1, sr))
    for sx, sy in ((1, 1), (-1, -1)):
        ring = ring.cut(_box(-75, 75, -75, 75, st0 - 2, st1 + 2).rotate((0, 0, 0), (0, 0, 1), 45).translate((sx * sc["x"], sy * sc["y"], 0)))
    out["status_light"] = (ring, "#2aa7e0")
    pf, ps = f["ports_front"], f["ports_side"]
    ports = None
    for sx in (1, -1):
        for sy in (1, -1):
            xf = sxf if sx > 0 else sxr
            a = cq.Workplane("YZ", origin=(xf - 2 if sx > 0 else xf - 1, sy * pf["y"], pf["z"])).circle(pf["d"] / 2).extrude(3)
            bb = cq.Workplane("XZ", origin=(sx * ps["x"], sy * shy + (2 if sy > 0 else 1), ps["z"])).circle(ps["d"] / 2).extrude(3)
            ports = a.union(bb) if ports is None else ports.union(a).union(bb)
    out["ports"] = (ports, black)
    cm = f["cameras"]
    cams = None
    for sy in (1, -1):
        w = _box(-2.0, 2.0, -cm["w"] / 2, cm["w"] / 2, -cm["h"] / 2, cm["h"] / 2).rotate((0, 0, 0), (1, 0, 0), sy * cm["lean"])
        xf = n["x_front_bot"] - (n["x_front_bot"] - n["x_front_top"]) * (cm["z"] - n["z_bot"]) / (173.0 - n["z_bot"])
        w = w.translate((xf, sy * cm["y"], cm["z"]))
        cams = w if cams is None else cams.union(w)
    out["depth_cameras"] = (cams, black)
    scn = None
    for sx, sy, yaw in ((1, 1, 45.0), (-1, -1, -135.0)):
        base = _box(-sc["d"] / 2, sc["d"] / 2 - 20, -sc["w"] / 2, sc["w"] / 2, sc["z"] - 45.0, sc["z"] + 35.0)
        head = cq.Workplane("XY").circle(sc["head_d"] / 2).extrude(34.0).translate((sc["d"] / 2 - 20 - sc["head_d"] / 2 + 6, 0, sc["z"] - 17.0))
        u = base.union(head).rotate((0, 0, 0), (0, 0, 1), yaw).translate((sx * sc["x"], sy * sc["y"], 0))
        scn = u if scn is None else scn.union(u)
    out["scanners"] = (scn, "#e8c21c")
    p = f["panel"]
    cpx, cpy = -f["panel_cut"] / 2 + 3.0 * 0, f["panel_cut"] / 2
    # the 45 deg face passes through (-390, 228.1) and (-338.1, 280); put the panel at its middle, 1.5 mm proud
    mx, my = (-390.0 - 338.1) / 2, (228.1 + 280.0) / 2
    pl = _box(-1.5, 1.5, -p["w"] / 2, p["w"] / 2, -p["h"] / 2, p["h"] / 2)
    for k, dy in enumerate((-22.0, -4.0, 14.0)):
        pl = pl.union(cq.Workplane("YZ", origin=(1.5, dy, 6.0)).circle(5.5).extrude(4.0))
    pl = pl.rotate((0, 0, 0), (0, 0, 1), 135.0).translate((mx - 1.0, my + 1.0, p["z"]))
    out["control_panel"] = (pl, "#6b7076")
    g = f["foot_guard"]
    guards = None
    for sx in (1, -1):
        poly = [(sx * 392.0, 125.0), (sx * 318.0, 125.0), (sx * 322.0, 40.0), (sx * 372.0, 40.0)]
        for sy in (1, -1):
            gg = _xz_prism(poly, min(sy * g["y_in"], sy * g["y_out"]), max(sy * g["y_in"], sy * g["y_out"]))
            guards = gg if guards is None else guards.union(gg)
    out["foot_guards"] = (guards, black)
    cp = f["charge_pads"]
    pads = None
    for y in cp["ys"]:
        pp = _box(cp["x0"], cp["x1"], y - cp["w"] / 2, y + cp["w"] / 2, z0 + 3.0, z0 + 6.0)
        pads = pp if pads is None else pads.union(pp)
    out["charging_pads"] = (pads, "#c87533")
    if antennas:
        a = f["antenna"]
        ant = None
        for sy in (1, -1):
            aa = cq.Workplane("XY").circle(a["d"] / 2).extrude(a["h"]).translate((a["x"], sy * a["y"], c["z1"]))
            ant = aa if ant is None else ant.union(aa)
        out["antennas"] = (ant, black)
    if wheels:
        wh = None
        for y in (W["drive_y"], -W["drive_y"]):
            d = (cq.Workplane("XZ", origin=(-W["act_dx"], y + W["drive_w"] / 2, W["drive_r"])).circle(W["drive_r"]).extrude(W["drive_w"]))
            wh = d if wh is None else wh.union(d)
        for cx in (W["caster_front_x"], W["caster_back_x"]):
            for cy in (W["caster_y"], -W["caster_y"]):
                wh = wh.union(cq.Workplane("XZ", origin=(cx - W["caster_trail"], cy + W["caster_w"] / 2, W["caster_r"]))
                              .circle(W["caster_r"]).extrude(W["caster_w"]))
                wh = wh.union(_box(cx - 22.0, cx + 22.0, cy - 24.0, cy + 24.0, W["caster_r"] + 20.0, z0 + 92.0))  # caster fork
        out["wheels"] = (wh, "#1d1f22")
    return out


# MiR's wordmark molded into the left (+y) skirt between the wheels, toward the rear: MiR's docked-robot render
# (charging.png, https://a.storyblok.com/f/230581/1675x808/b53dda15fe/charging.png) shows it tone on tone on the
# skirt's outer face; read off at 1.08 mm per pixel against the skirt's width at that height and its bottom edge
# (z 31): 106.8 x 48 mm (the outline of ../../standards/logos.py, traced from MiR's charger render, at 48 tall),
# reading toward the rear, its bottom-left corner (seen from outside) at x -41.3, z 49 (+/-5 mm); depth 1.0 mm and
# the floor's 0.05 mm color layer are estimates (part.yaml reconstruction)
LOGO = dict(x0=-41.3, z0=49.0, height=48.0, depth=1.0, floor=0.05, color="#24272a")


def _logo():
    """(cut tool, floor solid): the wordmark recessed LOGO depth into the +y skirt's outer face (y = skirt y_out)."""
    import sys
    std = str(Path(__file__).resolve().parents[2] / "standards")
    if std not in sys.path:
        sys.path.insert(0, std)
    import cadquery as cq
    import logos
    import markings as M
    faces = logos.mir(LOGO["height"])
    o, n, xd = (LOGO["x0"], F["skirt"]["y_out"], LOGO["z0"]), (0, 1, 0), (-1, 0, 0)   # reads toward -x seen from +y
    tool = M.engrave_tool(faces, o, n, xd, LOGO["depth"])
    floor = M.on_plane(M.prism(faces, -LOGO["depth"], -LOGO["depth"] + LOGO["floor"]), o, n, xd)
    return cq.Workplane("XY").newObject([tool]), cq.Workplane("XY").newObject([floor])


def build(source: str = "drawing", antennas: bool = False, markings: bool = False):
    """The MiR250 as one solid (body, bumpers, top cover with its 4 x M8, sensors, lights, wheels).

    `source` takes the library's build("drawing") call (check_dimensions.py and the other library tools); there is no
    vendor CAD, so it is always this reconstruction. Antennas and MiR's side wordmark (markings) only by keyword."""
    body = None
    for name, (s, _c) in parts(antennas=antennas, markings=markings).items():
        body = s if body is None else body.union(s)
    return body


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("reconstruction bbox", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1))
    m = vendor_mesh()
    print("DFKI mesh bounds", None if m is None else m.bounds.round(1).tolist())
    print("contacts (worst case)", [(round(x, 1), round(y, 1)) for x, y in contacts(True)])

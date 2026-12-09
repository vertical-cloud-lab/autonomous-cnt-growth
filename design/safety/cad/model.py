"""Safety and exhaust layout of the CNT growth lab: a concept model that checks itself.

Run with the CAD venv (cad-and-visualization skill), from the repository root:

    /tmp/cadvenv/bin/python design/safety/cad/model.py                  # checks and exports (what check_all runs)
    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/safety/cad/model.py --render
    /tmp/cadvenv/bin/python design/safety/cad/model.py --plant-fault    # must exit 1

It builds named parts (room, gas cabinet, cylinders, instrument enclosure, furnace and tube, HEPA
station, ducts, detectors, O2 monitor, E-stops, stack light, mobile robot envelope and its path), runs
the checks below, writes out/checks.md, out/parts.txt and out/safety_layout_revA.step, and renders a
labeled still and a turntable (MP4 and GIF). Units: millimeters. Every size is an agent-proposed
placeholder unless PARAMS says otherwise; this is a layout concept for EHS and Facilities to react
to, not a design. The checks exit 1 on any failure.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import subprocess
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "cad"

# ---- parameters (mm). (value, source) ---------------------------------------------------------
PARAMS = {
    "room": ((7000, 6000, 3000), "safety_calcs.py room_m (7 x 6 x 3 m, 126 m3); REQ-930 asks for at least 40 m2 and 3 m"),
    "cabinet": ((610, 460, 2030), "agent-proposed: typical two-cylinder exhausted cabinet envelope; confirm with the quote (SF22)"),
    "cabinet_x0": (400, "agent-proposed: against the back (outside or shaft) wall, REQ-930"),
    "cylinder": ((180, 900), "agent-proposed: small cylinders, inventory option B (diameter, height); placeholder"),
    "enclosure": ((3000, 1200, 2000), "agent-proposed: furnace and enclosure about 3 x 1.2 m (facility/requirements.md); growth task sets it"),
    "enclosure_xy0": ((1500, 4200), "agent-proposed: 600 mm service gap to the back wall"),
    "furnace": ((350, 600), "agent-proposed clamshell envelope (diameter, length); growth task sets it"),
    "tube": ((50, 1200), "47 mm ID quartz tube (safety_calcs.py tube_id_mm, tube_len_m); OD about 50 mm"),
    "hepa": ((1200, 800, 900), "agent-proposed HEPA hood on a 900 mm bench (SF28)"),
    "hepa_xy0": ((5300, 5000), "agent-proposed"),
    "duct_d": (152, "6 in. branch ducts (agent-proposed; Facilities sizes them)"),
    "main_d": (300, "agent-proposed exhaust main along the back wall"),
    "detector": ((120, 60, 160), "agent-proposed envelope of a wall-mount detector (Macurco GD-6 class)"),
    "ceiling_detector_max_gap": (300, "detector maker's guidance for hydrogen: about one foot below the ceiling"),
    "robot_base": ((800, 580, 300), "MiR250 published envelope 800 x 580 x 300 mm (robotics task, PR 27, owns it)"),
    "path": ((1200, 2400), "REQ-930: mobile base path at least 1.2 m wide (width, y of its near edge)"),
    "cyl_change_zone": (900, "agent-proposed: clear depth in front of the cabinet for cylinder changes"),
    "service_gap": (600, "agent-proposed: clear gap behind the enclosure for service"),
    "exhaust_cfm": ({"cabinet": 300, "enclosure": 150, "hepa": 150}, "REQ-931 and safety_calcs.py"),
}


def P(k):
    return PARAMS[k][0]


def box(x0, y0, z0, dx, dy, dz):
    return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((x0, y0, z0)).val()


def cyl_z(x, y, z0, d, h):
    return cq.Workplane("XY").circle(d / 2).extrude(h).translate((x, y, z0)).val()


def cyl_x(x0, y, z, d, length):  # +z rotated to +x
    return cq.Workplane("XY").circle(d / 2).extrude(length).rotate((0, 0, 0), (0, 1, 0), 90).translate((x0, y, z)).val()


def cyl_y(x, y0, z, d, length):  # +z rotated to +y
    return cq.Workplane("XY").circle(d / 2).extrude(length).rotate((0, 0, 0), (1, 0, 0), -90).translate((x, y0, z)).val()


def build(plant_fault: bool = False) -> dict:
    """Named parts: {name: dict(shape, color, opacity, role, label)}. role 'equipment' parts must keep
    clear of the robot path and of each other."""
    L, W, H = P("room")
    parts = {}

    def add(name, shape, color, opacity=1.0, role="equipment", label=None):
        parts[name] = dict(shape=shape, color=color, opacity=opacity, role=role, label=label)

    # room: floor, back wall and left wall (with a door opening); the others are left open for the view
    add("floor", box(0, 0, -100, L, W, 100), "#e9ebee", role="room")
    add("wall_back", box(0, W, -100, L, 150, H + 100), "#d5d8dc", role="room")
    door = box(-150, 600, 0, 150, 900, 2100)
    add("wall_left", box(-150, 0, -100, 150, W + 150, H + 100).cut(door), "#d5d8dc", 0.55, role="room")

    # gas cabinet against the back wall, with two small cylinders
    cw, cd, ch = P("cabinet")
    cx0 = P("cabinet_x0")
    cy0 = W - cd
    shell = box(cx0, cy0, 0, cw, cd, ch).cut(box(cx0 + 2.7, cy0 + 2.7, 2.7, cw - 5.4, cd - 5.4, ch - 5.4))
    add("gas_cabinet", shell, "#8a8f98", 0.35, label="Exhausted gas cabinet, 300 cfm (SF22)")
    d, h = P("cylinder")
    add("cylinder_h2", cyl_z(cx0 + cw * 0.3, cy0 + cd / 2, 3, d, h), "#c0392b", label="H2, 0.004 in. orifice")
    add("cylinder_c2h4", cyl_z(cx0 + cw * 0.7, cy0 + cd / 2, 3, d, h), "#7d3c98", label="C2H4, 0.006 in. orifice")

    # instrument enclosure with furnace and quartz tube
    ew, ed, eh = P("enclosure")
    ex0, ey0 = P("enclosure_xy0")
    t = 3.0
    enc = box(ex0, ey0, 0, ew, ed, eh).cut(box(ex0 + t, ey0 + t, t, ew - 2 * t, ed - 2 * t, eh - 2 * t))
    add("enclosure", enc, "#5d6d7e", 0.18, label="Instrument enclosure, 150 cfm")
    fd, fl = P("furnace")
    fz = 1100
    add("furnace", cyl_x(ex0 + ew / 2 - fl / 2, ey0 + ed / 2, fz, fd, fl), "#d35400", label="Furnace, 775 C")
    td, tl = P("tube")
    add("quartz_tube", cyl_x(ex0 + ew / 2 - tl / 2, ey0 + ed / 2, fz, td, tl).cut(
        cyl_x(ex0 + ew / 2 - fl / 2, ey0 + ed / 2, fz, fd, fl)), "#aed6f1", 0.6, role="inside")

    # HEPA station (bench and hood)
    hw, hd, hh = P("hepa")
    hx0, hy0 = P("hepa_xy0")
    if plant_fault:
        hy0 = 2600  # planted fault: station pushed into the robot path
    add("hepa_bench", box(hx0, hy0, 0, hw, hd, 900), "#a6acaf")
    hood = box(hx0, hy0, 900, hw, hd, hh).cut(box(hx0 + 3, hy0 + 3, 900, hw - 6, hd - 6, hh - 3)).cut(
        box(hx0 + 100, hy0 - 1, 950, hw - 200, 10, 450))
    add("hepa_hood", hood, "#7fb3d5", 0.35, label="HEPA station, 150 cfm (SF28)")

    # exhaust: a main along the back wall and three branches
    dd, md = P("duct_d"), P("main_d")
    mz, my = 2800, W - 200
    add("exhaust_main", cyl_x(200, my, mz, md, L - 300), "#bfc5cc", role="duct", label="Exhaust main, 600 cfm or more")
    ccx, ccy = cx0 + cw / 2, cy0 + cd / 2
    add("duct_cabinet", cyl_z(ccx, ccy, ch, dd, mz - ch), "#bfc5cc", role="duct")
    ecx, ecy = ex0 + ew / 2, ey0 + ed / 2
    add("duct_enclosure_up", cyl_z(ecx, ecy, eh, dd, mz - eh + dd / 2), "#bfc5cc", role="duct")
    add("duct_enclosure_run", cyl_y(ecx, ecy, mz, dd, my - ecy), "#bfc5cc", role="duct")
    hcx, hcy = hx0 + hw / 2, hy0 + hd / 2
    add("duct_hepa_up", cyl_z(hcx, hcy, 900 + hh, dd, mz - 900 - hh + dd / 2), "#bfc5cc", role="duct")
    add("duct_hepa_run", cyl_y(hcx, hcy, mz, dd, my - hcy), "#bfc5cc", role="duct")

    # detectors, O2 monitor, stack light, E-stops
    dx, dy, dz = P("detector")
    add("detector_cabinet_exhaust", box(ccx + dd / 2, ccy - dy / 2, 2250, dx, dy, dz), "#f39c12",
        label="Detector: cabinet exhaust")
    add("detector_enclosure_high", box(ex0 + 300, ey0 + 100, eh - t - dz - 20, dx, dy, dz), "#f39c12",
        role="inside", label="Detector: enclosure high point")
    # round 2: on the drawn side wall above the gas cabinet, where hydrogen from a cabinet leak would collect
    add("detector_ceiling", box(0, 5000, H - dz - 100, dy, dx, dz), "#f39c12", label="Detector: 0.1 m below ceiling")
    # round 2: moved from y = 2600 (inside the robot path, C2 failed) to beside the door
    add("o2_monitor", box(0, 1950, 1400, dy, dx, dz), "#2e86c1", label="O2 monitor, 19.5 % (SF16)")
    add("stack_light", cyl_z(ex0 + 150, ey0 + 150, eh, 60, 400), "#27ae60", label="Stack light")
    add("estop_enclosure", cyl_y(ex0 + 300, ey0 - 30, 1200, 40, 30), "#e74c3c", label="E-stop")
    add("estop_cabinet", cyl_y(cx0 + cw / 2, cy0 - 30, 1200, 40, 30), "#e74c3c")
    add("estop_door", cyl_x(0, 1700, 1200, 40, 30), "#e74c3c", label="E-stop at the door")

    # mobile robot envelope and its path (the path is a check volume, drawn flat)
    rl, rw, rh = P("robot_base")
    pw, py0 = P("path")
    add("robot_base", box(ex0 + 900, py0 + (pw - rw) / 2, 0, rl, rw, rh), "#34495e", role="robot",
        label="Mobile base envelope (MiR250 size)")
    add("robot_arm_column", cyl_z(ex0 + 900 + rl / 2, py0 + pw / 2, rh, 150, 700), "#5d6d7e", role="robot")
    add("robot_path", box(0, py0, 0, L, pw, 2), "#58d68d", 0.35, role="path", label="Robot path, 1.2 m")
    return parts


ALLOWED_TOUCH = {frozenset(p) for p in [
    ("duct_cabinet", "exhaust_main"), ("duct_enclosure_up", "duct_enclosure_run"),
    ("duct_enclosure_run", "exhaust_main"), ("duct_hepa_up", "duct_hepa_run"), ("duct_hepa_run", "exhaust_main"),
    ("duct_cabinet", "detector_cabinet_exhaust"), ("duct_enclosure_up", "enclosure"), ("duct_hepa_up", "hepa_hood"),
    ("hepa_bench", "hepa_hood"), ("robot_base", "robot_arm_column"), ("quartz_tube", "furnace"),
    ("stack_light", "enclosure"), ("estop_enclosure", "enclosure"), ("estop_cabinet", "gas_cabinet"),
    ("estop_door", "wall_left"), ("o2_monitor", "wall_left"), ("gas_cabinet", "wall_back"),
    ("exhaust_main", "wall_left"), ("cylinder_h2", "gas_cabinet"), ("cylinder_c2h4", "gas_cabinet"),
    ("detector_enclosure_high", "enclosure"), ("detector_ceiling", "wall_left"),
]}


def vol(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:  # noqa: BLE001
        return float("nan")


def checks(parts) -> list[dict]:
    L, W, H = P("room")
    res = []
    # C1 interference: every pair except listed joins; room parts only against equipment
    bad = []
    names = [n for n in parts if parts[n]["role"] not in ("path",)]
    for a, b in itertools.combinations(names, 2):
        if frozenset((a, b)) in ALLOWED_TOUCH:
            continue
        if parts[a]["role"] == "room" and parts[b]["role"] == "room":
            continue
        v = vol(parts[a]["shape"], parts[b]["shape"])
        if not (v <= 1.0):
            bad.append(f"{a} x {b}: {v:.0f} mm3")
    res.append(dict(check="C1 no interference between parts (exact OCC booleans, listed joins excepted)",
                    limit="0 mm3", result="; ".join(bad) or "0 overlaps", ok=not bad))
    # C2 robot path clear of equipment
    path = parts["robot_path"]["shape"]
    pw, py0 = P("path")
    corridor = box(0, py0, 0, L, pw, 2000)
    hits = [n for n, p in parts.items() if p["role"] in ("equipment", "duct") and vol(corridor, p["shape"]) > 1.0]
    res.append(dict(check="C2 robot path (1.2 m wide, 2 m high) clear of equipment", limit="REQ-930",
                    result=", ".join(hits) or "clear", ok=not hits))
    # C3 cylinder-change zone in front of the cabinet
    cw, cd, ch = P("cabinet")
    cx0 = P("cabinet_x0")
    zone = box(cx0, W - cd - P("cyl_change_zone"), 0, cw, P("cyl_change_zone") - 1, 2000)
    hits = [n for n, p in parts.items() if p["role"] in ("equipment", "duct", "robot") and n != "gas_cabinet"
            and not n.startswith(("cylinder", "estop_cabinet")) and vol(zone, p["shape"]) > 1.0]
    res.append(dict(check="C3 cylinder-change zone in front of the cabinet clear", limit=f"{P('cyl_change_zone')} mm deep",
                    result=", ".join(hits) or "clear", ok=not hits))
    # C4 ceiling detector height
    bb = parts["detector_ceiling"]["shape"].BoundingBox()
    gap = H - bb.zmax
    res.append(dict(check="C4 hydrogen ceiling detector within the maker's distance of the ceiling",
                    limit=f"<= {P('ceiling_detector_max_gap')} mm", result=f"{gap:.0f} mm", ok=gap <= P("ceiling_detector_max_gap")))
    # C5 exhaust total
    tot = sum(P("exhaust_cfm").values())
    res.append(dict(check="C5 exhaust branches add up to REQ-931", limit=">= 600 cfm", result=f"{tot} cfm", ok=tot >= 600))
    # C6 floor area
    area = L * W / 1e6
    res.append(dict(check="C6 floor area", limit=">= 40 m2 (REQ-930)", result=f"{area:.0f} m2", ok=area >= 40))
    # C7 cabinet against the back wall
    gapw = W - parts["gas_cabinet"]["shape"].BoundingBox().ymax
    res.append(dict(check="C7 gas cabinet against the back wall (short exhaust run)", limit="<= 50 mm",
                    result=f"{gapw:.0f} mm", ok=gapw <= 50))
    # C8 service gap behind the enclosure
    sg = W - parts["enclosure"]["shape"].BoundingBox().ymax
    res.append(dict(check="C8 service gap behind the instrument enclosure", limit=f">= {P('service_gap')} mm",
                    result=f"{sg:.0f} mm", ok=sg >= P("service_gap")))
    return res


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                              cwd=HERE).stdout.strip() or "uncommitted"
    except Exception:  # noqa: BLE001
        return "unknown"


def render(parts, out: Path, commit: str, frames: int = 48):
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont

    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

    def font(sz):
        try:
            return ImageFont.truetype(font_path, sz)
        except OSError:
            return ImageFont.load_default()

    def mesh(shape):
        v, f = shape.tessellate(2.0, 0.3)
        pts = np.array([[p.x, p.y, p.z] for p in v])
        faces = np.hstack([[3, *t] for t in f])
        return pv.PolyData(pts, faces)

    def frame(pl, w, h, title, labels=True):
        pl.render()
        img = Image.fromarray(pl.screenshot(return_img=True))
        dr = ImageDraw.Draw(img)
        s = w / 1600
        if labels:
            ren = pl.renderer
            f = font(int(17 * s))
            placed, anchors = [], []
            for n, p in parts.items():
                if not p["label"]:
                    continue
                bb = p["shape"].BoundingBox()
                ren.SetWorldPoint(bb.center.x, bb.center.y, bb.zmax, 1.0)
                ren.WorldToDisplay()
                x, y, _ = ren.GetDisplayPoint()
                anchors.append((h - y, x, p["label"]))
            for ay, ax, text in sorted(anchors):  # top of the image first
                tw = dr.textlength(text, font=f)
                th = 22 * s
                lx, ly = ax + 6 * s, ay - th - 10 * s
                rect = [lx - 3, ly, lx + tw + 6, ly + th]
                for _ in range(12):  # move down until it clears every placed label
                    if not any(rect[0] < q[2] and q[0] < rect[2] and rect[1] < q[3] and q[1] < rect[3] for q in placed):
                        break
                    ly += th + 4
                    rect = [lx - 3, ly, lx + tw + 6, ly + th]
                placed.append(rect)
                dr.line([ax, ay, lx, ly + th / 2], fill=(40, 40, 40), width=max(1, int(1.5 * s)))
                dr.ellipse([ax - 3 * s, ay - 3 * s, ax + 3 * s, ay + 3 * s], fill=(40, 40, 40))
                dr.rectangle(rect, fill=(255, 255, 255), outline=(150, 150, 150))
                dr.text((lx + 1, ly + 1), text, fill=(20, 20, 20), font=f)
        dr.text((16 * s, 12 * s), title, fill=(10, 10, 10), font=font(int(24 * s)))
        dr.text((16 * s, h - 34 * s), f"Render, not a photo. Concept layout, agent-proposed sizes; checks passed at {commit}.",
                fill=(60, 60, 60), font=font(int(17 * s)))
        return img

    def scene(w, h):
        pl = pv.Plotter(off_screen=True, window_size=(w, h))
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        for n, p in parts.items():
            pl.add_mesh(mesh(p["shape"]), color=p["color"], opacity=p["opacity"], smooth_shading=False,
                        show_edges=False)
        pl.enable_parallel_projection()
        return pl

    title = "CNT growth lab: gas cabinet, exhaust, detection and robot path (safety layout, rev A)"
    w, h = 1600, 1000
    pl = scene(w, h)
    L, W, H = P("room")
    focal = (L / 2, W / 2 + 600, 900)
    pl.camera.focal_point = focal
    pl.camera.position = (focal[0] + 9000, focal[1] - 12000, focal[2] + 8000)
    pl.camera.up = (0, 0, 1)
    pl.camera.parallel_scale = 3900
    frame(pl, w, h, title).save(out / "safety_layout_still.png")
    pl.close()

    # turntable: 48 frames, half a turn and back is enough to read the layout
    import imageio.v2 as imageio
    w2, h2 = 960, 600
    pl = scene(w2, h2)
    pl.camera.focal_point = focal
    pl.camera.up = (0, 0, 1)
    pl.camera.parallel_scale = 3900
    imgs = []
    r = math.hypot(9000, 12000)
    for i in range(frames):
        az = math.radians(-53) + math.radians(110) * (0.5 - 0.5 * math.cos(2 * math.pi * i / frames))
        pl.camera.position = (focal[0] + r * math.cos(az), focal[1] + r * math.sin(az), focal[2] + 8000)
        imgs.append(np.asarray(frame(pl, w2, h2, "Safety layout, rev A (turntable)", labels=False)))
    pl.close()
    imageio.mimsave(out / "safety_layout_turntable.mp4", imgs, fps=12, macro_block_size=1)
    small = [np.asarray(Image.fromarray(im).resize((640, 400))) for im in imgs]
    imageio.mimsave(out / "safety_layout_turntable.gif", small, duration=1000 / 12, loop=0)
    subprocess.run(["gifsicle", "-O3", "--lossy=80", "-b", str(out / "safety_layout_turntable.gif")], check=False)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plant-fault", action="store_true", help="push the HEPA station into the robot path; must fail")
    ap.add_argument("--render", action="store_true", help="also render the still and the turntable (needs a display: xvfb-run)")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    parts = build(a.plant_fault)
    res = checks(parts)
    ok = all(r["ok"] for r in res)
    for r in res:
        print(("PASS " if r["ok"] else "FAIL ") + r["check"] + f": {r['result']} (limit {r['limit']})")
    if a.plant_fault:
        return 0 if ok else 1
    a.out.mkdir(parents=True, exist_ok=True)
    commit = git_commit()
    lines = ["# Safety layout checks (generated by `design/safety/cad/model.py`; do not edit)", "",
             f"Model at commit `{commit}` (the outputs were made from it). Units mm. Sizes are agent-proposed unless the "
             "parameter table says otherwise.", "", "| Check | Limit | Result | Pass |", "|---|---|---|---|"]
    lines += [f"| {r['check']} | {r['limit']} | {r['result']} | {'pass' if r['ok'] else '**FAIL**'} |" for r in res]
    lines += ["", "## Parameters", "", "| Parameter | Value | Source |", "|---|---|---|"]
    lines += [f"| {k} | `{json.dumps(v[0])}` | {v[1]} |" for k, v in PARAMS.items()]
    import OCP  # noqa: F401
    lines += ["", f"Versions: cadquery {cq.__version__}, Python {sys.version.split()[0]}."]
    (a.out / "checks.md").write_text("\n".join(lines) + "\n")
    (a.out / "parts.txt").write_text("\n".join(parts) + "\n")
    asm = cq.Assembly()
    for n, p in parts.items():
        if p["role"] != "path":
            asm.add(p["shape"], name=n, color=cq.Color(p["color"]))
    asm.export(str(a.out / "safety_layout_revA.step"))
    if not ok:
        return 1
    if a.render:
        render(parts, a.out, commit)
    return 0


if __name__ == "__main__":
    sys.exit(main())

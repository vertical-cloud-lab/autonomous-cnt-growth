"""At-line catalyst thickness station: concept sketch, checks, STEP export (metrology/README.md section 4).

Agent-proposed (PR 70 ping F-metrology, 2026-12-12). A fixed Film Sense FS-8 ellipsometer looks down at 65 deg
onto a coupon that a Zaber X-LSM100A carries from the robot's hand-off (the load end, nothing overhead) to under
the spot, and an X-VSR20A sets its height. The plane of incidence is along y, across the catalyst wedge; the
stage steps the coupon's 13 mm window along x, the wedge axis (the carrier's 44 mm axis in design/substrate).

This is a sketch from envelopes: the Zaber bodies and the Film Sense heads are boxes and cylinders sized from
the makers' specification pages and estimates, not the makers' CAD, so the fidelity gates of the
cad-and-visualization skill do not apply yet. Every dimension has its source in P.

Units: mm. Frame: breadboard top at z = 0, x along the stage, y across (plane of incidence), z up.

    /tmp/cadvenv/bin/python metrology/cad/station.py            # checks, STEP, parts list, report
    xvfb-run -a /tmp/cadvenv/bin/python metrology/cad/render.py # renders (imports build())
"""
from __future__ import annotations

import gzip
import json
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

# value, source. "estimate" means no maker drawing was read; the quote and Zaber's drawings replace them.
P = {
    "plate": ((300.0, 600.0, 12.7), "Thorlabs MB3060/M, 600 x 300 x 12.7 mm (BOM MTR6), turned so its 600 mm runs along the plane of incidence: the FS-8 arms span about 400 mm (its ex-situ base is 180 x 400 mm)"),
    "xs_len": (230.0, "estimate: X-LSM100A body (101.6 mm travel plus motor and end blocks)"),
    "xs_w": (35.0, "estimate: X-LSM body width"),
    "xs_h": (21.4, "LSM family profile, Edmund X-LSM100A listing (mechanical BOM M93 note)"),
    "xs_travel": (101.6, "Zaber X-LSM100A specification page, read 2026-12-12"),
    "xs_x0": (-35.0, "agent-proposed: stage body center, so the body ends at the plate edge and the far end of travel passes the window under the spot"),
    "carriage": ((50.0, 35.0), "estimate: X-LSM carriage top"),
    "adapter_t": (6.0, "agent-proposed: 6061 adapter plate, X carriage to Z stage"),
    "zs": ((60.0, 60.0, 45.0), "estimate: X-VSR20A body at the bottom of its travel"),
    "zs_travel": (20.0, "Zaber X-VSR20A specification page, read 2026-12-12"),
    "z_nominal": (10.0, "agent-proposed: middle of the Z travel at the nominal carrier stack"),
    "stack_tol": (0.15, "agent-proposed: quartz plate +/-0.1 mm plus coupon +/-0.025 mm plus nest, rounded up"),
    "nest": ((64.0, 48.0, 8.0), "agent-proposed: 6061 nest plate under a 44 x 32 mm carrier, 10 mm a side for pins and fingers"),
    "pin": ((3.0, 2.0), "agent-proposed: locating pin diameter and height above the nest top (carrier is 1.6 mm)"),
    "carrier": ((44.0, 32.0, 1.6), "growth carrier, design/growth/cad/model.py carrier_wx, carrier_wy, carrier_t (IF-01 open)"),
    "coupon": ((15.0, 0.5), "design/substrate/cad/model.py: coupon 15 mm, 0.5 mm Si"),
    "window": (13.0, "design/substrate/cad/model.py: 13.0 mm catalyst window, 1.0 mm bare ledge"),
    "aoi": (65.0, "Film Sense FS-8 ex-situ: 65 deg angle of incidence (metrology/research/optical.md)"),
    "wd": (70.0, "estimate: head face to the measurement point (ask Film Sense, quote question 2)"),
    "head": ((45.0, 110.0), "estimate: head body diameter and length"),
    "beam_r": (2.0, "agent-proposed: clearance radius around the beam axis"),
    "spot": ((0.25, 0.55), "Film Sense focused option: 0.25 x 0.55 mm"),
    "wedge_slope": (0.115, "nm per mm: a 0.5 to 2 nm Fe wedge across the 13 mm window (metrology/analysis)"),
    "fe_target": (0.05, "REQ-251: Fe to 0.05 nm (1 sigma)"),
    "points_min": (5, "REQ-251: at least 5 points along a wedge"),
    "pitch": (1.0, "agent-proposed: point spacing along the wedge, mm"),
    "post": ((30.0, 30.0), "agent-proposed: 6061 head posts, x by y"),
    "cover_t": (2.0, "agent-proposed: black ABS cover wall"),
    "corridor": ((100.0, 150.0, 250.0), "estimate: Hand-E and wrist envelope above the load position, x by y by z, until the cell model checks it"),
    "min_clear": (5.0, "agent-proposed: moving stack against anything fixed"),
    "t_point": (1.0, "Film Sense: about 1 s per point"),
    "t_move": (0.5, "agent-proposed: 1 mm step and settle on the X-LSM100A (26 mm/s maximum)"),
    "t_align": (5.0, "agent-proposed: height set from the FS-8's alignment reading"),
    "xs_speed": (26.0, "Zaber X-LSM100A: 26 mm/s maximum"),
    "t_robot": (15.0, "estimate: one robot place or pick at a docked station (the cell's S2 sequence moves a carrier in 136 s with drives)"),
    "t_limit": (180.0, "REQ-251: 3 minutes per coupon including robot handling"),
}
V = {k: v for k, (v, _) in P.items()}


def box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_between(p0, p1, r) -> cq.Workplane:
    """A cylinder of radius r from point p0 to point p1."""
    v = cq.Vector(*p1) - cq.Vector(*p0)
    return cq.Workplane(cq.Plane(origin=p0, xDir=_perp(v), normal=v)).circle(r).extrude(v.Length)


def _perp(v: cq.Vector) -> cq.Vector:
    a = cq.Vector(1, 0, 0) if abs(v.normalized().x) < 0.9 else cq.Vector(0, 1, 0)
    return v.cross(a).normalized()


def levels(zpos: float) -> dict:
    """Heights of the moving stack for a Z-stage position (0 to 20 mm)."""
    z = {"xs_top": V["xs_h"]}
    z["adapter_top"] = z["xs_top"] + V["adapter_t"]
    z["zs_top"] = z["adapter_top"] + V["zs"][2] + zpos
    z["nest_top"] = z["zs_top"] + V["nest"][2]
    z["carrier_top"] = z["nest_top"] + V["carrier"][2]
    z["coupon_top"] = z["carrier_top"] + V["coupon"][1]
    return z


Z_M = levels(V["z_nominal"])["coupon_top"]  # the measurement point's height: the nominal coupon surface
X_M = 0.0                                    # the measurement point's x (the heads sit here)
C_MIN = V["xs_x0"] - V["xs_travel"] / 2      # carriage center at the load end
C_MAX = V["xs_x0"] + V["xs_travel"] / 2


def head_axis(side: int):
    """Unit vector from the measurement point toward a head (side -1 source, +1 detector)."""
    a = math.radians(V["aoi"])
    return (0.0, side * math.sin(a), math.cos(a))


def build(carriage_x: float = C_MIN, zpos: float = V["z_nominal"]) -> dict:
    """Named parts at a carriage position (its center x) and a Z-stage position. Each part: shape, material,
    color, BOM line, moving or fixed."""
    parts = {}

    def add(name, shape, material, bom, moving, color="#9a9a9a"):
        parts[name] = dict(shape=shape, material=material, bom=bom, moving=moving, color=color)

    pl = V["plate"]
    add("base_plate", box(-pl[0] / 2, pl[0] / 2, -pl[1] / 2, pl[1] / 2, -pl[2], 0), "6061 (Thorlabs)", "MTR6", False, "#b4b4b4")
    x0, L, W, H = V["xs_x0"], V["xs_len"], V["xs_w"], V["xs_h"]
    add("x_stage", box(x0 - L / 2, x0 + L / 2, -W / 2, W / 2, 0, H - 2.0), "Zaber X-LSM100A body (envelope)", "MTR2", False, "#7a7a7a")
    z = levels(zpos)
    cl, cw = V["carriage"]
    c = carriage_x
    add("x_carriage", box(c - cl / 2, c + cl / 2, -cw / 2, cw / 2, H - 2.0, H), "X-LSM100A carriage (envelope)", "MTR2", True, "#6a6a6a")
    zx, zy, zh = V["zs"]
    add("adapter", box(c - zx / 2, c + zx / 2, -zy / 2, zy / 2, z["xs_top"], z["adapter_top"]), "6061", "MTR8", True, "#a8a8a8")
    add("z_stage", box(c - zx / 2, c + zx / 2, -zy / 2, zy / 2, z["adapter_top"], z["zs_top"]), "Zaber X-VSR20A (envelope)", "MTR3", True, "#7a7a7a")
    nx, ny, nt = V["nest"]
    add("nest", box(c - nx / 2, c + nx / 2, -ny / 2, ny / 2, z["zs_top"], z["nest_top"]), "6061", "MTR8", True, "#a8a8a8")
    kx, ky, kt = V["carrier"]
    pd, ph = V["pin"]
    pins = None
    for (px, py) in [(c - 10.0, -ky / 2 - pd / 2), (c + 10.0, -ky / 2 - pd / 2), (c - kx / 2 - pd / 2, 0.0)]:
        p = cq.Workplane("XY").circle(pd / 2).extrude(ph + kt).translate((px, py, z["nest_top"]))
        pins = p if pins is None else pins.union(p)
    add("nest_pins", pins, "steel dowel pins", "MTR8", True, "#5a5a5a")
    add("carrier", box(c - kx / 2, c + kx / 2, -ky / 2, ky / 2, z["nest_top"], z["carrier_top"]), "fused quartz", "(growth G30)", True, "#cfe3ec")
    s, t = V["coupon"]
    add("coupon", box(c - s / 2, c + s / 2, -s / 2, s / 2, z["carrier_top"], z["coupon_top"]), "Si", "(substrate)", True, "#5f6b73")
    w = V["window"]
    add("catalyst_window", box(c - w / 2, c + w / 2, -w / 2, w / 2, z["coupon_top"], z["coupon_top"] + 0.05),
        "Al2O3 and Fe wedge (drawn 0.05 mm thick)", "(substrate)", True, "#0072B2")

    d, hl = V["head"]
    m = (X_M, 0.0, Z_M)
    for side, name in [(-1, "head_source"), (+1, "head_detector")]:
        u = head_axis(side)
        p0 = tuple(m[i] + V["wd"] * u[i] for i in range(3))
        p1 = tuple(m[i] + (V["wd"] + hl) * u[i] for i in range(3))
        add(name, cyl_between(p0, p1, d / 2), "Film Sense FS-8 arm (envelope)", "MTR1", False, "#4d4d4d")
        # post from the plate to just under the head's midpoint, and a saddle block reaching the head
        mid = tuple(m[i] + (V["wd"] + hl / 2) * u[i] for i in range(3))
        pxw, pyw = V["post"]
        a = math.radians(V["aoi"])
        under = mid[2] - (d / 2) / math.sin(a)             # the arm's underside above the post's center
        low = under - (pyw / 2) / math.tan(a)              # ... and at the post's edge nearer the sample
        add(f"post_{name[5:]}", box(-pxw / 2, pxw / 2, mid[1] - pyw / 2, mid[1] + pyw / 2, 0, low - 1.0), "6061", "MTR7", False, "#a8a8a8")
        add(f"saddle_{name[5:]}", box(-pxw / 2, pxw / 2, mid[1] - pyw / 2, mid[1] + pyw / 2, low - 1.0, under + 4.0), "6061", "MTR7", False, "#a8a8a8")

    # light-tight cover over the heads: two side walls, a roof and a back wall; the -x side stays open for the
    # moving stack and has a hood down to 15 mm above the carrier's highest path
    ct = V["cover_t"]
    yo = 185.0
    zr = 205.0
    xa, xb = -30.0, 85.0
    cover = box(xa, xb, -yo - ct, -yo, 0, zr).union(box(xa, xb, yo, yo + ct, 0, zr)).union(
        box(xa, xb, -yo - ct, yo + ct, zr, zr + ct)).union(box(xb, xb + ct, -yo - ct, yo + ct, 0, zr + ct))
    hood_z = levels(V["zs_travel"])["coupon_top"] + 15.0
    cover = cover.union(box(xa, xa + ct, -yo, yo, hood_z, zr))
    add("cover", cover, "black ABS", "MTR9", False, "#3a3a3a")
    return parts


def beam(side: int, s0: float = 6.0):
    """Clearance cylinder around one beam, from s0 mm off the measurement point to the head face."""
    u = head_axis(side)
    p0 = tuple((X_M, 0.0, Z_M)[i] + s0 * u[i] for i in range(3))
    p1 = tuple((X_M, 0.0, Z_M)[i] + (V["wd"] - 0.5) * u[i] for i in range(3))
    return cyl_between(p0, p1, V["beam_r"])


def corridor(carriage_x: float = C_MIN):
    """The volume the robot's hand and wrist need above the load position (estimate, see P)."""
    cx, cy, cz = V["corridor"]
    zt = levels(V["zs_travel"])["coupon_top"]
    return box(carriage_x - cx / 2, carriage_x + cx / 2, -cy / 2, cy / 2, zt + 2.0, zt + 2.0 + cz)


def vol(a: cq.Workplane, b: cq.Workplane) -> float:
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0


def dist(a: cq.Workplane, b: cq.Workplane) -> float:
    return a.val().distance(b.val())


TOUCHING = {frozenset(p) for p in [
    ("x_stage", "x_carriage"), ("x_carriage", "adapter"), ("adapter", "z_stage"), ("z_stage", "nest"),
    ("nest", "nest_pins"), ("nest", "carrier"), ("carrier", "coupon"), ("coupon", "catalyst_window"),
    ("post_source", "saddle_source"), ("post_detector", "saddle_detector"), ("saddle_source", "head_source"),
    ("saddle_detector", "head_detector"), ("base_plate", "x_stage"), ("base_plate", "post_source"),
    ("base_plate", "post_detector"), ("base_plate", "cover")]}


def scan_positions() -> list[tuple[str, float]]:
    """Carriage centers for the measurement plan: bare ledge, wedge points every pitch, bare ledge."""
    w, s, p = V["window"], V["coupon"][0], V["pitch"]
    ledge = (w / 2 + s / 2) / 2  # middle of the 1 mm bare ledge
    xs = [("ledge -x", -ledge)]
    n = int((w - 2 * V["spot"][0]) // p) + 1
    first = -(n - 1) * p / 2
    xs += [(f"wedge {i + 1}", first + i * p) for i in range(n)]
    xs.append(("ledge +x", ledge))
    return [(name, X_M - x) for name, x in xs]  # carriage center that puts point x under the spot


def checks() -> list[tuple[str, bool, str]]:
    R = []
    # 1. interference in the load configuration and at both ends of the scan, at both ends of the Z travel
    configs = [("load, Z low", C_MIN, 0.0), ("load, Z high", C_MIN, V["zs_travel"])]
    sp = scan_positions()
    configs += [(f"{sp[0][0]}, Z high", sp[0][1], V["zs_travel"]), (f"{sp[-1][0]}, Z high", sp[-1][1], V["zs_travel"]),
                (f"{sp[0][0]}, Z nominal", sp[0][1], V["z_nominal"])]
    worst = 0.0
    clashes = []
    for label, cx, zp in configs:
        parts = build(cx, zp)
        names = list(parts)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                if frozenset((a, b)) in TOUCHING:
                    continue
                v = vol(parts[a]["shape"], parts[b]["shape"])
                if v > 1e-3:
                    clashes.append(f"{label}: {a}/{b} {v:.1f} mm3")
                worst = max(worst, v)
    R.append(("no interference (5 configurations, every pair)", not clashes, "; ".join(clashes) or f"largest overlap {worst:.4f} mm3"))

    # 2. moving stack against fixed parts over the whole travel: closest approach
    fixed = ["head_source", "head_detector", "post_source", "post_detector", "saddle_source", "saddle_detector", "cover"]
    moving = ["adapter", "z_stage", "nest", "nest_pins", "carrier", "coupon"]
    dmin, where = 1e9, ""
    import numpy as np
    for cx in np.linspace(C_MIN, C_MAX, 9):
        for zp in (0.0, V["zs_travel"]):
            parts = build(float(cx), zp)
            for f in fixed:
                for mv in moving:
                    d = dist(parts[f]["shape"], parts[mv]["shape"])
                    if d < dmin:
                        dmin, where = d, f"{mv} to {f} at carriage {cx:.1f} mm, Z {zp:.0f} mm"
    R.append(("moving stack clears everything fixed over the full travel", dmin >= V["min_clear"],
              f"closest {dmin:.1f} mm ({where}); limit {V['min_clear']:.1f} mm"))

    # 3. both beams unobstructed at every measurement point
    blocked = []
    for name, cx in sp:
        parts = build(cx, V["z_nominal"])
        for side in (-1, 1):
            b = beam(side)
            for pn, p in parts.items():
                if pn in ("catalyst_window",):
                    continue
                if vol(b, p["shape"]) > 1e-3:
                    blocked.append(f"{name}: {'source' if side < 0 else 'detector'} beam hits {pn}")
    R.append(("both beams clear at every measurement point", not blocked,
              "; ".join(blocked[:4]) or f"{len(sp)} points x 2 beams, {V['beam_r']:.0f} mm clearance radius"))

    # 4. robot corridor above the load position
    parts = build(C_MIN, V["zs_travel"])
    cor = corridor(C_MIN)
    dc = min(dist(cor, parts[f]["shape"]) for f in fixed)
    R.append(("nothing fixed in the robot's corridor at the load position", dc > 0.0,
              f"{V['corridor'][0]:.0f} x {V['corridor'][1]:.0f} x {V['corridor'][2]:.0f} mm corridor; closest fixed part {dc:.1f} mm away"))

    # 5. travel: load position and every measurement point inside the stage's travel
    need = [cx for _, cx in sp]
    ok = all(C_MIN - 1e-6 <= cx <= C_MAX + 1e-6 for cx in need)
    R.append(("stage travel covers the load position and every point", ok,
              f"carriage {C_MIN:.1f} to {max(need):.1f} mm used of {C_MIN:.1f} to {C_MAX:.1f} mm ({C_MAX - max(need):.1f} mm spare)"))

    # 6. height: the Z travel covers the stack tolerance around the nominal setting
    lo, hi = V["z_nominal"] - V["stack_tol"], V["z_nominal"] + V["stack_tol"]
    R.append(("Z travel covers the carrier stack's height spread", 0.0 <= lo and hi <= V["zs_travel"],
              f"needs {lo:.2f} to {hi:.2f} mm of 0 to {V['zs_travel']:.0f} mm"))

    # 7. the spot against the wedge, and the number of points
    dthk = V["wedge_slope"] * V["spot"][0]
    npts = len(sp) - 2
    R.append(("thickness change inside the spot is below the Fe target", dthk <= V["fe_target"],
              f"{V['wedge_slope']:.3f} nm/mm x {V['spot'][0]:.2f} mm (short axis along the wedge) = {dthk:.3f} nm; target {V['fe_target']:.2f} nm"))
    R.append(("enough points along the wedge", npts >= V["points_min"],
              f"{npts} wedge points at {V['pitch']:.1f} mm plus 2 bare-ledge points; REQ-251 asks for {V['points_min']}"))

    # 8. time per coupon
    t_meas = len(sp) * (V["t_point"] + V["t_move"])
    t_travel = 2 * (max(need) - C_MIN) / V["xs_speed"]
    t = 2 * V["t_robot"] + V["t_align"] + t_meas + t_travel
    R.append(("time per coupon including robot place and pick", t <= V["t_limit"],
              f"{t:.0f} s = place {V['t_robot']:.0f} + align {V['t_align']:.0f} + {len(sp)} points {t_meas:.1f} + travel {t_travel:.1f} + pick {V['t_robot']:.0f}; limit {V['t_limit']:.0f} s"))

    # 9. footprint on the breadboard (the X stage overhangs nothing)
    parts = build(C_MIN, 0.0)
    bb = None
    for pn, p in parts.items():
        b = p["shape"].val().BoundingBox()
        bb = b if bb is None else bb.add(b)
    pl = V["plate"]
    inside = bb.xmin >= -pl[0] / 2 - 1e-6 and bb.xmax <= pl[0] / 2 + 1e-6 and bb.ymin >= -pl[1] / 2 - 1e-6 and bb.ymax <= pl[1] / 2 + 1e-6
    R.append(("station stays on its 300 x 600 mm breadboard", inside,
              f"x {bb.xmin:.0f} to {bb.xmax:.0f} mm, y {bb.ymin:.0f} to {bb.ymax:.0f} mm, height {bb.zmax:.0f} mm"))
    return R


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    R = checks()
    ok = all(r[1] for r in R)
    parts = build(C_MIN, V["z_nominal"])
    asm = cq.Assembly(name="thickness_station_revA")
    for n, p in parts.items():
        asm.add(p["shape"], name=n, color=cq.Color(p["color"]))
    step = OUT / "station_revA.step"
    asm.export(str(step))
    Path(str(step) + ".gz").write_bytes(gzip.compress(step.read_bytes(), mtime=0))
    step.unlink()
    (OUT / "parts.txt").write_text("\n".join(parts) + "\n")
    res = {"checks": [{"name": n, "pass": bool(p), "detail": d} for n, p, d in R], "all_pass": ok,
           "measurement_point": {"x": X_M, "y": 0.0, "z": round(Z_M, 2)},
           "carriage_range": [C_MIN, C_MAX], "scan": [[n, round(x, 2)] for n, x in scan_positions()],
           "parameters": {k: {"value": v, "source": s} for k, (v, s) in P.items()}}
    (OUT / "checks.json").write_text(json.dumps(res, indent=1) + "\n")
    lines = ["# Thickness station, rev A: checks", "",
             "Written by [`station.py`](../station.py); concept sketch from envelopes (see the parameter sources in",
             "`checks.json`). Units: mm.", "", "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {n} | {'pass' if p else 'FAIL'} | {d} |" for n, p, d in R]
    lines += ["", "| Part | Material | BOM | Moves |", "|---|---|---|---|"]
    lines += [f"| {n} | {p['material']} | {p['bom']} | {'yes' if p['moving'] else 'no'} |" for n, p in parts.items()]
    (OUT / "report.md").write_text("\n".join(lines) + "\n")
    for n, p, d in R:
        print(("PASS " if p else "FAIL ") + n + ": " + d)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

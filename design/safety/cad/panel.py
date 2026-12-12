"""Safety and control panel, rev A.

The AutomationDirect (Saginaw) SCE-30H2408LP wall enclosure with its SCE-30P24 subpanel, three DN-R35S1
rails, T1-1515W-1 duct, and every DIN-rail device in control/bom-control.csv and design/safety/bom.csv,
each placed from the shared library (cad/library/<vendor>/<part>/) by its rail_seat datum. The two
PS-1270 F2 batteries sit in a bent-steel tray (the one custom part here). The checks run on every call
and exit non-zero on a failure.

Frame: the enclosure's. The origin is at the center of the outside back face, on the wall; X is right
(facing the door), Y up, Z toward the door. Units mm. Every part comes from build("drawing"), the
committed reconstruction, so the STEP and renders written here carry no vendor geometry (AutomationDirect,
Banner and Mean Well do not allow their files to be redistributed; see each part.yaml).

    /tmp/cadvenv/bin/python design/safety/cad/panel.py               # checks and parts list
    /tmp/cadvenv/bin/python design/safety/cad/panel.py --step        # also the 26 MB STEP (not committed)
    xvfb-run -a /tmp/cadvenv/bin/python design/safety/cad/panel.py --render
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "cad" / "library"))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

OUT = HERE.parent / "out" / "cad"

# value, source. Library parts carry their own dimensions and sources in part.yaml.
PARAMS = {
    "subpanel_face_z": (30.5, "SCE-30H2408LP datum subpanel_face (Saginaw STEP)"),
    "door_inside_z": (228.5, "SCE-30H2408LP datum door_inside; 198 mm usable depth per the drawing"),
    "subpanel": ((531.8, 684.2), "SCE-30P24 (Saginaw STEP)"),
    "rail_height": (7.5, "DN-R35S1 drawing (EN 60715 35 x 7.5)"),
    "duct": (40.0, "T1-1515W-1: 1.5 x 1.5 in."),
    "edge_margin": (10.0, "agent-proposed: duct and rail inset from the subpanel edge"),
    "wiring_room": (25.0, "agent-proposed, common panel practice: terminal face to duct"),
    "psu_clearance_top_bottom_side": ((40.0, 20.0, 5.0), "Mean Well DIN-rail installation guidance as recalled "
                                      "(40 mm above, 20 mm below, 5 mm beside at full load); confirm in the "
                                      "SDR-240 instruction manual"),
    "door_margin": (10.0, "agent-proposed: nearest part to the door's inside face"),
    "device_gap": (1.0, "agent-proposed: gap between rail devices whose bus engagement is not drawn"),
    "screw": ("M6 x 1.0 x 10 mm socket head cap screw, stainless (Thorlabs SH6MS10)", "agent-proposed; the in-situ BOM already "
              "buys it (line C26); tapped M6 holes in the 11 ga subpanel (about 3 threads engaged)"),
    "screw_head": ((10.0, 6.0), "ISO 4762 M6 socket head: 10 mm diameter, 6 mm high"),
    "screw_length": (10.0, "SH6MS10"),
    "tap_drill": (5.0, "M6 x 1.0 tap drill; threads drawn at the tap drill diameter"),
    "battery_tray_t": (1.9, "agent-proposed: 14 ga steel, bent"),
    "heat_load_w": (48.0, "agent estimate (supplies' losses at about 30 % load, PLC, Pi 5 about 8 W, "
                    "switch, safety controller, two contactor coils)"),
    "heat_margin": (1.5, "agent-proposed factor on the heat load"),
    "k_enclosure": (5.5, "W/(m2 K), painted steel enclosure, free convection (common enclosure-maker value)"),
    "lab_max_c": (25.0, "assumed lab air temperature"),
    "inside_max_c": (40.0, "agent-proposed: keeps the VRLA batteries and the 55 C-rated devices well inside "
                     "their ratings"),
}


def P(k):
    return PARAMS[k][0]


SUB_Z, DOOR_Z = P("subpanel_face_z"), P("door_inside_z")
SUB_W, SUB_H = P("subpanel")
RAIL_Z = SUB_Z + P("rail_height")      # rail front face: every device's rail_seat datum lands here
DUCT, EDGE, WIRE = P("duct"), P("edge_margin"), P("wiring_room")
PSU_TOP, PSU_BOT, PSU_SIDE = P("psu_clearance_top_bottom_side")
X_LEFT = -SUB_W / 2 + EDGE                       # no left vertical duct: rails run to the edge margin
X_VDUCT = SUB_W / 2 - EDGE - DUCT                # right vertical duct, x from here to +DUCT
SCREW_HEAD_D, SCREW_HEAD_H = P("screw_head")
TAP = P("tap_drill")
THREAD_V = math.pi / 4 * (6.0 ** 2 - TAP ** 2) * 3.04  # thread engagement drawn as overlap: M6 major vs. tap drill, 11 ga plate

# Rails top to bottom: (tag, library part, role, side gap after it in mm or None for the default).
EB = "automationdirect/DN-EB35"
ROWS = {
    "R1 power": [
        ("EB1", EB, "end bracket", 0.0),
        ("QF0", "automationdirect/WMZT2C10", "main breaker, UL 489, 2-pole 10 A (control E819)", None),
        ("F1", "automationdirect/WMZS1C04", "SDR-240-24 AC input", None),
        ("F2", "automationdirect/WMZS1C04", "SDR-120-24 AC input", None),
        ("F3", "automationdirect/WMZS1C04", "DRC-100B AC input", None),
        ("F4", "automationdirect/WMZS1C04", "24 V field devices (detectors, switches)", None),
        ("F5", "automationdirect/WMZS1C04", "24 V outputs (valves, tower light)", None),
        ("F6", "automationdirect/WMZS1C04", "24 V PLC and switch", PSU_SIDE),
        ("PS1", "mean-well/SDR-240-24", "24 V 10 A control supply (E811)", PSU_SIDE),
        ("PS2", "mean-well/SDR-120-24", "24 V 5 A safety-output supply (SF11)", PSU_SIDE),
        ("PS3", "mean-well/DRC-100B", "27.6 V supply with battery charger, UPS (SF12)", PSU_SIDE),
        ("PS4", "mean-well/DDR-30G-5", "24 to 5 V DC-DC (E812)", 0.0),
        ("EB2", EB, "end bracket", None),
    ],
    "R2 control": [
        ("EB3", EB, "end bracket", 0.0),
        ("CPU", "automationdirect/P1-540", "PLC CPU (E805)", None),
        ("DI", "automationdirect/P1-16ND3", "16 DC inputs (E806)", None),
        ("DO", "automationdirect/P1-08TD2", "8 DC outputs (E807)", None),
        ("TC", "automationdirect/P1-04THM", "4 thermocouple inputs (E808)", None),
        ("AI", "automationdirect/P1-08ADL-1", "8 x 4-20 mA inputs (E809)", 4.0),
        ("SW", "automationdirect/SE3-SW8U", "Ethernet switch (E813)", 4.0),
        ("SC", "banner/XS26-2", "safety controller (SF1)", 0.0),
        ("SI", "banner/XS16SI", "safety input expansion (SF2)", 0.0),
        ("SO", "banner/XS2SO", "safety output expansion (SF3)", 4.0),
        ("KM1", "automationdirect/CWBS9-33-30C03", "safety contactor 1 (SF10)", None),
        ("KM2", "automationdirect/CWBS9-33-30C03", "safety contactor 2 (SF10)", 0.0),
        ("EB4", EB, "end bracket", None),
    ],
    "R3 terminals": (
        [("EB5", EB, "end bracket", 0.0)]
        + [(f"PE{i}", "automationdirect/DN-QG12", "protective earth terminal", 0.0) for i in range(1, 5)]
        + [(f"X{i}", "automationdirect/DN-T12-A", "feed-through terminal", 0.0) for i in range(1, 29)]
        + [("EB6", EB, "end bracket", 4.0)]
        + [("PC", "waveshare/PI5-CASE-DIN-RAIL-B", "supervisor computer, Raspberry Pi 5 in a DIN case (E814, E832)", None)]
    ),
}
# Banner expansion modules: the drawings (174026, 174028) give a 25.0 mm body; the side bus plug
# protrudes past it on the left and seats in the left neighbor's socket.
BUS_PLUG_BODY = {"banner/XS16SI": 25.0, "banner/XS2SO": 25.0}
COLORS = {"automationdirect/DN-EB35": "#3a3a3a", "automationdirect/DN-QG12": "#d8c81c", "automationdirect/DN-T12-A": "#b8b8b8",
          "mean-well": "#c9ccd1", "automationdirect/P1": "#4d5560", "banner/XS": "#e3b505", "automationdirect/WMZ": "#ececec",
          "automationdirect/CWBS9": "#5b6b7c", "automationdirect/SE3": "#2f6f9f", "waveshare": "#eeeeea"}


def color_for(ref):
    for k, c in COLORS.items():
        if ref.startswith(k):
            return c
    return "#8a8f96"


_CACHE: dict = {}


def lib(ref) -> cq.Shape:
    if ref not in _CACHE:
        wp, used = L.load_module(ref).build("drawing")
        _CACHE[ref] = wp.val()
    return _CACHE[ref]


def bb(shape):
    b = shape.BoundingBox()
    return b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax


def device_clearance(ref):
    """Wiring or convection room above and below a device (mm)."""
    if ref.startswith("mean-well/"):
        return PSU_TOP, PSU_BOT
    return WIRE, WIRE


def build() -> dict:
    parts = {}

    def add(name, shape, color, role, ref=None, label=None, opacity=1.0, bom=None, rail=None, seat=None):
        parts[name] = dict(shape=shape, color=color, role=role, ref=ref, label=label, opacity=opacity, bom=bom,
                           rail=rail, seat=seat)

    enc = lib("automationdirect/SCE-30H2408LP")
    add("panel enclosure", enc, "#9aa0a6", "enclosure", "automationdirect/SCE-30H2408LP", "SCE-30H2408LP enclosure",
        opacity=0.18, bom="control E817")
    sub = lib("automationdirect/SCE-30P24").moved(cq.Location(cq.Vector(0, 0, SUB_Z)))
    screws = []           # (x, y, z_seat, through) screw seats; holes are cut later
    # ---- duct: the top edge, between the rails, under the terminals; one vertical duct on the right
    y = SUB_H / 2 - EDGE
    ducts = [("D1", y - DUCT, X_LEFT, X_VDUCT)]
    y -= DUCT
    rails = {}
    batt_w = None
    for row, items in ROWS.items():
        shapes = [(tag, ref, role, gap, lib(ref)) for tag, ref, role, gap in items]
        # rail height: highest position that keeps every device's clearance to the duct above
        y_rail = min(y - device_clearance(ref)[0] - bb(s)[3] for _, ref, _, _, s in shapes)
        if row.startswith("R3"):
            y_rail = min(y_rail, y - WIRE - 23.5)
        # place along X from the left, leaving the first rail slot free for a screw
        x = X_LEFT + 22.0
        placed = []
        for tag, ref, role, gap, s in shapes:
            x0, x1 = bb(s)[0], bb(s)[1]
            if ref in BUS_PLUG_BODY:                       # bus plug overlaps the left neighbor
                x0 = x1 - BUS_PLUG_BODY[ref]
            dx = x - x0
            placed.append((tag, ref, role, s.moved(cq.Location(cq.Vector(dx, y_rail, RAIL_Z))), dx))
            x = dx + x1 + (P("device_gap") if gap is None else gap)
        x_end = x
        rail_len = (X_VDUCT - 2.0 - X_LEFT) if not row.startswith("R3") else None
        rails[row] = dict(y=y_rail, x_end=x_end, items=placed, length=rail_len)
        low = min(y_rail + bb(s)[2] - device_clearance(ref)[1] for _, ref, _, _, s in shapes)
        y = low
        if row.startswith("R3"):
            rails[row]["bottom"] = low
        else:
            ducts.append((f"D{len(ducts) + 1}", y - DUCT, X_LEFT, X_VDUCT))
            y -= DUCT
    # ---- batteries and tray, lower right, right of the terminal rail
    bat = lib("power-sonic/PS-1270F2")
    bx0, bx1, by0, by1, bz0, bz1 = bb(bat)               # battery frame: L along X, W along Y, H up Z
    t = P("battery_tray_t")
    gap_b = 3.0
    tray_w = 2 * (by1 - by0) + gap_b + 2 * 1.5 + 2 * t
    tray_x1 = X_VDUCT - 6.0
    tray_x0 = tray_x1 - tray_w
    tray_base_y = -SUB_H / 2 + EDGE + 16.0             # leaves a 14 mm tab below the base for the screws
    tray_d = (bx1 - bx0) + 2.0 + t                       # battery length plus clearance plus the front lip
    tray = (L.box(tray_x0, tray_x1, tray_base_y - t, tray_base_y, SUB_Z + t, SUB_Z + t + tray_d)
            .union(L.box(tray_x0, tray_x1, tray_base_y - t - 14.0, tray_base_y + 70.0, SUB_Z, SUB_Z + t))     # back flange with the screw tab
            .union(L.box(tray_x0, tray_x1, tray_base_y - t, tray_base_y + 20.0, SUB_Z + t + tray_d - t, SUB_Z + t + tray_d))  # front lip
            .union(L.box(tray_x0, tray_x0 + t, tray_base_y - t, tray_base_y + 45.0, SUB_Z + t, SUB_Z + t + tray_d))   # side walls
            .union(L.box(tray_x1 - t, tray_x1, tray_base_y - t, tray_base_y + 45.0, SUB_Z + t, SUB_Z + t + tray_d)))
    tray_screws = [(tray_x0 + tray_w * f, tray_base_y - t - 7.0) for f in (0.25, 0.75)]   # in the tab, below the batteries
    for sx, sy in tray_screws:
        tray = tray.cut(L.cyl(3.25, SUB_Z - 1, SUB_Z + t + 1, sx, sy))
    add("battery tray", tray.val(), "#5f6670", "custom", None, "battery tray (custom, 14 ga)", bom="control E828")
    for i, s in enumerate((-1, 1)):
        xc = (tray_x0 + tray_x1) / 2 + s * ((by1 - by0) + gap_b) / 2
        # battery frame -> enclosure: length X_b -> +Z, width Y_b -> +X, height Z_b -> +Y (rotation about (1,1,1) by -120 deg)
        b = bat.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 1, 1), -120)
        c = b.BoundingBox()
        b = b.moved(cq.Location(cq.Vector(xc - c.center.x, tray_base_y - c.ymin, SUB_Z + t + 0.5 - c.zmin)))
        add(f"BT{i + 1}", b, "#2b2b2b", "battery", "power-sonic/PS-1270F2", "PS-1270 F2 battery" if i == 0 else None,
            bom="SF31")
    batt_top = max(parts[n]["shape"].BoundingBox().ymax for n in ("BT1", "BT2"))
    # ---- terminal rail: left of the tray
    r3 = rails["R3 terminals"]
    r3["length"] = tray_x0 - 12.0 - X_LEFT
    ducts.append(("D4", r3["bottom"] - DUCT, X_LEFT, tray_x0 - 6.0))
    ducts.append(("D5 (vertical)", -SUB_H / 2 + EDGE, None, None))
    # ---- rails, devices, rail screws
    for row, r in rails.items():
        rail = L.load_module("automationdirect/DN-R35S1").cut(r["length"]).val()
        rail = rail.moved(cq.Location(cq.Vector(X_LEFT, r["y"], RAIL_Z)))
        add(f"{row.split()[0]} rail", rail, "#b0b4b8", "rail", "automationdirect/DN-R35S1",
            f"DN-R35S1 rail, {r['length']:.0f} mm" if row.startswith("R1") else None, bom="control E821")
        spans = [(it[3].BoundingBox().xmin, it[3].BoundingBox().xmax) for it in r["items"]]
        slots = [X_LEFT + 12.5 + 25.0 * k for k in range(int(r["length"] // 25) + 1) if 12.5 + 25.0 * k + 9.0 <= r["length"] - 2]
        free = [s for s in slots if all(s + SCREW_HEAD_D / 2 + 1.0 < a or s - SCREW_HEAD_D / 2 - 1.0 > b for a, b in spans)]
        pick = sorted({free[0], free[-1]} | ({min(free, key=lambda s: abs(s - (free[0] + free[-1]) / 2))} if len(free) > 2 else set())) if free else []
        r["screws"] = pick
        for s in pick:
            screws.append((f"{row.split()[0]} rail screw x{s:.0f}", s, r["y"], SUB_Z + 1.0))
        for tag, ref, role, shape, dx in r["items"]:
            add(tag, shape, color_for(ref), "device", ref, None if ref in (EB, "automationdirect/DN-T12-A", "automationdirect/DN-QG12") or tag in ("F2", "F3", "F4", "F5", "F6") else f"{tag}: {ref.split('/')[1]}",
                bom=role, rail=row, seat=(dx, r["y"], RAIL_Z))
    # ---- duct pieces (cut to length) and their screws
    T1 = L.load_module("automationdirect/T1-1515W-1")

    P24 = L.load_module("automationdirect/SCE-30P24")
    sub_holes = [(sx * P24.STUD_X / 2, sy * P24.STUD_Y / 2, P24.HOLE_D / 2) for sx in (-1, 1) for sy in (-1, 1)]
    sub_holes += [(sx * P24.AUX_HOLES[0], sy * P24.AUX_HOLES[1], P24.AUX_D / 2) for sx in (-1, 1) for sy in (-1, 1)]

    def stations(length, fracs, place):
        """Duct screws go through the duct's own 6.5 x 14 mm base slots (pitch 50 mm); the head bears on the base,
        or on the boss top where the slot runs through one of the duct's bosses. The tapped hole keeps a head's
        width clear of the subpanel's stud and auxiliary holes. Returns (x along the duct, seat above the panel)."""
        _, _, x0 = T1.BASE_SLOTS[0]
        bosses = [T1.BOSS_FIRST + T1.BOSS_PITCH * k for k in range(int(length // T1.BOSS_PITCH) + 1)
                  if T1.BOSS_FIRST + T1.BOSS_PITCH * k + T1.BOSS_D0 / 2 <= length]
        slots = [x0 + T1.BASE_SLOT_PITCH * j for j in range(int(length // T1.BASE_SLOT_PITCH) + 1)]
        slots = [x for x in slots if SCREW_HEAD_D / 2 + 1.0 <= x <= length - SCREW_HEAD_D / 2 - 1.0
                 and all(math.dist(place(x), (hx, hy)) >= hr + SCREW_HEAD_D / 2 + 1.0 for hx, hy, hr in sub_holes)]
        pick = sorted({min(slots, key=lambda x: abs(x - f * length)) for f in fracs})
        return [(x, T1.BASE + (T1.BOSS_H if any(abs(x - b) < 0.01 for b in bosses) else 0.0)) for x in pick]

    for name, y0, xa, xb in ducts:
        if xa is None:
            length = SUB_H - 2 * EDGE
            d = T1.cut(length).val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90)
            d = d.moved(cq.Location(cq.Vector(X_VDUCT + DUCT / 2, y0, SUB_Z)))
            place = lambda x: (X_VDUCT + DUCT / 2, y0 + x)  # noqa: E731
            pts = [(*place(x), seat) for x, seat in stations(length, (0.05, 0.35, 0.65, 0.95), place)]
        else:
            length = xb - xa
            d = T1.cut(length).val().moved(cq.Location(cq.Vector(xa, y0 + DUCT / 2, SUB_Z)))
            place = lambda x: (xa + x, y0 + DUCT / 2)  # noqa: E731
            pts = [(*place(x), seat) for x, seat in stations(length, (0.08, 0.5, 0.92) if length > 300 else (0.1, 0.9), place)]
        for px, py, seat in pts:
            screws.append((f"{name} screw ({px:.0f}, {py:.0f})", px, py, SUB_Z + seat))
        add(f"{name} duct", d, "#d5dae0", "duct", "automationdirect/T1-1515W-1",
            "T1-1515W-1 duct" if name == "D1" else None, bom=f"control E820, {length:.0f} mm")
    # tray screws seat on the back flange
    for sx, sy in tray_screws:
        screws.append((f"tray screw ({sx:.0f})", sx, sy, SUB_Z + t))
    # ---- subpanel with tapped holes (drawn at the tap drill), and the library screws (thread at its major diameter)
    screw = lib("thorlabs/SH6MS10").rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)  # head toward the door
    for name, sx, sy, zseat in screws:
        sub = sub.cut(L.cyl(TAP / 2, SUB_Z - 4, SUB_Z + 0.01, sx, sy).val())
        # the shank passes the rail slot, duct base slot or tray hole (all wider than the shank) and threads into its tapped hole
        add(name, screw.moved(cq.Location(cq.Vector(sx, sy, zseat))), "#6b6f73", "screw", "thorlabs/SH6MS10",
            None, bom="control E827")
    add("panel subpanel", sub, "#f4f4f0", "subpanel", "automationdirect/SCE-30P24", "SCE-30P24 subpanel", bom="control E818")
    parts["_meta"] = dict(rails=rails, ducts=ducts, batt_top=batt_top, tray=(tray_x0, tray_x1, tray_base_y, tray_d),
                          role="meta", shape=None)
    return parts


def vol(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:  # noqa: BLE001
        return float("nan")


# Engagements that are real joints, with the largest overlap the reconstruction may show (mm3).
def allowed(a, b, pa, pb):
    roles = {pa["role"], pb["role"]}
    if roles == {"device", "rail"}:
        dev, rail_name = (pa, b) if pa["role"] == "device" else (pb, a)
        if rail_name.startswith(dev["rail"].split()[0] + " "):
            return 2500.0, "DIN clip hooks the rail flanges (reconstruction extrudes the clip across the width)"
    if roles == {"screw", "subpanel"}:
        return THREAD_V * 1.15, "M6 thread engages the tapped hole (hole drawn at the 5.0 mm tap drill)"
    if roles == {"device"} and {pa.get("ref"), pb.get("ref")} & set(BUS_PLUG_BODY):
        return 2000.0, "Banner bus blade and side rim nest in the left neighbor's right side (recess not drawn)"
    return 0.0, ""


def checks(parts) -> list[dict]:
    meta = parts["_meta"]
    real = {n: p for n, p in parts.items() if n != "_meta"}
    res = []

    def rec(check, limit, result, ok):
        res.append(dict(check=check, limit=limit, result=result, ok=bool(ok)))

    # C1 fit on the subpanel and inside the door
    worst_z = max(p["shape"].BoundingBox().zmax for n, p in real.items() if p["role"] not in ("enclosure",))
    rec("C1 depth: nearest part to the door's inside face", f">= {P('door_margin')} mm",
        f"{DOOR_Z - worst_z:.1f} mm (max z {worst_z:.1f})", DOOR_Z - worst_z >= P("door_margin"))
    out = []
    for n, p in real.items():
        if p["role"] in ("enclosure", "subpanel"):
            continue
        b = p["shape"].BoundingBox()
        if b.xmin < -SUB_W / 2 - 0.01 or b.xmax > SUB_W / 2 + 0.01 or b.ymin < -SUB_H / 2 - 0.01 or b.ymax > SUB_H / 2 + 0.01:
            out.append(n)
    rec("C2 every part inside the subpanel outline", "0 outside", f"{len(out)} outside {out[:4]}", not out)
    # C3 interference, exact booleans with a bounding-box prefilter
    names = [n for n in real if real[n]["role"] != "enclosure"]
    bad, engaged, n_pairs = [], [], 0
    for a, b in itertools.combinations(names, 2):
        A, B = real[a]["shape"].BoundingBox(), real[b]["shape"].BoundingBox()
        if A.xmin > B.xmax or B.xmin > A.xmax or A.ymin > B.ymax or B.ymin > A.ymax or A.zmin > B.zmax or B.zmin > A.zmax:
            continue
        n_pairs += 1
        v = vol(real[a]["shape"], real[b]["shape"])
        lim, why = allowed(a, b, real[a], real[b])
        if v > 1.0 and v <= lim:
            engaged.append((a, b, v, why))
        elif v > 1.0 or math.isnan(v):
            bad.append((a, b, v))
    # enclosure against everything: the enclosure is a hollow shell, so test against it too
    enc = real["panel enclosure"]["shape"]
    for n in names:
        v = vol(enc, real[n]["shape"])
        if v > 1.0:
            bad.append(("panel enclosure", n, v))
    rec("C3 interference (exact booleans, every pair whose boxes meet)", "0 mm3 except listed joints",
        f"{n_pairs} pairs tested; {len(bad)} clashes {[(a, b, round(v)) for a, b, v in bad[:5]]}; "
        f"{len(engaged)} joints within their limits", not bad)
    # C4 rail seating: every device's seat on its rail's front face, and its clip spans the rail
    unseated = []
    for n, p in real.items():
        if p["role"] != "device":
            continue
        r = meta["rails"][p["rail"]]
        b = p["shape"].BoundingBox()
        if abs(p["seat"][1] - r["y"]) > 1e-6 or abs(p["seat"][2] - RAIL_Z) > 1e-6 or b.ymin > r["y"] - 17.5 or b.ymax < r["y"] + 17.5:
            unseated.append(n)
    rec("C4 rail seat: datum on the rail's front face, body spans the 35 mm rail", "all devices",
        f"{sum(p['role'] == 'device' for p in real.values()) - len(unseated)} seated, {len(unseated)} not {unseated[:4]}", not unseated)
    # C5 rail fill and screws
    msgs, ok5 = [], True
    for row, r in meta["rails"].items():
        used = max(it[3].BoundingBox().xmax for it in r["items"]) - X_LEFT
        ok = used <= r["length"] - 2 and len(r["screws"]) >= 2
        ok5 &= ok
        msgs.append(f"{row.split()[0]} {used:.0f}/{r['length']:.0f} mm, {len(r['screws'])} screws")
    rec("C5 rail fill and fixing", "devices within the rail; >= 2 screws per rail in free slots", "; ".join(msgs), ok5)
    # C6 wiring and convection room between devices and the ducts
    worst = []
    duct_boxes = [p["shape"].BoundingBox() for p in real.values() if p["role"] == "duct"]
    for n, p in real.items():
        if p["role"] != "device":
            continue
        b = p["shape"].BoundingBox()
        up, down = device_clearance(p["ref"])
        for d in duct_boxes:
            if d.xmin > b.xmax or b.xmin > d.xmax:
                continue
            if d.ymin >= b.ymax:
                worst.append((d.ymin - b.ymax - up, n, "above"))
            elif d.ymax <= b.ymin:
                worst.append((b.ymin - d.ymax - down, n, "below"))
    nearest = {}
    for m, n, side in worst:   # only the nearest duct above and below each device counts
        k = (n, side)
        nearest[k] = min(nearest.get(k, (1e9,)), (m,))
    fails = [(k, v[0]) for k, v in nearest.items() if v[0] < -0.01]
    tight = min(nearest.items(), key=lambda kv: kv[1][0])
    rec("C6 room to the ducts (25 mm wiring; supplies 40 above, 20 below)", "margin >= 0",
        f"tightest {tight[0][0]} {tight[0][1]}: {round(tight[1][0], 1) + 0.0:.1f} mm; {len(fails)} short", not fails)
    # C7 batteries: on the tray, terminals clear of the duct above
    tx0, tx1, tby, td = meta["tray"]
    bts = [real[n]["shape"].BoundingBox() for n in ("BT1", "BT2")]
    on_tray = all(abs(b.ymin - tby) < 0.01 and tx0 < b.xmin and b.xmax < tx1 for b in bts)
    above = [d.ymin - meta["batt_top"] for d in duct_boxes if d.xmax > tx0 and d.xmin < tx1 and d.ymin > meta["batt_top"]]
    room = min(above) if above else float("inf")
    rec("C7 batteries on the tray; terminal room under the next duct", f">= {WIRE} mm",
        f"on tray: {on_tray}; {room:.1f} mm to the duct above", on_tray and room >= WIRE)
    # C8 heat rise
    a_m2 = (0.6096 * 0.762) + 2 * (0.762 * 0.2032) + 2 * (0.6096 * 0.2032)   # front, sides, top and bottom (back on the wall)
    q = P("heat_load_w") * P("heat_margin")
    dt = q / (P("k_enclosure") * a_m2)
    inside = P("lab_max_c") + dt
    rec("C8 heat rise, sealed enclosure, free convection", f"inside <= {P('inside_max_c')} C",
        f"{q:.0f} W over {a_m2:.2f} m2: +{dt:.1f} K, {inside:.1f} C inside", inside <= P("inside_max_c"))
    rec("C9 screw heads wider than the rail slots", "head > 6.3 mm slot", f"{SCREW_HEAD_D} mm head", SCREW_HEAD_D > 6.3)
    res.append(dict(check="_engaged", limit="", result=engaged, ok=True))
    return res


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, cwd=HERE).stdout.strip()
    except OSError:
        return "unknown"


def bom_counts(parts) -> dict:
    from collections import Counter
    c = Counter()
    for n, p in parts.items():
        if n == "_meta":
            continue
        if p["role"] in ("device", "battery"):
            c[p["ref"]] += 1
        elif p["role"] == "screw":
            c["M6 x 10 mm cap screw (SH6MS10)"] += 1
    rails = [p for p in parts.values() if p.get("role") == "rail"]
    c["DN-R35S1 rail length (mm)"] = round(sum(p["shape"].BoundingBox().xlen for p in rails))
    ducts = [p for p in parts.values() if p.get("role") == "duct"]
    c["T1-1515W-1 duct length (mm)"] = round(sum(max(p["shape"].BoundingBox().xlen, p["shape"].BoundingBox().ylen) for p in ducts))
    return dict(c)


def render(parts, out: Path, commit: str, frames: int = 60):
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    import imageio.v2 as imageio

    def font(sz):
        try:
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", sz)
        except OSError:
            return ImageFont.load_default()

    def mesh(shape):
        v, f = shape.tessellate(0.3, 0.3)
        return pv.PolyData(np.array([[p.x, p.y, p.z] for p in v]), np.hstack([[3, *t] for t in f]))

    real = {n: p for n, p in parts.items() if n != "_meta" and p["shape"] is not None}

    def scene(w, h, hide=("panel enclosure",)):
        pl = pv.Plotter(off_screen=True, window_size=(w, h))
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        for n, p in real.items():
            if n in hide:
                continue
            pl.add_mesh(mesh(p["shape"]), color=p["color"], opacity=p["opacity"], smooth_shading=False)
        pl.enable_parallel_projection()
        return pl

    def caption(img, w, title, sub):
        dr = ImageDraw.Draw(img)
        s = w / 1600
        dr.text((16 * s, 12 * s), title, fill=(10, 10, 10), font=font(int(24 * s)))
        dr.text((16 * s, img.height - 34 * s), sub, fill=(60, 60, 60), font=font(int(16 * s)))
        return img

    def labels(pl, img, w, h, hide=("panel enclosure",)):
        dr = ImageDraw.Draw(img)
        s = w / 1600
        f = font(int(15 * s))
        ren = pl.renderer
        anchors = []
        for n, p in real.items():
            if not p["label"] or n in hide:
                continue
            b = p["shape"].BoundingBox()
            ren.SetWorldPoint(b.center.x, b.ymax - 8, b.zmax, 1.0)
            ren.WorldToDisplay()
            x, y, _ = ren.GetDisplayPoint()
            anchors.append((h - y, x, p["label"]))
        placed = []
        for ay, ax, text in sorted(anchors):
            tw = dr.textlength(text, font=f)
            th = 20 * s
            lx, ly = ax + 8 * s, ay - th - 6 * s
            if lx + tw > w - 10:
                lx = ax - tw - 14 * s
            rect = [lx - 3, ly, lx + tw + 6, ly + th]
            for _ in range(14):
                if not any(rect[0] < q[2] and q[0] < rect[2] and rect[1] < q[3] and q[1] < rect[3] for q in placed):
                    break
                ly += th + 3
                rect = [lx - 3, ly, lx + tw + 6, ly + th]
            placed.append(rect)
            dr.line([ax, ay, lx, ly + th / 2], fill=(40, 40, 40), width=max(1, int(1.4 * s)))
            dr.ellipse([ax - 3 * s, ay - 3 * s, ax + 3 * s, ay + 3 * s], fill=(40, 40, 40))
            dr.rectangle(rect, fill=(255, 255, 255), outline=(150, 150, 150))
            dr.text((lx + 1, ly + 1), text, fill=(20, 20, 20), font=f)
        return img

    sub = f"Render, not a photo. Library reconstructions placed by their datums; checks passed at {commit}."
    w, h = 1600, 1200
    pl = scene(w, h)
    pl.camera.focal_point = (0, 0, 100)
    pl.camera.position = (700, 500, 2600)
    pl.camera.up = (0, 1, 0)
    pl.camera.parallel_scale = 430
    pl.render()
    img = Image.fromarray(pl.screenshot(return_img=True))
    img = labels(pl, img, w, h)
    caption(img, w, "Safety and control panel, rev A: 30 x 24 x 8 in. enclosure, door removed", sub).save(out / "panel_still.png")
    pl.close()
    # turntable with the enclosure shown faintly
    w2, h2 = 960, 720
    pl = scene(w2, h2, hide=())
    pl.camera.focal_point = (0, 0, 100)
    pl.camera.up = (0, 1, 0)
    pl.camera.parallel_scale = 470
    imgs = []
    for i in range(frames):
        az = math.radians(-50) + math.radians(100) * (0.5 - 0.5 * math.cos(2 * math.pi * i / frames))
        pl.camera.position = (2600 * math.sin(az), 400, 2600 * math.cos(az) + 100)
        pl.render()
        im = Image.fromarray(pl.screenshot(return_img=True))
        imgs.append(np.asarray(caption(im, w2, "Safety and control panel, rev A (turntable)", sub)))
    pl.close()
    imageio.mimsave(out / "panel_turntable.mp4", imgs, fps=15, macro_block_size=1)
    small = [np.asarray(Image.fromarray(im).resize((640, 480))) for im in imgs[::2]]
    imageio.mimsave(out / "panel_turntable.gif", small, duration=1000 / 8, loop=0)
    subprocess.run(["gifsicle", "-O3", "--lossy=80", "-b", str(out / "panel_turntable.gif")], check=False)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--render", action="store_true", help="also render the still and the turntable (xvfb-run)")
    ap.add_argument("--step", action="store_true", help="also write panel_revA.step (about 26 MB; not committed)")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    parts = build()
    res = checks(parts)
    engaged = next(r for r in res if r["check"] == "_engaged")["result"]
    res = [r for r in res if r["check"] != "_engaged"]
    ok = all(r["ok"] for r in res)
    for r in res:
        print(("PASS " if r["ok"] else "FAIL ") + r["check"] + f": {r['result']} (limit {r['limit']})")
    a.out.mkdir(parents=True, exist_ok=True)
    commit = git_commit()
    counts = bom_counts(parts)
    lines = ["# Safety and control panel checks (generated by `design/safety/cad/panel.py`; do not edit)", "",
             f"Model at commit `{commit}`. Units mm, enclosure frame (origin at the center of the outside back face; "
             "X right facing the door, Y up, Z toward the door). Parts are the library reconstructions "
             "(`build(\"drawing\")`).", "", "| Check | Limit | Result | Pass |", "|---|---|---|---|"]
    lines += [f"| {r['check']} | {r['limit']} | {r['result']} | {'pass' if r['ok'] else '**FAIL**'} |" for r in res]
    lines += ["", "## Joints that overlap in the model by design", "", "| Part | Part | Overlap (mm3) | Joint |", "|---|---|---|---|"]
    seen = set()
    for x, y, v, why in engaged:
        lines.append(f"| {x} | {y} | {v:.0f} | {why} |")
        seen.add(why)
    meta = parts["_meta"]
    lines += ["", "## Rails", "", "| Rail | Centerline y | Length | Devices (left to right) | Screw slots x |", "|---|---|---|---|---|"]
    for row, r in meta["rails"].items():
        lines.append(f"| {row} | {r['y']:.1f} | {r['length']:.0f} | {', '.join(t for t, *_ in r['items'])} | "
                     f"{', '.join(f'{s:.1f}' for s in r['screws'])} |")
    lines += ["", "## Counts for the BOM", "", "| Item | Count |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in sorted(counts.items())]
    lines += ["", "## Parameters", "", "| Parameter | Value | Source |", "|---|---|---|"]
    lines += [f"| {k} | `{json.dumps(v[0])}` | {v[1]} |" for k, v in PARAMS.items()]
    lines += ["", f"Versions: cadquery {cq.__version__}, Python {sys.version.split()[0]}."]
    (a.out / "panel_checks.md").write_text("\n".join(lines) + "\n")
    (a.out / "panel_parts.txt").write_text("\n".join(f"{n}\t{p['ref'] or p['role']}\t{p['bom'] or ''}"
                                                     for n, p in parts.items() if n != "_meta") + "\n")
    if a.step:
        asm = cq.Assembly()
        for n, p in parts.items():
            if n != "_meta":
                asm.add(p["shape"], name=n.replace(" ", "_").replace("(", "").replace(")", "").replace(",", ""), color=cq.Color(p["color"]))
        asm.export(str(a.out / "panel_revA.step"))
    if not ok:
        return 1
    if a.render:
        render(parts, a.out, commit)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Moves ping A's 3-D robot cell (design/robotics/cell) onto the lab layout of layout.py.

Ping A's cell.py imports this module when CNT_CELL_LAYOUT=lab:
- install(cellmod) at import: room size, hotel position, bench height, charger dock, door, extinguisher, cameras and the
  robot's per-trip turn spots, so every one of ping A's scripts plans, checks, simulates and renders on the lab plan;
- apply(cell) inside build_cell(): moves each group of the integrated cell's meshes (growth module, at-line indenter,
  sample hotel, balance, gas cabinet, safety panel) by a rigid transform (the charger, its plate and contacts come
  from ping G's dock.py, already in the lab frame because install() set the room and the docking line), replaces the
  idealized tables with
  the Uline benches, adds the fume hood, walls and utility drops, and drops what the lab does not hold (the DMA 850
  option, the optical placeholder);
- patch_render(rmod), patch_routes(rmod): the lab's camera shots, labels and people's destinations.

Groups that move parts during a run (growth tray, at-line shuttle, hotel pockets) only translate, because
ping A's code moves them along the room's axes; static groups (balance, panel) may also turn.
"""
from __future__ import annotations

import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layout as LY  # noqa: E402

PL = LY.build()
LY.plan_trips(PL)
P0 = dict(room_x=7000.0, room_y=5000.0, hotel_x=450.0, hotel_y=3200.0, bench_h=900.0, face_y=4250.0,
          charger_y=1110.0)  # ping A's values (design/robotics/cad/model.py), the frame the cache was built in
B30, B36 = LY.PRODUCTS["bench_72x30"], LY.PRODUCTS["bench_72x36"]
BENCH_H = B30["h"]            # 889 mm: hotel, balance
ATLINE_H = B36["h"]           # 737 mm: at-line indenter (ping A: 750 mm isolation table)
WALL_H = 3000.0               # REQ-930: 3 m ceiling
HOTEL_EDGE = 60.0             # hotel plate's robot-side edge this far behind the bench front (agent-proposed)
ATLINE_STANDOFF = 250.0       # DEC-713, part of layout.STATION_FACE_GAP["mechanical"] (100 + 250 mm)


def T(xyz=(0.0, 0.0, 0.0), rz_deg=0.0):
    c, s = math.cos(math.radians(rz_deg)), math.sin(math.radians(rz_deg))
    M = np.eye(4)
    M[:2, :2] = [[c, -s], [s, c]]
    M[:3, 3] = xyz
    return M


def about(pivot, rz_deg, to):
    """Turn by rz_deg about the vertical through pivot (x, y), then move pivot to `to` (x, y, dz)."""
    return T((to[0], to[1], to[2])) @ T(rz_deg=rz_deg) @ T((-pivot[0], -pivot[1], 0.0))


def pt(M, p):
    return tuple(float(v) for v in (M @ np.array([p[0], p[1], p[2], 1.0]))[:3])


# --- group transforms (ping A frame -> lab frame) ------------------------------------------------------------------
hx_new = PL.params["x_h"] + 37.5                          # pocket (1, 3) sits 37.5 mm west of the plate center
hy_new = B30["d"] - HOTEL_EDGE - 215.0                    # plate 430 mm along y
XG, XA = PL.params["x_g"], PL.params["x_a"]
BAL_PAN = (1450.0, 592.0)                                 # balance pan on bench S1, east of the hotel (agent-proposed)
GX = PL.fixtures["gas_cabinet"].poly.bounds[0]
L, W = PL.L, PL.W
Y_CH = PL.docks["charger"][1]
UY_CH = Y_CH + LY.CHG["plate_y"]                          # the charger's wall unit: 192 mm north of its docking line
PANEL_C = (PL.panel["y0"] + PL.panel["y1"]) / 2
G = {
    "growth": T((XG - 2400.0, PL.faces["growth"][0] - P0["face_y"], 0.0)),
    "mechanical": T((XA - 3100.0, 0.0, ATLINE_H - 750.0)),
    "hotel": T((hx_new - P0["hotel_x"], hy_new - P0["hotel_y"], BENCH_H - P0["bench_h"])),
    "balance": about((6550.0, 3000.0), -90.0, (BAL_PAN[0], BAL_PAN[1], BENCH_H - 750.0)),
    "cabinet": T((GX - 5934.0, (W - 516.0) - 4484.0, 0.0)),
    "panel": about((4835.0, 5000.0), -90.0, (L, PANEL_C, 0.0)),
}
GROUP_OF = {"growth": "growth", "insitu": "growth", "station:growth": "growth", "atline": "mechanical",
            "station:mechanical": "mechanical", "station:hotel": "hotel", "station:balance": "balance",
            "cabinet": "cabinet", "panel": "panel"}
DROP_GROUPS = {"station:optical", "dma850"}
DROP_ITEMS = {"bench_west", "isolation_table", "weighing_table", "floor", "wall_north", "wall_west"}

# --- cameras (byu-vcl's vertical-lab kit, ping A) on the lab plan --------------------------------------------------
GF = PL.faces["growth"][0]
CAMS = [
    dict(name="cam_overview_nw", kind="overview", pos=(60.0, W - 1150.0, 2300.0), look=(3300.0, 1800.0, 700.0),
         fov=(102.0, 67.0), mount="wall", label="Overview camera NW (Pi 5 + Camera Module 3 Wide)"),
    dict(name="cam_overview_se", kind="overview", pos=(L - 150.0, 150.0, 2300.0), look=(2500.0, 2800.0, 700.0),
         fov=(102.0, 67.0), mount="wall", label="Overview camera SE (Pi 5 + Camera Module 3 Wide)"),
    dict(name="cam_hotel", kind="station", pos=(300.0, 60.0, 1650.0), look=(hx_new, hy_new, BENCH_H + 12.0),
         fov=(22.2, 16.7), mount="post", post_xy=(300.0, 60.0), post_z0=BENCH_H, station="hotel",
         label="Hotel camera (Pi 5 + HQ Camera, 16 mm)"),
    dict(name="cam_growth", kind="station", pos=(XG + 550.0, GF - 20.0, 1750.0), look=(XG, GF - 75.0, 1060.0),
         fov=(22.2, 16.7), mount="face", station="growth", label="Load-lock camera (Pi 5 + HQ Camera, 16 mm)"),
    dict(name="cam_atline", kind="station", pos=(XA + 320.0, 160.0, 1500.0 + ATLINE_H - 750.0),
         look=(XA, 600.0, 956.0 + ATLINE_H - 750.0), fov=(22.2, 16.7), mount="enclosure", station="mechanical",
         label="Indenter camera (Pi 5 + HQ Camera, 16 mm)"),
    dict(name="cam_balance", kind="station", pos=(BAL_PAN[0] + 250.0, 60.0, 1500.0),
         look=(BAL_PAN[0], BAL_PAN[1], 995.0), fov=(22.2, 16.7), mount="wall", station="balance",
         label="Balance camera (Pi 5 + HQ Camera, 16 mm)"),
    dict(name="cam_charger", kind="station", pos=(L - 40.0, Y_CH + 900.0, 1900.0),
         look=(L - 600.0, Y_CH, 300.0), fov=(22.2, 16.7), mount="wall", station="charger",
         label="Charger camera (Pi 5 + HQ Camera, 16 mm)"),
]


# ---------------------------------------------------------------------------------------------------------------
# install: module constants every script reads at call time
# ---------------------------------------------------------------------------------------------------------------
_HUBS = {}


def _key(e):
    return (round(e[0]), round(e[1]), round(e[2]))


def install(cm):
    rob, P = cm.rob, cm.rob.P
    old_dock_x = rob.CHARGER_DOCK[0]
    P["room_x"], P["room_y"] = L, W
    P["hotel_x"], P["hotel_y"] = hx_new, hy_new
    P["bench_h"] = BENCH_H
    rob.HOTEL_REF = (rob.HOTEL_REF[0] + hx_new - P0["hotel_x"], rob.HOTEL_REF[1] + hy_new - P0["hotel_y"])
    rob.FACE_Y = GF
    rob.CHARGER_Y = Y_CH
    # MiR's station: the plate (on the docking line) is 192 mm right of the unit's center, so on the east wall the unit
    # hangs 192 mm north of the line (ping G's fix; dock.py builds the charger, its plate and contacts from these)
    rob.CHARGER_UNIT_Y = Y_CH + rob.CHG.K["plate_y"]
    # the docked pose from ping G's rule (the pads centered on the CAN strips), kept at the same distance from the
    # east wall: model.charger_dock_x() is measured from room_x, which this function has just changed
    rob.CHARGER_DOCK = (L - (P0["room_x"] - old_dock_x), Y_CH, 0.0)
    rob.CHARGER_ENTRY = (rob.CHARGER_DOCK[0] - rob.LANE_DX, Y_CH, 0.0)
    # door, extinguisher, waste bin, consumables cabinet (cell.ROOM keys; same meaning, lab positions). ROOM keeps
    # (value, source) for the results file; R_ holds the values the checks read
    d0, d1 = PL.door
    ex = PL.fixtures["extinguisher"].poly.bounds
    wb = PL.fixtures["waste_bin"].poly.bounds
    cb = PL.fixtures["consumables"].poly.bounds
    src = "lab layout (design/lab-layout/layout.py)"
    cm.ROOM.update({
        "door": ((d0, d1), f"{src}: 36 in. (915 mm) door in the south wall, swinging out (ROOM-NEEDS.md)"),
        "ext330_at": (((ex[0] + ex[2]) / 2 - 20.0, 0.0), f"{src}: Amerex 330 on the south wall east of the door"),
        "waste_bin": (((wb[0], wb[1]), (wb[2], wb[3]), 460.0), f"{src}: sealed CNT waste container between the "
                                                                "benches"),
        "cabinet": (((cb[0], cb[1]), (cb[2], cb[3]), 900.0), f"{src}: consumables cabinet in the north-east corner"),
    })
    cm.R_.update({k: v[0] for k, v in cm.ROOM.items()})
    cm.CAMS[:] = CAMS
    cm.C["drive_hub"] = (LY.hub_points(PL.trips[0][2]) or [PL.entries["hotel"][:2]])[0]
    # per-trip turn spots from the plan-view search (layout.plan_trips): the base turns in place only where MiR's
    # 1,800 mm pivot circle is free and drives only where MiR's 1,450 mm corridor is free; S4 needs two (it turns
    # around west of the at-line marker, then leaves the travel line for the charger's docking line)
    for a, b, hub, _ in PL.trips:
        _HUBS[(_key(PL.entries[a]), _key(PL.entries[b]))] = LY.hub_points(hub) or None
    orig = rob.drive_poses

    def several(dock_a, entry_a, dock_b, entry_b, hubs):
        """model.drive_poses with more than one turn spot: the same lane, turn and straight pieces."""
        out = rob.lane(entry_a, dock_a, reverse=True)[1:]
        x, y, h = entry_a
        for (lx, ly) in list(hubs) + [(entry_b[0], entry_b[1])]:
            if math.dist((x, y), (lx, ly)) < 1:
                continue
            hd = math.degrees(math.atan2(ly - y, lx - x))
            out += rob.turn(x, y, h, hd)
            out += rob.straight((x, y), (lx, ly), hd)
            x, y, h = lx, ly, hd
        out += rob.turn(x, y, h, entry_b[2])
        out += rob.lane(entry_b, dock_b)[1:]
        return out

    def drive_poses_lab(dock_a, entry_a, dock_b, entry_b):
        hub = _HUBS.get((_key(entry_a), _key(entry_b)))
        if hub is None:   # a trip the plan view did not list (a planted fault moves a dock): pick a turn spot now
            pl = LY.build()
            pl.docks.update({"a": tuple(dock_a), "b": tuple(dock_b)})
            pl.entries.update({"a": tuple(entry_a), "b": tuple(entry_b)})
            hub = [(entry_b[0], entry_b[1])]
            for cand in [(entry_b[0], entry_b[1]), (entry_a[0], entry_a[1])] + \
                    [(x, PL.yc) for x in np.arange(900.0, L - 899.0, 50.0)]:
                pv = LY.pivots(LY.drive_poses(dock_a, entry_a, dock_b, entry_b, cand))
                if all(LY.free_circle(PL, c, LY.R["mir_pivot"] / 2)[0] for c in pv):
                    hub = [cand]
                    break
        if len(hub) == 1:
            P["hub_x"], P["hub_y"] = float(hub[0][0]), float(hub[0][1])
            poses = orig(dock_a, entry_a, dock_b, entry_b)
        else:
            P["hub_x"], P["hub_y"] = float(hub[-1][0]), float(hub[-1][1])
            poses = several(dock_a, entry_a, dock_b, entry_b, hub)
        # straight-through trips give zero-angle "turns" (a pose repeated): drop repeats so no two samples share a time
        out, prev = [], tuple(dock_a)
        for q in poses:
            if math.dist(q[:2], prev[:2]) < 0.5 and abs(LY._wrap(q[2] - prev[2])) < 0.01:
                continue
            out.append(q)
            prev = q
        return out

    rob.drive_poses = drive_poses_lab
    cm.LAB = sys.modules[__name__]


# ---------------------------------------------------------------------------------------------------------------
# apply: move the meshes and stations
# ---------------------------------------------------------------------------------------------------------------
def _tbox(M, b, rz=0.0):
    """Station boxes (rob.Box) through a translation or a quarter turn (they stay axis-aligned)."""
    c = np.array([pt(M, lo_hi) for lo_hi in ((b.lo[0], b.lo[1], b.lo[2]), (b.hi[0], b.hi[1], b.hi[2]))])
    lo, hi = c.min(axis=0), c.max(axis=0)
    return replace(b, lo=tuple(lo), hi=tuple(hi))


def apply(cell):
    import trimesh
    cm = sys.modules["cell"]
    rob, P = cm.rob, cm.rob.P
    Item, hexrgb, box_tm = cm.Item, cm.hexrgb, cm.box_tm
    moved = {}
    for n in list(cell.items):
        it = cell.items[n]
        if it.group in DROP_GROUPS or n in DROP_ITEMS or n.startswith("vl_"):
            del cell.items[n]
            continue
        if n in ("charger", "charging_plate", "charger_contacts"):
            continue     # cell.build_cell made these with dock.py in the lab frame (install set room_x, CHARGER_UNIT_Y)
        g = GROUP_OF.get(it.group)
        if g is None:
            raise RuntimeError(f"lab layout: no group for item {n} (group {it.group})")
        it.mesh = it.mesh.copy().apply_transform(G[g])
        moved[g] = moved.get(g, 0) + 1
    # stations: docks and entries from the plan view; hand-offs, vias, fiducials and boxes through the group transforms
    sts = cell.sts
    sts.pop("optical", None)
    for name, g in (("hotel", "hotel"), ("growth", "growth"), ("mechanical", "mechanical"), ("balance", "balance")):
        st = sts[name]
        M = G[g]
        yaw = st.carrier_yaw + (-90.0 if g == "balance" else 0.0)
        dock = PL.docks["hotel" if name == "balance" else name]
        entry = PL.entries["hotel" if name == "balance" else name]
        if name == "mechanical":
            # the plan's at-line dock includes DEC-713's standoff; the planted fault "standoff" (run.py) sets
            # C["atline_standoff"] to 0 and must still move the dock back to the robotics model's 100 mm gap
            dock = (dock[0], dock[1] - (ATLINE_STANDOFF - cm.C["atline_standoff"]), dock[2])
        fid = pt(M, st.fiducial)
        if name == "hotel":   # AprilTag plate beside the hotel's robot-side east corner (ping A: front corner)
            fid = (hx_new + rob.HOTEL.H["lx"] / 2 + 40.0, hy_new + rob.HOTEL.H["ly"] / 2 - 35.0, BENCH_H)
        sts[name] = replace(st, dock=tuple(dock), entry=tuple(entry), handoff=pt(M, st.handoff), carrier_yaw=yaw,
                            vias=[pt(M, v) for v in st.vias], fiducial=fid,
                            boxes=[_tbox(M, b) for b in st.boxes
                                   if b.name not in ("bench_west", "isolation_table", "weighing_table")])
    # the hotel lid hinges on the plate edge away from the robot. Ping A's robot docked east of the plate (the part's
    # +x, "toward the robot"), so the lid stood open on the west edge; on bench S1 the robot docks north of the plate,
    # where a west-edge lid stands beside the forearm (the exact check found contact, 0.0 mm, at the pick). Here the
    # two hinges go on the south edge (agent-proposed), and the open lid stands 430 mm tall behind the plate.
    # cell.add_room_items (collision item) and render.hotel_lid_meshes both read parts_tm["hotel_lid"].
    Hh = rob.HOTEL.H
    cx, cy = P["hotel_x"] - rob.HOTEL_REF[0], P["hotel_y"] - rob.HOTEL_REF[1]   # plate center in the parts frame
    lid = trimesh.creation.box(extents=(Hh["lx"], Hh["lid_t"], Hh["ly"]))
    lid.apply_translation((cx, cy - Hh["ly"] / 2 - Hh["lid_gap"] - Hh["lid_t"] / 2, Hh["t"] + Hh["ly"] / 2))
    cell.parts_tm["hotel_lid"] = lid
    # the at-line shuttle rides with its station (translation only)
    sh, M = cell.shuttle, G["mechanical"]
    d = M[:3, 3]
    sh["x"] = sh["x"] + d[0]
    sh["y_load"], sh["y_test"] = sh["y_load"] + d[1], sh["y_test"] + d[1]
    sh["body_y"] = (sh["body_y"][0] + d[1], sh["body_y"][1] + d[1])
    sh["column_face"] = sh["column_face"] + d[1]
    sh["kb_top"], sh["z_pad_top"] = sh["kb_top"] + d[2], sh["z_pad_top"] + d[2]
    sh["moving"] = {k: m.copy().apply_transform(M) for k, m in sh["moving"].items()}
    # VL-markers at the lab docks (the balance shares the hotel's dock, so one marker there)
    vl = cell.parts_tm["vl_markers"]
    for name in ("hotel", "growth", "mechanical"):
        x, y, h = sts[name].dock
        dd = P["mir_length"] / 2 + 150.0
        mk = vl.copy().apply_transform(T((x + dd * math.cos(math.radians(h)), y + dd * math.sin(math.radians(h)), 0.0),
                                         h + 180.0))
        cell.items["vl_" + name] = Item("vl_" + name, mk, "robotics", hexrgb("#e67e22"), 1.0, "room",
                                        label=f"VL-marker ({name})")
    for it in furniture_items(cm):
        cell.items[it.name] = it
    cell.notes.append(f"lab layout (design/lab-layout): room {L:.0f} x {W:.0f} mm; groups moved: {moved}")
    cell.lab = dict(plan=PL, groups=G, hubs=_HUBS)
    return cell


# ---------------------------------------------------------------------------------------------------------------
# furniture, walls and utilities (all real products or code clearances; see bom.csv and ROOM-NEEDS.md)
# ---------------------------------------------------------------------------------------------------------------
def bench_meshes(x0, y0, w, d, h, shelf=True):
    import trimesh
    from cell import box_tm
    top_t, leg, inset = 25.4, 50.8, 25.0
    parts = [box_tm((x0, y0, h - top_t), (x0 + w, y0 + d, h))]
    for lx in (x0 + inset, x0 + w - inset - leg):
        for ly in (y0 + inset, y0 + d - inset - leg):
            parts.append(box_tm((lx, ly, 0.0), (lx + leg, ly + leg, h - top_t)))
    frame = [box_tm((x0 + inset, y0 + inset, h - top_t - 76.0), (x0 + w - inset, y0 + inset + 25.0, h - top_t)),
             box_tm((x0 + inset, y0 + d - inset - 25.0, h - top_t - 76.0), (x0 + w - inset, y0 + d - inset, h - top_t))]
    parts += frame
    if shelf:
        parts.append(box_tm((x0 + inset, y0 + inset, 152.0), (x0 + w - inset, y0 + d - inset, 171.0)))
    return trimesh.util.concatenate(parts[:1]), trimesh.util.concatenate(parts[1:])


def furniture_items(cm):
    import trimesh
    Item, hexrgb, box_tm, cyl_tm = cm.Item, cm.hexrgb, cm.box_tm, cm.cyl_tm
    out = []
    F = PL.fixtures
    for key, prod in (("bench_s1", B30), ("bench_s2", B36)):
        b = F[key].poly.bounds
        top, frame = bench_meshes(b[0], b[1], b[2] - b[0], b[3] - b[1], prod["h"])
        model = prod["model"].split(" lab workbench")[0]
        out.append(Item(key + "_top", top, "facility", hexrgb("#2f2f2f"), 1.0, "lab",
                        label=f"{model} bench, top at {prod['h'] / 25.4:.0f} in."))
        out.append(Item(key + "_frame", frame, "facility", hexrgb("#7f8c8d"), 1.0, "lab"))
    # fume hood on its base cabinet, with the work surface, sash and exhaust duct
    hb = F["hood"].poly.bounds
    hood, base = LY.PRODUCTS["hood"], LY.PRODUCTS["hood_base"]
    x0, x1, yb = hb[0], hb[2], W
    zb, zs = base["h"], base["h"] + 31.8
    cab = box_tm((x0, yb - 762.0, 0.0), (x1, yb, zb))
    surf = box_tm((x0, yb - 813.0, zb), (x1, yb, zs))
    side_w = (hood["w"] - 38.1 * 25.4) / 2
    body = [box_tm((x0, yb - hood["d"] + 100.0, zs), (x0 + side_w, yb, zs + hood["h"])),
            box_tm((x1 - side_w, yb - hood["d"] + 100.0, zs), (x1, yb, zs + hood["h"])),
            box_tm((x0, yb - 120.0, zs), (x1, yb, zs + hood["h"])),
            box_tm((x0, yb - hood["d"] + 100.0, zs + hood["h"] - 300.0), (x1, yb, zs + hood["h"])),
            box_tm((x0, yb - hood["d"], zs), (x1, yb - hood["d"] + 100.0, zs + 60.0))]     # airfoil sill
    sash = box_tm((x0 + side_w, yb - hood["d"] + 110.0, zs + hood["sash_open"]),
                  (x1 - side_w, yb - hood["d"] + 125.0, zs + hood["h"] - 300.0))
    duct = cyl_tm(162.5, WALL_H - (zs + hood["h"]), ((x0 + x1) / 2, yb - 450.0, (zs + hood["h"] + WALL_H) / 2))
    out += [Item("hood_base_cabinet", trimesh.util.concatenate([cab, surf]), "facility", hexrgb("#d5d8dc"), 1.0, "lab",
                 label="Labconco 48 in. base cabinet"),
            Item("hood_body", trimesh.util.concatenate(body), "facility", hexrgb("#ecf0f1"), 1.0, "lab",
                 label="Fume hood: Labconco XStream 4 ft"),
            Item("hood_sash", sash, "facility", hexrgb("#aed6f1"), 0.35, "lab"),
            Item("hood_duct", duct, "facility", hexrgb("#bdc3c7"), 1.0, "lab", collide=False,
                 label="Hood exhaust: 12.8 in. collar, 290-480 cfm")]
    # walls (drawn on the north and west sides so the overview camera looks in from the south-east), floor
    out += [Item("floor", box_tm((0, 0, -20.0), (L, W, 0.0)), "facility", hexrgb("#f4f4f4"), 1.0, "room",
                 collide=False),
            Item("wall_north", box_tm((0, W, 0), (L, W + 100.0, WALL_H)), "facility", hexrgb("#ececec"), 1.0, "room",
                 collide=False),
            Item("wall_west", box_tm((-100.0, 0, 0), (0, W + 100.0, WALL_H)), "facility", hexrgb("#ececec"), 1.0,
                 "room", collide=False)]
    # utilities: exhaust drops, gas lines, outlets, data (visual, above or on the walls)
    for u in UTILITIES:
        out.append(Item(u["name"], u["mesh"](cm), "facility", hexrgb(u["color"]), 1.0, "utility", collide=False,
                        label=u["label"]))
    # floor marking of the robot's travel lane (yellow tape edges at MiR's corridor width)
    yc, hw = PL.yc, LY.R["mir_corridor"] / 2
    tape = [box_tm((PL.entries["growth"][0] - 400.0, yc + s * hw - 25.0, 0.0),
                   (PL.docks["charger"][0] - 400.0, yc + s * hw + 25.0, 1.5)) for s in (-1, 1)]
    out.append(Item("travel_lane_tape", trimesh.util.concatenate(tape), "robotics", hexrgb("#f1c40f"), 0.6, "room",
                    collide=False, label="Robot lane, MiR corridor 1,450 mm (floor tape)"))
    return out


def _duct(cm, x, y, z0, r=50.0):
    return cm.cyl_tm(r, WALL_H - z0, (x, y, (z0 + WALL_H) / 2))


def _gas_lines(cm):
    import trimesh
    gb = PL.fixtures["gas_cabinet"].poly.bounds
    xg0 = XG - 1010.0
    parts = []
    for k in range(5):           # H2, C2H4, Ar, He, O2 mix (ping A's mass flow controllers)
        z = 2150.0 + 30.0 * k
        parts.append(cm.box_tm((xg0, W - 60.0 - 6.35, z - 3.2), (gb[0] + 200.0, W - 60.0, z + 3.2)))
        parts.append(cm.box_tm((xg0 + 60.0 * k, W - 60.0 - 6.35, 1300.0), (xg0 + 60.0 * k + 6.35, W - 60.0, z)))
    return trimesh.util.concatenate(parts)


def _outlets(cm):
    import trimesh
    pts = [(1000.0, 0.0, 1100.0, "S"), (XA, 0.0, 1650.0 + 50.0, "S"), (XG - 600.0, W, 1700.0, "N"),
           (L, Y_CH - 500.0, 450.0, "E"), (600.0, W, 2300.0, "N")]
    parts = []
    for x, y, z, w in pts:
        if w == "S":
            parts.append(cm.box_tm((x - 35, 0.0, z - 60), (x + 35, 20.0, z + 60)))
        elif w == "N":
            parts.append(cm.box_tm((x - 35, W - 20.0, z - 60), (x + 35, W, z + 60)))
        else:
            parts.append(cm.box_tm((L - 20.0, y - 35, z - 60), (L, y + 35, z + 60)))
    return trimesh.util.concatenate(parts)


UTILITIES = [
    dict(name="exhaust_growth", label="Exhaust drop: growth module (pump and enclosure)", color="#bdc3c7",
         mesh=lambda cm: _duct(cm, XG + 300.0, W - 300.0, 2100.0, 76.0)),
    dict(name="exhaust_gas_cabinet", label="Exhaust drop: gas cabinet", color="#bdc3c7",
         mesh=lambda cm: _duct(cm, GX + 508.0, W - 279.4, 1963.4, 101.6)),   # 1179F: 8 in. stack, centered, 279.4 from the back
    dict(name="gas_lines", label="Process gas lines, 1/4 in. 316L (H2, C2H4, Ar, He, O2 mix)", color="#95a5a6",
         mesh=_gas_lines),
    dict(name="outlets", label="120/208 V outlets", color="#f5b041", mesh=_outlets),
]


# ---------------------------------------------------------------------------------------------------------------
# render and routes: the lab's shots, tool names and people's destinations
# ---------------------------------------------------------------------------------------------------------------
def blend_straight(a, b, u):
    """Camera blend for the lab's renders: the camera's position and its look point each move along a straight line
    (eased as render.blend_shot eases), instead of orbiting the look point. Ping A's orbit between the room shot
    (camera outside the room, south-east, high) and a station shot facing it (the at-line shot, 180 degrees round)
    swings the camera behind the lab's drawn north or west wall for half a second, so the frame shows the wall from
    outside; the straight path comes in over the open south and east sides."""
    u = 0.5 - 0.5 * math.cos(math.pi * min(max(u, 0.0), 1.0))

    def cam(sh):
        look, d, az, el = sh
        a_, e_ = math.radians(az), math.radians(el)
        f = np.array([math.cos(e_) * math.cos(a_), math.cos(e_) * math.sin(a_), math.sin(e_)])
        return np.asarray(look, float) - d * f

    c = cam(a) + (cam(b) - cam(a)) * u
    look = np.asarray(a[0], float) + (np.asarray(b[0], float) - np.asarray(a[0], float)) * u
    v = look - c
    d = float(np.linalg.norm(v))
    return (tuple(look), d, math.degrees(math.atan2(v[1], v[0])),
            math.degrees(math.asin(max(-1.0, min(1.0, v[2] / d)))))


def sticky_labeler(rm):
    """render.Labeler that keeps each label on its previous side at any distance (70 to 250 px) before it tries another
    side; ping A's tries every side at the nearest distance first, so a label flips sides as soon as its old spot is
    blocked. With each clip rendered in one process (V4 hand-off: no --part split, whose two processes keep separate
    label memories and made labels alternate frame by frame), labels move only when they must."""
    base = rm.Labeler

    class StickyLabeler(base):
        def place(self, draw, items, shot):
            uv = rm.project([p for p, _ in items], shot)
            boxes, out = [], []
            anchors = [u for u in uv if u is not None]
            for (p, txt), a in zip(items, uv):
                if a is None:
                    continue
                u, v = a
                if not (8 < u < rm.W - 8 and 8 < v < rm.SH - 8):
                    continue
                bw, bh = draw.textlength(txt, font=self.f) + 28, rm.PX_TEXT + 18
                prev = self.prev.get(txt)
                groups = ([[prev], [o for o in self.OFFS if o != prev]] if prev else [list(self.OFFS)])
                best = None
                for group in groups:
                    for dist in (70, 120, 180, 250):
                        for sx, sy in group:
                            x0 = u + (dist * 0.6 if sx > 0 else -dist * 0.6 - bw)
                            y0 = v + (dist * 0.5 if sy > 0 else -dist * 0.5 - bh)
                            box = (x0, y0, x0 + bw, y0 + bh)
                            if box[0] < 10 or box[2] > rm.W - 10 or box[1] < 10 or box[3] > rm.SH - 10:
                                continue
                            if any(box[0] < b[2] + 8 and box[2] > b[0] - 8 and box[1] < b[3] + 8 and box[3] > b[1] - 8
                                   for b in boxes):
                                continue
                            if any(box[0] - 6 < au < box[2] + 6 and box[1] - 6 < av < box[3] + 6 for au, av in anchors):
                                continue
                            best = (box, (sx, sy))
                            break
                        if best:
                            break
                    if best:
                        break
                if best is None:
                    continue
                box, side = best
                self.prev[txt] = side
                boxes.append(box)
                out.append((a, box, txt))
            return out

    rm.Labeler = StickyLabeler


def patch_render(rm):
    rm.blend_shot = blend_straight
    sticky_labeler(rm)
    sts_h = (PL.params["x_h"], 520.0)
    gx, gy = XG, GF - 75.0
    rm.SHOTS.update({
        "room": ((L / 2, W / 2, 350.0), 9600.0, 118.0, -50.0),
        "hotel": ((950.0, 750.0, 950.0), 2700.0, -127.0, -30.0),     # az: the way the camera looks (from the NE)
        "growth": ((XG + 100.0, GF - 500.0, 900.0), 3500.0, 62.0, -22.0),
        "mechanical": ((XA - 100.0, 900.0, 800.0), 3500.0, -62.0, -26.0),
        "charger": ((L - 700.0, Y_CH, 380.0), 3300.0, -28.0, -22.0),
        "dock_close": ((L - 550.0, Y_CH + 80.0, 800.0), 3000.0, -35.0, -19.0),
        "overview": ((L / 2, W / 2, 300.0), 9800.0, 125.0, -44.0),
    })
    zt = 1059.0
    rm.STATION_LABELS.clear()
    rm.STATION_LABELS.update({
        "hotel": [((hx_new, hy_new - 150.0, BENCH_H + 20.0), "Sample hotel (24 pockets)"),
                  ((300.0, 60.0, 1650.0), "Hotel camera: Pi 5 + HQ Camera"),
                  ((BAL_PAN[0], BAL_PAN[1], 1000.0), "Balance (task 4 placeholder)"),
                  ((900.0, 380.0, 450.0), "Uline H-11220 bench, 35 in.")],
        "growth": [((gx, gy, zt), "Growth load-lock tray"),
                   ((XG + 550.0, GF - 20.0, 1790.0), "Load-lock camera: Pi 5 + HQ"),
                   ((XG - 400.0, W - 300.0, 1750.0), "Growth module enclosure"),
                   ((GX + 500.0, W - 260.0, 1600.0), "1179F gas cabinet")],
        "mechanical": [((XA + 10.0, 470.0, 1200.0), "Custom at-line indenter"),
                       ((XA, 600.0, 925.0), "Zaber X-LSM150A load shuttle"),
                       ((XA + 320.0, 160.0, 1510.0), "Indenter camera: Pi 5 + HQ"),
                       ((XA + 700.0, 450.0, 400.0), "Uline H-11221 bench, 29 in.")],
        "charger": [((L - 90.0, UY_CH, 330.0), "MiR Charge 48V"),
                    ((L - 40.0, Y_CH + 900.0, 1920.0), "Charger camera: Pi 5 + HQ"),
                    ((PL.door[1] + 250.0, 120.0, 1000.0), "Amerex 330 CO₂, 10 lb"),
                    ((L - 1400.0, Y_CH, 5.0), "Keep-clear floor tape")],
        "room": [((XG - 300.0, W - 400.0, 1900.0), "Growth module"),
                 ((XA, 470.0, 1500.0), "At-line indenter"),
                 ((hx_new, hy_new, 1000.0), "Sample hotel"),
                 ((GX + 500.0, W - 260.0, 2050.0), "Gas cabinet"),
                 ((600.0, W - 500.0, 2300.0), "Fume hood"),
                 ((L - 90.0, UY_CH, 360.0), "MiR Charge 48V")],
    })
    # most important first: the labeler drops a label it cannot place without overlap
    rm.OVERVIEW_LABELS[:] = [((610.0, PL.hood["face_y"] + 150.0, 1500.0), "Fume hood, Labconco 4 ft"),
                             ((hx_new, hy_new, 1000.0), "Sample hotel, Uline H-11220 bench"),
                             ((XA, 470.0, 1500.0), "At-line indenter, Uline H-11221 bench"),
                             ((XG - 300.0, W - 400.0, 1900.0), "Growth module"),
                             ((GX + 500.0, W - 260.0, 1700.0), "Gas cabinet, 1179F"),
                             ((L - 60.0, UY_CH - 250.0, 250.0), "MiR Charge 48V")]   # door, extinguishers: station shots
    # clip titles: ping A's messages, marked as the lab plan (Overlay.fit cuts anything wider than the band)
    rm.TITLE_FMT.update({"S1": "S1: hotel to growth tray in {t:.0f} s (lab plan)",
                         "S2": "S2: forest to the at-line indenter in {t:.0f} s (lab plan)",
                         "S3": "S3: forest back to the hotel in {t:.0f} s (lab plan)",
                         "S4": "S4: back onto its charger in {t:.0f} s, 44 s of it docking (lab plan)"})
    meta = rm.clip_meta

    def clip_meta_lab(seq, kind, res):
        title, tag = meta(seq, kind, res)
        return title, tag + ", lab layout"

    rm.clip_meta = clip_meta_lab
    rm.render_overview = lambda part=(0, 1), only=None: render_overview_lab(rm, part, only)


AREA_BEFORE = 7.0 * 5.0     # m2, ping A's room (P0)


def render_overview_lab(rm, part=(0, 1), only=None, seconds=16.0, az=(95.0, 104.0)):
    """Ping A's overview clip (render.render_overview), with the lab's title and a camera framed on the lab room."""
    from PIL import Image
    samples, res, cell, arm, sc = rm._setup("cad")
    s = samples[-1]
    n, hold = int(seconds * rm.FPS), int(rm.HOLD * rm.FPS)
    azs = [az[0]] * hold + [az[0] + (az[1] - az[0]) * (0.5 - 0.5 * math.cos(math.pi * k / (n - 1))) for k in range(n)] \
        + [az[1]] * hold
    ov = rm.Overlay()
    area = L * W / 1e6
    title = f"Two benches and a hood: the cell fits in {area:.1f} m², was {AREA_BEFORE:.1f} m²"
    step = "Docked on its charger between runs; benches, hood and stations named"
    tag = "RENDER: lab layout CAD (vendor CAD off)"
    outd = rm.BUILD / "frames" / "overview_cad"
    outd.mkdir(parents=True, exist_ok=True)
    k0, nn = part
    t0 = rm.time.time()
    rp = rm.robot_points(s, arm)
    labels = [(rp["base"], "UR12e on MiR250")] + rm.OVERVIEW_LABELS
    todo = [f for f in range(len(azs)) if f % nn == k0 and (only is None or f in only)]
    for c, f in enumerate(todo):
        shot = ((L / 2 + 100.0, W / 2 - 300.0, 600.0), 8700.0, azs[f], -38.0)
        img = sc.frame(s, shot)
        fr = ov.compose(img, title, step, tag, "", labels, shot)
        Image.fromarray(fr).save(outd / f"{f:05d}.jpg", quality=92)
        if c % 40 == 0:
            print(f"overview part {k0}/{nn}: {c + 1}/{len(todo)} frames ({rm.time.time() - t0:.0f} s)", flush=True)
    return len(azs)


def destinations(cell):
    """Where a person stands for each job, on the lab plan (routes.py's keys)."""
    hot = cell.sts["hotel"].handoff
    gro = cell.sts["growth"].handoff
    mec = cell.sts["mechanical"].handoff
    cb = PL.fixtures["consumables"].poly.bounds
    wb = PL.fixtures["waste_bin"].poly.bounds
    gb = PL.fixtures["gas_cabinet"].poly.bounds
    return {
        "hotel": ((hot[0], hot[1] + 560.0), "in front of the sample hotel on bench S1"),
        "cabinet": ((cb[0] - 380.0, (cb[1] + cb[3]) / 2), "in front of the consumables cabinet"),
        "waste": (((wb[0] + wb[2]) / 2, wb[3] + 380.0), "in front of the sealed CNT waste bin"),
        "growth": ((gro[0], gro[1] - 520.0), "at the growth module's front (load-lock tray, quartz parts)"),
        "atline": ((mec[0] - 450.0, mec[1] + 560.0), "at the at-line indenter's open front (tips)"),
        "gas_cabinet": (((gb[0] + gb[2]) / 2, gb[1] - 450.0), "in front of the 1179F gas cabinet doors"),
        "hood": (((PL.hood["x0"] + PL.hood["x1"]) / 2, PL.hood["face_y"] - 450.0), "at the fume hood's sash"),
    }

#!/usr/bin/env python3
"""The robot cell on Sterling's decisions of 2026-12-12 (DEC-711 mobile base, DEC-524 custom at-line indenter).

The environment is the integrated cell's CAD (design/integrated/animate_assembly.py Layout, cached by
cache_layout.py): the growth module, the in-situ camera train, the custom at-line indenter on its riser, the safety
panel, the 1179F gas cabinet with its cylinders, the DMA 850 option, the stations, benches and room. This module adds
what this task owns, each with its source:

- the IF-17 fix: a load shuttle (Zaber X-LSM150A) in place of the at-line indenter's specimen riser, so the robot
  sets the carrier down where nothing is overhead and the station's own stage carries it under the punch;
- the auto-charging parking spot (MiR Charge 48V, BOM R11): docking lane, keep-clear zone and floor marking;
- cameras as in byu-vcl's vertical lab: Raspberry Pi 5 units with a Camera Module 3 Wide (overview) or an HQ Camera
  with a 16 mm lens (per station) on 20 mm T-slot posts;
- fire extinguishers: an Amerex 330 (10 lb CO2, 10-B:C) on the wall by the exit and the charger, and an Amerex 322
  (5 lb CO2, 5-B:C) strapped to the robot's load deck, as the vertical lab carries one on each MiR;
- the consumables' homes: sample hotel (fresh and archive pockets), the indenter's tip rack, a sealed CNT waste
  bin, and the consumables cabinet (spare carriers, quartz tubes and parts).

Units: millimeters and seconds, room frame of design/robotics (x east, y north, z up).
"""
from __future__ import annotations

import math
import os
import pickle
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cache_layout import load_aa  # noqa: E402

aa = load_aa()
rob = aa.rob
P = rob.P

# ---------------------------------------------------------------------------------------------------------------
# Parameters with sources (agent-proposed unless a document is named)
# ---------------------------------------------------------------------------------------------------------------
CELL = {
    # IF-17 fix: the at-line indenter's seat rides a linear stage between the load position (robot side, nothing
    # overhead) and the test position under the punch
    "shuttle_travel": (152.4, "Zaber X-LSM150A: 152.4 mm travel (zaber.com X-LSM specs page, read 2026-12-12)"),
    "shuttle_offset": (130.0, "agent-proposed: load position this far from the punch axis toward the robot; the Hand-E "
                              "and its D405 clear the punch stack by the margin reported in checks.md"),
    "shuttle_speed": (20.0, "agent-proposed, under the X-LSM150A's 26 mm/s maximum (zaber.com specs), so a grown "
                            "forest on the carrier is not jolted"),
    "shuttle_accel": (50.0, "agent-proposed, mm/s^2"),
    "shuttle_body": ((300.0, 50.0, 21.4), "X-LSM150A envelope: 21.4 mm high as Edmund Optics lists for an X-LSM100A "
                                           "variant (the LSM family's 21 mm profile); 50 mm wide and 300 mm long are "
                                           "estimates (Zaber's drawing was not read from the runner)"),
    "shuttle_end_margin": (60.0, "estimate: body end to the carriage center at the end of travel"),
    "base_ext": (150.0, "agent-proposed: the station's base plate grows from 600 x 300 to 600 x 450 mm toward the "
                        "robot so the shuttle's body is supported along its length"),
    # Charging parking spot (MiR Charge 48V; MiR's guide asks for free space in front of and beside the station)
    "charger_front_clear": (1200.0, "agent-proposed keep-clear depth in front of the charger: the straight docking lane"),
    "charger_side_clear": (550.0, "MiR's minimum free space to each side of a charging station, as byu-vcl's warehouse "
                                  "used (notes/warehouse.md)"),
    # Motion timing (agent-proposed values inside the makers' limits)
    "mir_v_open": (1000.0, "agent-proposed cruise in open floor with people around (MiR250 maximum 2000 mm/s, spec page)"),
    "mir_v_lane": (300.0, "agent-proposed in docking lanes beside benches"),
    "mir_v_dock": (100.0, "agent-proposed for the last 300 mm onto a VL-marker or the charger"),
    "mir_a": (400.0, "agent-proposed acceleration, mm/s^2 (byu-vcl's warehouse used 300)"),
    "mir_w": (45.0, "agent-proposed turn rate in place, deg/s (byu-vcl's warehouse used 60)"),
    "mir_alpha": (60.0, "agent-proposed angular acceleration, deg/s^2"),
    "dock_settle": (3.0, "agent-proposed: MiR's VL-marker docking routine settling at the end of a lane, s"),
    "movej_frac": (0.5, "agent-proposed: joint moves at half of UR's maximum joint speeds"),
    "movej_acc": (90.0, "agent-proposed joint acceleration, deg/s^2"),
    "movel_v": (150.0, "agent-proposed tool speed between via points, mm/s (collaborative application)"),
    "movel_v_seat": (30.0, "agent-proposed tool speed for the last 20 mm onto a seat or out of a pocket, mm/s"),
    "movel_a": (500.0, "agent-proposed tool acceleration, mm/s^2"),
    "grip_time": (0.6, "Hand-E 5 mm of stroke at 50 mm/s plus grip detection (Robotiq: 20 to 150 mm/s), s"),
    "fiducial_time": (1.5, "agent-proposed: the D405 reads the station's AprilTag and the arm corrects, s"),
    "lid_time": (2.0, "agent-proposed: open or close a pod or hotel lid, s (not yet planned as an arm motion)"),
    "tray_time": (8.0, "agent-proposed: growth load-lock tray out or in, s (growth task to set)"),
    "z_hub": (1250.0, "agent-proposed (DEC-712): the hand turns between a station and the pod only at or above this "
                      "height: above the growth tray's approach (1210 mm) and 350 mm above the benches (900 mm)"),
    "atline_standoff": (250.0, "agent-proposed (DEC-713): the robot docks this much farther from the at-line "
                               "enclosure's front than the robotics model's 100 mm gap, so the upper arm (612 mm, "
                               "elbow housing about 75 mm) cannot reach the front's posts at any pan angle: their "
                               "nearest corners are then 707 mm from the arm's base axis (second full check: the "
                               "upper arm hit them by up to 225 mm)"),
    "drive_hub": ((2300.0, 2700.0), "agent-proposed (DEC-713): the open-floor turning point between drives moves "
                                    "from the robotics model's (3500, 2700) mm, whose leg to the hotel crosses the "
                                    "at-line VL-marker once that dock moves back (third check: 0 mm). The 2-D sweep "
                                    "of the open-floor legs keeps 228 mm from everything (the consumables cabinet)"),
    "r_hub": (350.0, "agent-proposed (DEC-712): before turning, the hand pulls in to at most this far from the arm's "
                     "base axis, so the turn stays in front of the growth enclosure face and off the at-line front"),
    "dt": (0.01, "plan sample time, s"),
}
C = {k: v[0] for k, v in CELL.items()}

CACHE = HERE / "build" / "layout.pkl"
# CNT_CELL_LAYOUT=lab runs every script on the lab layout (design/lab-layout): its results go to that folder and its
# intermediate files to build/lab, so ping A's own results here stay as they are
LAYOUT = os.environ.get("CNT_CELL_LAYOUT", "pingA")
if LAYOUT not in ("pingA", "lab"):
    raise SystemExit(f"CNT_CELL_LAYOUT={LAYOUT}: use pingA or lab")
LAB_DIR = HERE.parents[1] / "lab-layout"
OUT_DIR = HERE / "out" if LAYOUT == "pingA" else LAB_DIR / "out" / "cell"
BUILD_DIR = HERE / "build" if LAYOUT == "pingA" else HERE / "build" / "lab"
LAB = None   # the lab layout module when LAYOUT == "lab" (set by lab_cell.install)


def load_cache() -> dict:
    with open(CACHE, "rb") as f:
        return pickle.load(f)


def T(xyz=(0.0, 0.0, 0.0), rz_deg: float = 0.0) -> np.ndarray:
    return aa.T(xyz, rz_deg)


def box_tm(lo, hi):
    import trimesh
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    m = trimesh.creation.box(extents=hi - lo)
    m.apply_translation((lo + hi) / 2)
    return m


def cyl_tm(r, h, at, axis="z", sections=32):
    import trimesh
    m = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
    if axis == "x":
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, (0, 1, 0)))
    elif axis == "y":
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, (1, 0, 0)))
    m.apply_translation(at)
    return m


@dataclass
class Item:
    """One environment object in room coordinates."""
    name: str
    mesh: object
    owner: str
    rgb: tuple
    opacity: float = 1.0
    group: str = "cell"
    collide: bool = True
    label: str = ""


@dataclass
class Cell:
    items: dict = field(default_factory=dict)        # name -> Item (static environment)
    sts: dict = field(default_factory=dict)          # station name -> rob.Station
    labels: list = field(default_factory=list)       # (xyz, text) tool names for the renders
    cameras: list = field(default_factory=list)      # dicts: name, kind, pos, look_at, fov (deg h, v), station
    extinguishers: list = field(default_factory=list)
    shuttle: dict = field(default_factory=dict)      # load/test seat positions, axis, moving meshes
    notes: list = field(default_factory=list)
    hotel_fresh: tuple = (1, 3)
    hotel_archive: tuple = (2, 3)


def hexrgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def build_cell(cache: dict | None = None) -> Cell:
    import trimesh
    cache = cache or load_cache()
    cell = Cell(sts=dict(cache["sts"]))
    # the at-line dock, its lane entry and its VL-marker move away from the enclosure's front (DEC-713)
    dy = C["atline_standoff"]
    st = cell.sts["mechanical"]
    cell.sts["mechanical"] = replace(st, dock=(st.dock[0], st.dock[1] + dy, st.dock[2]),
                                     entry=(st.entry[0], st.entry[1] + dy, st.entry[2]))
    for n, e in cache["env"].items():
        if n.startswith("mech:"):
            continue  # the at-line station is placed below, with its shuttle
        m = e["mesh"]
        if n == "vl_mechanical":
            m = m.copy().apply_translation((0.0, dy, 0.0))
        cell.items[n] = Item(n, m, e["owner"], e["rgb"], e["opacity"], e["group"], e.get("collide", True))
    rob.P["hub_x"], rob.P["hub_y"] = C["drive_hub"]       # read by rob.drive_poses at call time
    # the MiR Charge 48V as MiR draws it (the library model: V recess on the left, the plate and its four contacts on
    # the right), with its plate under the docking line; it replaces the layout's centered box (dock.py, PR 70 ping G)
    import dock as DK
    chg = DK.charger_meshes(rob)
    body = trimesh.util.concatenate([chg[n][0] for n in chg if n not in ("charging_plate", "contacts")])
    cell.items["charger"] = Item("charger", body, "robotics", chg["body"][1], 1.0, "room",
                                 label="MiR Charge 48V")
    # the robot drives over the plate by design (23 mm with its contacts, under the MiR250's 25 to 28 mm ground
    # clearance): the robot's collision shape is its convex hull, which reaches the floor between the wheels, so the
    # plate is left out of the collision check and dock.check() tests the clearance instead
    cell.items["charging_plate"] = Item("charging_plate", chg["charging_plate"][0], "robotics",
                                        chg["charging_plate"][1], 1.0, "room", collide=False)
    cell.items["charger_contacts"] = Item("charger_contacts", chg["contacts"][0], "robotics", chg["contacts"][1],
                                          1.0, "room", collide=False, label="Charging contacts (+, CAN H, CAN L, -)")
    cell.notes.append(f"at-line dock {dy:.0f} mm farther from the enclosure front: arm base axis at y = "
                      f"{cell.sts['mechanical'].dock[1]:.0f} mm (DEC-713)")

    # --- the custom at-line indenter on its riser, with the IF-17 load shuttle -------------------------------------
    M2R = cache["M2R"]
    seat_parts = {"specimen_riser", "kinematic_base", "screw_kb_base", "screw_specimen_riser_1", "screw_specimen_riser_2"}
    ho = np.array(cell.sts["mechanical"].handoff, float)
    # the robot's approach comes from +y (the enclosure's open front); the shuttle runs along y. The station moves
    # back (-y) by the shuttle offset so the punch axis is behind the hand-off point; the seat rides the shuttle
    # between the test position under the punch and the load position at the robot's hand-off point.
    off, ext = C["shuttle_offset"], C["base_ext"]
    M_station = T((0.0, -off, 0.0)) @ M2R
    for n, d in cache["mech_local"].items():
        if n in seat_parts:
            continue
        m = d["mesh"].copy().apply_transform(M_station)
        cell.items["mech:" + n] = Item("mech:" + n, m, "mechanical", d["rgb"], 1.0, "atline")
    seat_meshes = {n: cache["mech_local"][n]["mesh"].copy().apply_transform(M_station) for n in seat_parts
                   if n in cache["mech_local"]}
    # the placeholder riser under the station moves with it and grows with the base plate
    if "atline_riser" in cell.items:
        rb_ = cell.items["atline_riser"].mesh.bounds
        cell.items["atline_riser"].mesh = box_tm((rb_[0][0], rb_[0][1] - off, rb_[0][2]),
                                                 (rb_[1][0], rb_[1][1] - off + ext, rb_[1][2]))
    bb = cell.items["mech:atline_base"].mesh.bounds
    cell.items["atline_base_ext"] = Item("atline_base_ext", box_tm((bb[0][0], bb[1][1], bb[0][2]),
                                                                   (bb[1][0], bb[1][1] + ext, bb[1][2])),
                                         "mechanical", cell.items["mech:atline_base"].rgb, 1.0, "atline",
                                         label="Base plate extension (600 x 450 mm, IF-17)")
    # the shuttle: an X-LSM150A on the base plate where the 41.4 mm specimen riser stood; a seat block on its
    # carriage and two ceramic pads in place of the KB25/M put the carrier's bottom where the KB25/M's top was, so the
    # punch, the side optics and the robot's hand-off keep their heights
    sl, sw, sh = C["shuttle_body"]
    em = C["shuttle_end_margin"]
    y_test, y_load = ho[1] - off, ho[1]
    rb = seat_meshes["specimen_riser"].bounds
    z_base, z_pad0 = rb[0][2], rb[1][2]
    kb_top = seat_meshes["kinematic_base"].bounds[1][2]
    z_pad_top = ho[2]
    z_car = z_base + sh
    if z_pad0 - z_car < 6.0:
        raise RuntimeError(f"no room for the seat block: carriage top {z_car:.1f}, pads from {z_pad0:.1f}")
    col = cell.items["mech:atline_column"].mesh.bounds
    y_body0 = y_test - em
    if y_body0 < col[1][1] + 5.0:
        raise RuntimeError(f"shuttle body starts at y {y_body0:.1f}, under the column (front face {col[1][1]:.1f})")
    body = box_tm((ho[0] - sw / 2, y_body0, z_base), (ho[0] + sw / 2, y_body0 + sl, z_car - 2.0))
    cell.items["atline_shuttle_stage"] = Item("atline_shuttle_stage", body, "mechanical", hexrgb("#2f3640"), 1.0,
                                              "atline", label="Load shuttle (Zaber X-LSM150A, IF-17)")
    rx0, rx1 = rb[0][0], rb[1][0]
    ry = (rb[1][1] - rb[0][1]) / 2
    moving = {"carriage": box_tm((ho[0] - sw / 2, y_load - 40, z_car - 2.0), (ho[0] + sw / 2, y_load + 40, z_car)),
              "seat_block": box_tm((rx0, y_load - ry, z_car), (rx1, y_load + ry, z_pad0)),
              "seat_pads": trimesh.util.concatenate([box_tm((ho[0] - 10, y_load + k, z_pad0),
                                                            (ho[0] + 10, y_load + k + 16, z_pad_top))
                                                     for k in (-30, 14)])}
    cell.notes.append(f"at-line seat: the KB25/M top was at {kb_top:.1f} mm and the robot's hand-off (carrier bottom) "
                      f"is {z_pad_top:.1f} mm; X-LSM150A {sh:.1f} mm + seat block {z_pad0 - z_car:.1f} mm + pads "
                      f"{z_pad_top - z_pad0:.1f} mm replace the {z_pad0 - z_base:.1f} mm riser and the KB25/M")
    cell.shuttle = dict(axis=np.array([0.0, -1.0, 0.0]), y_load=y_load, y_test=y_test, x=ho[0], moving=moving,
                        travel=off, kb_top=kb_top, z_pad_top=z_pad_top, body_y=(y_body0, y_body0 + sl),
                        column_face=col[1][1])
    cell.notes.append(f"IF-17 fix: the at-line station moved {off:.0f} mm along -y; its seat rides a Zaber "
                      f"X-LSM150A between y = {y_test:.0f} (under the punch) and y = {y_load:.0f} (the robot's "
                      f"hand-off); the stage body starts {y_body0 - col[1][1]:.0f} mm in front of the column")
    cell.parts_tm = cache["parts_tm"]
    if LAYOUT == "lab":
        LAB.apply(cell)
    add_room_items(cell)
    return cell


# ---------------------------------------------------------------------------------------------------------------
# Room items this task adds: exit door, cameras, extinguisher, charging spot, consumables
# ---------------------------------------------------------------------------------------------------------------
ROOM = {
    "door": ((4100.0, 5000.0), "agent-proposed: 900 mm exit door in the south wall, swinging out into the corridor "
                               "(the direction of egress; NFPA 101 7.2.1.4.2 asks for it where a door serves a "
                               "high-hazard contents area, and BYU EHS decides whether this room is one). Swinging "
                               "in, its leaf stood in the MiR250's turn at the at-line lane's entry (first full "
                               "check, 2026-12-12). The facility task sets the real room (IF-08)"),
    "ext330_at": ((5150.0, 0.0), "agent-proposed: Amerex 330 on the south wall beside the door's latch side"),
    "ext330": ((178.0, 610.0, 300.0), "Amerex 330 10 lb CO2: about 7 in. (178 mm) diameter, 24 in. (610 mm) tall, "
                                       "12 in. (300 mm) with its horn (distributor listings; Amerex sheet to confirm)"),
    "ext330_bottom": (450.0, "NFPA 10 6.1.3.8: top at most 5 ft (1530 mm) for units up to 40 lb, bottom at least "
                             "4 in. (102 mm); 450 mm puts the handle near 1060 mm (byu-vcl used 42 in. tops)"),
    "waste_bin": (((20.0, 1100.0), (420.0, 1420.0), 460.0), "agent-proposed: sealed CNT waste container on the floor "
                                                             "against the west wall, south of the bench"),
    "cabinet": (((0.0, 100.0), (520.0, 1000.0), 900.0), "agent-proposed: consumables cabinet against the west wall "
                                                          "(spare carriers, quartz tubes and parts, tips, wipes)"),
}
R_ = {k: v[0] for k, v in ROOM.items()}
DOOR_SWING = "out"   # "in" only as a planted fault (run.py --plant-fault door)

# cameras as in byu-vcl's vertical lab: Raspberry Pi 5 units; overview = Camera Module 3 Wide (102 x 67 deg),
# station = HQ Camera with the 16 mm C-mount lens (22.2 x 16.7 deg on the IMX477, byu-vcl vertical-lab README)
CAMS = [
    dict(name="cam_overview_nw", kind="overview", pos=(150.0, 4850.0, 2300.0), look=(3500.0, 2300.0, 700.0),
         fov=(102.0, 67.0), mount="wall", label="Overview camera NW (Pi 5 + Camera Module 3 Wide)"),
    dict(name="cam_overview_se", kind="overview", pos=(6850.0, 150.0, 2300.0), look=(3000.0, 3000.0, 700.0),
         fov=(102.0, 67.0), mount="wall", label="Overview camera SE (Pi 5 + Camera Module 3 Wide)"),
    dict(name="cam_hotel", kind="station", pos=(60.0, 2620.0, 1650.0), look=(450.0, 3200.0, 912.0),
         fov=(22.2, 16.7), mount="post", post_xy=(60.0, 2620.0), post_z0=900.0, station="hotel",
         label="Hotel camera (Pi 5 + HQ Camera, 16 mm)"),
    dict(name="cam_growth", kind="station", pos=(2950.0, 4230.0, 1750.0), look=(2400.0, 4175.0, 1060.0),
         fov=(22.2, 16.7), mount="face", station="growth", label="Load-lock camera (Pi 5 + HQ Camera, 16 mm)"),
    dict(name="cam_atline", kind="station", pos=(3420.0, 160.0, 1500.0), look=(3100.0, 600.0, 956.0),
         fov=(22.2, 16.7), mount="enclosure", station="mechanical",
         label="Indenter camera (Pi 5 + HQ Camera, 16 mm)"),
    dict(name="cam_balance", kind="station", pos=(6960.0, 2560.0, 1500.0), look=(6550.0, 3000.0, 856.0),
         fov=(22.2, 16.7), mount="wall", station="balance", label="Balance camera (Pi 5 + HQ Camera, 16 mm)"),
    dict(name="cam_charger", kind="station", pos=(6960.0, 1600.0, 1900.0), look=(6400.0, 1110.0, 300.0),
         fov=(22.2, 16.7), mount="wall", station="charger", label="Charger camera (Pi 5 + HQ Camera, 16 mm)"),
]


def look_rot(pos, look):
    """Rotation whose +z is the viewing direction (camera body drawn along it)."""
    z = np.asarray(look, float) - np.asarray(pos, float)
    z /= np.linalg.norm(z)
    up = np.array([0, 0, 1.0])
    x = np.cross(up, z)
    if np.linalg.norm(x) < 1e-6:
        x = np.array([1.0, 0, 0])
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return np.column_stack([x, y, z])


def camera_mesh(cam):
    """Pi 5 case with the camera board and lens, pointing at look, plus its mount (2020 post or wall arm)."""
    import trimesh
    R = look_rot(cam["pos"], cam["look"])
    parts = []
    case = trimesh.creation.box(extents=(95.0, 70.0, 45.0))
    lens = (trimesh.creation.cylinder(radius=15.0, height=40.0, sections=24) if cam["kind"] == "station"
            else trimesh.creation.cylinder(radius=7.0, height=8.0, sections=16))
    lens.apply_translation((0, 0, 22.5 + (20.0 if cam["kind"] == "station" else 4.0)))
    head = trimesh.util.concatenate([case, lens])
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = cam["pos"]
    head.apply_transform(M)
    parts.append(head)
    px, py, pz = cam["pos"]
    if cam["mount"] == "post":
        x0, y0 = cam["post_xy"]
        parts.append(box_tm((x0 - 10, y0 - 10, cam["post_z0"]), (x0 + 10, y0 + 10, pz - 30)))
        parts.append(box_tm((x0 - 40, y0 - 40, cam["post_z0"]), (x0 + 40, y0 + 40, cam["post_z0"] + 8)))
    elif cam["mount"] == "wall":
        # a 2020 arm from the nearest wall to the camera
        if px < 500:
            parts.append(box_tm((0, py - 10, pz - 10), (px, py + 10, pz + 10)))
        elif px > P["room_x"] - 500:
            parts.append(box_tm((px, py - 10, pz - 10), (P["room_x"], py + 10, pz + 10)))
        elif py < 500:
            parts.append(box_tm((px - 10, 0, pz - 10), (px + 10, py, pz + 10)))
        else:
            parts.append(box_tm((px - 10, py, pz - 10), (px + 10, P["room_y"], pz + 10)))
    elif cam["mount"] == "face":
        parts.append(box_tm((px - 10, py, pz - 10), (px + 10, rob.FACE_Y, pz + 10)))
    elif cam["mount"] == "enclosure":
        parts.append(box_tm((px - 10, py - 10, pz), (px + 10, py + 10, 1590.0)))
    return trimesh.util.concatenate(parts)


def add_room_items(cell):
    import trimesh
    # exit door, drawn open 90 deg on its west jamb: outside the room (swinging out, ROOM["door"]); DOOR_SWING = "in"
    # is the planted fault that puts the leaf back in the robot's turn
    x0, x1 = R_["door"]
    if DOOR_SWING == "in":
        leaf = box_tm((x0, 0.0, 0.0), (x0 + 45.0, x1 - x0, 2100.0))
    else:
        leaf = box_tm((x0, -(x1 - x0), 0.0), (x0 + 45.0, -60.0, 2100.0))
    cell.items["exit_door_leaf_open"] = Item("exit_door_leaf_open", leaf, "facility", hexrgb("#b9a27e"), 1.0, "room",
                                             label="Exit door, swinging out")
    # the sample hotel's lid, standing open behind the plate (design/robotics/cad/parts/hotel_rack): the arm works
    # beside it at every hotel pick and place, so it is a collision item (the robotics model's own check left it out)
    lid = cell.parts_tm["hotel_lid"].copy().apply_translation((rob.HOTEL_REF[0], rob.HOTEL_REF[1], P["bench_h"]))
    cell.items["hotel_lid_open"] = Item("hotel_lid_open", lid, "robotics", hexrgb("#d6eaf8"), 0.45, "station:hotel",
                                        label="Hotel lid (open)")
    # wall extinguisher: Amerex 330, cylinder plus horn hose, on a wall hook
    ex, ey = R_["ext330_at"]
    dia, h, w = R_["ext330"]
    zb = R_["ext330_bottom"]
    body = cyl_tm(dia / 2, h - 120.0, (ex, ey + 40.0 + dia / 2, zb + (h - 120.0) / 2))
    valve = cyl_tm(25.0, 120.0, (ex, ey + 40.0 + dia / 2, zb + h - 60.0))
    horn = cyl_tm(30.0, 260.0, (ex + 110.0, ey + 40.0 + dia / 2, zb + 300.0))
    hook = box_tm((ex - 40, 0.0, zb + h - 200), (ex + 40, ey + 45.0, zb + h - 160))
    sign = box_tm((ex - 100, 0.0, zb + h + 150), (ex + 100, 3.0, zb + h + 450))
    cell.items["extinguisher_330_wall"] = Item("extinguisher_330_wall", trimesh.util.concatenate([body, valve, horn, hook]),
                                               "safety", hexrgb("#c0392b"), 1.0, "room",
                                               label="Amerex 330 CO2 extinguisher (10 lb, 10-B:C)")
    cell.items["extinguisher_sign"] = Item("extinguisher_sign", sign, "safety", hexrgb("#e74c3c"), 1.0, "room")
    cell.extinguishers = [dict(model="Amerex 330", agent="CO2 10 lb", rating="10-B:C", where="south wall by the exit",
                               xyz=(ex, ey, zb), top=zb + h),
                          dict(model="Amerex 322", agent="CO2 5 lb", rating="5-B:C", where="robot load deck (-y strip)",
                               xyz=None, top=None)]
    # cameras
    for cam in CAMS:
        cell.items[cam["name"]] = Item(cam["name"], camera_mesh(cam), "robotics", hexrgb("#2c3e50"), 1.0, "room",
                                       label=cam["label"])
    cell.cameras = CAMS
    # charging spot: keep-clear floor marking (not a collision object) and its zone
    cd = rob.CHARGER_DOCK
    zone = box_tm((cd[0] - P["mir_length"] / 2 - C["charger_front_clear"], cd[1] - P["mir_width"] / 2 - 100, 0.0),
                  (P["room_x"] - rob.CHG.K["depth"], cd[1] + P["mir_width"] / 2 + 100, 1.5))
    cell.items["charger_keep_clear"] = Item("charger_keep_clear", zone, "robotics", hexrgb("#f1c40f"), 0.35, "room",
                                            collide=False, label="Charging spot keep-clear (yellow floor tape)")
    # consumables
    (wx0, wy0), (wx1, wy1), wh = R_["waste_bin"]
    cell.items["cnt_waste_bin"] = Item("cnt_waste_bin", box_tm((wx0, wy0, 0), (wx1, wy1, wh)), "safety",
                                       hexrgb("#f39c12"), 1.0, "room", label="Sealed CNT waste container")
    (cx0, cy0), (cx1, cy1), chh = R_["cabinet"]
    cell.items["consumables_cabinet"] = Item("consumables_cabinet", box_tm((cx0, cy0, 0), (cx1, cy1, chh)), "facility",
                                             hexrgb("#95a5a6"), 1.0, "room",
                                             label="Consumables cabinet (carriers, quartz, tips)")
    # tip rack on the at-line breadboard, beside the station's west end (people change tips; robot parked)
    base = cell.items.get("mech:atline_base")
    if base is not None:
        b = base.mesh.bounds
        cell.items["atline_tip_rack"] = Item("atline_tip_rack", box_tm((b[0][0] + 15, b[0][1] + 15, b[1][2]),
                                                                       (b[0][0] + 95, b[0][1] + 55, b[1][2] + 30)),
                                             "mechanical", hexrgb("#d4ac0d"), 1.0, "atline",
                                             label="Indenter tip rack (punches M13, M13b, M14, M25)")


if LAYOUT == "lab":
    sys.path.insert(0, str(LAB_DIR))
    import lab_cell  # noqa: E402
    lab_cell.install(sys.modules[__name__])

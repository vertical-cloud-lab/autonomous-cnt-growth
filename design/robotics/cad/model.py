#!/usr/bin/env python3
"""Robotics cell for the CNT growth instrument: a UR12e-1300 arm on a MiR250 base (MiR MC250) carrying
one sample carrier through every station of a sample's path, with the checks that the cell can work.

    /tmp/cadvenv/bin/python design/robotics/cad/model.py --out design/robotics/out
    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/robotics/cad/model.py \
        --out design/robotics/out --render --animate
    /tmp/cadvenv/bin/python design/robotics/cad/model.py --out /tmp/x --plant-fault keepout   # must FAIL
    /tmp/cadvenv/bin/python design/robotics/cad/model.py --out /tmp/x --arm ur7e               # reach comparison

Checks (each writes a table to <out>/checks.md and fails the run when it fails):
  reach        IK solves every via point of every station within joint limits, position error < 0.1 mm,
               and still solves with the base parked at the corners of MiR's docking tolerance
  interference arm links, gripper and carrier against every station, bench, wall and the robot's own
               base and top module, at every frame of the motion replay (contact threshold 1.5 mm)
  keepout      no robot part crosses the growth enclosure's face or comes near the gas cabinet
  tipping      static and 0.3 g lateral stability of the mobile cobot at every frame, and at full
               payload at full reach
  clearance    the carrier's placement tolerance against the pocket and tray clearances
  route        the MiR250's footprint along the driving route against benches, enclosures and walls

Units: millimeters and seconds. Station geometry belongs to other tasks (growth, characterization,
mechanical testing, safety) and is a labeled placeholder here. Every dimension has a source in PARAMS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CACHE = Path("/tmp/robotics-cad-cache")

# ---------------------------------------------------------------------------------------------
# Parameters. Source for every number: datasheet (with URL), UR's URDF (commit), agent-proposed.
# ---------------------------------------------------------------------------------------------
UR_DESC = "https://raw.githubusercontent.com/UniversalRobots/Universal_Robots_ROS2_Description/d2d53bb"
PARAMS = {
    # MiR250 (https://mobile-industrial-robots.com/products/robots/mir250/specifications, read 2026-12-09)
    "mir_length": (800.0, "MiR250 spec page"),
    "mir_width": (580.0, "MiR250 spec page"),
    "mir_height": (300.0, "MiR250 spec page"),
    "mir_mass": (94.0, "MiR250 spec page (kg)"),
    "mir_ground_clearance": (25.0, "MiR250 spec page, 25-28 mm"),
    "dock_tol_xy": (3.0, "MiR250 spec page, docking to VL-marker +/-3 mm"),
    "dock_tol_yaw_deg": (0.5, "MiR250 spec page, docking to VL-marker +/-0.5 deg"),
    "support_inset": (60.0, "agent-proposed: wheel/caster contact polygon inset from the footprint; confirm on MiR drawing"),
    # MC250 top module (Konica Minolta MC250 listing: 580 x 800 x 840 mm excluding the arm; AHP sheet 147-165 kg)
    "module_top_z": (840.0, "MC250 height excluding arm, 840 mm (distributor listing)"),
    "module_mass": (30.0, "agent-proposed from MC250 147-165 kg minus MiR250 94 kg and UR arm 33.5 kg"),
    "arm_mount_x": (200.0, "agent-proposed: arm base 200 mm forward of the footprint center"),
    "arm_mount_y": (0.0, "agent-proposed"),
    # UR12e-1300 (datasheet updated Nov 2026; kinematics from UR's ROS 2 description at d2d53bb)
    "arm_reach": (1300.0, "UR12e-1300 tech sheet, Nov 2026"),
    "arm_payload_max": (12.5, "UR12e-1300 tech sheet (kg)"),
    # End effector (Robotiq Hand-E envelope; agent-proposed until Robotiq's STEP is fetched)
    "gripper_body_dx": (75.0, "Hand-E envelope, to confirm with Robotiq drawing"),
    "gripper_body_dy": (50.0, "Hand-E envelope, to confirm"),
    "gripper_body_h": (110.0, "Hand-E envelope incl. coupling, to confirm"),
    "finger_len": (45.0, "agent-proposed custom finger"),
    "gripper_mass": (1.1, "Hand-E about 1 kg plus coupling (to confirm)"),
    "camera_mass": (0.06, "RealSense D405 about 60 g (to confirm)"),
    # Sample carrier (agent-proposed; material and size to agree with the growth task)
    "carrier_l": (60.0, "agent-proposed"),
    "carrier_w": (30.0, "agent-proposed"),
    "carrier_t": (3.0, "agent-proposed"),
    "carrier_mass": (0.012, "fused quartz 60 x 30 x 3 mm, 2.2 g/cm3"),
    "place_tol": (0.5, "agent-proposed REQ-702: carrier placement error after fiducial correction"),
    "pocket_clear": (1.5, "agent-proposed: pocket or tray clearance per side"),
    # Cell (agent-proposed layout; the facility task sets the real room)
    "room_x": (7000.0, "agent-proposed"),
    "room_y": (5000.0, "agent-proposed"),
    "bench_h": (900.0, "standard lab bench height (agent-proposed)"),
    "dock_gap": (100.0, "agent-proposed gap between the robot side and a bench front when docked"),
    "keepout_face_margin": (20.0, "agent-proposed: no robot part within 20 mm of the growth enclosure face plane"),
    "gas_cabinet_margin": (500.0, "agent-proposed: robot parts at least 500 mm from the gas cabinet (EHS to set)"),
    "stage_depth": (300.0, "agent-proposed interface: test stage at most 300 mm behind the enclosure door plane"),
    "tray_protrusion": (150.0, "agent-proposed interface: load-lock tray extends 150 mm beyond the enclosure face"),
    "lane_dx": (1200.0, "agent-proposed: straight docking lane length (charger)"),
    "lane_dy": (0.0, "straight lanes: the base drives along the bench front from beyond the bench end"),
    "hub_x": (3500.0, "agent-proposed: open-floor turning point between drives"),
    "hub_y": (2300.0, "agent-proposed: open-floor turning point between drives"),
    "pad_h": (6.0, "agent-proposed interface: every station holds the carrier on ceramic pads 6 mm tall (finger relief)"),
    "finger_below": (2.0, "agent-proposed: V-inserts reach 2 mm below the carrier's bottom face"),
    "route_clear": (100.0, "agent-proposed: footprint-to-obstacle clearance while driving"),
    "contact_threshold": (1.5, "DAL motion replay threshold (cad-and-visualization skill)"),
    "lateral_g": (0.3, "agent-proposed: equivalent lateral acceleration for an arm stop or a base stop"),
}
P = {k: v[0] for k, v in PARAMS.items()}
LANE_DX, LANE_DY, FACE_Y = P["lane_dx"], P["lane_dy"], 4250.0

ARMS = {
    # UR's ROS 2 description, config/<arm>/default_kinematics.yaml at d2d53bb (meters, radians)
    "ur12e": {
        "kin": [  # x, y, z, roll, pitch, yaw
            (0, 0, 0.1807, 0, 0, 0),
            (0, 0, 0, 1.570796327, 0, 0),
            (-0.6127, 0, 0, 0, 0, 0),
            (-0.57155, 0, 0.17415, 0, 0, 0),
            (0, -0.11985, 0, 1.570796327, 0, 0),
            (0, 0.11655, 0, 1.570796326589793, math.pi, math.pi),
        ],
        "meshes": "ur10e",  # UR: the UR12e is the renamed UR10e, mechanically unchanged
        "masses": [7.369, 13.051, 3.989, 2.1, 1.98, 0.615],  # physical_parameters.yaml
        "base_mass": 4.0,
        "cogs": [(0.021, -0.027, 0.0), (-0.2327, 0.0, 0.158), (-0.33155, 0.0, 0.068),
                 (0.0, -0.018, 0.007), (0.0, 0.018, -0.007), (0.0, 0.0, -0.026)],
    },
    "ur7e": {
        "kin": [
            (0, 0, 0.1625, 0, 0, 0),
            (0, 0, 0, 1.570796327, 0, 0),
            (-0.425, 0, 0, 0, 0, 0),
            (-0.3922, 0, 0.1333, 0, 0, 0),
            (0, -0.0997, 0, 1.570796327, 0, 0),
            (0, 0.0996, 0, 1.570796326589793, math.pi, math.pi),
        ],
        "meshes": None,
        "masses": [3.761, 8.058, 2.846, 1.37, 1.3, 0.365],
        "base_mass": 4.0,
        "cogs": [(0, -0.02561, 0.00193), (-0.2125, 0, 0.11336), (-0.15, 0, 0.0265),
                 (0, -0.0018, 0.01634), (0, 0.0018, 0.01634), (0, 0, -0.001159)],
    },
}
# mesh offsets (visual_parameters.yaml, same for UR10e meshes): x, y, z, roll, pitch, yaw
MESH_OFFSETS = {
    "base": (0, 0, 0, 0, 0, math.pi),
    "shoulder": (0, 0, 0, 0, 0, math.pi),
    "upperarm": (0, 0, 0.1762, math.pi / 2, 0, -math.pi / 2),
    "forearm": (0, 0, 0.0393, math.pi / 2, 0, -math.pi / 2),
    "wrist1": (0, 0, -0.135, math.pi / 2, 0, 0),
    "wrist2": (0, 0, -0.12, 0, 0, 0),
    "wrist3": (0, -0.0005, -0.1168, math.pi / 2, 0, 0),
}
MESH_SHA256 = {}  # filled on first fetch and written to the report (UR's files, BSD-3-Clause)
LINK_MESHES = ["shoulder", "upperarm", "forearm", "wrist1", "wrist2", "wrist3"]


# ---------------------------------------------------------------------------------------------
# Small transform helpers
# ---------------------------------------------------------------------------------------------
def rpy(roll: float, pitch: float, yaw: float) -> np.ndarray:
    cr, sr, cp, sp, cy, sy = map(lambda f: f, (math.cos(roll), math.sin(roll), math.cos(pitch),
                                                 math.sin(pitch), math.cos(yaw), math.sin(yaw)))
    rx = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])
    ry = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
    rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    return rz @ ry @ rx


def tf(xyz=(0, 0, 0), r=None) -> np.ndarray:
    t = np.eye(4)
    if r is not None:
        t[:3, :3] = r
    t[:3, 3] = xyz
    return t


def rotz(a: float) -> np.ndarray:
    return tf(r=rpy(0, 0, a))


# ---------------------------------------------------------------------------------------------
# Arm kinematics (URDF chain, millimeters)
# ---------------------------------------------------------------------------------------------
class Arm:
    def __init__(self, name: str = "ur12e", tcp_len: float | None = None):
        a = ARMS[name]
        self.name = name
        self.joint_origins = [tf(np.array(k[:3]) * 1000.0, rpy(*k[3:])) for k in a["kin"]]
        self.masses = a["masses"]
        self.base_mass = a["base_mass"]
        self.cogs = [np.array(c) * 1000.0 for c in a["cogs"]]
        self.mesh_set = a["meshes"]
        # tool0 = wrist_3_link * flange(rpy 0,-pi/2,-pi/2) * tool0(rpy pi/2,0,pi/2)  (ur_macro.xacro)
        self.t_tool0 = tf(r=rpy(0, -math.pi / 2, -math.pi / 2)) @ tf(r=rpy(math.pi / 2, 0, math.pi / 2))
        # TCP: between the finger tips; the camera bracket and coupling are inside this length
        self.tcp_len = tcp_len if tcp_len is not None else (P["gripper_body_h"] - 10.0 + P["finger_len"]
                                                            - P["carrier_t"] / 2 - P["finger_below"])
        self.t_tcp = tf((0, 0, self.tcp_len))
        self.limits = (-2 * math.pi, 2 * math.pi)

    def frames(self, q, t_base):
        """Return [base_inertia, shoulder, upper_arm, forearm, wrist1, wrist2, wrist3] world frames."""
        t = t_base @ tf(r=rpy(0, 0, math.pi))  # base_link -> base_link_inertia
        out = [t]
        for qi, jo in zip(q, self.joint_origins):
            t = t @ jo @ rotz(qi)
            out.append(t)
        return out

    def tcp(self, q, t_base):
        return self.frames(q, t_base)[-1] @ self.t_tool0 @ self.t_tcp

    def ik(self, target: np.ndarray, t_base: np.ndarray, seeds, w_rot: float = 300.0):
        from scipy.optimize import least_squares

        def res(q):
            t = self.tcp(q, t_base)
            dp = t[:3, 3] - target[:3, 3]
            dr = (t[:3, :3] - target[:3, :3]).ravel() * w_rot
            return np.concatenate([dp, dr])

        best = None
        for s in seeds:
            r = least_squares(res, np.asarray(s, float), bounds=(self.limits[0], self.limits[1]),
                              xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=400)
            t = self.tcp(r.x, t_base)
            perr = float(np.linalg.norm(t[:3, 3] - target[:3, 3]))
            rerr = float(np.degrees(np.arccos(np.clip((np.trace(t[:3, :3].T @ target[:3, :3]) - 1) / 2, -1, 1))))
            cand = (perr + rerr, perr, rerr, r.x)
            if best is None or cand[0] < best[0] - 1e-9 or (abs(cand[0] - best[0]) < 1e-6 and
                                                               np.linalg.norm(r.x - seeds[0]) < np.linalg.norm(best[3] - seeds[0])):
                best = cand
            if perr < 0.01 and rerr < 0.01:
                break
        return best[3], best[1], best[2]

    def com(self, q, t_base):
        fr = self.frames(q, t_base)
        pts, ms = [fr[0][:3, 3] + np.array([0, 0, 20.0])], [self.base_mass]
        for f, c, m in zip(fr[1:], self.cogs, self.masses):
            pts.append((f @ np.append(c, 1.0))[:3])
            ms.append(m)
        return np.array(pts), np.array(ms)


def fetch_mesh(mesh_set: str, link: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / f"{mesh_set}_{link}.stl"
    if not p.exists():
        url = f"{UR_DESC}/meshes/{mesh_set}/collision/{link}.stl"
        with urllib.request.urlopen(url, timeout=60) as r:
            p.write_bytes(r.read())
    MESH_SHA256[f"{mesh_set}/collision/{link}.stl"] = hashlib.sha256(p.read_bytes()).hexdigest()
    return p


# ---------------------------------------------------------------------------------------------
# Cell: stations (placeholders owned by other tasks), robot-owned parts, docks and route
# ---------------------------------------------------------------------------------------------
@dataclass
class Box:
    name: str
    lo: tuple
    hi: tuple
    color: str = "#c8c8c8"
    owner: str = "placeholder"
    opacity: float = 1.0
    collide: bool = True
    keepout: str | None = None  # "face" or "gas" for the keep-out check

    @property
    def center(self):
        return (np.array(self.lo) + np.array(self.hi)) / 2

    @property
    def size(self):
        return np.array(self.hi) - np.array(self.lo)


@dataclass
class Station:
    name: str
    label: str
    owner: str
    dock: tuple  # robot center x, y, heading (deg)
    entry: tuple = (0, 0, 0)  # where the base starts its lane change into the dock (reverses out the same way)
    handoff: tuple = (0, 0, 0)  # carrier center x, y, z (bottom face of the carrier)
    carrier_yaw: float = 0.0  # deg, long axis direction
    vias: list = field(default_factory=list)  # carrier positions from outside to the hand-off (last = hand-off)
    fiducial: tuple = (0, 0, 0)
    boxes: list = field(default_factory=list)


def stations() -> list[Station]:
    bh = P["bench_h"]
    gap, hw = P["dock_gap"], P["mir_width"] / 2
    ax = P["arm_mount_x"]
    st = []
    # Sample hotel (robotics): west bench, tray with 4 x 6 pockets under a lid
    hz = bh + 15.0 + 1.0  # carrier bottom sits on the pocket floor (plate 15 mm thick, pocket 1 mm deep below top)
    st.append(Station(
        "hotel", "Sample hotel (robotics)", "robotics",
        dock=(750 + gap + hw, 3200 - ax, 90.0), handoff=(250.0, 3200.0, hz), carrier_yaw=0.0,
        entry=(750 + gap + hw, 900.0, 90.0),
        vias=[(250.0, 3200.0, hz + 160), (250.0, 3200.0, hz)], fiducial=(250.0, 3340.0, bh + 16),
        boxes=[Box("bench_west", (0, 1500, 0), (750, 4000, bh), "#d9d4c7", "facility")]))
    # Optical and Raman microscope (in-situ/characterization task placeholder), west bench
    oz = bh + 120.0
    st.append(Station(
        "optical", "Optical/Raman station (task 4 placeholder)", "in-situ",
        dock=(750 + gap + hw, 2200 - ax, 90.0), handoff=(330.0, 2200.0, oz), carrier_yaw=0.0,
        entry=(750 + gap + hw, 900.0, 90.0),
        vias=[(330.0, 2200.0, oz + 150), (330.0, 2200.0, oz)], fiducial=(330.0, 2330.0, oz),
        boxes=[Box("microscope_base", (130, 2000, bh), (530, 2400, oz), "#8fa9c4", "in-situ"),
               Box("microscope_column", (130, 2290, oz), (330, 2400, bh + 650), "#8fa9c4", "in-situ")]))
    # Growth enclosure (growth task placeholder): north wall; load-lock tray extends out of the face
    face_y = FACE_Y
    tz = 1050.0
    tp = P["tray_protrusion"]
    gy = face_y - tp - gap - hw
    st.append(Station(
        "growth", "Growth load-lock tray (task 3 placeholder)", "growth",
        dock=(2400 + ax, gy, 180.0), handoff=(2400.0, face_y - tp / 2, tz + 3.0 + P["pad_h"]),
        carrier_yaw=90.0, entry=(3900.0, gy, 180.0),
        vias=[(2400.0, face_y - tp / 2, tz + 160), (2400.0, face_y - tp / 2, tz + 3.0 + P["pad_h"])],
        fiducial=(2520.0, face_y - 1.0, tz + 60),
        boxes=[Box("growth_enclosure", (1500, face_y, 0), (3300, 5000, 2100), "#e0b080", "growth",
                   opacity=0.55, keepout="face"),
               Box("loadlock_tray", (2340, face_y - tp, tz - 6), (2460, face_y, tz + 3), "#a0a0a0", "growth"),
               Box("tray_support", (2330, face_y - 30, tz - 160), (2470, face_y, tz - 6), "#a0a0a0", "growth"),
               Box("pads_growth", (2390, face_y - tp / 2 - 25, tz + 3), (2410, face_y - tp / 2 + 25, tz + 3 + P["pad_h"]), "#ecf0f1", "growth")]))
    # Analytical balance with automatic draft-shield top door (characterization placeholder), east
    pan_z = 850.0
    bal_x = 6250.0 + 300.0
    st.append(Station(
        "balance", "Microbalance, auto top door (task 4 placeholder)", "in-situ",
        dock=(6250 - gap - hw, 3000 - ax, 90.0), handoff=(bal_x, 3000.0, pan_z + P["pad_h"]), carrier_yaw=0.0,
        entry=(6250 - gap - hw, 1900.0, 90.0),
        vias=[(bal_x, 3000.0, pan_z + 260), (bal_x, 3000.0, pan_z + P["pad_h"])], fiducial=(bal_x - 175, 3000.0, pan_z + 152),
        boxes=[Box("weighing_table", (6250, 2500, 0), (7000, 3500, 750), "#bdbdbd", "in-situ"),
               Box("balance_body", (6400, 2820, 750), (6900, 3180, pan_z - 2), "#f0f0f0", "in-situ"),
               Box("pads_balance", (bal_x - 25, 2990, pan_z - 2), (bal_x + 25, 3010, pan_z + P["pad_h"]), "#ecf0f1", "in-situ"),
               # draft shield around a 260 x 200 mm top opening, 150 mm tall (interface number for task 4)
               Box("shield_wall_w", (6380, 2820, pan_z), (6420, 3180, pan_z + 150), "#d6eaf8", "in-situ", 0.45),
               Box("shield_wall_e", (6680, 2820, pan_z), (6720, 3180, pan_z + 150), "#d6eaf8", "in-situ", 0.45),
               Box("shield_wall_s", (6420, 2820, pan_z), (6680, 2900, pan_z + 150), "#d6eaf8", "in-situ", 0.45),
               Box("shield_wall_n", (6420, 3100, pan_z), (6680, 3180, pan_z + 150), "#d6eaf8", "in-situ", 0.45)]))
    # Mechanical test (mechanical task placeholder): south wall, isolation table, enclosure with a front door
    sz = 950.0
    sy = 900.0 - P["stage_depth"]
    st.append(Station(
        "mechanical", "Indentation/bend stage in enclosure (task 5 placeholder)", "mechanical",
        dock=(3100 + ax, 900 + gap + hw, 180.0), handoff=(3100.0, sy, sz + P["pad_h"]), carrier_yaw=90.0,
        entry=(4300.0, 900 + gap + hw, 180.0),
        vias=[(3100.0, 1050.0, sz + 100), (3100.0, sy, sz + 100), (3100.0, sy, sz + P["pad_h"])],
        fiducial=(3290.0, 905.0, 1000),
        boxes=[Box("isolation_table", (2500, 0, 0), (3700, 900, 750), "#7f8c8d", "mechanical"),
               Box("encl_back", (2600, 0, 750), (3600, 60, 1650), "#aab7b8", "mechanical", 0.45),
               Box("encl_w", (2600, 60, 750), (2660, 900, 1650), "#aab7b8", "mechanical", 0.45),
               Box("encl_e", (3540, 60, 750), (3600, 900, 1650), "#aab7b8", "mechanical", 0.45),
               Box("encl_top", (2660, 60, 1590), (3540, 900, 1650), "#aab7b8", "mechanical", 0.45),
               # front door opening 600 x 650 mm (interface number for task 5)
               Box("encl_front_low", (2660, 840, 750), (3540, 900, 860), "#aab7b8", "mechanical", 0.45),
               Box("encl_front_w", (2660, 840, 860), (2800, 900, 1590), "#aab7b8", "mechanical", 0.45),
               Box("encl_front_e", (3400, 840, 860), (3540, 900, 1590), "#aab7b8", "mechanical", 0.45),
               Box("encl_front_top", (2800, 840, 1560), (3400, 900, 1590), "#aab7b8", "mechanical", 0.45),
               Box("test_frame", (3000, sy - 220, 750), (3200, sy - 100, 1450), "#5d6d7e", "mechanical"),
               Box("stage", (3040, sy - 50, 750), (3160, sy + 50, sz), "#34495e", "mechanical"),
               Box("pads_mechanical", (3090, sy - 25, sz), (3110, sy + 25, sz + P["pad_h"]), "#ecf0f1", "mechanical")]))
    return st


def static_boxes() -> list[Box]:
    rx, ry = P["room_x"], P["room_y"]
    return [
        Box("floor", (0, 0, -20), (rx, ry, 0), "#f4f4f4", "facility", collide=False),
        Box("wall_north", (0, ry, 0), (rx, ry + 100, 2400), "#ececec", "facility", collide=False),
        Box("wall_west", (-100, 0, 0), (0, ry + 100, 2400), "#ececec", "facility", collide=False),
        Box("gas_cabinet", (6300, 4400, 0), (6900, 5000, 2000), "#c0392b", "safety", keepout="gas"),
        Box("charger", (6800, 800, 0), (7000, 1420, 200), "#4a4a4a", "robotics"),
    ]


CHARGER_DOCK = (6800 - 50 - P["mir_length"] / 2, 1110.0, 0.0)
CHARGER_ENTRY = (CHARGER_DOCK[0] - LANE_DX, CHARGER_DOCK[1], 0.0)
STOW_Q = [0.0, -2.95, 2.55, -1.17, -math.pi / 2, 0.0]  # arm folded over the top module for driving
PATH = ["charger", "hotel", "balance", "growth", "growth", "balance", "mechanical", "hotel", "charger"]
ACTIONS = ["", "pick", "place+pick", "place", "pick", "place+pick", "place+pick", "place", ""]
AISLE_Y = 2550.0


def _wrap(d: float) -> float:
    return ((d + 180.0) % 360.0) - 180.0


def lane(entry: tuple, dock: tuple, n: int = 24, reverse: bool = False) -> list[tuple]:
    """Smooth lane change from an entry pose to a dock pose with the same heading (x, y, heading deg)."""
    h = math.radians(dock[2])
    c, s_ = math.cos(h), math.sin(h)
    dx, dy = dock[0] - entry[0], dock[1] - entry[1]
    lon, lat = dx * c + dy * s_, -dx * s_ + dy * c
    pts = []
    for k in range(n + 1):
        u = k / n
        sm, dsm = 3 * u * u - 2 * u ** 3, 6 * u - 6 * u * u
        lo, la = lon * u, lat * sm
        hd = dock[2] + math.degrees(math.atan2(lat * dsm, lon)) if abs(lon) > 1e-6 else dock[2]
        pts.append((entry[0] + lo * c - la * s_, entry[1] + lo * s_ + la * c, hd))
    return pts[::-1] if reverse else pts


def _on_segment(p, a, b, tol: float = 5.0) -> bool:
    a, b, p = np.array(a, float), np.array(b, float), np.array(p, float)
    ab = b - a
    t = np.clip(np.dot(p - a, ab) / max(np.dot(ab, ab), 1e-9), 0, 1)
    return float(np.linalg.norm(a + t * ab - p)) < tol


def turn(x: float, y: float, h0: float, h1: float, step: float = 12.0) -> list[tuple]:
    d = _wrap(h1 - h0)
    n = max(1, int(abs(d) / step))
    return [(x, y, h0 + d * k / n) for k in range(1, n + 1)]


def straight(p0: tuple, p1: tuple, h: float, step: float = 120.0) -> list[tuple]:
    n = max(2, int(math.dist(p0, p1) / step))
    return [(p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n, h) for k in range(1, n + 1)]


def drive_poses(dock_a: tuple, entry_a: tuple, dock_b: tuple, entry_b: tuple) -> list[tuple]:
    """Base poses from dock a to dock b: reverse out of a's lane, the central aisle, into b's lane."""
    out = lane(entry_a, dock_a, reverse=True)[1:]
    x, y, h = entry_a
    legs = [(P["hub_x"], P["hub_y"]), (entry_b[0], entry_b[1])]
    for (lx, ly) in legs:
        if math.dist((x, y), (lx, ly)) < 1:
            continue
        hd = math.degrees(math.atan2(ly - y, lx - x))
        out += turn(x, y, h, hd)
        out += straight((x, y), (lx, ly), hd)
        x, y, h = lx, ly, hd
    out += turn(x, y, h, entry_b[2])
    out += lane(entry_b, dock_b)[1:]
    return out


def robot_base_tf(dock: tuple) -> np.ndarray:
    x, y, h = dock
    return tf((x, y, 0), rpy(0, 0, math.radians(h)))


def arm_base_tf(t_robot: np.ndarray) -> np.ndarray:
    return t_robot @ tf((P["arm_mount_x"], P["arm_mount_y"], P["module_top_z"]))


def carrier_tf(pos, yaw_deg) -> np.ndarray:
    """Carrier frame: origin at the bottom-face center, x along the long axis."""
    return tf(pos, rpy(0, 0, math.radians(yaw_deg)))


def grip_target(pos, yaw_deg) -> np.ndarray:
    """TCP pose that holds a carrier at pos: tool z down, fingers close across the carrier width."""
    t = carrier_tf(pos, yaw_deg)
    r = t[:3, :3] @ rpy(math.pi, 0, 0)  # tool z = -world z; tool x = carrier long axis
    return tf(t[:3, 3] + np.array([0, 0, P["carrier_t"] / 2]), r)


# ---------------------------------------------------------------------------------------------
# CadQuery parts owned by robotics (exported as STEP/STL) and simple solids for everything else
# ---------------------------------------------------------------------------------------------
def cq_parts():
    import cadquery as cq

    cl, cw, ct = P["carrier_l"], P["carrier_w"], P["carrier_t"]
    carrier = (cq.Workplane("XY").box(cl, cw, ct, centered=(True, True, False))
               .faces(">Z").workplane().rect(25.6, 25.6).cutBlind(-1.0)
               .faces(">Z").workplane().pushPoints([(0, cw / 2), (0, -cw / 2)]).polygon(4, 6.0).cutThruAll())
    finger = (cq.Workplane("XY").box(20, 8, P["finger_len"], centered=(True, True, False))
              .faces("<Z").workplane().center(0, 0).polygon(4, 5.2).extrude(-3.0))
    gripper = (cq.Workplane("XY").circle(37.5).extrude(10)
               .faces(">Z").workplane().rect(P["gripper_body_dx"], P["gripper_body_dy"]).extrude(P["gripper_body_h"] - 10))
    camera = cq.Workplane("XY").box(42, 42, 23)
    bracket = (cq.Workplane("XY").box(60, 4, 70, centered=(True, False, False))
               .faces(">Y").workplane().rect(40, 30).cutThruAll())
    hotel = (cq.Workplane("XY").box(220, 330, 15, centered=(True, True, False))
             .faces(">Z").workplane().rarray(52, 52, 4, 6).rect(cl + 2 * P["pocket_clear"], cw + 2 * P["pocket_clear"]).cutBlind(-1.0)
             .faces(">Z").workplane().rarray(52, 52, 4, 6).rect(14, cw + 14).cutBlind(-8.0))
    pod = (cq.Workplane("XY").box(200, 130, 60, centered=(True, True, False))
           .faces(">Z").workplane().rarray(64, 64, 3, 2).rect(cl + 3, cw + 3).cutBlind(-40))
    fiducial = cq.Workplane("XY").box(50, 50, 3, centered=(True, True, False))
    vl = (cq.Workplane("XY").polyline([(0, 0), (150, 0), (150, 15), (90, 15), (75, 45), (60, 15), (0, 15)]).close()
          .extrude(200))
    return {"carrier": carrier, "fingers": finger, "hand_e_gripper": gripper, "d405_camera": camera,
            "camera_bracket": bracket, "hotel_rack": hotel, "transport_pod": pod, "fiducials": fiducial,
            "vl_markers": vl}


ROBOTICS_PARTS = ["mir250_base", "top_module", "ur12e_arm", "hand_e_gripper", "fingers", "d405_camera",
                  "camera_bracket", "carrier", "hotel_rack", "transport_pod", "charger", "fiducials", "vl_markers"]


def to_trimesh(shape, tol=0.4):
    import trimesh
    vs, fs = shape.val().tessellate(tol)
    return trimesh.Trimesh(np.array([(v.x, v.y, v.z) for v in vs]), np.array(fs), process=False)


def box_mesh(b: Box):
    import trimesh
    m = trimesh.creation.box(extents=b.size)
    m.apply_translation(b.center)
    return m


# ---------------------------------------------------------------------------------------------
# The robot's moving geometry at a configuration
# ---------------------------------------------------------------------------------------------
class Robot:
    def __init__(self, arm: Arm, parts_tm: dict):
        import trimesh
        self.arm = arm
        self.link_meshes = {}
        if arm.mesh_set:
            for ln in ["base"] + LINK_MESHES:
                m = trimesh.load(fetch_mesh(arm.mesh_set, ln), force="mesh")
                m.apply_scale(1000.0)
                o = MESH_OFFSETS[ln]
                m.apply_transform(tf(np.array(o[:3]) * 1000.0, rpy(*o[3:])))
                self.link_meshes[ln] = m
        L, W, H = P["mir_length"], P["mir_width"], P["mir_height"]
        g = P["mir_ground_clearance"]
        self.base_mesh = trimesh.creation.box(extents=(L, W, H - g))
        self.base_mesh.apply_translation((0, 0, g + (H - g) / 2))
        self.module_mesh = trimesh.creation.box(extents=(L - 20, W - 20, P["module_top_z"] - H))
        self.module_mesh.apply_translation((0, 0, H + (P["module_top_z"] - H) / 2))
        self.pod_mesh = parts_tm["transport_pod"].copy()
        self.pod_mesh.apply_translation((-230, 0, P["module_top_z"]))
        # end effector in the tool0 frame: coupling + body, fingers, camera on the side
        self.gripper = parts_tm["hand_e_gripper"].copy()
        self.camera = parts_tm["d405_camera"].copy()
        self.camera.apply_translation((0, 62, 55))
        self.bracket = parts_tm["camera_bracket"].copy()
        self.bracket.apply_translation((0, 40, 20))
        self.finger = parts_tm["fingers"]
        self.carrier = parts_tm["carrier"]

    def finger_meshes(self, opening: float):
        """Two fingers in the tool0 frame; opening is the gap between finger faces (mm)."""
        out = []
        for s in (-1, 1):
            m = self.finger.copy()
            m.apply_translation((0, s * (opening / 2 + 4), P["gripper_body_h"] - 10 + 0))
            out.append(m)
        return out

    def posed(self, t_robot, q, opening=40.0, carrier_in_hand=False):
        """Dict name -> trimesh in world coordinates for the robot at t_robot with joints q."""
        t_arm = arm_base_tf(t_robot)
        fr = self.arm.frames(q, t_arm)
        out = {"mir250_base": self.base_mesh.copy().apply_transform(t_robot),
               "top_module": self.module_mesh.copy().apply_transform(t_robot),
               "transport_pod": self.pod_mesh.copy().apply_transform(t_robot)}
        if self.link_meshes:
            out["arm_base"] = self.link_meshes["base"].copy().apply_transform(fr[0])
            for ln, f in zip(LINK_MESHES, fr[1:]):
                out[f"arm_{ln}"] = self.link_meshes[ln].copy().apply_transform(f)
        t0 = fr[-1] @ self.arm.t_tool0
        out["gripper"] = self.gripper.copy().apply_transform(t0)
        out["camera"] = self.camera.copy().apply_transform(t0)
        out["bracket"] = self.bracket.copy().apply_transform(t0)
        for i, m in enumerate(self.finger_meshes(opening)):
            out[f"finger_{i}"] = m.apply_transform(t0)
        if carrier_in_hand:
            tc = t0 @ self.arm.t_tcp @ tf((0, 0, P["carrier_t"] / 2), rpy(math.pi, 0, 0))
            out["carrier"] = self.carrier.copy().apply_transform(tc)
        return out


# ---------------------------------------------------------------------------------------------
# Motion plan for one sample's path
# ---------------------------------------------------------------------------------------------
@dataclass
class Frame:
    t_robot: np.ndarray
    q: np.ndarray
    opening: float
    carrier_in_hand: bool
    carrier_world: np.ndarray | None  # carrier pose when not in hand
    caption: str
    station: str
    phase: str  # drive / arm / wait
    tray_out: float = 1.0  # growth tray extension (1 out, 0 in)


def seeds_for(arm: Arm, q_prev):
    base = [np.asarray(q_prev, float)]
    for s0 in (0.0, math.pi / 2, -math.pi / 2, math.pi):
        base.append(np.array([s0, -1.4, 1.6, -1.77, -math.pi / 2, 0.0]))
        base.append(np.array([s0, -1.0, 1.2, -1.77, -math.pi / 2, 0.0]))
    return base


def plan(arm: Arm, sts: dict, n_drive=36, n_arm=16, dock_offset=(0.0, 0.0, 0.0)):
    """Frames for the whole path, plus per-station IK records for the reach check."""
    frames, ik_records = [], []
    q = np.array(STOW_Q)
    docks = {k: s.dock for k, s in sts.items()}
    docks["charger"] = CHARGER_DOCK
    entries = {k: s.entry for k, s in sts.items()}
    entries["charger"] = CHARGER_ENTRY
    carrier_world = carrier_tf(sts["hotel"].handoff, sts["hotel"].carrier_yaw)
    in_hand = False
    cur, cur_name = docks["charger"], "charger"
    open_w, closed_w = P["carrier_w"] + 12.0, P["carrier_w"] - 0.5

    def drive(to_name):
        nonlocal cur, cur_name
        for (px, py, hh) in drive_poses(docks[cur_name], entries[cur_name], docks[to_name], entries[to_name]):
            frames.append(Frame(robot_base_tf((px, py, hh)), q.copy(), open_w if not in_hand else closed_w,
                                in_hand, None if in_hand else carrier_world, "", "", "drive"))
        cur, cur_name = docks[to_name], to_name

    def arm_to(q_to, n, opening, station, caption):
        nonlocal q
        for k in range(1, n + 1):
            qq = q + (q_to - q) * (0.5 - 0.5 * math.cos(math.pi * k / n))
            frames.append(Frame(robot_base_tf(cur), qq, opening, in_hand, None if in_hand else carrier_world,
                                caption, station, "arm"))
        q = q_to.copy()

    for idx, (sname, act) in enumerate(zip(PATH, ACTIONS)):
        to = docks[sname]
        if sname != cur_name:
            drive(sname)
        if not act:
            continue
        s = sts[sname]
        t_robot = robot_base_tf((to[0] + dock_offset[0], to[1] + dock_offset[1], to[2] + dock_offset[2]))
        t_arm = arm_base_tf(t_robot)
        qs = []
        for v in s.vias:
            qv, perr, rerr = arm.ik(grip_target(v, s.carrier_yaw), t_arm, seeds_for(arm, qs[-1] if qs else q))
            qs.append(qv)
            ik_records.append({"station": sname, "via": [round(c, 1) for c in v], "pos_err_mm": perr,
                               "rot_err_deg": rerr, "q_deg": [round(math.degrees(a), 1) for a in qv],
                               "wrist_dist_mm": float(np.linalg.norm(arm.frames(qv, t_arm)[4][:3, 3] -
                                                                     arm.frames(qv, t_arm)[2][:3, 3]))})
        steps = act.split("+")
        for st_ in steps:
            cap = f"{s.label}: {'pick' if st_ == 'pick' else 'place'}"
            arm_to(qs[0], n_arm, open_w if st_ == "pick" else closed_w, sname, cap)
            for qv in qs[1:]:
                arm_to(qv, n_arm // 2 + 2, open_w if st_ == "pick" else closed_w, sname, cap)
            if st_ == "pick":
                for k in range(1, 7):
                    frames.append(Frame(robot_base_tf(cur), q.copy(), open_w + (closed_w - open_w) * k / 6, False,
                                        carrier_world, cap, sname, "arm"))
                in_hand = True
            else:
                carrier_world = carrier_tf(s.handoff, s.carrier_yaw)
                for k in range(1, 7):
                    frames.append(Frame(robot_base_tf(cur), q.copy(), closed_w + (open_w - closed_w) * k / 6, False,
                                        carrier_world, cap, sname, "arm"))
                in_hand = False
            for qv in reversed(qs[:-1]):
                arm_to(qv, n_arm // 2 + 2, closed_w if in_hand else open_w, sname, cap)
            if st_ == "place" and len(steps) > 1:
                wait = {"balance": "weighing (mass before/after growth)", "mechanical": "indentation / bending test",
                        "optical": "optical and Raman check"}.get(sname, "")
                for k in range(10):
                    frames.append(Frame(robot_base_tf(cur), q.copy(), open_w, False, carrier_world,
                                        f"{s.label}: {wait}", sname, "wait"))
        arm_to(np.array(STOW_Q), n_arm, closed_w if in_hand else open_w, sname, f"{s.label}: stow arm")
        if sname == "growth" and act == "place":
            for k in range(24):
                frac = 1 - min(1, k / 8) if k < 12 else min(1, (k - 12) / 8)
                frames.append(Frame(robot_base_tf(cur), q.copy(), open_w, False, carrier_world,
                                    "Growth run behind the closed load lock (in-situ height and mass; time not to scale)",
                                    "growth", "wait", tray_out=frac))
    return frames, ik_records


# ---------------------------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------------------------
def env_meshes(sts, extra_boxes):
    env = {}
    for s in sts.values():
        for b in s.boxes:
            if b.collide:
                env[b.name] = (box_mesh(b), b)
    for b in extra_boxes:
        if b.collide:
            env[b.name] = (box_mesh(b), b)
    return env


def check_reach(ik_records, arm, perturbed_records) -> tuple[bool, list[str]]:
    rows = ["| Station | Via (mm) | Position error (mm) | Rotation error (deg) | Shoulder-to-wrist (mm) | Result |",
            "|---|---|---|---|---|---|"]
    ok = True
    reach_lim = 0.95 * (abs(arm.joint_origins[2][0, 3]) + abs(arm.joint_origins[3][0, 3]))
    for r in ik_records + perturbed_records:
        good = r["pos_err_mm"] < 0.1 and r["rot_err_deg"] < 0.1 and r["wrist_dist_mm"] < reach_lim
        ok &= good
        tag = r.get("tag", "")
        rows.append(f"| {r['station']}{tag} | {r['via']} | {r['pos_err_mm']:.3f} | {r['rot_err_deg']:.3f} | "
                    f"{r['wrist_dist_mm']:.0f} (limit {reach_lim:.0f}) | {'pass' if good else 'FAIL'} |")
    return ok, rows


def check_motion(frames, robot: Robot, env, sts) -> tuple[bool, list[str], dict]:
    import trimesh
    thr = P["contact_threshold"]
    # environment collision manager
    cm = trimesh.collision.CollisionManager()
    for name, (m, b) in env.items():
        cm.add_object(name, m)
    worst = {}
    fails = []
    face_y = 4250.0
    gas = next(b for b in static_boxes() if b.keepout == "gas")
    gas_m = box_mesh(gas)
    min_face, min_gas = 1e9, 1e9
    for i, f in enumerate(frames):
        meshes = robot.posed(f.t_robot, f.q, f.opening, f.carrier_in_hand)
        for name, m in meshes.items():
            if name in ("mir250_base", "top_module", "transport_pod") and f.phase != "drive":
                pass
            ignore = set()
            if name == "carrier":
                # the carrier touches the surface it is placed on at the hand-off
                ignore = {"pads_growth", "pads_balance", "pads_mechanical", "bench_west", "microscope_base"}
            d, pair = cm.min_distance_single(m, return_name=True)
            if pair in ignore:
                continue
            key = (name, pair)
            if key not in worst or d < worst[key][0]:
                worst[key] = (d, i)
            if d < thr:
                fails.append(f"frame {i} ({f.caption or f.phase}): {name} within {d:.1f} mm of {pair}")
            if name.startswith(("arm_", "gripper", "finger", "camera", "bracket", "carrier")):
                ymax = m.bounds[1][1]
                xr = (m.bounds[0][0] < 3300 and m.bounds[1][0] > 1500)
                if xr:
                    min_face = min(min_face, face_y - ymax)
                cp = trimesh.collision.CollisionManager()
                cp.add_object("gas", gas_m)
                min_gas = min(min_gas, cp.min_distance_single(m))
        # self-collision: links vs. the top module and base (not the arm base, which sits on it)
        mm = trimesh.collision.CollisionManager()
        mm.add_object("top_module", meshes["top_module"])
        mm.add_object("transport_pod", meshes["transport_pod"])
        for name in ("arm_upperarm", "arm_forearm", "arm_wrist1", "arm_wrist2", "arm_wrist3", "gripper",
                     "finger_0", "finger_1", "camera", "bracket", "carrier"):
            if name in meshes:
                d, pair = mm.min_distance_single(meshes[name], return_name=True)
                key = (name, "self:" + pair)
                if key not in worst or d < worst[key][0]:
                    worst[key] = (d, i)
                if d < thr:
                    fails.append(f"frame {i} ({f.caption or f.phase}): {name} within {d:.1f} mm of {pair} (self)")
    rows = ["| Robot part | Nearest object | Minimum distance (mm) | Frame |", "|---|---|---|---|"]
    for (a, b), (d, i) in sorted(worst.items(), key=lambda kv: kv[1][0])[:25]:
        rows.append(f"| {a} | {b} | {d:.1f} | {i} |")
    stats = {"frames": len(frames), "min_face_mm": min_face, "min_gas_mm": min_gas, "fails": fails[:20],
             "n_fail_frames": len(fails)}
    return len(fails) == 0, rows, stats


def check_keepout(stats) -> tuple[bool, list[str]]:
    ok_face = stats["min_face_mm"] >= P["keepout_face_margin"]
    ok_gas = stats["min_gas_mm"] >= P["gas_cabinet_margin"]
    rows = ["| Keep-out | Limit (mm) | Closest approach (mm) | Result |", "|---|---|---|---|",
            f"| growth enclosure face plane (no robot part inside) | {P['keepout_face_margin']:.0f} | "
            f"{stats['min_face_mm']:.0f} | {'pass' if ok_face else 'FAIL'} |",
            f"| gas cabinet | {P['gas_cabinet_margin']:.0f} | {stats['min_gas_mm']:.0f} | {'pass' if ok_gas else 'FAIL'} |"]
    return ok_face and ok_gas, rows


def support_polygon(t_robot):
    L, W, s = P["mir_length"] / 2 - P["support_inset"], P["mir_width"] / 2 - P["support_inset"], 1
    pts = np.array([[L, W, 0, 1], [L, -W, 0, 1], [-L, -W, 0, 1], [-L, W, 0, 1]]).T
    return (t_robot @ pts)[:2].T


def stability_margin(arm: Arm, t_robot, q, payload_kg: float, lateral_g: float) -> float:
    """Smallest distance (mm) from the effective center of mass to the support polygon edge, worst direction."""
    t_arm = arm_base_tf(t_robot)
    pts, ms = arm.com(q, t_arm)
    tcp = arm.tcp(q, t_arm)[:3, 3]
    c_base = (t_robot @ np.array([0, 0, 150.0, 1]))[:3]
    c_mod = (t_robot @ np.array([0, 0, (P["mir_height"] + P["module_top_z"]) / 2, 1]))[:3]
    allp = np.vstack([pts, c_base, c_mod, tcp])
    allm = np.concatenate([ms, [P["mir_mass"], P["module_mass"], P["gripper_mass"] + P["camera_mass"] + payload_kg]])
    com = (allp * allm[:, None]).sum(0) / allm.sum()
    poly = support_polygon(t_robot)
    worst = 1e9
    for i in range(4):
        a, b = poly[i], poly[(i + 1) % 4]
        e = b - a
        n = np.array([e[1], -e[0]]) / np.linalg.norm(e)  # outward normal for clockwise order
        if np.dot(n, com[:2] - poly.mean(0)) < 0 and np.dot(n, a - poly.mean(0)) < 0:
            n = -n
        if np.dot(n, a - poly.mean(0)) < 0:
            n = -n
        dist = np.dot(a - com[:2], n)  # positive inside
        worst = min(worst, dist - lateral_g * com[2])  # inertial shift toward this edge
    return float(worst)


def check_tipping(arm: Arm, frames) -> tuple[bool, list[str]]:
    rows = ["| Case | Payload (kg) | Lateral (g) | Margin (mm) | Result |", "|---|---|---|---|---|"]
    ok = True
    m_all = min(stability_margin(arm, f.t_robot, f.q, P["carrier_mass"], P["lateral_g"]) for f in frames)
    ok &= m_all > 0
    rows.append(f"| every frame of the sample path | {P['carrier_mass']} | {P['lateral_g']} | {m_all:.0f} | "
                f"{'pass' if m_all > 0 else 'FAIL'} |")
    # full payload at full horizontal reach, sideways (worst static case)
    t0 = robot_base_tf((0, 0, 0))
    q_side = np.array([math.pi / 2, 0.0, 0.0, -math.pi / 2, -math.pi / 2, 0.0])
    for lg in (0.0, P["lateral_g"]):
        m = stability_margin(arm, t0, q_side, P["arm_payload_max"], lg)
        good = m > 0
        if lg == 0.0:
            ok &= good
        rows.append(f"| arm straight out sideways, full payload {'(static)' if lg == 0 else '(with lateral)'} | "
                    f"{P['arm_payload_max']} | {lg} | {m:.0f} | {'pass' if good else ('FAIL' if lg == 0 else 'not allowed: limit speed or payload')} |")
    return ok, rows


def check_clearance() -> tuple[bool, list[str]]:
    rows = ["| Fit | Clearance per side (mm) | Placement error (mm) | Margin (mm) | Result |", "|---|---|---|---|---|"]
    ok = True
    dock_after_fid = P["place_tol"]
    for fit, c in (("carrier in hotel pocket", P["pocket_clear"]), ("carrier on load-lock tray guides", P["pocket_clear"]),
                   ("finger V-insert capture (+/-2 mm by design)", 2.0)):
        margin = c - dock_after_fid
        good = margin > 0.5  # margin must exceed the uncertainty of the inputs (0.5 mm, agent-proposed)
        ok &= good
        rows.append(f"| {fit} | {c} | {dock_after_fid} | {margin:.1f} | {'pass' if good else 'FAIL'} |")
    raw = P["dock_tol_xy"] + 600 * math.radians(P["dock_tol_yaw_deg"])
    rows.append(f"| without fiducial correction: docking +/-{P['dock_tol_xy']:.0f} mm and +/-{P['dock_tol_yaw_deg']} deg "
                f"at 600 mm reach | {P['pocket_clear']} | {raw:.1f} | {P['pocket_clear'] - raw:.1f} | "
                f"needs the camera correction (REQ-702) |")
    return ok, rows


def check_route(sts, extra) -> tuple[bool, list[str]]:
    """Footprint (with the top module) along every drive of the sample path, including turns in place."""
    import trimesh
    obstacles = []
    for s in sts.values():
        obstacles += [b for b in s.boxes if b.collide]
    obstacles += [b for b in extra if b.collide and b.name != "charger"]
    cm = trimesh.collision.CollisionManager()
    for b in obstacles:
        cm.add_object(b.name, box_mesh(b))
    docks = {k: s.dock for k, s in sts.items()}
    docks["charger"] = CHARGER_DOCK
    entries = {k: s.entry for k, s in sts.items()}
    entries["charger"] = CHARGER_ENTRY
    L, W = P["mir_length"], P["mir_width"]
    rows = ["| Drive | Closest obstacle | Clearance (mm) | Where (x, y, heading) | Limit (mm) | Result |",
            "|---|---|---|---|---|---|"]
    ok = True
    for a, b in zip(PATH[:-1], PATH[1:]):
        if a == b:
            continue
        worst = (1e9, "", None)
        poses = drive_poses(docks[a], entries[a], docks[b], entries[b])
        for (px, py, hh) in poses:
            # docking itself brings the side within dock_gap of the bench: allowed only on the lane
            fp = trimesh.creation.box(extents=(L, W, P["module_top_z"]))
            fp.apply_transform(tf((px, py, P["module_top_z"] / 2 + 5), rpy(0, 0, math.radians(hh))))
            d, nm = cm.min_distance_single(fp, return_name=True)
            on_lane = any(_on_segment((px, py), entries[k][:2], docks[k][:2]) for k in (a, b))
            lim = P["dock_gap"] - 10 if on_lane else P["route_clear"]
            if d - lim < worst[0]:
                worst = (d - lim, nm, (px, py, hh, d, lim))
        good = worst[0] >= 0
        ok &= good
        px, py, hh, d, lim = worst[2]
        rows.append(f"| {a} -> {b} | {worst[1]} | {d:.0f} | ({px:.0f}, {py:.0f}, {hh:.0f}) | {lim:.0f} | "
                    f"{'pass' if good else 'FAIL'} |")
    return ok, rows


# ---------------------------------------------------------------------------------------------
# Exports, rendering
# ---------------------------------------------------------------------------------------------
def export_parts(out: Path, parts):
    import cadquery as cq
    ex = out / "parts"
    ex.mkdir(parents=True, exist_ok=True)
    files = []
    for name in ("carrier", "fingers", "camera_bracket", "hotel_rack", "transport_pod", "fiducials"):
        p = ex / f"{name}_revA.step"
        cq.exporters.export(parts[name], str(p))
        files.append(p.name)
    p = ex / "camera_bracket_revA.stl"
    cq.exporters.export(parts["camera_bracket"], str(p))
    files.append(p.name)
    return files


COLORS = {"mir250_base": "#3d3d3d", "top_module": "#5b6770", "transport_pod": "#2e86c1", "arm_base": "#9aa4ad",
          "arm_shoulder": "#2f6fb5", "arm_upperarm": "#9aa4ad", "arm_forearm": "#9aa4ad", "arm_wrist1": "#2f6fb5",
          "arm_wrist2": "#2f6fb5", "arm_wrist3": "#9aa4ad", "gripper": "#1c1c1c", "finger_0": "#d35400",
          "finger_1": "#d35400", "camera": "#222222", "bracket": "#7f8c8d", "carrier": "#f7dc6f"}


def pv_mesh(m):
    import pyvista as pv
    faces = np.hstack([np.full((len(m.faces), 1), 3), m.faces]).ravel()
    return pv.PolyData(np.asarray(m.vertices), faces)


def render(out: Path, frames, robot: Robot, sts, extra, parts_tm, commit: str, animate: bool, fps: int = 15,
           stride: int = 2):
    import imageio.v2 as imageio
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont

    pv.OFF_SCREEN = True
    W, H = 1280, 720
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
        small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except OSError:
        font = small = ImageFont.load_default()
    static = []
    for s in sts.values():
        for b in s.boxes:
            static.append((pv.Box(bounds=(b.lo[0], b.hi[0], b.lo[1], b.hi[1], b.lo[2], b.hi[2])), b.color, b.opacity))
    for b in extra:
        static.append((pv.Box(bounds=(b.lo[0], b.hi[0], b.lo[1], b.hi[1], b.lo[2], b.hi[2])), b.color,
                       0.35 if b.name.startswith("wall") else b.opacity))
    # robotics station parts: hotel rack, fiducials, VL-markers
    hotel = parts_tm["hotel_rack"].copy().apply_translation((250, 3200, P["bench_h"]))
    static.append((pv_mesh(hotel), "#5dade2", 1.0))
    for s in sts.values():
        fm = parts_tm["fiducials"].copy()
        if s.name in ("growth", "mechanical"):
            fm.apply_transform(tf((0, 0, 0), rpy(math.pi / 2, 0, 0)))
        fm.apply_translation(s.fiducial)
        static.append((pv_mesh(fm), "#111111", 1.0))
    # route on the floor
    docks = {k: s.dock for k, s in sts.items()}
    docks["charger"] = CHARGER_DOCK
    entries = {k: s.entry for k, s in sts.items()}
    entries["charger"] = CHARGER_ENTRY
    route_lines = []
    for a, b in zip(PATH[:-1], PATH[1:]):
        if a != b:
            pts = drive_poses(docks[a], entries[a], docks[b], entries[b])
            route_lines.append(pv.lines_from_points(np.array([(p[0], p[1], 3) for p in pts])))

    label_pts = np.array([(2400, 4300, 1900), (6600, 4500, 2150), (6650, 3000, 1250), (3100, 450, 1750),
                          (330, 2200, 1650), (250, 3200, 1150), (6900, 1110, 450)], float)
    label_txt = ["Growth enclosure (task 3)", "Gas cabinet (task 9)", "Microbalance (task 4)",
                 "Mechanical test (task 5)", "Optical/Raman (task 4)", "Sample hotel", "Charger"]

    def scene(p, f: Frame, show_route=True, labels=True, font_size=15):
        for mesh, color, op in static:
            p.add_mesh(mesh, color=color, opacity=op, smooth_shading=False)
        if labels:
            p.add_point_labels(label_pts, label_txt, font_size=font_size, point_size=1, shape_opacity=0.75,
                               show_points=False, always_visible=True, text_color="black", shape_color="white")
        if show_route:
            for ln in route_lines:
                p.add_mesh(ln, color="#27ae60", line_width=4)
        meshes = robot.posed(f.t_robot, f.q, f.opening, f.carrier_in_hand)
        for name, m in meshes.items():
            p.add_mesh(pv_mesh(m), color=COLORS.get(name, "#999999"), smooth_shading=True)
        if not f.carrier_in_hand and f.carrier_world is not None:
            cm = parts_tm["carrier"].copy().apply_transform(f.carrier_world)
            if f.station == "growth" and f.phase == "wait":
                cm.apply_translation((0, 110 * (1 - f.tray_out), 0))
            p.add_mesh(pv_mesh(cm), color=COLORS["carrier"])

    def overlay(img, title, caption):
        im = Image.fromarray(img)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W, 34), fill=(255, 255, 255))
        d.text((12, 6), title, fill=(20, 20, 20), font=font)
        d.rectangle((0, H - 30, W, H), fill=(255, 255, 255))
        d.text((12, H - 26), f"Render, not a photo. Concept rev A at {commit}; station shapes are placeholders "
                             f"from other tasks. UR arm meshes: Universal Robots (BSD-3-Clause).",
               fill=(60, 60, 60), font=small)
        if caption:
            d.rectangle((0, 36, W, 66), fill=(255, 255, 240))
            d.text((12, 40), caption, fill=(120, 60, 0), font=small)
        return np.asarray(im)

    out.mkdir(parents=True, exist_ok=True)
    stills = {}
    # 1. overview still with the robot docked at the growth load lock
    k = next(i for i, f in enumerate(frames) if f.station == "growth" and f.phase == "arm" and f.opening > 35)
    views = {
        "cell_overview": ((9800, -4300, 7700), (3500, 2400, 400)),
        "cell_top": ((3500, 2500, 11000), (3500, 2500, 0)),
        "growth_handoff": ((2400 + 1500, 4250 - 2200, 2100), (2400, 4100, 1000)),
        "mechanical_handoff": ((3100 + 1900, 2300, 2300), (3100, 650, 1050)),
    }
    def nearest(sname):
        h = np.array(sts[sname].handoff)
        best = min((i for i, f in enumerate(frames) if f.station == sname and f.phase == "arm"),
                   key=lambda i: np.linalg.norm(robot.arm.tcp(frames[i].q, arm_base_tf(frames[i].t_robot))[:3, 3] - h))
        return best
    picks = {"cell_overview": k, "cell_top": k, "growth_handoff": nearest("growth"),
             "mechanical_handoff": nearest("mechanical")}
    titles = {"cell_overview": "Robotics cell, concept: UR12e-1300 on MiR250 (MC250) at the growth load-lock tray",
              "cell_top": "Cell layout from above: green line is the MiR250 route for one sample",
              "growth_handoff": "Hand-off at the growth load-lock tray: the arm stays outside the enclosure face",
              "mechanical_handoff": "Hand-off inside the mechanical-test enclosure (placeholder geometry)"}
    for name, (pos, foc) in views.items():
        p = pv.Plotter(off_screen=True, window_size=(W, H))
        p.set_background("white")
        p.enable_anti_aliasing("ssaa")
        scene(p, frames[picks[name]])
        p.camera_position = [pos, foc, (0, 0, 1)]
        if name == "cell_top":
            p.camera.parallel_projection = True
            p.camera.parallel_scale = 2900
            p.camera.up = (0, 1, 0)
        img = p.screenshot(return_img=True)
        p.close()
        fn = out / f"{name}.png"
        Image.fromarray(overlay(img, titles[name], "")).save(fn)
        stills[name] = fn.name
    if not animate:
        return stills
    # 2. animation of one sample's path
    p = pv.Plotter(off_screen=True, window_size=(W, H))
    p.set_background("white")
    p.enable_anti_aliasing("fxaa")  # the stills use SSAA, which took 4.3 s a frame here: too slow for every frame
    mp4 = out / "sample_path.mp4"
    writer = imageio.get_writer(mp4, fps=fps, codec="libx264", quality=7, macro_block_size=8)
    gif_frames = []
    cap = ""
    for i, f in enumerate(frames[::stride]):
        p.clear()
        scene(p, f, font_size=12)
        # camera follows the robot loosely
        c = f.t_robot[:3, 3]
        foc = 0.6 * c + 0.4 * np.array([3300, 2600, 0]) + np.array([0, 0, 900])
        p.camera_position = [tuple(foc + np.array([4200, -4600, 3600])), tuple(foc), (0, 0, 1)]
        img = p.screenshot(return_img=True)
        cap = f.caption or ("Driving to the next station (arm stowed, carrier in the closed pod)" if f.carrier_in_hand
                            else "Driving to the next station (arm stowed)")
        fr = overlay(img, "One sample's path: hotel, balance, growth, balance, mechanical test, hotel "
                          "(time compressed)", cap)
        writer.append_data(fr)
        if i % 3 == 0:
            gif_frames.append(Image.fromarray(fr).resize((640, 360), Image.LANCZOS))
    writer.close()
    p.close()
    gif = out / "sample_path.gif"
    gif_frames[0].save(gif, save_all=True, append_images=gif_frames[1:], duration=int(1000 * 3 / fps), loop=0,
                       optimize=True)
    subprocess.run(["gifsicle", "-O3", "--lossy=80", "--colors", "128", "-b", str(gif)], check=False)
    stills["animation_mp4"] = mp4.name
    stills["animation_gif"] = gif.name
    return stills


# ---------------------------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--render", action="store_true", help="render stills (needs xvfb-run)")
    ap.add_argument("--animate", action="store_true", help="render the sample-path animation (with --render)")
    ap.add_argument("--arm", default="ur12e", choices=sorted(ARMS))
    ap.add_argument("--stride", type=int, default=2, help="render every n-th frame of the motion replay")
    ap.add_argument("--plant-fault", choices=["keepout", "reach", "pocket"], default=None,
                    help="move something wrong on purpose; the matching check must fail")
    a = ap.parse_args()
    t0 = time.time()
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    if a.plant_fault == "pocket":
        P["pocket_clear"] = 0.6
    if a.plant_fault == "reach":  # docking positions set 1.2 m too far from the benches
        P["dock_gap"] = 1300.0
    sts = {s.name: s for s in stations()}
    if a.plant_fault == "keepout":  # the tray is drawn back inside the enclosure, so the arm must reach in
        s = sts["growth"]
        s.handoff = (s.handoff[0], s.handoff[1] + 140, s.handoff[2])
        s.vias = [(v[0], v[1] + 140, v[2]) for v in s.vias]
        s.boxes = [b for b in s.boxes if b.name not in ("loadlock_tray", "tray_support")]
    extra = static_boxes()
    arm = Arm(a.arm)
    import cadquery  # noqa: F401  (fail early without the CAD environment)
    parts = cq_parts()
    parts_tm = {k: to_trimesh(v) for k, v in parts.items()}
    robot = Robot(arm, parts_tm) if arm.mesh_set else None

    frames, ik = plan(arm, sts)
    # reach with the base parked at the corners of the docking tolerance
    pert = []
    for dx, dy, dyaw in ((1, 1, 1), (-1, -1, -1), (1, -1, 1), (-1, 1, -1)):
        off = (dx * P["dock_tol_xy"] * 3, dy * P["dock_tol_xy"] * 3, dyaw * P["dock_tol_yaw_deg"] * 3)
        _, ikp = plan(arm, sts, n_drive=2, n_arm=2, dock_offset=off)
        for r in ikp:
            r["tag"] = f" (dock off {off[0]:+.0f},{off[1]:+.0f} mm, {off[2]:+.1f} deg)"
        pert += [r for r in ikp if r["via"] == list(r["via"])]
    results = {}
    md = [f"# Robotics cell checks ({arm.name}, {time.strftime('%Y-%m-%d')})", "",
          "Generated by `design/robotics/cad/model.py`; do not edit. Units mm. Station geometry is a placeholder "
          "from the other tasks; the robot, end effector and carrier are this task's.", ""]
    ok, rows = check_reach(ik, arm, pert)
    results["reach"] = ok
    md += ["## Reach (IK at every via point; docking tolerance x3 at the corners)", ""] + rows + [""]
    if robot is not None:
        env = env_meshes(sts, extra)
        ok, rows, stats = check_motion(frames, robot, env, sts)
        results["interference"] = ok
        md += [f"## Interference (motion replay, {stats['frames']} frames, threshold {P['contact_threshold']} mm)", "",
               "Closest approaches (the 25 smallest):", ""] + rows + [""]
        if stats["fails"]:
            md += ["Failures (first 20):", ""] + [f"- {x}" for x in stats["fails"]] + [""]
        ok, rows = check_keepout(stats)
        results["keepout"] = ok
        md += ["## Keep-out (hot zone and flammable gas)", ""] + rows + [""]
    ok, rows = check_tipping(arm, frames)
    results["tipping"] = ok
    md += ["## Tip-over (center of mass inside the wheel polygon, inset "
           f"{P['support_inset']:.0f} mm)", ""] + rows + [""]
    ok, rows = check_clearance()
    results["clearance"] = ok
    md += ["## Clearance and placement tolerance", ""] + rows + [""]
    ok, rows = check_route(sts, extra)
    results["route"] = ok
    md += ["## Driving route", ""] + rows + [""]
    md += ["## Summary", "", "| Check | Result |", "|---|---|"] + [f"| {k} | {'pass' if v else 'FAIL'} |"
                                                                    for k, v in results.items()] + [""]
    if MESH_SHA256:
        md += ["## Vendor geometry", "", f"UR collision meshes from `{UR_DESC}` (BSD-3-Clause):", ""]
        md += [f"- `{k}` sha256 `{v}`" for k, v in sorted(MESH_SHA256.items())] + [""]
    md += ["## Parameters", "", "| Name | Value | Source |", "|---|---|---|"]
    md += [f"| {k} | {v[0]} | {v[1]} |" for k, v in PARAMS.items()]
    (out / "checks.md").write_text("\n".join(md) + "\n")
    (out / "ik.json").write_text(json.dumps({"ik": ik, "perturbed": pert}, indent=1))
    (out / "parts.txt").write_text("\n".join(ROBOTICS_PARTS) + "\n")
    export_parts(out, parts)
    for k, v in results.items():
        print(f"{k}: {'pass' if v else 'FAIL'}")
    if a.render and robot is not None:
        try:
            commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                                    cwd=HERE).stdout.strip() or "uncommitted"
        except FileNotFoundError:
            commit = "uncommitted"
        stills = render(out, frames, robot, sts, extra, parts_tm, commit, a.animate, stride=a.stride)
        print("rendered:", ", ".join(stills.values()))
    print(f"frames: {len(frames)}; time {time.time() - t0:.1f} s")
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

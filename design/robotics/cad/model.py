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

  pockets      the end effector at every one of the hotel's 24 pockets (and the pod's 6): IK, and the fingers,
               V-inserts, camera and bracket against the pocket plate and the neighboring carriers
  pod_mount    the transport pod's bolts on the ER-FLEX deck's 100 mm M6 grid, its plate and open lid on the load
               deck in front of the tower

Robot geometry comes from the parts library (cad/library/<vendor>/<part>/, vendor CAD fetched into the ignored
cad/vendor-cache/ when the vendor's terms do not allow committing it) and the drawn parts in parts/: UR12e-1300
(UR's meshes), MiR250 (DFKI mesh, wheel and caster contacts), ER-FLEX top module, Robotiq Hand-E and coupling,
RealSense D405, MiR Charge 48V, and this task's fingers, camera bracket, carrier, hotel, pod, fiducials and
VL-markers. Units: millimeters and seconds. Station geometry belongs to other tasks (growth,
characterization, mechanical testing, safety) and is a labeled placeholder here. Every dimension has a
source in PARAMS or in the part's part.yaml / build.py.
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


def _load_cadlib():
    import importlib.util
    name = "robotics_cadlib"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE / "cadlib.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


cadlib = _load_cadlib()
UR = cadlib.load("universal-robots/ur12e-1300")
MIR = cadlib.load("mobile-industrial-robots/mir250")
ERF = cadlib.load("enabled-robotics/102450")
CPL = cadlib.load("robotiq/grp-es-cpl-077")
HND = cadlib.load("robotiq/hnd-grp")
D405 = cadlib.load("intel-realsense/82635dsd405")
CHG = cadlib.load("mobile-industrial-robots/mir-charge-48v")
FING = cadlib.load("fingers")
BRKT = cadlib.load("camera_bracket")
CARR = cadlib.load("carrier")
HOTEL = cadlib.load("hotel_rack")
POD = cadlib.load("transport_pod")
FIDU = cadlib.load("fiducial_plate")
VLM = cadlib.load("vl_marker")

# ---------------------------------------------------------------------------------------------
# Parameters. Source for every number: datasheet (with URL), UR's URDF (commit), agent-proposed.
# ---------------------------------------------------------------------------------------------
UR_DESC = UR.UR_DESC
PARAMS = {
    # MiR250 (https://mobile-industrial-robots.com/products/robots/mir250/specifications, read 2026-12-09)
    "mir_length": (800.0, "MiR250 spec page"),
    "mir_width": (580.0, "MiR250 spec page"),
    "mir_height": (300.0, "MiR250 spec page"),
    "mir_mass": (94.0, "MiR250 spec page (kg); DFKI's URDF has 97"),
    "mir_ground_clearance": (25.0, "MiR250 spec page, 25-28 mm"),
    "dock_tol_xy": (3.0, "MiR250 spec page, docking to VL-marker +/-3 mm"),
    "dock_tol_yaw_deg": (0.5, "MiR250 spec page, docking to VL-marker +/-0.5 deg"),
    "support": ("6 contacts", "cad/library/mobile-industrial-robots/mir250 contacts(): drive wheels at y = +/-201.5 "
                "and casters swung inward by their 38.2 mm trail (DFKI URDF), worst case"),
    # MC250's top module: Enabled Robotics ER-FLEX 250 with UR, read from its reconstruction
    # (cad/library/enabled-robotics/102450, reconstruction 16: build.py E, MASS and part.yaml mass_properties)
    "module_top_z": (ERF.E["tower_top"], "ER-FLEX 250 spec sheet drawing: 836 mm floor to tower top (arm mounting face)"),
    "deck_top_z": (ERF.E["deck_top"], "ER-FLEX 250 spec sheet drawing: 357 mm floor to load deck"),
    "module_mass": (ERF.E["mass_module_kg"], "ER-FLEX reconstruction: 95 +/- 3 kg (spec sheet 209-229 kg over the arm "
                    "options minus MiR250 94 kg and the arm; includes the UR control box, pendant and electronics)"),
    "module_com_x": (ERF.E["com"][0], "ER-FLEX reconstruction mass_budget(): -145 +/- 36 mm (tower share 60 +/- 15 %, "
                     "an estimate), behind the robot's center"),
    "module_com_z": (ERF.E["com"][2], "ER-FLEX reconstruction mass_budget(): 486 +/- 43 mm (estimate, as module_com_x)"),
    "arm_mount_x": (ERF.E["arm_mount"][0], "ER-FLEX reconstruction: UR base center -247 +/- 6 mm, triangulated from two "
                    "renders; tower 297.5 mm long at the robot's REAR (x -389.8 to -92.3), load deck in front of it"),
    "arm_mount_y": (ERF.E["arm_mount"][1], "ER-FLEX tower centered across the robot (UR base 0 +/- 5)"),
    # UR12e-1300 (datasheet updated Nov 2026; kinematics from UR's ROS 2 description at d2d53bb)
    "arm_reach": (1300.0, "UR12e-1300 tech sheet, Nov 2026"),
    "arm_payload_max": (12.5, "UR12e-1300 tech sheet (kg)"),
    # End effector: Robotiq Hand-E on GRP-ES-CPL-077 (cad/library/robotiq), fingers and bracket (parts/)
    "gripper_body_dx": (75.0, "Hand-E Ø75 (Robotiq manual Fig. 5-1)"),
    "gripper_body_dy": (62.0, "Hand-E flats 62 across (Robotiq manual Fig. 5-1)"),
    "gripper_body_h": (121.7, "rack top 111.7 from the UR flange (coupling seat 11.0 + Hand-E 100.7, Robotiq STEP) "
                       "+ 10; kept so design/integrated places the fingers at the rack top"),
    "rack_top": (111.7, "Robotiq: coupling seat 11.0 above the flange + base to rack top 100.7 (STEP; manual 100.5)"),
    "finger_len": (45.0, "fingers part: rack face to fingertip"),
    "open_gap": (34.0, "fingers part: V-apex gap for picks and places (stroke 23.71 of 26.51 per side)"),
    "grip_gap": (24.58, "fingers part: V-apex gap holding a carrier (V flanks on the notch flanks, stroke 19.0)"),
    "gripper_mass": (1.141, "Hand-E with coupling 1070 g (Robotiq manual p.115) + fingers 2 x 21.5 g + bracket 27.6 g"),
    "camera_mass": (0.06, "RealSense D405 about 60 g (to confirm)"),
    # Sample carrier (agent-proposed; material and size to agree with the growth task)
    "carrier_l": (60.0, "agent-proposed"),
    "carrier_w": (30.0, "agent-proposed"),
    "carrier_t": (3.0, "agent-proposed"),
    "carrier_mass": (0.012, "fused quartz 60 x 30 x 3 mm, 2.2 g/cm3 (carrier part: 10.3 g)"),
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
    "hub_y": (2700.0, "agent-proposed: open-floor turning point between drives; 2300 until the ER-FLEX reconstruction "
              "moved the arm to the robot's rear, which moved the mechanical dock and its VL-marker under the hub-to-hotel "
              "leg (the base ran 126 mm into the marker)"),
    "pad_h": (6.0, "agent-proposed interface: every station holds the carrier on ceramic pads 6 mm tall (finger relief)"),
    "hotel_x": (450.0, "hotel plate center on the west bench (front edge 133 mm from the bench front)"),
    "hotel_y": (3200.0, "agent-proposed"),
    "finger_below": (2.0, "fingers part: blades reach 2 mm below the carrier's bottom face (V-inserts 1 mm)"),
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
MESH_OFFSETS = UR.MESH_OFFSETS  # visual_parameters.yaml, in the library part
MESH_SHA256 = UR.SHA256         # filled as UR's files are fetched (BSD-3-Clause)
LINK_MESHES = ["shoulder", "upperarm", "forearm", "wrist1", "wrist2", "wrist3"]
# The end effector is drawn in UR's tool0 (flange) frame, where the coupling's Ø6 pin sets the Hand-E's finger
# axis along tool0 x. The model's tool frame is tool0 turned -90° about z, so the fingers close along the model's
# tool y as in rev A and grip_target() keeps the carrier's long axis on tool x.
R_EE = None  # set below, after the transform helpers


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


R_EE = rotz(-math.pi / 2)                       # model tool frame in UR's tool0 frame
FLANGE_TO_TOOL = np.linalg.inv(R_EE)            # maps flange-frame geometry into the model tool frame
HANDE_IN_FLANGE = tf((0, 0, CPL.C["seat_z"]))   # Hand-E base on the coupling's seat, 11.0 out from the flange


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
        self.t_flange = tf(r=rpy(0, -math.pi / 2, -math.pi / 2)) @ tf(r=rpy(math.pi / 2, 0, math.pi / 2))
        self.t_tool0 = self.t_flange @ R_EE  # model tool frame (see R_EE)
        # TCP: between the finger tips; the camera bracket and coupling are inside this length
        self.tcp_len = tcp_len if tcp_len is not None else (P["gripper_body_h"] - 10.0 + P["finger_len"]
                                                            - P["carrier_t"] / 2 - P["finger_below"])
        self.t_tcp = tf((0, 0, self.tcp_len))
        # joint ranges for the IK: the arm's own +/-360 deg, with the shoulder and elbow held to the elbow-up branch
        # (upper arm above the shoulder's horizontal plane, forearm bent down from it) so a pick never swings the
        # arm over backward through the benches; every station's pose has an elbow-up solution
        self.limits = (np.array([-2 * math.pi, -math.pi, 0.0, -2 * math.pi, -2 * math.pi, -2 * math.pi]),
                       np.array([2 * math.pi, 0.0, math.pi, 2 * math.pi, 2 * math.pi, 2 * math.pi]))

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
            x0 = np.clip(np.asarray(s, float), self.limits[0] + 1e-6, self.limits[1] - 1e-6)
            r = least_squares(res, x0, bounds=(self.limits[0], self.limits[1]),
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
    # Sample hotel (robotics, parts/hotel_rack): west bench, 4 x 6 pockets in a 1/2 in. plate under a lid
    hz = bh + HOTEL.carrier_floor_z()  # carrier bottom on the pocket floor, 1.5 below the plate top
    hx, hy = hotel_pocket(PATH_POCKET)
    st.append(Station(
        "hotel", "Sample hotel (robotics)", "robotics",
        dock=(750 + gap + hw, P["hotel_y"] - ax, 90.0), handoff=(hx, hy, hz), carrier_yaw=0.0,
        entry=(750 + gap + hw, 900.0, 90.0),
        vias=[(hx, hy, hz + 160), (hx, hy, hz)], fiducial=HOTEL_FIDUCIAL,
        boxes=[Box("bench_west", (0, 1500, 0), (750, 4000, bh), "#d9d4c7", "facility")]))
    # Optical and Raman microscope (in-situ/characterization task placeholder), west bench. The robot docks facing
    # the bench (heading 180) so this station's VL-marker stands against the bench front, out of the west lane that
    # continues past it to the hotel (a marker on the floor ahead of a robot docked along the lane blocks the lane).
    oz = bh + 120.0
    vl_d = P["mir_length"] / 2 + 150.0
    st.append(Station(
        "optical", "Optical/Raman station (task 4 placeholder)", "in-situ",
        dock=(752.0 + vl_d, 2200.0, 180.0), handoff=(330.0, 2200.0, oz), carrier_yaw=0.0,
        entry=(752.0 + vl_d + 1000.0, 2200.0, 180.0),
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


HOTEL_REF = (250.0, 3200.0)  # placement reference of parts_tm["hotel_rack"] (kept for design/integrated)
PATH_POCKET = (1, 3)          # the pocket the animated sample uses (i along x, j along y)
HOTEL_FIDUCIAL = (P["hotel_x"] + HOTEL.H["lx"] / 2 - 35.0, P["hotel_y"] - HOTEL.H["ly"] / 2 - 27.0 - 10.0,
                  P["bench_h"])  # fiducial plate on the bench beside the hotel's front corner


def hotel_pocket(ij) -> tuple:
    """World (x, y) of hotel pocket (i, j)."""
    i, j = ij
    nx, ny = HOTEL.H["nx"], HOTEL.H["ny"]
    return (P["hotel_x"] + (i - (nx - 1) / 2) * HOTEL.H["pitch_x"], P["hotel_y"] + (j - (ny - 1) / 2) * HOTEL.H["pitch_y"])


def static_boxes() -> list[Box]:
    rx, ry = P["room_x"], P["room_y"]
    return [
        Box("floor", (0, 0, -20), (rx, ry, 0), "#f4f4f4", "facility", collide=False),
        Box("wall_north", (0, ry, 0), (rx, ry + 100, 2400), "#ececec", "facility", collide=False),
        Box("wall_west", (-100, 0, 0), (0, ry + 100, 2400), "#ececec", "facility", collide=False),
        Box("gas_cabinet", (6300, 4400, 0), (6900, 5000, 2000), "#c0392b", "safety", keepout="gas"),
        # MiR Charge 48V on the east wall (cad/library/mobile-industrial-robots/mir-charge-48v): wall unit
        # 237 x 622 x 287, charging plate on the floor in front of it (the robot drives over it)
        # The plate is K["plate_y"] = 192 mm right of the unit's center (MiR's Fig. 4.1: V recess left, plate right),
        # so the unit's center is at CHARGER_UNIT_Y, north of the docking line (PR 70, ping G; it was drawn centered)
        Box("charger", (P["room_x"] - CHG.K["depth"], CHARGER_UNIT_Y - CHG.K["width"] / 2, 0),
            (P["room_x"], CHARGER_UNIT_Y + CHG.K["width"] / 2, CHG.K["height"]), "#4a4a4a", "robotics"),
        Box("charging_plate", (P["room_x"] - CHG.K["plate_total"], CHARGER_Y - CHG.K["plate_w"] / 2, 0),
            (P["room_x"] - CHG.K["depth"], CHARGER_Y + CHG.K["plate_w"] / 2, CHG.K["plate_t"]), "#4a4a4a", "robotics",
            collide=False),
    ]


CHARGER_Y = 1110.0          # the docking line: the MiR250's centerline and the charging plate's
CHARGER_UNIT_Y = CHARGER_Y + CHG.K["plate_y"]   # the wall unit's center: the plate sits 192 mm right of it (world -y)


def charger_dock_x() -> float:
    """Docked MiR250 center x, as MiR defines docking: the robot drives onto the plate until the pads under its front
    sit on the plate's contacts (MiRCharge 48V operating guide v1.3 pp. 17 to 19). The pads' center goes to the center
    of the short (CAN) strips, the binding pair. The bumper's gap to the face (about 13 mm) follows from that; it used
    to be the input (PR 70, ping G; design/robotics/cell/dock.py checks it against MiR's numbers)."""
    cp = MIR.F["charge_pads"]
    short = min(c[1] for c in CHG.K["contacts"])
    return P["room_x"] - CHG.K["contacts_front_x"] + short / 2 - (cp["x0"] + cp["x1"]) / 2


CHARGER_DOCK = (charger_dock_x(), CHARGER_Y, 0.0)
CHARGER_ENTRY = (CHARGER_DOCK[0] - LANE_DX, CHARGER_DOCK[1], 0.0)
# arm folded forward over the load deck for driving: the tower (and the arm base) is at the robot's rear, so with the
# base joint at 0 the elbow would stand 450 mm behind the robot; at pi it is at x 354, inside the deck's 390 front edge
STOW_Q = [math.pi, -2.95, 2.55, -1.17, -math.pi / 2, 0.0]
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
    """CadQuery solids of the robotics parts, in the frames the model and design/integrated place them in."""
    hotel = HOTEL.build("plate").translate((P["hotel_x"] - HOTEL_REF[0], P["hotel_y"] - HOTEL_REF[1], 0))
    pod = POD.build("plate").union(POD.build("lid"))
    vl = VLM.build()
    fid = FIDU.build()
    return {"carrier": CARR.build(), "fingers": FING.build(1, FING.F["grip_stroke"]),
            "hand_e_gripper": HND.build("drawing")[0], "coupling": CPL.build("drawing")[0],
            "d405_camera": D405.build(), "camera_bracket": BRKT.build(), "hotel_rack": hotel,
            "hotel_lid": HOTEL.build("lid").translate((P["hotel_x"] - HOTEL_REF[0], P["hotel_y"] - HOTEL_REF[1], 0)),
            "transport_pod": pod, "fiducials": fid, "vl_markers": vl, "charger": CHG.build(),
            "top_module": ERF.build(detail=True)}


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


def vl_marker_poses(sts) -> list[tuple]:
    """VL-marker (x, y, yaw deg) for every station dock: on the floor with the V's apex 150 mm ahead of the docked
    robot's front, the mouth facing the robot (MiR docks to a VL-marker it sees ahead; the robot reverses out of
    every lane). The optical station docks facing the bench, so its marker stands against the bench front."""
    out = []
    for s in sts.values():
        x, y, h = s.dock
        d = P["mir_length"] / 2 + 150.0
        out.append((s.name, x + d * math.cos(math.radians(h)), y + d * math.sin(math.radians(h)), h + 180.0))
    return out


def _ee_mesh(shape, t_in_flange, tol=0.25):
    m = to_trimesh(shape, tol)
    m.apply_transform(FLANGE_TO_TOOL @ t_in_flange)
    return m


# ---------------------------------------------------------------------------------------------
# The robot's moving geometry at a configuration
# ---------------------------------------------------------------------------------------------
class Robot:
    def __init__(self, arm: Arm, parts_tm: dict):
        import trimesh
        self.arm = arm
        self.link_meshes, self.link_meshes_visual = {}, {}
        if arm.mesh_set:
            for ln in ["base"] + LINK_MESHES:
                m = UR.link_mesh(ln, "collision")
                if m is None:
                    raise RuntimeError("UR's link meshes are not cached and cannot be fetched (CAD_OFFLINE?)")
                self.link_meshes[ln] = m
                try:
                    v = UR.link_mesh(ln, "visual")
                except Exception:  # the DAE loader needs pycollada; fall back to the collision mesh
                    v = None
                self.link_meshes_visual[ln] = v if v is not None else m
        base = MIR.vendor_mesh("visual")
        self.base_source = "DFKI MiR250 mesh" if base is not None else "reconstruction (DFKI mesh not cached)"
        self.base_mesh = base if base is not None else to_trimesh(MIR.build(), 1.0)
        self.module_mesh = parts_tm["top_module"].copy()
        # light meshes for the distance queries (the detailed ones are for renders): the MiR250's convex hull and
        # the top module without its 90 deck holes
        self.base_col = self.base_mesh.convex_hull
        self.module_col = to_trimesh(ERF.build(detail=False), 1.0)
        self.pod_mesh = parts_tm["transport_pod"].copy()
        self.pod_mesh.apply_translation((POD.POD_XY[0], POD.POD_XY[1], P["deck_top_z"]))
        # lid swung open on its hinges (the arm opens it before picking from the pod)
        self.pod_open_mesh = to_trimesh(POD.build("plate").union(POD.build("lid_open")))
        self.pod_open_mesh.apply_translation((POD.POD_XY[0], POD.POD_XY[1], P["deck_top_z"]))
        # end effector, drawn in UR's tool0 (flange) frame, carried into the model tool frame
        # Robotiq's coupling STEP tessellates to 1.1 M triangles: the model uses the reconstruction, which matches
        # the STEP's bounding box exactly (cad/library/robotiq/grp-es-cpl-077/part.yaml)
        cpl = CPL.build("drawing")[0]
        self.coupling_source = "reconstruction from Robotiq's Fig. 5-5 and STEP sections"
        hnd_body = HND.body()
        for side in (1, -1):  # the racks' slots in the housing (the racks move with the fingers)
            cy = -side * HND.G["rack_line"]
            hnd_body = hnd_body.cut(cadlib_box(-38, 38, cy - HND.G["rack_w"] / 2 - 0.3, cy + HND.G["rack_w"] / 2 + 0.3,
                                               HND.G["housing_top"] - 15.3, 101))
        self.gripper = trimesh.util.concatenate([_ee_mesh(cpl, np.eye(4), 0.3), _ee_mesh(hnd_body, HANDE_IN_FLANGE)])
        org, xd, zd = BRKT.camera_pose()
        t_cam = HANDE_IN_FLANGE @ tf(org, np.column_stack([xd, np.cross(zd, xd), zd]))
        cam = D405.vendor_mesh()
        self.camera = (cam.copy().apply_transform(FLANGE_TO_TOOL @ t_cam) if cam is not None
                       else _ee_mesh(D405.build(), t_cam))
        self.bracket = _ee_mesh(BRKT.build(), HANDE_IN_FLANGE)
        # one finger with its rack at the grip stroke (Hand-E frame), the other is it turned 180° about z
        s0 = FING.F["grip_stroke"]
        f_shape = FING.build(1, s0).union(HND.racks(s0).intersect(cadlib_box(-60, 80, -40, 0, 0, 120)))
        self._finger_ref = _ee_mesh(f_shape, HANDE_IN_FLANGE)
        self.finger_axis = (FLANGE_TO_TOOL @ np.array([1.0, 0, 0, 0]))[:3]  # +X finger's stroke direction
        # legacy single-finger mesh for design/integrated: V apex at y = 0, rack face at z = 0
        apex = s0 - FING.F["face_offset"] - FING.F["insert_boss"] - FING.F["v_proud"]
        self.finger = self._finger_ref.copy()
        self.finger.apply_translation(-self.finger_axis * apex - np.array([0, 0, P["rack_top"]]))
        self.carrier = parts_tm["carrier"]
        # carrier in the hand: bottom face center ct/2 beyond the TCP, long axis on tool x, up = -tool z
        self.t_carrier_tool = tf((0, 0, P["carrier_t"] / 2), rpy(math.pi, 0, 0))

    @staticmethod
    def stroke(opening: float) -> float:
        """Carriage position (hole-group center from the axis) for a V-apex gap."""
        return opening / 2 + FING.F["face_offset"] + FING.F["insert_boss"] + FING.F["v_proud"]

    def finger_meshes(self, opening: float):
        """Two fingers (with their racks) in the model tool frame; opening is the V-apex gap (mm)."""
        ds = self.stroke(opening) - FING.F["grip_stroke"]
        a = self.finger_axis
        m1 = self._finger_ref.copy()
        m1.apply_translation(a * ds)
        m0 = self._finger_ref.copy()
        m0.apply_transform(tf(r=rpy(0, 0, math.pi)))
        m0.apply_translation(-a * ds)
        return [m0, m1]

    def posed(self, t_robot, q, opening=34.0, carrier_in_hand=False, visual=False):
        """Dict name -> trimesh in world coordinates for the robot at t_robot with joints q."""
        t_arm = arm_base_tf(t_robot)
        fr = self.arm.frames(q, t_arm)
        out = {"mir250_base": (self.base_mesh if visual else self.base_col).copy().apply_transform(t_robot),
               "top_module": (self.module_mesh if visual else self.module_col).copy().apply_transform(t_robot),
               "transport_pod": self.pod_mesh.copy().apply_transform(t_robot)}
        links = self.link_meshes_visual if visual else self.link_meshes
        if links:
            out["arm_base"] = links["base"].copy().apply_transform(fr[0])
            for ln, f in zip(LINK_MESHES, fr[1:]):
                out[f"arm_{ln}"] = links[ln].copy().apply_transform(f)
        t0 = fr[-1] @ self.arm.t_tool0
        out["gripper"] = self.gripper.copy().apply_transform(t0)
        out["camera"] = self.camera.copy().apply_transform(t0)
        out["bracket"] = self.bracket.copy().apply_transform(t0)
        for i, m in enumerate(self.finger_meshes(opening)):
            out[f"finger_{i}"] = m.apply_transform(t0)
        if carrier_in_hand:
            out["carrier"] = self.carrier.copy().apply_transform(t0 @ self.arm.t_tcp @ self.t_carrier_tool)
        return out


def cadlib_box(x0, x1, y0, y1, z0, z1):
    import cadquery as cq
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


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
    open_w, closed_w = P["open_gap"], P["grip_gap"]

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

    def arm_line(p_from, p_to, q_to, n, opening, station, caption, yaw, t_arm):
        """Straight-line tool move between two via points (UR MoveL): IK at each step from the previous joints.
        A joint-space move between the approach and hand-off vias bows the wrist sideways by several mm."""
        nonlocal q
        for k in range(1, n + 1):
            u = 0.5 - 0.5 * math.cos(math.pi * k / n)
            if k == n:
                qq = q_to.copy()
            else:
                pt = tuple(a_ + (b_ - a_) * u for a_, b_ in zip(p_from, p_to))
                qq = arm.ik(grip_target(pt, yaw), t_arm, [q])[0]
            frames.append(Frame(robot_base_tf(cur), qq, opening, in_hand, None if in_hand else carrier_world,
                                caption, station, "arm"))
            q = qq.copy()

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
            for kv in range(1, len(qs)):
                arm_line(s.vias[kv - 1], s.vias[kv], qs[kv], n_arm // 2 + 2, open_w if st_ == "pick" else closed_w,
                         sname, cap, s.carrier_yaw, t_arm)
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
            for kv in range(len(qs) - 1, 0, -1):
                arm_line(s.vias[kv], s.vias[kv - 1], qs[kv - 1], n_arm // 2 + 2, closed_w if in_hand else open_w,
                         sname, cap, s.carrier_yaw, t_arm)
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
def hotel_meshes(parts_tm, skip=None):
    """The hotel plate in the world and the carriers in every pocket except `skip` (i, j)."""
    import trimesh
    plate = parts_tm["hotel_rack"].copy().apply_translation((HOTEL_REF[0], HOTEL_REF[1], P["bench_h"]))
    cars = []
    for i in range(HOTEL.H["nx"]):
        for j in range(HOTEL.H["ny"]):
            if (i, j) == skip:
                continue
            x, y = hotel_pocket((i, j))
            cars.append(parts_tm["carrier"].copy().apply_translation((x, y, P["bench_h"] + HOTEL.carrier_floor_z())))
    return plate, trimesh.util.concatenate(cars)


def vl_meshes(sts, parts_tm):
    out = {}
    for name, x, y, yaw in vl_marker_poses(sts):
        out["vl_" + name] = parts_tm["vl_markers"].copy().apply_transform(tf((x, y, 0), rpy(0, 0, math.radians(yaw))))
    return out


def env_meshes(sts, extra_boxes, parts_tm=None):
    env = {}
    for s in sts.values():
        for b in s.boxes:
            if b.collide:
                env[b.name] = (box_mesh(b), b)
    for b in extra_boxes:
        if b.collide:
            env[b.name] = (box_mesh(b), b)
    if parts_tm is not None:
        plate, cars = hotel_meshes(parts_tm, skip=PATH_POCKET)
        env["hotel_rack"] = (plate, None)
        env["hotel_carriers"] = (cars, None)
        for k, m in vl_meshes(sts, parts_tm).items():
            env[k] = (m, None)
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
                ignore = {"pads_growth", "pads_balance", "pads_mechanical", "bench_west", "microscope_base",
                          "hotel_rack"}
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


def support_polygon_local() -> np.ndarray:
    """Convex hull (counterclockwise) of the MiR250's wheel and caster contacts, casters swung inward."""
    pts = sorted(set((round(x, 6), round(y, 6)) for x, y in MIR.contacts(worst=True)))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for q in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    for q in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    return np.array(lower[:-1] + upper[:-1], float)


def support_polygon(t_robot):
    loc = support_polygon_local()
    pts = np.column_stack([loc, np.zeros(len(loc)), np.ones(len(loc))]).T
    return (t_robot @ pts)[:2].T


def stability_margin(arm: Arm, t_robot, q, payload_kg: float, lateral_g: float) -> float:
    """Smallest distance (mm) from the effective center of mass to the support polygon edge, worst direction."""
    t_arm = arm_base_tf(t_robot)
    pts, ms = arm.com(q, t_arm)
    tcp = arm.tcp(q, t_arm)[:3, 3]
    c_base = (t_robot @ np.array([0, 0, 150.0, 1]))[:3]
    c_mod = (t_robot @ np.array([P["module_com_x"], 0, P["module_com_z"], 1]))[:3]
    allp = np.vstack([pts, c_base, c_mod, tcp])
    allm = np.concatenate([ms, [P["mir_mass"], P["module_mass"], P["gripper_mass"] + P["camera_mass"] + payload_kg]])
    com = (allp * allm[:, None]).sum(0) / allm.sum()
    poly = support_polygon(t_robot)
    worst = 1e9
    c0 = poly.mean(0)
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        e = b - a
        n = np.array([e[1], -e[0]]) / np.linalg.norm(e)
        if np.dot(n, a - c0) < 0:  # make it the outward normal
            n = -n
        dist = np.dot(a - com[:2], n)  # positive inside
        worst = min(worst, dist - lateral_g * com[2])  # inertial shift toward this edge
    return float(worst)


TIP_DIRS = (("forward (+x, over the load deck)", 0.0), ("back (-x, over the tower)", math.pi),
            ("left (+y)", math.pi / 2), ("right (-y)", -math.pi / 2))
TIP_PAYLOADS = (0.012, 2.0, 5.0, 12.5)   # kg: one carrier, REQ-707's 2 kg threshold, and up to the arm's 12.5 kg


def reach_pose(arm: Arm, theta: float, r: float):
    """Joints that put the TCP r mm (horizontally) from the arm's axis in direction theta (robot frame, robot at the
    origin), at bench height with the tool down, on the IK's elbow-up branch; None if the IK does not reach."""
    t_arm = arm_base_tf(robot_base_tf((0, 0, 0)))
    b = t_arm[:3, 3]
    tgt = grip_target((b[0] + r * math.cos(theta), b[1] + r * math.sin(theta), P["bench_h"]), math.degrees(theta))
    seeds = [np.array([s0, q1, q2, q3, -math.pi / 2, 0.0]) for s0 in (theta, theta + math.pi, theta - math.pi)
             for q1, q2, q3 in ((-1.0, 1.2, -1.77), (-0.5, 0.6, -1.6))]
    q, pe, re = arm.ik(tgt, t_arm, seeds)
    return q if (pe < 0.5 and re < 0.5) else None


def straight_out(theta: float) -> np.ndarray:
    """The arm straight out at shoulder height toward theta: the longest horizontal reach (about 1.3 m)."""
    return np.array([theta, 0.0, 0.0, -math.pi / 2, -math.pi / 2, 0.0])


def _largest(f, lo: float, hi: float, n: int = 36):
    """Largest x in [lo, hi] with f(x) >= 0, for f decreasing in x; None if f(lo) < 0."""
    if f(lo) < 0:
        return None
    if f(hi) >= 0:
        return hi
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) >= 0 else (lo, mid)
    return lo


def tip_limits(arm: Arm) -> dict:
    """REQ-707 limits that keep the 0.3 g margin non-negative: per direction, the largest TCP reach for each payload,
    and at full reach the largest payload and the largest equivalent lateral acceleration with the full payload."""
    t0 = robot_base_tf((0, 0, 0))
    lg, pmax = P["lateral_g"], P["arm_payload_max"]
    out = {}
    for name, th in TIP_DIRS:
        q_full = straight_out(th)
        b = arm_base_tf(t0)[:3, 3]
        r_full = float(np.hypot(*(arm.tcp(q_full, arm_base_tf(t0))[:3, 3] - b)[:2]))
        reach = {}
        for m in TIP_PAYLOADS:
            if stability_margin(arm, t0, q_full, m, lg) >= 0:
                reach[m] = ("full", r_full)
                continue

            def f(r, m=m):
                q = reach_pose(arm, th, r)
                return -1e9 if q is None else stability_margin(arm, t0, q, m, lg)
            r_ok = _largest(f, 300.0, 1100.0, n=24)
            reach[m] = ("limit", r_ok)
        out[name] = {"r_full": r_full, "reach": reach,
                     "static_full": stability_margin(arm, t0, q_full, pmax, 0.0),
                     "lateral_full": stability_margin(arm, t0, q_full, pmax, lg),
                     "payload_full": _largest(lambda m: stability_margin(arm, t0, q_full, m, lg), 0.0, pmax),
                     "g_full": _largest(lambda g: stability_margin(arm, t0, q_full, pmax, g), 0.0, lg)}
    return out


def check_tipping(arm: Arm, frames) -> tuple[bool, list[str], list[str]]:
    """Gate: every frame of the sample path at 0.3 g (carrier), the stowed arm at 0.3 g with the full payload, and the
    full payload at full reach in every direction without lateral load. Reported, not gated: the full payload at full
    reach with 0.3 g, and the limits (reach per payload, payload and acceleration at full reach) that make it hold."""
    rows = ["| Case | Payload (kg) | Lateral (g) | Margin (mm) | Result |", "|---|---|---|---|---|"]
    ok = True
    lg, pmax = P["lateral_g"], P["arm_payload_max"]
    m_all = min(stability_margin(arm, f.t_robot, f.q, P["carrier_mass"], lg) for f in frames)
    ok &= m_all > 0
    rows.append(f"| every frame of the sample path | {P['carrier_mass']} | {lg} | {m_all:.0f} | "
                f"{'pass' if m_all > 0 else 'FAIL'} |")
    t0 = robot_base_tf((0, 0, 0))
    m = stability_margin(arm, t0, np.array(STOW_Q), pmax, lg)
    ok &= m > 0
    rows.append(f"| arm stowed for driving, full payload | {pmax} | {lg} | {m:.0f} | {'pass' if m > 0 else 'FAIL'} |")
    lim = tip_limits(arm)
    for name, d in lim.items():
        good = d["static_full"] > 0
        ok &= good
        rows.append(f"| arm straight out {name}, full reach ({d['r_full']:.0f} mm), full payload (static) | {pmax} | 0.0 | "
                    f"{d['static_full']:.0f} | {'pass' if good else 'FAIL'} |")
        lat = d["lateral_full"]
        rows.append(f"| arm straight out {name}, full reach, full payload (with lateral) | {pmax} | {lg} | {lat:.0f} | "
                    f"{'pass' if lat >= 0 else 'not allowed: REQ-707 limits below apply'} |")
    lrows = ["| Direction | " + " | ".join(f"Largest TCP reach at {lg} g, {m} kg (mm)" for m in TIP_PAYLOADS) +
             f" | Full reach, {lg} g: largest payload (kg) | Full reach, {pmax} kg: largest lateral (g) |",
             "|---|" + "---|" * (len(TIP_PAYLOADS) + 2)]
    for name, d in lim.items():
        cells = []
        for m in TIP_PAYLOADS:
            kind, r = d["reach"][m]
            cells.append(f"full ({r:.0f})" if kind == "full" else ("under 300" if r is None else
                                                                   ("1100 or more" if r >= 1100 else f"{r:.0f}")))
        pf, gf = d["payload_full"], d["g_full"]
        pf_txt = "none (the arm alone tips at this reach)" if pf is None else f"{pf:.1f}"
        gf_txt = "0" if gf is None else f"{gf:.2f}"
        lrows.append(f"| {name} | " + " | ".join(cells) + f" | {pf_txt} | {gf_txt} |")
    return ok, rows, lrows


def check_pockets(arm: Arm, robot: Robot, sts, parts_tm) -> tuple[bool, list[str], list[dict]]:
    """IK at every hotel and pod pocket, and the end effector's clearance to the plate and the other carriers with
    the fingers open (arriving) and closed on the carrier (leaving)."""
    import trimesh
    thr = P["contact_threshold"]
    rows = ["| Pocket | IK position / rotation error | Shoulder-to-wrist (mm) | Closest end-effector part | "
            "Clearance open / closed (mm) | Closest arm link to the plate or bench (mm) | Result |",
            "|---|---|---|---|---|---|---|"]
    recs, ok = [], True
    reach_lim = 0.95 * (abs(arm.joint_origins[2][0, 3]) + abs(arm.joint_origins[3][0, 3]))
    ee = ("gripper", "finger_0", "finger_1", "camera", "bracket")
    links = ("arm_upperarm", "arm_forearm", "arm_wrist1", "arm_wrist2", "arm_wrist3")
    t_hotel = robot_base_tf(sts["hotel"].dock)
    bench = next(b for b in sts["hotel"].boxes if b.name == "bench_west")
    cases = []
    for i in range(HOTEL.H["nx"]):
        for j in range(HOTEL.H["ny"]):
            x, y = hotel_pocket((i, j))
            cases.append((f"hotel ({i},{j})", t_hotel, (x, y, P["bench_h"] + HOTEL.carrier_floor_z()), (i, j), "hotel"))
    t_pod = robot_base_tf((0.0, 0.0, 0.0))
    pod_pockets = POD.pockets()
    for k, (px, py) in enumerate(pod_pockets):
        cases.append((f"pod {k}", t_pod, (POD.POD_XY[0] + px, POD.POD_XY[1] + py,
                                          P["deck_top_z"] + HOTEL.carrier_floor_z()), k, "pod"))
    q_prev = np.array(STOW_Q)
    for name, t_robot, pos, key, kind in cases:
        t_arm = arm_base_tf(t_robot)
        qa, pa, ra = arm.ik(grip_target((pos[0], pos[1], pos[2] + 160), 0.0), t_arm, seeds_for(arm, q_prev))
        q, perr, rerr = arm.ik(grip_target(pos, 0.0), t_arm, seeds_for(arm, qa))
        wd = float(np.linalg.norm(arm.frames(q, t_arm)[4][:3, 3] - arm.frames(q, t_arm)[2][:3, 3]))
        cm = trimesh.collision.CollisionManager()
        if kind == "hotel":
            plate, cars = hotel_meshes(parts_tm, skip=key)
            cm.add_object("hotel plate", plate)
            cm.add_object("other carriers", cars)
            lm = trimesh.collision.CollisionManager()
            lm.add_object("hotel plate", plate)
            lm.add_object("bench", box_mesh(bench))
        else:
            pod_world = robot.pod_open_mesh.copy().apply_transform(t_robot)
            cm.add_object("pod", pod_world)
            others = [parts_tm["carrier"].copy().apply_translation((POD.POD_XY[0] + px, POD.POD_XY[1] + py,
                                                                     P["deck_top_z"] + HOTEL.carrier_floor_z()))
                      for kk, (px, py) in enumerate(pod_pockets) if kk != key]
            cm.add_object("other carriers", trimesh.util.concatenate(others))
            lm = trimesh.collision.CollisionManager()
            lm.add_object("pod", pod_world)
            lm.add_object("top module", robot.module_col.copy().apply_transform(t_robot))
        res = {}
        for label, gap in (("open", P["open_gap"]), ("closed", P["grip_gap"])):
            meshes = robot.posed(t_robot, q, gap, carrier_in_hand=False)
            best = (1e9, "")
            for n in ee:
                d, pair = cm.min_distance_single(meshes[n], return_name=True)
                if d < best[0]:
                    best = (d, f"{n} / {pair}")
            res[label] = best
        meshes = robot.posed(t_robot, q, P["open_gap"])
        dl = min(lm.min_distance_single(meshes[n]) for n in links)
        good = (perr < 0.1 and rerr < 0.1 and pa < 0.1 and wd < reach_lim and res["open"][0] >= thr
                and res["closed"][0] >= thr and dl >= thr)
        ok &= good
        worst = min(res.values())
        rows.append(f"| {name} | {perr:.3f} mm / {rerr:.3f} deg | {wd:.0f} | {worst[1]} | {res['open'][0]:.1f} / "
                    f"{res['closed'][0]:.1f} | {dl:.0f} | {'pass' if good else 'FAIL'} |")
        recs.append({"pocket": name, "pos": [round(c, 1) for c in pos], "pos_err_mm": perr, "rot_err_deg": rerr,
                     "q_deg": [round(math.degrees(a_), 1) for a_ in q], "clear_open_mm": res["open"][0],
                     "clear_closed_mm": res["closed"][0], "arm_clear_mm": dl})
        q_prev = q
    return ok, rows, recs


def check_pod_mount() -> tuple[bool, list[str]]:
    """The pod's four bolts on the ER-FLEX deck's M6 grid, and the plate with its lid open on the load deck in front
    of the tower (enabled-robotics/102450: grid absolute position +/- 15 mm, so the edges keep 15 mm)."""
    holes = np.array(ERF.deck_fixing_holes(), float)
    px, py = POD.POD_XY
    rows = ["| Item | Value (mm) | Limit (mm) | Result |", "|---|---|---|---|"]
    ok = True
    for bx, by in POD.POD["bolts"]:
        x, y = px + bx, py + by
        d = float(np.min(np.hypot(holes[:, 0] - x, holes[:, 1] - y)))
        good = d <= 0.5
        ok &= good
        rows.append(f"| bolt at ({x:.0f}, {y:.0f}): nearest deck M6 hole | {d:.1f} | <= 0.5 | {'pass' if good else 'FAIL'} |")
    lx, ly, lt = POD.POD["lx"], POD.POD["ly"], POD.POD["lid_t"]
    gaps = {"plate to the tower's front face": (px - lx / 2) - ERF.E["tower_x"][1],
            "plate to the deck's front edge": ERF.E["deck_x"][1] - (px + lx / 2),
            "plate (-y) to the deck's side edge": (py - ly / 2) + ERF.E["deck_w"] / 2,
            "open lid (+y) to the deck's side edge": ERF.E["deck_w"] / 2 - (py + ly / 2 + lt)}
    for k, g in gaps.items():
        good = g >= 15.0
        ok &= good
        rows.append(f"| {k} | {g:.1f} | >= 15 | {'pass' if good else 'FAIL'} |")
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
    """STEP of every part this task draws (rev B, from parts/), plus an STL of the bracket for printing a trial."""
    import cadquery as cq
    ex = out / "parts"
    ex.mkdir(parents=True, exist_ok=True)
    for old in ex.glob("*_revA.*"):
        old.unlink()
    items = {"carrier": CARR.build(), "fingers": FING.build(1, FING.F["grip_stroke"]), "camera_bracket": BRKT.build(),
             "hotel_rack": HOTEL.build("plate"), "transport_pod": POD.build("plate"), "fiducials": FIDU.build(),
             "vl_markers": VLM.build()}
    files = []
    for name, shape in items.items():
        p = ex / f"{name}_revB.step"
        cq.exporters.export(shape, str(p))
        files.append(p.name)
    p = ex / "camera_bracket_revB.stl"
    cq.exporters.export(items["camera_bracket"], str(p))
    files.append(p.name)
    return files


COLORS = {"mir250_base": "#3d3d3d", "top_module": "#5b6770", "transport_pod": "#2e86c1", "arm_base": "#9aa4ad",
          "arm_shoulder": "#2f6fb5", "arm_upperarm": "#9aa4ad", "arm_forearm": "#9aa4ad", "arm_wrist1": "#2f6fb5",
          "arm_wrist2": "#2f6fb5", "arm_wrist3": "#9aa4ad", "gripper": "#1c1c1c", "finger_0": "#d35400",
          "finger_1": "#d35400", "camera": "#222222", "bracket": "#7f8c8d", "carrier": "#f7dc6f",
          "hotel_rack": "#5dade2", "charger": "#4a4a4a", "vl_markers": "#d4ac0d", "fiducials": "#111111"}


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
        if b.name in ("charger", "charging_plate"):  # drawn from the charger part below
            continue
        static.append((pv.Box(bounds=(b.lo[0], b.hi[0], b.lo[1], b.hi[1], b.lo[2], b.hi[2])), b.color,
                       0.35 if b.name.startswith("wall") else b.opacity))
    # robotics station parts: hotel rack, fiducials, VL-markers
    plate, cars = hotel_meshes(parts_tm, skip=PATH_POCKET)
    static.append((pv_mesh(plate), COLORS["hotel_rack"], 1.0))
    static.append((pv_mesh(cars), COLORS["carrier"], 1.0))
    lid = parts_tm["hotel_lid"].copy().apply_translation((HOTEL_REF[0], HOTEL_REF[1], P["bench_h"]))
    static.append((pv_mesh(lid), "#d6eaf8", 0.45))
    chg = parts_tm["charger"].copy().apply_transform(tf((P["room_x"], CHARGER_UNIT_Y, 0), rpy(0, 0, math.pi)))
    static.append((pv_mesh(chg), COLORS["charger"], 1.0))
    for m in vl_meshes(sts, parts_tm).values():
        static.append((pv_mesh(m), COLORS["vl_markers"], 1.0))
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
                          (330, 2200, 1650), (P["hotel_x"], P["hotel_y"], 1300), (6900, 1110, 450)], float)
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
        meshes = robot.posed(f.t_robot, f.q, f.opening, f.carrier_in_hand, visual=True)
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
        d.text((12, H - 26), f"Render, not a photo. Rev B at {commit}; other tasks' stations are placeholders. "
                             f"Meshes: UR, DFKI (BSD-3); Robotiq parts redrawn.",
               fill=(60, 60, 60), font=small)
        if caption:
            d.rectangle((0, 36, W, 66), fill=(255, 255, 240))
            d.text((12, 40), caption, fill=(120, 60, 0), font=small)
        return np.asarray(im)

    out.mkdir(parents=True, exist_ok=True)
    stills = {}
    # 1. overview still with the robot docked at the growth load lock
    k = next(i for i, f in enumerate(frames)
             if f.station == "growth" and f.phase == "arm" and f.opening > P["grip_gap"] + 1.0)  # fingers open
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
    try:
        subprocess.run(["gifsicle", "-O3", "--lossy=80", "--colors", "128", "-b", str(gif)], check=False)
    except FileNotFoundError:   # not on every runner (apt-get install gifsicle)
        print("gifsicle not installed: sample_path.gif left unoptimized", file=sys.stderr)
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
        env = env_meshes(sts, extra, parts_tm)
        ok, rows, stats = check_motion(frames, robot, env, sts)
        results["interference"] = ok
        md += [f"## Interference (motion replay, {stats['frames']} frames, threshold {P['contact_threshold']} mm)", "",
               "Closest approaches (the 25 smallest):", ""] + rows + [""]
        if stats["fails"]:
            md += ["Failures (first 20):", ""] + [f"- {x}" for x in stats["fails"]] + [""]
        ok, rows = check_keepout(stats)
        results["keepout"] = ok
        md += ["## Keep-out (hot zone and flammable gas)", ""] + rows + [""]
    if robot is not None:
        ok, rows, pocket_recs = check_pockets(arm, robot, sts, parts_tm)
        results["pockets"] = ok
        md += ["## Pockets (every hotel and pod pocket: IK, end-effector clearance open and closed, arm clearance; "
               f"threshold {P['contact_threshold']} mm)", "",
               f"Open = V-apex gap {P['open_gap']} mm (arriving), closed = {P['grip_gap']} mm (holding the carrier). "
               "The target carrier is not in the scene; the other pockets are full.", ""] + rows + [""]
    else:
        pocket_recs = []
    ok, rows, lim_rows = check_tipping(arm, frames)
    results["tipping"] = ok
    poly = support_polygon_local()
    md += ["## Tip-over (center of mass inside the MiR250's wheel and caster polygon)", "",
           "Support polygon: the drive wheels and the four casters with each caster's contact swung toward the "
           "center by its 38.2 mm trail (the worst case), from DFKI's MiR250 URDF in "
           "`cad/library/mobile-industrial-robots/mir250`: " +
           ", ".join(f"({x:.0f}, {y:.0f})" for x, y in poly) + " mm from the footprint center. "
           f"Top module: {P['module_mass']} kg at ({P['module_com_x']:.0f}, 0, {P['module_com_z']:.0f}) mm (ER-FLEX "
           f"reconstruction; the center of mass is an estimate, +/- 36 mm in x and +/- 43 mm in z). Arm base at "
           f"x = {P['arm_mount_x']:.0f} mm (the tower is at the robot's rear). {P['lateral_g']} g acts on the whole "
           "robot's center of mass toward the nearest edge (REQ-707).",
           ""] + rows + ["",
           "### REQ-707 limits (proposed): reach, payload or acceleration that keep the 0.3 g margin non-negative", "",
           "Reach: horizontal distance from the arm's axis to the TCP, tool down at bench height "
           f"({P['bench_h']:.0f} mm), elbow up; 'full' is the arm straight out at shoulder height. The robot does not "
           "drive with the arm out (it stows first), so these apply to arm motion while docked; a lower lateral value "
           "means a lower arm speed (a stop's deceleration scales with speed) or a gentler stop.", ""] + lim_rows + [""]
    ok, rows = check_pod_mount()
    results["pod_mount"] = ok
    md += ["## Transport pod on the ER-FLEX deck (bolts on the M6 grid, plate on the load deck)", "",
           f"Pod center at ({POD.POD_XY[0]:.0f}, {POD.POD_XY[1]:.0f}) in the robot frame; deck grid and load area from "
           "`cad/library/enabled-robotics/102450` (reconstruction 16).", ""] + rows + [""]
    ok, rows = check_clearance()
    results["clearance"] = ok
    md += ["## Clearance and placement tolerance", ""] + rows + [""]
    ok, rows = check_route(sts, extra)
    results["route"] = ok
    md += ["## Driving route", ""] + rows + [""]
    md += ["## Summary", "", "| Check | Result |", "|---|---|"] + [f"| {k} | {'pass' if v else 'FAIL'} |"
                                                                    for k, v in results.items()] + [""]
    md += ["## Vendor geometry", "",
           "Fetched at run time into the ignored `cad/vendor-cache/` and checked against the SHA-256 in each part's "
           "`part.yaml`; the model falls back to the part's own reconstruction when a file is missing.", ""]
    if MESH_SHA256:
        md += [f"- UR12e-1300 link meshes from `{UR_DESC}` (BSD-3-Clause):"]
        md += [f"  - `{k}` sha256 `{v}`" for k, v in sorted(MESH_SHA256.items())]
    if robot is not None:
        md += [f"- MiR250 body: {robot.base_source} (`cad/library/mobile-industrial-robots/mir250`)",
               f"- Robotiq GRP-ES-CPL-077 coupling: {robot.coupling_source} (Robotiq STEP when cached, else the "
               "reconstruction from the manual's Fig. 5-5); Hand-E body: reconstruction from the manual and STEP "
               "sections (`cad/library/robotiq/hnd-grp`)"]
    md += [""]
    md += ["## Parameters", "", "| Name | Value | Source |", "|---|---|---|"]
    md += [f"| {k} | {v[0]} | {v[1]} |" for k, v in PARAMS.items()]
    (out / "checks.md").write_text("\n".join(md) + "\n")
    (out / "ik.json").write_text(json.dumps({"ik": ik, "perturbed": pert, "pockets": pocket_recs}, indent=1))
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

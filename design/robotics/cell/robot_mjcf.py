#!/usr/bin/env python3
"""MuJoCo (MJCF) model of the mobile manipulator: a UR12e-1300 on a MiR250 with the ER-FLEX 250 top module, the
Robotiq Hand-E on its GRP-ES-CPL-077 coupling, this project's fingers and camera bracket, and the RealSense D405.

Every frame comes from design/robotics/cad/model.py, so the MuJoCo robot and the CAD checks share one kinematic
chain: the MiR250 frame is robot_base_tf (x, y, heading), the UR base sits at arm_base_tf on the ER-FLEX tower, each
UR joint origin is UR's default_kinematics.yaml (ARMS["ur12e"]["kin"]) with a hinge about its local z, and the tool
frame is wrist 3 times Arm.t_tool0. Link meshes are UR's (BSD-3, fetched into the ignored cad/vendor-cache/), the
MiR250 is DFKI's mesh (BSD-3) when cached and the reconstruction otherwise, and the top module, coupling, Hand-E,
bracket, fingers and pod are this project's reconstructions (Robotiq's own STEP is never rendered: DEC-707).

Joint limits are UR's hardware limits (+/-360 deg on every joint, UR12e tech sheet) and the speeds and torques used
in the simulation are in LIMITS with their sources. The IK's elbow-up policy (q2 in [-180, 0], q3 in [0, 180] deg,
DEC-708) is a planning rule, not a hardware limit; the simulation reports the margin to both.

Units: the CAD model works in millimeters; MJCF is in meters (SCALE).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

SCALE = 1e-3  # mm -> m
GRIP_FORCE_N = 60.0   # per finger: inside the Hand-E's 20 to 185 N (Robotiq); 2 N only as a planted fault

# UR12e-1300 (UR10e renamed, "mechanically unchanged"): UR e-Series tech sheet and UR's ROS 2 description
# (config/ur10e/joint_limits.yaml at d2d53bb: effort 330/330/150/56/56/56 N m, velocity 2.094/2.094/3.142/3.142/3.142/3.142
# rad/s, position +/-2 pi; the elbow is +/-pi in the description, which the planner's elbow-up policy sits inside).
LIMITS = {
    "names": ["shoulder_pan", "shoulder_lift", "elbow", "wrist_1", "wrist_2", "wrist_3"],
    "pos_deg": [(-360, 360), (-360, 360), (-180, 180), (-360, 360), (-360, 360), (-360, 360)],
    "vel_deg_s": [120, 120, 180, 180, 180, 180],
    "effort_nm": [330, 330, 150, 56, 56, 56],
    "policy_deg": [(-360, 360), (-180, 0), (0, 180), (-360, 360), (-360, 360), (-360, 360)],
    "source": "UR12e-1300 tech sheet (Nov 2026): +/-360 deg, 120 deg/s base and shoulder, 180 deg/s elbow and wrists; "
              "UR ROS 2 description ur10e/joint_limits.yaml at d2d53bb (effort, elbow +/-180 deg); elbow-up policy DEC-708",
}


def mat2quat(r: np.ndarray) -> tuple:
    """Rotation matrix -> MuJoCo quaternion (w, x, y, z)."""
    m = np.asarray(r, float)
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        w, x, y, z = 0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        w, x, y, z = (m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        w, x, y, z = (m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s
    else:
        s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        w, x, y, z = (m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s
    q = np.array([w, x, y, z])
    return tuple(q / np.linalg.norm(q))


def fmt(v, nd=6) -> str:
    return " ".join(f"{float(x):.{nd}f}".rstrip("0").rstrip(".") if abs(float(x)) > 1e-12 else "0" for x in v)


def pose_attr(t: np.ndarray) -> str:
    return f'pos="{fmt(t[:3, 3] * SCALE)}" quat="{fmt(mat2quat(t[:3, :3]), 8)}"'


def write_mesh(mesh, path: Path, max_faces: int | None = None):
    """Write a trimesh (mm) as a binary STL in meters, decimated to max_faces when it is larger."""
    m = mesh.copy()
    if max_faces and len(m.faces) > max_faces:
        try:
            m = m.simplify_quadric_decimation(face_count=max_faces)
        except Exception:
            pass
    m.apply_scale(SCALE)
    path.parent.mkdir(parents=True, exist_ok=True)
    m.export(path)
    return path


def box_inertia(mass: float, size_m) -> str:
    a, b, c = size_m
    return fmt([mass / 12 * (b * b + c * c), mass / 12 * (a * a + c * c), mass / 12 * (a * a + b * b)], 8)


def robot_xml(rob, robot, mesh_dir: Path, carrier_rgba="0.85 0.92 0.98 0.9") -> tuple[str, str, dict]:
    """Return (assets, body, info) MJCF fragments for the mobile manipulator.

    rob: design/robotics/cad/model.py as a module; robot: its Robot instance (meshes in mm).
    The body fragment starts with the MiR250 body (slide x, slide y, hinge yaw) at the world origin.
    """
    P = rob.P
    arm = robot.arm
    assets, info = [], {"meshes": {}}

    def mesh_asset(name, m, max_faces=None):
        p = write_mesh(m, mesh_dir / f"{name}.stl", max_faces)
        assets.append(f'<mesh name="{name}" file="{p.name}" inertia="shell"/>')
        info["meshes"][name] = len(m.faces)
        return name

    # robot-owned meshes, each in its body frame (mm)
    mesh_asset("mir250", robot.base_mesh, 60000)
    mesh_asset("erflex", robot.module_col, 20000)
    # the pod's plate and its lid apart (closed and swung open), so a render can show the lid as the plan has it
    pod_at = (rob.POD.POD_XY[0], rob.POD.POD_XY[1], P["deck_top_z"])
    mesh_asset("pod", rob.to_trimesh(rob.POD.build("plate")).apply_translation(pod_at), 20000)
    mesh_asset("pod_lid", rob.to_trimesh(rob.POD.build("lid")).apply_translation(pod_at), 2000)
    mesh_asset("pod_lid_open", rob.to_trimesh(rob.POD.build("lid_open")).apply_translation(pod_at), 2000)
    for ln in ["base"] + rob.LINK_MESHES:
        mesh_asset(f"ur_{ln}", robot.link_meshes_visual.get(ln, robot.link_meshes[ln]), 30000)
    mesh_asset("hande", robot.gripper, 30000)
    mesh_asset("d405", robot.camera, 10000)
    mesh_asset("bracket", robot.bracket, 5000)
    f0, f1 = robot.finger_meshes(P["grip_gap"])  # at the grip stroke: joint value 0 = holding a carrier
    # finger meshes about their own slide origin: the mesh is already in the tool frame at the grip stroke
    mesh_asset("finger_0", f0, 8000)
    mesh_asset("finger_1", f1, 8000)

    t_arm = rob.arm_base_tf(np.eye(4)) @ rob.tf(r=rob.rpy(0, 0, math.pi))  # base_link_inertia in the robot frame
    jo = arm.joint_origins
    ax = robot.finger_axis / np.linalg.norm(robot.finger_axis)
    tcp = arm.t_tcp
    gray, ur_blue, dark = "0.62 0.66 0.70 1", "0.45 0.62 0.80 1", "0.20 0.20 0.22 1"
    # margins: robot geoms report every environment geom within 60 mm (gap = margin: detected, no force)
    clr = 'contype="1" conaffinity="2" margin="0.06" gap="0.06"'
    ws = [(-dict(enumerate(arm.masses))[i] if False else arm.masses[i], arm.cogs[i]) for i in range(6)]
    lines = []
    A = lines.append
    A('<body name="mir250" pos="0 0 0">')
    A('  <joint name="base_x" type="slide" axis="1 0 0" damping="100" armature="50"/>')
    A('  <joint name="base_y" type="slide" axis="0 1 0" damping="100" armature="50"/>')
    A('  <joint name="base_yaw" type="hinge" axis="0 0 1" damping="100" armature="50"/>')
    # MiR250 94 kg at its center, ER-FLEX 95 kg with its center of mass behind the robot's center (reconstruction)
    A(f'  <inertial pos="{fmt([P["module_com_x"] * 95 / 189 * SCALE, 0, (150 * 94 + P["module_com_z"] * 95) / 189 * SCALE])}" '
      f'mass="189" diaginertia="{box_inertia(189, (0.8, 0.58, 0.6))}"/>')
    A(f'  <geom name="mir250_body" type="mesh" mesh="mir250" rgba="{dark}" {clr} group="1"/>')
    A(f'  <geom name="erflex" type="mesh" mesh="erflex" rgba="0.36 0.40 0.44 1" {clr} group="1"/>')
    A(f'  <geom name="pod" type="mesh" mesh="pod" rgba="0.18 0.53 0.76 1" {clr} group="1"/>')
    A(f'  <geom name="pod_lid" type="mesh" mesh="pod_lid" rgba="0.84 0.92 0.97 0.45" {clr} group="1"/>')
    A(f'  <geom name="pod_lid_open" type="mesh" mesh="pod_lid_open" rgba="0.84 0.92 0.97 0.45" {clr} group="1"/>')
    A(f'  <site name="robot_center" pos="0 0 0.02" size="0.01"/>')
    A(f'  <body name="ur_base" {pose_attr(t_arm)}>')
    A(f'    <geom name="ur_base" type="mesh" mesh="ur_base" rgba="{gray}" {clr} group="1"/>')
    A(f'    <inertial pos="0 0 0.03" mass="{arm.base_mass}" diaginertia="0.01 0.01 0.01"/>')
    names = ["shoulder", "upperarm", "forearm", "wrist1", "wrist2", "wrist3"]
    for i, ln in enumerate(names):
        ind = "    " + "  " * (i + 1)
        j = LIMITS["names"][i]
        lo, hi = LIMITS["pos_deg"][i]
        m, c = arm.masses[i], np.array(arm.cogs[i]) * SCALE
        A(f'{ind}<body name="{ln}" {pose_attr(jo[i])} gravcomp="1">')
        A(f'{ind}  <joint name="{j}" type="hinge" axis="0 0 1" range="{lo} {hi}" damping="2" armature="0.5" '
          f'frictionloss="1"/>')
        A(f'{ind}  <inertial pos="{fmt(c)}" mass="{m}" diaginertia="{box_inertia(m, (0.12, 0.12, 0.3 if i in (1, 2) else 0.12))}"/>')
        rgba = ur_blue if ln in ("shoulder", "wrist3") else gray
        A(f'{ind}  <geom name="{ln}" type="mesh" mesh="ur_{ln}" rgba="{rgba}" {clr} group="1"/>')
    ind = "    " + "  " * 7
    A(f'{ind}<body name="tool" {pose_attr(arm.t_tool0)} gravcomp="1">')
    A(f'{ind}  <inertial pos="0 0 0.06" mass="{P["gripper_mass"] + P["camera_mass"]}" diaginertia="0.004 0.004 0.002"/>')
    A(f'{ind}  <geom name="hande" type="mesh" mesh="hande" rgba="0.15 0.15 0.17 1" {clr} group="1"/>')
    A(f'{ind}  <geom name="bracket" type="mesh" mesh="bracket" rgba="0.75 0.76 0.78 1" {clr} group="1"/>')
    A(f'{ind}  <geom name="d405" type="mesh" mesh="d405" rgba="0.12 0.12 0.12 1" {clr} group="1"/>')
    A(f'{ind}  <site name="tcp" {pose_attr(tcp)} size="0.004" rgba="1 0.2 0.2 1"/>')
    A(f'{ind}  <camera name="wrist_d405" {pose_attr(tcp @ rob.tf((0, 0, -tcp[2, 3] + 40.0), rob.rpy(math.pi, 0, 0)))} fovy="58"/>')
    # fingers: slide along the stroke axis; 0 = the grip stroke (V-apex gap grip_gap), + opens
    open_max = (rob.Robot.stroke(P["open_gap"] + 6.0) - rob.FING.F["grip_stroke"])
    close_min = -(rob.FING.F["grip_stroke"] - rob.Robot.stroke(P["grip_gap"] - 6.0))
    # PEEK V-inserts as drawn (cad/parts/fingers: 90 deg V, 0.6 mm flat, 3.2 mm proud of a 12 mm wide boss), in the
    # tool frame. Each flank is a 2 mm slab whose face is the flank; the boss face behind the V keeps the carrier
    # square. At joint value 0 (V apexes grip_gap apart) the flanks touch the carrier's notch flanks.
    zc = tcp[2, 3]
    half_gap = P["grip_gap"] / 2
    zt = np.array([0.0, 0.0, 1.0])
    axh = ax - ax.dot(zt) * zt
    axh /= np.linalg.norm(axh)
    wv = np.cross(zt, axh)                       # along the carrier's length at the grip
    FF = rob.FING.F
    proud, flat2 = FF["v_proud"], FF["v_flat"] / 2
    pad_bits = ('contype="4" conaffinity="4" friction="0.6 0.01 0.001" solref="0.004 1" '
                'solimp="0.95 0.99 0.0005" condim="4" rgba="0.95 0.75 0.35 1" group="3"')

    def v_insert(o):
        """Geoms of one V-insert whose outward direction (from the carrier's center) is o."""
        out = []
        L = proud * math.sqrt(2)
        for sv, tag in ((1.0, "p"), (-1.0, "n")):
            d = (o + sv * wv) / math.sqrt(2)          # along the flank, from the apex outward
            n_in = (o - sv * wv) / math.sqrt(2)       # into the insert
            c = half_gap * o + flat2 * sv * wv + d * L / 2 + n_in * 1.0 + zc * zt
            out.append((f"vflank_{tag}", c, (L / 2, 1.0, 3.0), d, n_in))
        c = (half_gap + proud + 1.0) * o + zc * zt
        out.append(("boss", c, (1.0, FF["insert_w"] / 2, 3.0), o, wv))
        return out

    for k, (fname, sgn) in enumerate((("finger_0", -1.0), ("finger_1", 1.0))):
        A(f'{ind}  <body name="{fname}" gravcomp="1">')
        A(f'{ind}    <joint name="{fname}_slide" type="slide" axis="{fmt(ax * sgn)}" range="{close_min * SCALE:.4f} '
          f'{open_max * SCALE:.4f}" damping="20" armature="0.05"/>')
        A(f'{ind}    <inertial pos="{fmt(ax * sgn * (half_gap + 8) * SCALE + np.array([0, 0, zc - 20]) * SCALE)}" '
          f'mass="0.05" diaginertia="2e-5 2e-5 2e-5"/>')
        A(f'{ind}    <geom name="{fname}" type="mesh" mesh="{fname}" rgba="0.80 0.81 0.83 1" {clr} group="1"/>')
        # the V-insert's flanks and boss: collide only with the carrier (bit 4)
        for gname, c, half, xa, ya in v_insert(axh * sgn):
            A(f'{ind}    <geom name="{fname}_{gname}" type="box" size="{fmt(np.array(half) * SCALE)}" '
              f'pos="{fmt(c * SCALE)}" xyaxes="{fmt(xa)} {fmt(ya)}" {pad_bits}/>')
        A(f'{ind}  </body>')
    A(f'{ind}</body>')
    for i in range(6, 0, -1):
        A("    " + "  " * i + "</body>")
    A('  </body>')
    A('</body>')
    info["finger_range_mm"] = (close_min, open_max)
    info["finger_axis"] = ax.tolist()
    return "\n".join(assets), "\n".join(lines), info


def actuators_xml() -> str:
    """Position servos: MiR250 base (x, y, yaw), the six UR joints, the two fingers."""
    kp = [9000, 9000, 4000, 1500, 1500, 1500]
    out = ['<position name="a_base_x" joint="base_x" kp="200000" kv="40000" forcerange="-1500 1500"/>',
           '<position name="a_base_y" joint="base_y" kp="200000" kv="40000" forcerange="-1500 1500"/>',
           '<position name="a_base_yaw" joint="base_yaw" kp="200000" kv="40000" forcerange="-1200 1200"/>']
    for i, j in enumerate(LIMITS["names"]):
        e = LIMITS["effort_nm"][i]
        out.append(f'<position name="a_{j}" joint="{j}" kp="{kp[i]}" kv="{kp[i] / 12:.0f}" forcerange="{-e} {e}"/>')
    # Hand-E: 20 to 185 N per finger (Robotiq); the servo's force limit is set to the grip force used
    g = GRIP_FORCE_N
    for f in ("finger_0", "finger_1"):
        out.append(f'<position name="a_{f}" joint="{f}_slide" kp="20000" kv="200" forcerange="{-g:g} {g:g}"/>')
    return "\n".join(out)

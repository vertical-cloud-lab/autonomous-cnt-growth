#!/usr/bin/env python3
"""MuJoCo model and simulation of the robot cell's key sequences (S1 to S4) with the mobile manipulator.

The model (build/mjcf/cell.xml, written by build_model) is the UR12e-1300 on the MiR250 of robot_mjcf.py inside the
cell of cell.py: every environment solid as its own mesh geom (MuJoCo collides with its convex hull), the growth
load-lock tray and the at-line shuttle on slide joints, the carrier as a free body. Physics: the MiR250's x, y and
heading, the six UR joints, the two Hand-E fingers, the tray and the shuttle are driven by PD servos with velocity
feedforward tracking plan.py's samples; UR's gravity compensation is MuJoCo's gravcomp; the carrier is held by
friction between the fingers' PEEK pads (60 N force limit per finger, mu 0.6) and set on pads, pockets and seats
by contact, so a slip, a drop or a missed seat shows up in the carrier's own pose.

Clearances: every 0.1 s, mj_geomDistance between each robot geom and each environment geom whose bounding spheres
are within 100 mm (MuJoCo's convex hulls, so these distances are lower bounds of check.py's exact ones).
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("MUJOCO_GL", "egl")
os.environ.setdefault("PYOPENGL_PLATFORM", "egl")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import robot_mjcf as RM  # noqa: E402
from cell import C, P, rob  # noqa: E402

SC = RM.SCALE
from cell import BUILD_DIR  # noqa: E402
BUILD = BUILD_DIR / "mjcf"
MOVING = ("loadlock_tray", "pads_growth")      # on the growth tray's slide joint, not static
NAMED = ("hotel_lid_open", "exit_door_leaf_open")
# left out of MuJoCo's clearances: MuJoCo measures convex hulls, and the MiR250's hull fills the space under its body
# down to its wheels, so it "overlaps" the 22 mm charging plate it drives onto; the hotel rack's hull fills the pockets
# the fingers reach into. The exact check measures the real meshes of both.
CLEARANCE_SKIP = ("charging_plate", "hotel_rack")   # the rack's hull also fills its 24 pockets, which the fingers enter


def env_geoms(cell, mesh_dir: Path, max_faces_item=40000, min_diag=12.0):
    """Split each environment item into connected solids; big solids are collision-and-visual mesh geoms, small
    ones are merged per item into one visual-only geom."""
    import trimesh
    assets, geoms, names = [], [], []
    k = 0
    for n, it in cell.items.items():
        m = it.mesh
        if n in ("floor",) + MOVING or len(m.faces) == 0:
            continue
        if n in NAMED:   # one geom named after its item, so a render can show or hide it
            RM.write_mesh(m, mesh_dir / f"{n}.stl", max_faces=4000)
            assets.append(f'<mesh name="{n}" file="{n}.stl" inertia="shell"/>')
            rgba = f"{it.rgb[0]:.3f} {it.rgb[1]:.3f} {it.rgb[2]:.3f} {min(1.0, max(0.12, it.opacity)):.2f}"
            geoms.append(f'<geom name="{n}" type="mesh" mesh="{n}" rgba="{rgba}" contype="0" conaffinity="0" group="0"/>')
            names.append((n, n, it.owner, it.collide))
            continue
        try:
            parts = m.split(only_watertight=False)
        except Exception:
            parts = [m]
        if len(parts) > 60:    # screw sets and fragmented reconstructions: one geom (its hull bounds the clearance)
            parts = [m]
        parts = [p for p in parts if len(p.vertices) >= 4 and p.extents.min() > 0.05] or \
            ([m] if len(m.vertices) >= 4 else [])
        small = []
        rgba = f"{it.rgb[0]:.3f} {it.rgb[1]:.3f} {it.rgb[2]:.3f} {min(1.0, max(0.12, it.opacity)):.2f}"
        for p in parts:
            diag = float(np.linalg.norm(p.bounds[1] - p.bounds[0]))
            if diag < min_diag:
                small.append(p)
                continue
            mn = f"e{k}"
            k += 1
            RM.write_mesh(p, mesh_dir / f"{mn}.stl", max_faces=min(max_faces_item, max(200, len(p.faces))))
            assets.append(f'<mesh name="{mn}" file="{mn}.stl" inertia="shell"/>')
            col = 'contype="0" conaffinity="0"'
            geoms.append(f'<geom name="{mn}" type="mesh" mesh="{mn}" rgba="{rgba}" {col} group="0"/>')
            names.append((mn, n, it.owner, it.collide))
        small = [p for p in small if len(p.vertices) >= 4]
        if small:
            mn = f"e{k}"
            k += 1
            RM.write_mesh(trimesh.util.concatenate(small), mesh_dir / f"{mn}.stl", max_faces=20000)
            assets.append(f'<mesh name="{mn}" file="{mn}.stl" inertia="shell"/>')
            geoms.append(f'<geom name="{mn}" type="mesh" mesh="{mn}" rgba="{rgba}" contype="0" conaffinity="0" '
                         f'group="0"/>')
            names.append((mn, n, it.owner, False))
    return assets, geoms, names


def pocket_walls(name: str, cx: float, cy: float, z_floor: float) -> list[str]:
    """The walls of one carrier pocket (hotel R9 and transport pod R10, as drawn): 1.5 mm clearance per side,
    1.5 mm deep, the long walls cut by the finger reliefs (|x| < 15 mm). Carrier long axis along x; mm in, MJCF out."""
    H = rob.HOTEL.H
    hx, hy = H["carrier_l"] / 2 + H["clear"], H["carrier_w"] / 2 + H["clear"]
    hz, rx = H["pocket_depth"] / 2, H["relief_x"] / 2
    boxes = [(f"{name}_end_p", (hx + 1.0, 0.0), (1.0, hy + 2.0)), (f"{name}_end_n", (-hx - 1.0, 0.0), (1.0, hy + 2.0))]
    for sy, ty in ((1.0, "p"), (-1.0, "n")):
        for sx, tx in ((1.0, "p"), (-1.0, "n")):
            boxes.append((f"{name}_side_{ty}{tx}", (sx * (rx + hx) / 2, sy * (hy + 1.0)), ((hx - rx) / 2, 1.0)))
    return [f'<geom name="{n}" type="box" pos="{RM.fmt(np.array([cx + x, cy + y, z_floor + hz]) * SC)}" '
            f'size="{RM.fmt(np.array([a, b, hz]) * SC)}" contype="8" conaffinity="8" friction="0.6 0.01 0.001" '
            f'rgba="0.6 0.64 0.68 0" group="3"/>' for n, (x, y), (a, b) in boxes]


def build_model(cell, robot, plan, out_dir: Path = BUILD) -> dict:
    """Write cell.xml and its meshes; return the name map."""
    out_dir.mkdir(parents=True, exist_ok=True)
    mesh_dir = out_dir
    r_assets, r_body, info = RM.robot_xml(rob, robot, mesh_dir)
    e_assets, e_geoms, e_names = env_geoms(cell, mesh_dir)
    sts = cell.sts
    gro, mec = sts["growth"], sts["mechanical"]
    tray_boxes = [b for b in gro.boxes if b.name in ("loadlock_tray", "pads_growth")]
    lines = []
    A = lines.append
    # growth load-lock tray: slides +y into the enclosure by tray_protrusion; carrier support = its pads
    A('<body name="growth_tray" pos="0 0 0">')
    A(f'  <joint name="tray" type="slide" axis="0 1 0" range="0 {P["tray_protrusion"] * SC:.4f}" damping="200"/>')
    A('  <inertial pos="0 0 0" mass="2" diaginertia="0.01 0.01 0.01"/>')
    for b in tray_boxes:
        c, s = (np.array(b.lo) + np.array(b.hi)) / 2 * SC, (np.array(b.hi) - np.array(b.lo)) / 2 * SC
        bits = 'contype="8" conaffinity="8"' if b.name == "pads_growth" else 'contype="0" conaffinity="0"'
        A(f'  <geom name="{b.name}" type="box" pos="{RM.fmt(c)}" size="{RM.fmt(s)}" rgba="0.75 0.75 0.75 1" {bits} '
          f'friction="0.6 0.01 0.001"/>')
    A('</body>')
    # at-line shuttle: the seat group slides -y to the test position
    sh = cell.shuttle
    A('<body name="shuttle" pos="0 0 0">')
    A(f'  <joint name="shuttle" type="slide" axis="0 -1 0" range="0 {sh["travel"] * SC:.4f}" damping="200"/>')
    A('  <inertial pos="0 0 0" mass="1.5" diaginertia="0.01 0.01 0.01"/>')
    for n, m in sh["moving"].items():
        mn = f"sh_{n}"
        RM.write_mesh(m, mesh_dir / f"{mn}.stl", 6000)
        e_assets.append(f'<mesh name="{mn}" file="{mn}.stl" inertia="shell"/>')
        bits = 'contype="8" conaffinity="8"' if n == "seat_pads" else 'contype="0" conaffinity="0"'
        A(f'  <geom name="{mn}" type="mesh" mesh="{mn}" rgba="0.55 0.6 0.66 1" {bits} friction="0.6 0.01 0.001"/>')
    A('</body>')
    # carrier supports: hotel pocket floors (fresh and archive) as boxes at the pocket floor
    for tag, ij in (("fresh", cell.hotel_fresh), ("archive", cell.hotel_archive)):
        x, y = rob.hotel_pocket(ij)
        z = P["bench_h"] + rob.HOTEL.carrier_floor_z()
        A(f'<geom name="hotel_floor_{tag}" type="box" pos="{RM.fmt(np.array([x, y, z - 2.0]) * SC)}" '
          f'size="{RM.fmt(np.array([31.0, 16.0, 2.0]) * SC)}" rgba="0.6 0.64 0.68 0" contype="8" conaffinity="8" '
          f'friction="0.6 0.01 0.001" group="3"/>')
        lines.extend(pocket_walls(f"hotel_{tag}", x, y, z))
    # visuals only: the hotel's other carriers and its lid closed (flat over the pockets)
    import trimesh
    cars = []
    for i in range(rob.HOTEL.H["nx"]):
        for j in range(rob.HOTEL.H["ny"]):
            if (i, j) in (cell.hotel_fresh, cell.hotel_archive):
                continue
            x, y = rob.hotel_pocket((i, j))
            cars.append(cell.parts_tm["carrier"].copy().apply_translation((x, y, P["bench_h"] + rob.HOTEL.carrier_floor_z())))
    RM.write_mesh(trimesh.util.concatenate(cars), mesh_dir / "hotel_cars.stl", 20000)
    e_assets.append('<mesh name="hotel_cars" file="hotel_cars.stl" inertia="shell"/>')
    A('<geom name="hotel_cars" type="mesh" mesh="hotel_cars" rgba="0.97 0.86 0.44 1" contype="0" conaffinity="0"/>')
    Hh = rob.HOTEL.H
    zl = P["bench_h"] + Hh["t"] + 1.5 + 2.0 + Hh["lid_t"] / 2
    A(f'<geom name="hotel_lid" type="box" pos="{RM.fmt(np.array([P["hotel_x"], P["hotel_y"], zl]) * SC)}" '
      f'size="{RM.fmt(np.array([Hh["lx"] / 2, Hh["ly"] / 2, Hh["lid_t"] / 2]) * SC)}" rgba="0.84 0.92 0.97 0.45" '
      f'contype="0" conaffinity="0"/>')
    # the carrier (fused quartz 60 x 30 x 3, 12 g) with its contact geometry as drawn (cad/parts/carrier): the plate,
    # and a 90 deg V-notch 3 mm deep in each long edge at x = 0. The fingers' V-inserts seat in the notches, which
    # centers the carrier along its length and keeps it square (as on the real part); friction holds it vertically.
    c0 = plan.samples[0].carrier_tf
    car_pos = c0[:3, 3] + np.array([0, 0, P["carrier_t"] / 2])
    A(f'<body name="carrier" pos="{RM.fmt(car_pos * SC)}">')
    A('  <freejoint name="carrier"/>')
    A(f'  <inertial pos="0 0 0" mass="{P["carrier_mass"]}" diaginertia="{RM.box_inertia(P["carrier_mass"], (0.06, 0.03, 0.003))}"/>')
    hl, hw, ht, nd = 30.0, 15.0, P["carrier_t"] / 2, 3.0
    phys = ('friction="0.6 0.01 0.001" condim="4" solref="0.004 1" solimp="0.95 0.99 0.0005" rgba="0.8 0.9 1 0" '
            'group="3"')
    A(f'  <geom name="carrier_core" type="box" size="{RM.fmt(np.array([hl, hw - nd, ht]) * SC)}" contype="12" '
      f'conaffinity="12" {phys}/>')
    for sy in (-1.0, 1.0):
        for sx in (-1.0, 1.0):
            tag = f'{"n" if sy < 0 else "p"}{"n" if sx < 0 else "p"}'
            c = np.array([sx * (nd + hl) / 2, sy * (hw - nd / 2), 0.0])
            A(f'  <geom name="carrier_edge_{tag}" type="box" pos="{RM.fmt(c * SC)}" '
              f'size="{RM.fmt(np.array([(hl - nd) / 2, nd / 2, ht]) * SC)}" contype="12" conaffinity="12" {phys}/>')
            # the notch flank from the apex (0, 12) to the edge (3, 15): a 2 mm slab of the plate behind it
            d = np.array([sx, sy, 0.0]) / math.sqrt(2)
            n_in = np.array([sx, -sy, 0.0]) / math.sqrt(2)
            L = nd * math.sqrt(2)
            c = np.array([0.0, sy * (hw - nd), 0.0]) + d * L / 2 + n_in * 1.0
            A(f'  <geom name="carrier_flank_{tag}" type="box" pos="{RM.fmt(c * SC)}" '
              f'size="{RM.fmt(np.array([L / 2, 1.0, ht]) * SC)}" xyaxes="{RM.fmt(d)} {RM.fmt(n_in)}" contype="4" '
              f'conaffinity="4" {phys}/>')
    A(f'  <geom name="carrier_vis" type="box" size="{RM.fmt(np.array([30.0, 15.0, 1.5]) * SC)}" contype="0" '
      f'conaffinity="0" rgba="0.86 0.93 0.98 0.85"/>')
    # a 25 mm coupon in the carrier's 1 mm pocket and, from S2 on, the forest grown on it (1.5 mm, to scale)
    A(f'  <geom name="coupon" type="box" pos="0 0 {(1.5 - 1.0 + 0.25) * SC:.5f}" '
      f'size="{RM.fmt(np.array([12.5, 12.5, 0.25]) * SC)}" contype="0" conaffinity="0" rgba="0.50 0.55 0.58 1"/>')
    A(f'  <geom name="forest" type="box" pos="0 0 {(1.5 - 0.5 + 0.75) * SC:.5f}" '
      f'size="{RM.fmt(np.array([12.0, 12.0, 0.75]) * SC)}" contype="0" conaffinity="0" rgba="0.07 0.07 0.07 1"/>')
    A('</body>')
    # pod pocket floor on the robot (the robot body is built by robot_mjcf; add a support geom to the mir250 body)
    pod_k = 1
    px, py = rob.POD.pockets()[pod_k]
    pod_floor = np.array([rob.POD.POD_XY[0] + px, rob.POD.POD_XY[1] + py, P["deck_top_z"] + rob.HOTEL.carrier_floor_z() - 2.0])
    r_body = r_body.replace('<site name="robot_center"',
                            f'<geom name="pod_floor" type="box" pos="{RM.fmt(pod_floor * SC)}" '
                            f'size="{RM.fmt(np.array([31.0, 16.0, 2.0]) * SC)}" contype="8" conaffinity="8" '
                            f'friction="0.6 0.01 0.001" rgba="0 0 0 0" group="3"/>\n  <site name="robot_center"', 1)
    walls = pocket_walls("pod", pod_floor[0], pod_floor[1], pod_floor[2] + 2.0)
    r_body = r_body.replace('<site name="robot_center"', "\n  ".join(walls) + '\n  <site name="robot_center"', 1)
    # robot clearance geoms: no contacts in the dynamics (measured with mj_geomDistance instead)
    r_body = r_body.replace('contype="1" conaffinity="2" margin="0.06" gap="0.06"', 'contype="0" conaffinity="0"')
    # cameras for the renders
    cams = []
    for c in cell.cameras:
        pass
    xml = f"""<mujoco model="cnt-robot-cell">
  <compiler meshdir="." angle="degree" autolimits="true"/>
  <option timestep="0.001" integrator="implicitfast" cone="elliptic" impratio="10" gravity="0 0 -9.81"/>
  <size memory="400M"/>
  <visual>
    <global offwidth="1920" offheight="1080" fovy="40"/>
    <quality shadowsize="4096" offsamples="4"/>
    <headlight ambient="0.42 0.42 0.42" diffuse="0.55 0.55 0.55" specular="0.1 0.1 0.1"/>
    <map znear="0.01" zfar="60"/>
  </visual>
  <asset>
    <texture name="sky" type="skybox" builtin="gradient" width="256" height="256" rgb1="1 1 1" rgb2="0.93 0.94 0.95"/>
    <texture name="grid" type="2d" builtin="checker" width="512" height="512" rgb1="0.93 0.93 0.92" rgb2="0.88 0.88 0.87"/>
    <material name="floor" texture="grid" texrepeat="14 10" reflectance="0.05"/>
    {r_assets}
    {chr(10).join(e_assets)}
  </asset>
  <worldbody>
    <light name="sun" pos="3.5 1.5 6" dir="0 0.3 -1" diffuse="0.5 0.5 0.5" castshadow="true"/>
    <geom name="floor" type="plane" size="{P['room_x'] * SC} {P['room_y'] * SC} 0.05" pos="{P['room_x'] * SC / 2} {P['room_y'] * SC / 2} 0" material="floor" contype="8" conaffinity="8"/>
    {chr(10).join(e_geoms)}
    {chr(10).join(lines)}
    {r_body}
  </worldbody>
  <actuator>
    {RM.actuators_xml()}
    <position name="a_tray" joint="tray" kp="20000" kv="400" forcerange="-500 500"/>
    <position name="a_shuttle" joint="shuttle" kp="20000" kv="400" forcerange="-500 500"/>
  </actuator>
</mujoco>
"""
    (out_dir / "cell.xml").write_text(xml)
    return dict(xml=out_dir / "cell.xml", env_names=e_names, robot_info=info)


def targets(plan, robot):
    """Per-sample targets: base x, y (m), yaw (rad), six joints (rad), fingers (m), tray (m), shuttle (m)."""
    F = rob.FING.F
    g0 = rob.Robot.stroke(P["grip_gap"])
    rows = []
    for s in plan.samples:
        x, y, h = s.base
        fing = (rob.Robot.stroke(s.opening) - g0) * SC
        if s.opening <= P["grip_gap"] + 1e-6:
            fing -= 1.2 * SC     # squeeze 1.2 mm past the carrier's notches: 24 N per finger with kp 20 kN/m
        rows.append([x * SC, y * SC, math.radians(h), *s.q, fing, fing, (1 - s.tray) * P["tray_protrusion"] * SC,
                     (1 - s.shuttle) * C["shuttle_offset"] * SC])
    return np.array(rows)


def unwrap_targets(X):
    X = X.copy()
    X[:, 2] = np.unwrap(X[:, 2])
    return X


def simulate(model_path: Path, plan, robot, record_hz=30, clear_hz=10, log=print, only_seqs=None,
             skip_env=()) -> dict:
    import mujoco
    t0 = time.time()
    m = mujoco.MjModel.from_xml_path(str(model_path))
    d = mujoco.MjData(m)
    log(f"MuJoCo model: {m.ngeom} geoms, {m.nmesh} meshes, {m.nbody} bodies, {m.nu} actuators, {m.njnt} joints "
        f"({time.time() - t0:.0f} s to load)")
    jn = ["base_x", "base_y", "base_yaw"] + RM.LIMITS["names"] + ["finger_0_slide", "finger_1_slide", "tray", "shuttle"]
    qadr = [m.jnt_qposadr[m.joint(n).id] for n in jn]
    vadr = [m.jnt_dofadr[m.joint(n).id] for n in jn]
    act = ["a_base_x", "a_base_y", "a_base_yaw"] + [f"a_{n}" for n in RM.LIMITS["names"]] + \
          ["a_finger_0", "a_finger_1", "a_tray", "a_shuttle"]
    aid = [m.actuator(n).id for n in act]
    X = unwrap_targets(targets(plan, robot))
    tt = np.array([s.t for s in plan.samples])
    V = np.gradient(X, tt, axis=0)
    # initial state on the plan
    for k, a in enumerate(qadr):
        d.qpos[a] = X[0, k]
    mujoco.mj_forward(m, d)
    # geoms for the clearance queries
    robot_g = [g for g in range(m.ngeom) if m.body(m.geom_bodyid[g]).name in
               ("mir250", "ur_base", "shoulder", "upperarm", "forearm", "wrist1", "wrist2", "wrist3", "tool",
                "finger_0", "finger_1") and m.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH
               and not m.geom(g).name.startswith("pod_lid")]
    env_g = [g for g in range(m.ngeom) if (m.geom(g).name.startswith("e") or m.geom(g).name in NAMED)
             and m.geom_bodyid[g] == 0 and m.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH
             and m.geom(g).name != "exit_door_leaf_open" and m.geom(g).name not in skip_env]
    names = {g: m.geom(g).name for g in robot_g + env_g}
    carrier_b = m.body("carrier").id
    tcp_site = m.site("tcp").id
    steps_per = max(1, int(round(C["dt"] / m.opt.timestep)))
    rec, clr = [], []
    rec_every = max(1, int(round(1.0 / record_hz / m.opt.timestep)))
    clr_every = max(1, int(round(1.0 / clear_hz / m.opt.timestep)))
    track_err = np.zeros(len(jn))
    max_torque = np.zeros(6)
    slip = []
    place_dev = []          # (t, mm, seq, where): set-down carrier against the plan's pose
    fromto = np.zeros(6)
    from plan import carrier_world
    cell_ = getattr(plan, "cell", None)
    n_steps = 0
    car_rel0 = None
    t_release = -1e9        # plan time the carrier last left the fingers
    last = len(plan.samples) - 1
    if only_seqs:
        last = max(i for i, s in enumerate(plan.samples) if s.seq in only_seqs)
    t_log = time.time()
    for i in range(last):
        if time.time() - t_log > 60:
            t_log = time.time()
            log(f"  MuJoCo: sample {i} of {last}, sim t = {d.time:.1f} s ({time.time() - t0:.0f} s wall)")
        for k in range(steps_per):
            u = (k + 1) / steps_per
            xt = X[i] + (X[i + 1] - X[i]) * u
            vt = V[i] + (V[i + 1] - V[i]) * u
            # PD with velocity feedforward: position servo target plus the feedforward folded in as a lead
            for j, a in enumerate(aid):
                kp = m.actuator_gainprm[a, 0]
                kv = -m.actuator_biasprm[a, 2]
                d.ctrl[a] = xt[j] + (kv / kp) * vt[j] if kp > 0 else xt[j]
            mujoco.mj_step(m, d)
            n_steps += 1
            if n_steps % rec_every == 0:
                rec.append((d.time, d.qpos.copy()))
            if n_steps % clr_every == 0:
                best = (1e9, None, None)
                for g1 in robot_g:
                    p1, r1 = d.geom_xpos[g1], m.geom_rbound[g1]
                    for g2 in env_g:
                        if np.linalg.norm(d.geom_xpos[g2] - p1) - r1 - m.geom_rbound[g2] > 0.1:
                            continue
                        dist = mujoco.mj_geomDistance(m, d, g1, g2, 0.1, fromto)
                        if dist < best[0]:
                            best = (dist, g1, g2)
                clr.append((d.time, best[0], names.get(best[1]), names.get(best[2]), plan.samples[i].seq))
        e = np.abs(np.array([d.qpos[a] for a in qadr]) - X[i + 1])
        track_err = np.maximum(track_err, e)
        max_torque = np.maximum(max_torque, np.abs(d.actuator_force[aid[3:9]]))
        s = plan.samples[i + 1]
        if s.carrier == "hand" and s.phase != "grip":
            # slip: the carrier's drift in the hand's frame from the end of the grip to the release
            tcp = d.site_xpos[tcp_site].copy()
            rel = d.xpos[carrier_b] - tcp
            R = d.site_xmat[tcp_site].reshape(3, 3)
            rel_t = R.T @ rel
            if car_rel0 is None:
                car_rel0 = rel_t
            slip.append((s.t, float(np.linalg.norm(rel_t - car_rel0) * 1000.0), s.seq))
        elif s.carrier == "hand":
            pass
        else:
            if car_rel0 is not None or (i > 0 and plan.samples[i].carrier == "hand"):
                t_release = s.t
            car_rel0 = None
            if cell_ is not None and (i % 10 == 0 or i == len(plan.samples) - 2):
                M = carrier_world(s, cell_)
                want = (M @ np.array([0, 0, P["carrier_t"] / 2, 1.0]))[:3] * SC
                dv = (d.xpos[carrier_b] - want) * 1000.0
                # in the pocket's axes (the carrier's long axis along x): the pod turns with the base
                yaw = math.radians(s.base[2]) if s.carrier == "pod" else 0.0
                dx = math.cos(yaw) * dv[0] + math.sin(yaw) * dv[1]
                dy = -math.sin(yaw) * dv[0] + math.cos(yaw) * dv[1]
                place_dev.append((s.t, float(np.linalg.norm(dv)), s.seq, s.carrier, float(dx), float(dy),
                                  float(dv[2]), s.t - t_release))
    log(f"simulated {d.time:.1f} s in {n_steps} steps ({time.time() - t0:.0f} s wall)")
    return dict(model=m, data=d, rec=rec, clr=clr, track_err=track_err, max_torque=max_torque, slip=slip,
                place_dev=place_dev, joint_names=jn, X=X, t=tt, wall_s=time.time() - t0, version=mujoco.__version__)

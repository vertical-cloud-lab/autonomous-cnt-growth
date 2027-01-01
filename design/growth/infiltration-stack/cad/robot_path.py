#!/usr/bin/env python3
"""The robot's path to the shared lock's lid and to the stacked infiltration tube, from one parking spot (issue 119).

Calculation from CAD, nothing built. Agent-proposed.

Rob's sketch (issue 119, 2027-01-01) planned the arm as capsules among boxes and said what it left out: "enclosure walls
and doors, camera, gas lines, ducts, and the robot's own camera and cables." This check puts them in. It uses ping A's
mobile manipulator unchanged (design/robotics/cad/model.py: UR12e-1300 on the MiR250 with the ER-FLEX top module, the
Robotiq Hand-E on its coupling, the fingers and the RealSense D405 on its bracket), with the growth carrier's numbers
from design/growth/options/robot_check_c.py (44 x 32 x 1.6 mm, holding gap 26.58 mm, arriving gap 36 mm), as the
sputter module's check does (design/substrate/sputter-module/fit/reach.py, whose replay this follows). Added here:
- the robot's own cables: the D405's USB-C lead from its +x side and the Hand-E's lead from its coupling, each drawn
  as a 12 mm (USB) or 10 mm (Hand-E) tube with its bend, from the tool to the wrist 2 link, moving with the tool;
- every part of model.py's stack in the state the robot meets it (the hood's walls, top, front door, port shutter
  and its actuator, the 4 in. exhaust duct, the gas line and exhaust hose, the drawer, the frame posts), option C's
  growth side with the side camera, its bracket, lens and backlight, the shared lock's open lid and fork (envelope,
  CONCEPT.md), and a placeholder growth enclosure: front face y = -345 (option C's), east wall x = 672 (between the
  inner gate and the lock, CONCEPT.md), roof under the hood.

One parking spot (heading +x, the arm over the lock's front): the script scans arm-base positions, keeps those where
every via at both targets solves within ping A's reach limit (shoulder to wrist at most 95 % of the upper arm plus
forearm, 1,125 mm), and replays both visits at the one with the most clearance: stow -> hub -> approach -> place or pick
-> back -> stow, measuring every robot part against every fixed part (ping A's 1.5 mm threshold). At the lid the robot
picks from the lift's fork (the carrier raised 21 mm above the top flange); at the upper tube it places on the drawer's
sled, 90 mm outside the hood's +x wall, approaching level from the front 40 mm above the carrier and going straight down.

    /tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/robot_path.py                  # the result
    /tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/robot_path.py --plant-fault    # must FAIL
    /tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/robot_path.py --d-out 76.2     # Rob's 3 in.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

os.environ["CNT_VENDOR_CAD"] = "off"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
ROBOT = ROOT / "design" / "robotics" / "cad" / "model.py"
sys.path.insert(0, str(ROOT / "design" / "robotics" / "cad"))
_spec = importlib.util.spec_from_file_location("robot_model_a", ROBOT)
R = importlib.util.module_from_spec(_spec)
sys.modules["robot_model_a"] = R
_spec.loader.exec_module(R)
MESH_CACHE = Path(os.environ.get("ROBOT_MESH_CACHE", "/tmp/robot-mesh-cache"))   # open meshes, not cad/vendor-cache
for _lib, _sub in ((R.UR, "universal-robots/ur12e-1300"), (R.MIR, "mobile-industrial-robots/mir250"),
                   (R.D405, "intel-realsense/82635dsd405")):
    _lib.CACHE = MESH_CACHE / _sub
sys.path.insert(0, str(HERE))
import model as S  # noqa: E402

TAG = "Calculation from CAD, nothing built. Agent-proposed."
CARRIER = dict(carrier_l=44.0, carrier_w=32.0, carrier_t=1.6, grip_gap=26.58, open_gap=36.0)   # robot_check_c.py
CARR_PART = dict(l=44.0, w=32.0, t=1.6, pocket=15.6, pocket_depth=0.3, code=6.0, code_x=16.0)
HW_LIMITS = np.radians([360, 360, 180, 360, 360, 360])       # UR12e-1300 tech sheet
ARM_L = 612.7 + 571.55                                        # UR12e upper arm + forearm (UR's kinematics)
FZ = -S.FLOOR_Z                                               # option C's z to height above the floor
STOW_PARTS = ("mir250_base", "top_module", "transport_pod")


def cable_meshes():
    """The robot's own leads in the model tool frame: the D405's USB-C from its +x side (camera_bracket's note) and the
    Hand-E's lead from its coupling, each a chain of cylinders to the wrist 2 link (agent-proposed routing)."""
    import trimesh

    def chain(pts, r):
        ms = []
        for a, b in zip(pts[:-1], pts[1:]):
            ms.append(trimesh.creation.cylinder(radius=r, segment=np.array([a, b]), sections=12))
            ms.append(trimesh.creation.icosphere(subdivisions=1, radius=r).apply_translation(b))
        return trimesh.util.concatenate(ms)
    cam = R.BRKT.B
    yc = cam["cam_y"]
    zc = cam["cam_back_z"] + cam["cam_d"] / 2
    usb = chain([(cam["cam_w"] / 2, yc, zc), (cam["cam_w"] / 2 + 14, yc, zc - 10), (36.0, yc - 6, -15.0),
                 (30.0, 30.0, -70.0), (0.0, 20.0, -140.0)], 6.0)
    hande = chain([(-38.0, 0.0, 6.0), (-46.0, 0.0, -10.0), (-44.0, -8.0, -60.0), (0.0, -20.0, -140.0)], 5.0)
    t = R.FLANGE_TO_TOOL @ R.HANDE_IN_FLANGE
    return {"cable_usb": usb.apply_transform(t), "cable_hande": hande.apply_transform(t)}


def posed(robot, cables, t_robot, q, opening, in_hand):
    m = robot.posed(t_robot, q, opening, in_hand)
    fr = robot.arm.frames(q, R.arm_base_tf(t_robot))
    t0 = fr[-1] @ robot.arm.t_tool0
    for k, c in cables.items():
        m[k] = c.copy().apply_transform(t0)
    return m


def to_tm(shape, tol=0.8):
    import trimesh
    ms = []
    for s in shape.vals() if hasattr(shape, "vals") else [shape]:
        vs, fs = s.tessellate(tol, 0.5)
        if fs:
            ms.append(trimesh.Trimesh(np.array([(v.x, v.y, v.z + FZ) for v in vs]), np.array(fs), process=False))
    return trimesh.util.concatenate(ms) if len(ms) > 1 else ms[0]


def enclosure_boxes(p) -> dict:
    """Placeholder growth enclosure for the robot check (the growth task owns it): front face on option C's plane
    y = -345 from the floor to under the hood's floor, east wall at x = 672 (CONCEPT.md: between the inner gate and
    the lock) from the deck to the same roof, 3 mm sheet. The stack's hood sits on its own floor above that roof."""
    import trimesh
    L = S.layout(p)

    def bx(x0, x1, y0, y1, z0, z1):
        m = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
        m.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 + FZ))
        return m
    zr = L["z_beam0"] - 5.0
    return {"growth_encl_face": bx(-900.0, 672.0, -348.0, -345.0, S.FLOOR_Z, zr),
            "growth_encl_east": bx(672.0, 675.0, -348.0, 400.0, S.FLOOR_Z + 766.6, zr),
            "growth_encl_roof": bx(-900.0, 672.0, -348.0, -50.0, zr - 3.0, zr)}


def env_for(p, state: str, payload: tuple) -> dict:
    P = S.build(p, state)
    env = {}
    for k, v in P.items():
        if v["bom"] is None or k in payload:
            continue
        env[k] = to_tm(v["shape"], 1.0 if k.startswith(("c_furnace", "up_furnace")) else 0.6)
    env.update(enclosure_boxes(p))
    return env


def vias_for(p, target: str):
    """Carrier bottom-face positions (height above the floor) at each via, and the yaw: (hub, approach, hand)."""
    L = S.layout(p)
    c = S.M.P0
    if target == "lid":
        xl = S.M.x_positions(c)["x_ll"]
        h = (xl, 0.0, p.carrier_at_lid_z + FZ)
        return [(xl, -300.0, h[2] + 250.0), (xl, 0.0, h[2] + 160.0), h], 0.0
    zc = L["z_u"] + c.carrier_top_z - c.carrier_t + FZ       # carrier bottom on the sled at the hand-off
    h = (L["x_load"], L["y_u"], zc)
    # from 200 mm further out than the hand-off (+x, away from the hood) and 250 mm in front of the tube, in along -x,
    # then along +y at 40 mm over the sled (the drawer's slide and actuator are behind the tube), then straight down
    return [(L["x_load"] + 200.0, L["y_u"] - 250.0, zc + 40.0), (L["x_load"], L["y_u"] - 250.0, zc + 40.0),
            (L["x_load"], L["y_u"], zc + 40.0), h], 0.0


def q_rotated(dock, via) -> np.ndarray:
    """The stowed arm turned on its base joint toward a via (the short way from the stow's pi), so the arm turns folded
    before it unfolds: at the stow the upper arm points along the base's world angle q0 - pi (ping A's STOW_Q)."""
    xa = dock[0] + R.P["arm_mount_x"] * math.cos(math.radians(dock[2]))
    ya = dock[1] + R.P["arm_mount_x"] * math.sin(math.radians(dock[2]))
    phi = math.atan2(via[1] - ya, via[0] - xa)
    q0 = (phi + math.pi - math.radians(dock[2])) % (2 * math.pi)
    q = np.array(R.STOW_Q)
    q[0] = q0
    return q


BRANCH_SEEDS = [np.array([a, b, c, d, e, 0.0]) for a in np.arange(-2 * math.pi + 0.4, 2 * math.pi, math.pi / 3)
                for b in (-0.5, -1.3, -2.1, -2.7) for c in (-2.0, -0.9, 0.9, 2.0) for d in (-1.57, -3.0)
                for e in (-1.57, 1.57)]


def branches(arm, t_arm, target) -> list:
    """Every distinct IK solution (UR branches: shoulder, elbow, wrist) for one TCP pose."""
    sols = []
    for s0 in BRANCH_SEEDS:
        q, pe, re_ = arm.ik(target, t_arm, [s0])
        if pe > 0.05 or re_ > 0.05:
            continue
        if any(np.allclose(np.mod(q + math.pi, 2 * math.pi), np.mod(o + math.pi, 2 * math.pi), atol=0.02) for o in sols):
            continue
        sols.append(q)
    return sols


def solve_vias(arm, dock, vias, yaw, clearance=None):
    """IK at the vias. The hand-off's branch is chosen first: elbow 300 mm or more above the shoulder (so the elbow
    stays over the robot, not beside the hood), reach within the limit, then the most single-pose clearance
    (`clearance(q)`, mm); its base joint is wrapped to within half a turn of the stow's, and the approach and hub are
    solved backward from it so all three vias stay on that branch."""
    t_arm = R.arm_base_tf(R.robot_base_tf(dock))
    sh = arm.frames(np.zeros(6), t_arm)[2][:3, 3]

    def info(q):
        fr = arm.frames(q, t_arm)
        return float(np.linalg.norm(fr[4][:3, 3] - fr[2][:3, 3])) / ARM_L, float(fr[3][2, 3] - sh[2])
    sols = branches(arm, t_arm, R.grip_target(vias[-1], yaw))
    ok = [q for q in sols if info(q)[1] >= 300.0 and info(q)[0] <= 0.95] or sols
    qh = max(ok, key=clearance) if clearance else max(ok, key=lambda q: info(q)[1])
    qh = np.array(qh)
    while qh[0] - math.pi > math.pi and qh[0] - 2 * math.pi >= -2 * math.pi:
        qh[0] -= 2 * math.pi
    while qh[0] - math.pi < -math.pi and qh[0] + 2 * math.pi <= 2 * math.pi:
        qh[0] += 2 * math.pi
    # track the straight lines back from the hand-off to the hub in 5 mm steps, so every via is on the hand-off's
    # branch (solving each via on its own can land on another branch 200 mm away); a via's error is the worst step
    def rec(v, q, pe, re_, st_max):
        st, el = info(q)
        return dict(via=[round(x, 1) for x in v], pos_err_mm=pe, rot_err_deg=re_, wrist_dist_mm=st * ARM_L,
                    stretch=st, stretch_path=max(st, st_max), elbow_above_shoulder_mm=el, q=q,
                    margin_deg=float(np.degrees(np.min(HW_LIMITS - np.abs(q)))))
    q, pe, re_ = arm.ik(R.grip_target(vias[-1], yaw), t_arm, [qh])
    out = [rec(vias[-1], q, pe, re_, 0.0)]
    for a_, b_ in zip(vias[:0:-1], vias[-2::-1]):
        n = max(2, int(math.dist(a_, b_) / 5.0))
        wpe, wre, wst = 0.0, 0.0, 0.0
        for i in range(1, n + 1):
            pt = tuple(x + (y - x) * i / n for x, y in zip(a_, b_))
            q, pe, re_ = arm.ik(R.grip_target(pt, yaw), t_arm, [q])
            wpe, wre, wst = max(wpe, pe), max(wre, re_), max(wst, info(q)[0])
        out.append(rec(b_, q, wpe, wre, wst))
    return list(reversed(out))


def replay(robot, cables, env_cm, dock, vias, yaw, recs, grip_open, payload_mesh, env_ns=None):
    """Frames stow -> hub -> approach -> hand -> release/grip -> approach -> hub -> stow, and the closest approaches.
    `env_ns` is the scene without the carrier's support (the lift's fork or the sled): the carrier in the hand is
    checked against it while it goes straight down onto or up off that support (down, release, grip, up)."""
    import trimesh
    arm = robot.arm
    t_robot = R.robot_base_tf(dock)
    t_arm = R.arm_base_tf(t_robot)
    g, o = CARRIER["grip_gap"], CARRIER["open_gap"]
    frames, errs = [], []
    q0 = np.array(R.STOW_Q)
    qh = recs[0]["q"]
    place = grip_open == "place"          # place: carrier in hand on the way in; pick: on the way out

    def movel(q, a, b, n, op, hand, ph):
        for i in range(1, n + 1):
            u = 0.5 - 0.5 * math.cos(math.pi * i / n)
            pt = tuple(a_ + (b_ - a_) * u for a_, b_ in zip(a, b))
            q, pe, re_ = arm.ik(R.grip_target(pt, yaw), t_arm, [q])
            errs.append((pe, re_))
            frames.append((q.copy(), op, hand, ph))
        return q
    # stow -> upright ("candle": upper arm and forearm vertical over the shoulder) -> turn on the base joint, upright
    # -> lower into the hub's shape in the vertical plane toward the target; the same way back
    cs = np.array([q0[0], -math.pi / 2, 0.0, -math.pi / 2, q0[4], q0[5]])
    ch = cs.copy()
    ch[0] = qh[0]
    legs_in = [(q0, cs), (cs, ch), (ch, np.array(qh))]
    for a_, b_ in legs_in:
        for i in range(1, 13):
            u = 0.5 - 0.5 * math.cos(math.pi * i / 12)
            frames.append((a_ + (b_ - a_) * u, g if place else o, place, "stow to hub"))
    q = qh
    for a_, b_ in zip(vias[:-2], vias[1:-1]):      # straight lines through the vias, the last one down
        q = movel(q, a_, b_, 12, g if place else o, place, "to approach")
    q = movel(q, vias[-2], vias[-1], 10, g if place else o, place, "down")
    for i in range(1, 7):
        op = g + (o - g) * i / 6 if place else o + (g - o) * i / 6
        frames.append((q.copy(), op, (not place) and i == 6, "release" if place else "grip"))
    q = movel(q, vias[-1], vias[-2], 10, o if place else g, not place, "up")
    for a_, b_ in zip(vias[-2:0:-1], vias[-3::-1]):
        q = movel(q, a_, b_, 12, o if place else g, not place, "back to hub")
    for a_, b_ in [(np.array(q), ch), (ch, cs), (cs, q0)]:
        for i in range(1, 13):
            u = 0.5 - 0.5 * math.cos(math.pi * i / 12)
            frames.append((a_ + (b_ - a_) * u, o if place else g, not place, "hub to stow"))
    placed = trimesh.collision.CollisionManager()
    placed.add_object("carrier at the station", payload_mesh)
    sm = trimesh.collision.CollisionManager()
    base = robot.posed(t_robot, q0, o, False)
    for n in ("top_module", "transport_pod"):
        sm.add_object(n, base[n])
    cmin, smin, jm = {}, {}, 1e9
    bpairs = []
    for n in STOW_PARTS:
        d, oo = env_cm.min_distance_single(base[n], return_name=True)
        bpairs.append(dict(robot_part=n, nearest=oo, mm=round(float(d), 1)))
    for i, (qq, op, hand, ph) in enumerate(frames):
        jm = min(jm, float(np.degrees(np.min(HW_LIMITS - np.abs(qq)))))
        ms = posed(robot, cables, t_robot, qq, op, hand)
        # the carrier in the hand going straight down onto its support (or up off it) closes that gap on purpose;
        # its sideways moves ("to approach", "back to hub") are checked against the support like everything else
        seated = ph in ("down", "up", "release", "grip")
        for n, m in ms.items():
            if n in STOW_PARTS:
                continue
            if n == "carrier" and seated and env_ns is not None:
                d, other = env_ns.min_distance_single(m, return_name=True)
            else:
                d, other = env_cm.min_distance_single(m, return_name=True)
            key = (n, other)
            if key not in cmin or d < cmin[key][0]:
                cmin[key] = (float(d), i, ph)
            if n in ("arm_upperarm", "arm_forearm", "arm_wrist1", "arm_wrist2", "arm_wrist3", "gripper", "camera",
                     "bracket", "finger_0", "finger_1", "carrier", "cable_usb", "cable_hande"):
                ds, os_ = sm.min_distance_single(m, return_name=True)
                k2 = (n, "self: " + os_)
                if k2 not in smin or ds < smin[k2][0]:
                    smin[k2] = (float(ds), i, ph)
        # the carrier at the station (before a pick, after a place) must be cleared by the hand
        at_station = (not hand) and ph not in ("release", "grip")
        if at_station and ph in ("down", "up", "to approach", "back to hub"):
            for n in ("finger_0", "finger_1", "gripper", "camera", "bracket", "cable_usb", "cable_hande"):
                d = placed.min_distance_single(ms[n])
                key = (n, "carrier at the station")
                if key not in cmin or d < cmin[key][0]:
                    cmin[key] = (float(d), i, ph)
    fork = sorted(((d, n, o_, i, ph) for (n, o_), (d, i, ph) in cmin.items() if o_ == "lock_fork"))
    pairs = sorted(((d, n, o_, i, ph) for (n, o_), (d, i, ph) in cmin.items() if o_ != "lock_fork"))
    spairs = sorted(((d, n, o_, i, ph) for (n, o_), (d, i, ph) in smin.items()))
    return dict(frames=frames, pairs=[dict(robot_part=n, nearest=o_, mm=round(d, 1), frame=i, phase=ph)
                                      for d, n, o_, i, ph in pairs[:14]],
                fork=[dict(robot_part=n, nearest=o_, mm=round(d, 1), phase=ph) for d, n, o_, i, ph in fork[:3]],
                bpairs=bpairs, spairs=[dict(robot_part=n, nearest=o_, mm=round(d, 1), phase=ph)
                                       for d, n, o_, i, ph in spairs[:3]],
                joint_min_deg=jm, line_err=(max(e[0] for e in errs), max(e[1] for e in errs)))


def main() -> int:
    import trimesh
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plant-fault", action="store_true", help="hood +x wall 45 mm further out (over the gripper's path)")
    ap.add_argument("--d-out", type=float, default=S.P0.d_out, help="carrier center past the cap's face when open, mm")
    ap.add_argument("--dock", type=float, nargs=2, default=None, help="arm base x y (option C frame), skips the scan")
    a = ap.parse_args()
    t0 = time.time()
    p = S.P0
    flags = []
    if a.plant_fault:
        p = replace(p, hood_gap_x=p.hood_gap_x + 45.0)
        flags.append("--plant-fault")
    if abs(a.d_out - S.P0.d_out) > 1e-9:
        p = replace(p, d_out=a.d_out)
        flags.append(f"--d-out {a.d_out:g}")
    if a.dock:
        flags.append(f"--dock {a.dock[0]:g} {a.dock[1]:g}")
    variant = " ".join(flags)
    for k, v in CARRIER.items():
        R.P[k] = v
    R.CARR.C.update(CARR_PART)
    arm = R.Arm("ur12e")
    parts_tm = {k: R.to_trimesh(v) for k, v in R.cq_parts().items()}
    robot = R.Robot(arm, parts_tm)
    cables = cable_meshes()
    thr = R.P["contact_threshold"]
    lim = 0.95
    targets = {}
    for tgt, state, payload in (("lid", "park", ("lock_carrier",)), ("upper tube", "load", ("up_carrier", "up_coupon"))):
        env = env_for(p, state, payload)
        cm = trimesh.collision.CollisionManager()
        for n, m in env.items():
            cm.add_object(n, m)
        ns = trimesh.collision.CollisionManager()
        sup = "lock_fork" if tgt == "lid" else "up_sled"
        for n, m in env.items():
            if n != sup:
                ns.add_object(n, m)
        P = S.build(p, state)
        pay = to_tm(P[payload[0]]["shape"], 0.3)
        targets[tgt] = dict(env=env, cm=cm, ns=ns, support=sup, payload=pay,
                            vias=vias_for(p, "lid" if tgt == "lid" else "tube"))
    print(f"environments built, {time.time() - t0:.0f} s", flush=True)
    # ---- dock scan: heading +x (robot body toward +x, away from the stack); arm base = robot center - 247 mm in x.
    # Each candidate gets the IK at every via and the full replay at both targets (both wrist yaws); the result is the
    # candidate with the most clearance among those that reach.
    ax = R.P["arm_mount_x"]
    cands = [tuple(a.dock)] if a.dock else [(x, y) for y in (-600.0, -650.0) for x in (950.0, 1000.0)]
    prev = OUT / "robot_path.json"
    if variant and not a.dock and prev.exists() and "result" in json.loads(prev.read_text()):
        cands = [tuple(json.loads(prev.read_text())["result"]["arm_base"])]   # variants: the result's parking spot

    def clear(dock, T, q):
        ms = posed(robot, cables, R.robot_base_tf(dock), q, CARRIER["grip_gap"], True)
        return min(T["ns"].min_distance_single(m) for n, m in ms.items() if n not in STOW_PARTS)

    def run_yaw(dock, tgt, T, wy, recs=None):
        vias, yaw = T["vias"]
        if recs is None:
            recs = solve_vias(arm, dock, vias, yaw + wy, lambda q: clear(dock, T, q))
        rp = replay(robot, cables, T["cm"], dock, vias, yaw + wy, recs, "pick" if tgt == "lid" else "place",
                    T["payload"], T["ns"])
        dmin = min([x["mm"] for x in rp["pairs"]] + [x["mm"] for x in rp["bpairs"]])
        reach = all(r["pos_err_mm"] < 0.1 and r["rot_err_deg"] < 0.1 and r["stretch_path"] <= lim for r in recs) \
            and rp["line_err"][0] < 0.1 and rp["line_err"][1] < 0.1
        return (reach, dmin, recs, rp)

    def evaluate(dock):
        """Both wrist yaws are solved at the vias; the one with more single-pose clearance there is replayed (the
        other yaw is replayed only at the chosen spot, for the report)."""
        out = {}
        for tgt, T in targets.items():
            vias, yaw = T["vias"]
            sol = {}
            for wy in (0.0, 180.0):
                recs = solve_vias(arm, dock, vias, yaw + wy, lambda q: clear(dock, T, q))
                sol[wy] = (min(clear(dock, T, r["q"]) for r in recs), recs)
            wy = max(sol, key=lambda k: sol[k][0])
            out[tgt] = (wy, {wy: run_yaw(dock, tgt, T, wy, sol[wy][1]), 180.0 - wy: None})
        return out

    scan, evals = [], {}
    for xa, ya in cands:
        dock = (xa - ax, ya, 0.0)
        ev = evaluate(dock)
        evals[(xa, ya)] = (dock, ev)
        row = dict(arm_base=(xa, ya), dock=dock)
        for tgt, (wy, runs) in ev.items():
            reach, dmin, recs, rp = runs[wy]
            row[tgt] = dict(reach=reach, min_mm=round(dmin, 1), stretch_max=max(r["stretch_path"] for r in recs),
                            stretch_hand=recs[-1]["stretch"], closest=f"{rp['pairs'][0]['robot_part']} to "
                                                                      f"{rp['pairs'][0]['nearest']}")
        row["ok"] = all(row[t]["reach"] and row[t]["min_mm"] >= thr for t in targets)
        row["min_mm"] = min(row[t]["min_mm"] for t in targets)
        scan.append(row)
        print(f"arm base ({xa:.0f}, {ya:.0f}): lid {row['lid']['min_mm']} mm ({row['lid']['closest']}), stretch "
              f"{100 * row['lid']['stretch_max']:.1f} %; tube {row['upper tube']['min_mm']} mm "
              f"({row['upper tube']['closest']}), stretch {100 * row['upper tube']['stretch_max']:.1f} %", flush=True)
    reach_rows = [r for r in scan if all(r[t]["reach"] for t in targets)] or scan
    pick = max(reach_rows, key=lambda r: r["min_mm"])
    dock, ev = evals[tuple(pick["arm_base"])]
    res = dict(generated_by="design/growth/infiltration-stack/cad/robot_path.py" + (f" {variant}" if variant else ""),
               tag=TAG, generated_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), flags=variant,
               role=("fault" if a.plant_fault else "variant") if variant else "result",
               robot_model="design/robotics/cad/model.py (unchanged)", carrier=CARRIER, d_out=p.d_out,
               arm_base=pick["arm_base"], dock=[round(v, 1) for v in dock], scan=scan,
               reach_limit_stretch=lim, threshold_mm=thr, targets={},
               inputs_sha256={n: hashlib.sha256(f.read_bytes()).hexdigest() for n, f in
                              (("robot_path.py", Path(__file__)), ("model.py", HERE / "model.py"),
                               ("robotics cad/model.py", ROBOT), ("model_c.py", S.MODEL_C))})
    ok_all = True
    for tgt, (wy, runs) in ev.items():
        reach_ok, dmin, recs, rp = runs[wy]
        joint_ok = min(r["margin_deg"] for r in recs) > 0 and rp["joint_min_deg"] > 0
        motion_ok = dmin >= thr
        self_ok = min(x["mm"] for x in rp["spairs"]) >= thr
        ok = reach_ok and joint_ok and motion_ok and self_ok
        ok_all &= ok
        oth = runs[180.0 - wy] or run_yaw(dock, tgt, targets[tgt], 180.0 - wy)
        res["targets"][tgt] = dict(
            ok=ok, reach_ok=reach_ok, joint_ok=joint_ok, motion_ok=motion_ok, self_ok=self_ok, wrist_yaw_deg=wy,
            min_mm=round(dmin, 1), closest=rp["pairs"], closest_base=rp["bpairs"], closest_self=rp["spairs"],
            fork=rp["fork"],
            other_yaw=dict(wrist_yaw_deg=180.0 - wy, min_mm=round(oth[1], 1), closest=oth[3]["pairs"][:2]),
            vias=[dict(via=r["via"], pos_err_mm=round(r["pos_err_mm"], 4), rot_err_deg=round(r["rot_err_deg"], 4),
                       shoulder_to_wrist_mm=round(r["wrist_dist_mm"], 1), stretch_pct=round(100 * r["stretch"], 1),
                       stretch_path_pct=round(100 * r["stretch_path"], 1),
                       joint_margin_deg=round(r["margin_deg"], 1)) for r in recs],
            q_hand_deg=[round(math.degrees(v), 2) for v in recs[-1]["q"]],
            q_approach_deg=[round(math.degrees(v), 2) for v in recs[1]["q"]],
            frames=len(rp["frames"]), joint_min_deg=round(rp["joint_min_deg"], 1),
            line_err=[round(v, 4) for v in rp["line_err"]])
        print(f"{tgt}: {'pass' if ok else 'FAIL'}; closest {dmin:.1f} mm ({rp['pairs'][0]['robot_part']} to "
              f"{rp['pairs'][0]['nearest']}, {rp['pairs'][0]['phase']}); stretch at the hand "
              f"{100 * recs[-1]['stretch']:.1f} %, worst via {100 * max(r['stretch'] for r in recs):.1f} %", flush=True)
    res["ok"] = bool(ok_all)
    res["seconds"] = round(time.time() - t0)
    OUT.mkdir(exist_ok=True)
    path = OUT / "robot_path.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    if variant:
        old.setdefault("variants", {})[variant] = res
        doc = old
    else:
        doc = dict(result=res, variants=old.get("variants", {}))
    path.write_text(json.dumps(doc, indent=1, default=float) + "\n")
    if "result" in doc:
        (OUT / "robot_path.md").write_text(render_md(doc))
    print(json.dumps(dict(ok=res["ok"], arm_base=res["arm_base"], seconds=res["seconds"])))
    if a.plant_fault:
        return 0 if not res["ok"] else 1
    return 0 if res["ok"] else 1


def _pf(b):
    return "pass" if b else "FAIL"


def render_md(doc: dict) -> str:
    r = doc["result"]
    md = ["# The robot at the shared lock's lid and the stacked infiltration tube (ping A's model)", "", f"**{TAG}**", "",
          "Commands (repo root; the first writes the result, the others add a line under Variants):", "", "```",
          "/tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/robot_path.py",
          "/tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/robot_path.py --plant-fault",
          "/tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/robot_path.py --d-out 76.2", "```", "",
          f"Generated {r['generated_utc']} ({r['seconds']} s); `design/robotics/cad/model.py` and option C's model "
          "read, not edited; option C's frame (x along the growth gas flow, y from the robot's side -y to the rear), "
          "heights above the floor. Robot: UR12e-1300 on the MiR250 (ER-FLEX top module), Hand-E, fingers, D405 on its "
          "bracket, plus the D405's USB-C lead and the Hand-E's lead (drawn here). Growth carrier "
          f"{r['carrier']}. Reach limit: shoulder to wrist at most {100 * r['reach_limit_stretch']:.0f} % of the upper arm "
          f"plus forearm ({ARM_L:.0f} mm), as ping A's check; motion threshold {r['threshold_mm']} mm.", "",
          f"**One parking spot:** arm base at x = {r['arm_base'][0]:.0f}, y = {r['arm_base'][1]:.0f} (robot center "
          f"{r['dock'][:2]}, heading +x, the body toward the lock and away from the stack).", "",
          "| Target | Result | Closest approach | Stretch at the hand-off | Worst via | Wrist yaw |", "|---|---|---|---|---|---|"]
    for tgt, t in r["targets"].items():
        c = t["closest"][0]
        md.append(f"| {tgt} | {_pf(t['ok'])} | {t['min_mm']} mm ({c['robot_part']} to {c['nearest']}, {c['phase']}) | "
                  f"{t['vias'][-1]['stretch_pct']} % ({t['vias'][-1]['shoulder_to_wrist_mm']:.0f} mm) | "
                  f"{max(v['stretch_pct'] for v in t['vias'])} % | {t['wrist_yaw_deg']:.0f} |")
    md += ["", f"**Overall: {_pf(r['ok'])}.**", ""]
    for tgt, t in r["targets"].items():
        md += [f"## {tgt.capitalize()}", "",
               f"Reach {_pf(t['reach_ok'])}, joints {_pf(t['joint_ok'])} (nearest limit {t['joint_min_deg']} deg in the "
               f"replay), motion {_pf(t['motion_ok'])}, self-clearance {_pf(t['self_ok'])}; {t['frames']} frames; "
               f"straight-line error {t['line_err'][0]} mm, {t['line_err'][1]} deg. The other wrist yaw "
               f"({t['other_yaw']['wrist_yaw_deg']:.0f}) gets {t['other_yaw']['min_mm']} mm ("
               + ", ".join(f"{x['robot_part']} to {x['nearest']}" for x in t['other_yaw']['closest']) + ")."
               + (f" Fingers to the lift's prongs: {t['fork'][0]['mm']} mm in this folder's envelope of the fork "
                  "(CONCEPT.md), not judged here: the shared lock's own fit owns that check "
                  "(design/substrate/shared-lock/fit/out/reach_lid.md, 1.8 mm with its fork)." if t.get("fork") else "")
               + " Closest pairs include the hand-off's own parts: the fingers closing on the carrier and the carrier "
               "setting onto its support come within a few mm by design.", "",
               "| Robot part | Nearest | mm | Phase |", "|---|---|---|---|"]
        for x in t["closest"][:14]:
            md.append(f"| {x['robot_part']} | {x['nearest']} | {x['mm']} | {x['phase']} |")
        for x in t["closest_base"]:
            md.append(f"| {x['robot_part']} (docked) | {x['nearest']} | {x['mm']} | stowed |")
        for x in t["closest_self"][:1]:
            md.append(f"| {x['robot_part']} | {x['nearest']} | {x['mm']} | {x['phase']} |")
        md += ["", "| Via (carrier bottom, mm) | Position error (mm) | Rotation error (deg) | Shoulder to wrist (mm) | "
               "Stretch | Nearest joint limit (deg) |", "|---|---|---|---|---|---|"]
        for v in t["vias"]:
            md.append(f"| {v['via']} | {v['pos_err_mm']} | {v['rot_err_deg']} | {v['shoulder_to_wrist_mm']} | "
                      f"{v['stretch_pct']} % | {v['joint_margin_deg']} |")
        md.append("")
    md += ["## Parking spots tried (arm base, option C frame; full replay at each)", "",
           "| Arm base x, y | Pass | Lid: closest (mm), worst stretch | Upper tube: closest (mm), worst stretch |",
           "|---|---|---|---|"]
    for s in r["scan"]:
        md.append(f"| {s['arm_base'][0]:.0f}, {s['arm_base'][1]:.0f} | {'yes' if s['ok'] else 'no'} | "
                  f"{s['lid']['min_mm']} ({s['lid']['closest']}), {100 * s['lid']['stretch_max']:.1f} % | "
                  f"{s['upper tube']['min_mm']} ({s['upper tube']['closest']}), "
                  f"{100 * s['upper tube']['stretch_max']:.1f} % |")
    md += ["", "## Variants", ""]
    for k, v in doc.get("variants", {}).items():
        role = "planted fault, must FAIL" if v["role"] == "fault" else "variant"
        s = (f"- `robot_path.py {k}` ({role}; {v['generated_utc'][:16]}Z): **{_pf(v['ok'])}**"
             + ("" if v["role"] != "fault" else (" (as it must)" if not v["ok"] else " (the check is blind to it)")) + "; ")
        s += "; ".join(f"{tgt} {_pf(t['ok'])} (reach {_pf(t['reach_ok'])}, motion {_pf(t['motion_ok'])}), closest "
                       f"{t['min_mm']} mm ({t['closest'][0]['robot_part']} to {t['closest'][0]['nearest']}), stretch "
                       f"at the hand {t['vias'][-1]['stretch_pct']} %, worst via "
                       f"{max(x['stretch_pct'] for x in t['vias'])} % "
                       f"({max(x['shoulder_to_wrist_mm'] for x in t['vias']):.0f} of {v['reach_limit_stretch'] * ARM_L:.0f} mm)"
                       for tgt, t in v["targets"].items())
        if k.startswith("--dock 856.2 -935"):
            s += (". This is the lab plan's growth dock (docking axis 590 mm in front of option C's face line, "
                  "design/substrate/shared-lock/fit/reach_lid.py)")
        md.append(s + ".")
    if not doc.get("variants"):
        md.append("(none run)")
    md += ["", "## What the check includes and leaves out", "",
           "- Included: the hood's walls, top, front door, port shutter and its actuator, exhaust duct, gas line, "
           "fixed exhaust line, drawer (slide, actuator, cap, rod, sled), frame posts and beams; option C's furnaces, "
           "tube, lock, tube arm, side camera, lens, backlight and a drawn camera bracket; the shared lock's open lid, "
           "actuator and fork (envelope from CONCEPT.md); a placeholder growth enclosure (face y = -345, east wall "
           "x = 672); the robot's D405 and its USB-C lead, and the Hand-E's lead.",
           "- Stretch is shoulder to wrist over the UR12e's 1,184 mm (upper arm plus forearm); the limit is 95 %, "
           "1,125 mm, as ping A's model and the shared lock's fit use.",
           "- Left out: the balance visit between the lid and the tube (a separate dock), the robot's route between "
           "docks, the room's walls, people, the sputter module (behind the lock, +y), the lock's pump and gauge tree "
           "below the deck, and cable slack beyond the drawn 6 and 5 mm radius tubes.", ""]
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())

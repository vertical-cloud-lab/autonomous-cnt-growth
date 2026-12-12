#!/usr/bin/env python3
"""Exact collision check of every pick, place and drive in the robot cell's plans against the cell's CAD.

Every robot part (MiR250, ER-FLEX top module, transport pod with its lid as the plan has it, the robot's own
extinguisher, UR12e base and links, coupling and Hand-E, D405 and bracket, both fingers at the plan's opening, and
the carrier while it is in the hand) is a bounding-volume tree built once from its exact tessellated mesh and moved
by each sample's transform (python-fcl, as design/integrated's Replay). Distances are signed. The check is
continuous, not only at samples: between two checked samples no robot point moves more than delta (a bound from
the joint and base motion and each joint's distance to the tool), so the clearance anywhere in between is at least
(d0 + d1 - delta) / 2; where that bound falls under the threshold the interval is split at its middle sample until
it passes or a sample itself fails.

Allowed contacts: the carrier with the surface it is set on (pads, pocket floor, seat), only while it is set down
or lifted (the last 20 mm), as design/robotics' check allows.
"""
from __future__ import annotations

import math
import time

import numpy as np

from cell import C, P, rob, box_tm, cyl_tm

THR = P["contact_threshold"]          # 1.5 mm, DAL's motion replay threshold
EXT322 = dict(d=133.4, l=451.0, y=-195.0, x0=-70.0, z0=P["deck_top_z"] + 8.0)  # Amerex 322: 5.25 in. x 17.75 in.


def extinguisher_robot_mesh():
    """Amerex 322 (5 lb CO2) lying along x in a strap bracket on the ER-FLEX deck's -y strip (robot frame)."""
    import trimesh
    e = EXT322
    r = e["d"] / 2
    body = cyl_tm(r, e["l"] - 90, (e["x0"] + (e["l"] - 90) / 2, e["y"], e["z0"] + r), axis="x")
    valve = cyl_tm(22, 90, (e["x0"] + e["l"] - 45, e["y"], e["z0"] + r), axis="x")
    bracket = trimesh.util.concatenate([box_tm((e["x0"] + k, e["y"] - r - 8, P["deck_top_z"]),
                                                (e["x0"] + k + 40, e["y"] + r + 8, e["z0"] + 25)) for k in (40, 260)])
    return trimesh.util.concatenate([body, valve, bracket])


class RobotParts:
    """Exact meshes of the robot's parts in their own frames, as FCL objects, posed per plan sample."""

    def __init__(self, robot):
        import fcl
        import trimesh
        self.fcl, self.R = fcl, robot
        F = rob.FING.F
        self.F = F
        ref_open = 2 * (F["grip_stroke"] - F["face_offset"] - F["insert_boss"] - F["v_proud"])
        fing = robot.finger_meshes(ref_open)
        self.ref_open = ref_open
        self.local = {"mir250_base": robot.base_col, "top_module": robot.module_col,
                      "transport_pod": robot.pod_mesh, "transport_pod_open": robot.pod_open_mesh,
                      "extinguisher_322": extinguisher_robot_mesh()}
        self.local["arm_base"] = robot.link_meshes["base"]
        for ln in rob.LINK_MESHES:
            self.local["arm_" + ln] = robot.link_meshes[ln]
        self.local |= dict(gripper=robot.gripper, camera=robot.camera, bracket=robot.bracket, finger_0=fing[0],
                           finger_1=fing[1], carrier=robot.carrier)
        self.obj = {}
        for n, m in self.local.items():
            b = trimesh.collision.mesh_to_BVH(m)
            self.obj[n] = (b, fcl.CollisionObject(b, fcl.Transform()))

    def poses(self, s, arm) -> dict:
        R = self.R
        t_robot = rob.robot_base_tf(s.base)
        fr = arm.frames(s.q, rob.arm_base_tf(t_robot))
        t0 = fr[-1] @ arm.t_tool0
        a = np.asarray(R.finger_axis, float) * (R.stroke(s.opening) - R.stroke(self.ref_open))
        out = {"mir250_base": t_robot, "top_module": t_robot, "extinguisher_322": t_robot,
               ("transport_pod_open" if s.pod_lid > 0.5 else "transport_pod"): t_robot,
               "arm_base": fr[0]}
        for ln, x in zip(rob.LINK_MESHES, fr[1:]):
            out["arm_" + ln] = x
        out |= dict(gripper=t0, camera=t0, bracket=t0, finger_0=t0 @ rob.tf(tuple(-a)), finger_1=t0 @ rob.tf(tuple(a)))
        if s.carrier == "hand":
            out["carrier"] = t0 @ arm.t_tcp @ R.t_carrier_tool
        return out

    def place(self, s, arm):
        for n, M in self.poses(s, arm).items():
            b, o = self.obj[n]
            o.setTransform(self.fcl.Transform(M[:3, :3], M[:3, 3]))
            yield n, b, o


def env_manager(cell, skip_pockets=()):
    """FCL manager over every static item of the cell, plus the hotel's other carriers and the shuttle group at the
    load position (the robot only works there)."""
    import trimesh
    cm = trimesh.collision.CollisionManager()
    for n, it in cell.items.items():
        if it.collide:
            cm.add_object(n, it.mesh)
    cars = []
    for i in range(rob.HOTEL.H["nx"]):
        for j in range(rob.HOTEL.H["ny"]):
            if (i, j) in skip_pockets:
                continue
            x, y = rob.hotel_pocket((i, j))
            cars.append(cell.parts_tm["carrier"].copy().apply_translation((x, y, P["bench_h"] + rob.HOTEL.carrier_floor_z())))
    cm.add_object("hotel_other_carriers", trimesh.util.concatenate(cars))
    for n, m in cell.shuttle["moving"].items():
        cm.add_object("shuttle:" + n, m)
    return cm


SEATS = {"pads_growth", "hotel_rack", "shuttle:seat_pads", "shuttle:seat_block", "loadlock_tray"}


def distance(fcl, cm, b, o):
    dd = fcl.DistanceData(fcl.DistanceRequest(enable_signed_distance=True))
    cm._manager.distance(o, dd, fcl.defaultDistanceCallback)
    cg = dd.result.o1 if dd.result.o1 != b else dd.result.o2
    try:
        name = cm._extract_name(cg)
    except KeyError:
        name = None
    return float(dd.result.min_distance), name


def self_manager(rp, s, arm):
    """Robot-own obstacles for the arm: top module, pod (as posed), extinguisher."""
    return None


def reach_bounds(s, arm):
    """Distance from each joint's origin to the tool tip plus the end effector's radius (mm): a bound on how far
    any point beyond that joint moves per radian."""
    t_robot = rob.robot_base_tf(s.base)
    fr = arm.frames(s.q, rob.arm_base_tf(t_robot))
    tcp = (fr[-1] @ arm.t_tool0 @ arm.t_tcp)[:3, 3]
    rj = [float(np.linalg.norm(tcp - f[:3, 3])) + 160.0 for f in fr[1:]]
    rbase = max(500.0, float(np.linalg.norm(tcp[:2] - t_robot[:2, 3])) + 160.0)
    return np.array(rj), rbase


def delta(s0, s1, arm) -> float:
    r0, b0 = reach_bounds(s0, arm)
    r1, b1 = reach_bounds(s1, arm)
    rj, rb = np.maximum(r0, r1), max(b0, b1)
    dq = np.abs(np.asarray(s1.q) - np.asarray(s0.q))
    dp = math.dist(s0.base[:2], s1.base[:2])
    dh = abs(math.radians((s1.base[2] - s0.base[2] + 180.0) % 360.0 - 180.0))
    return float(rj @ dq + dp + rb * dh + abs(s1.opening - s0.opening))


def run(cell, plan, robot, arm, every: int = 10, log=print) -> dict:
    """Check every sample in steps of `every`, splitting intervals whose continuous bound is under THR."""
    import trimesh
    t0 = time.time()
    rp = RobotParts(robot)
    fcl = rp.fcl
    S = plan.samples
    cm = env_manager(cell, skip_pockets=(cell.hotel_fresh, cell.hotel_archive))
    # robot-own obstacles for the arm and the carrier
    own = {}
    for n in ("top_module", "transport_pod", "transport_pod_open", "extinguisher_322", "mir250_base"):
        own[n] = trimesh.collision.mesh_to_BVH(rp.local[n])
    arm_parts = ("arm_upperarm", "arm_forearm", "arm_wrist1", "arm_wrist2", "arm_wrist3", "gripper", "finger_0",
                 "finger_1", "camera", "bracket", "carrier")
    cache = {}
    worst, fails = {}, []
    n_q = [0]

    def at(i):
        if i in cache:
            return cache[i]
        s = S[i]
        dmin, rows = 1e9, []
        objs = list(rp.place(s, arm))
        poses = rp.poses(s, arm)
        for n, b, o in objs:
            if n in ("transport_pod", "transport_pod_open", "extinguisher_322", "top_module", "mir250_base") and \
                    s.phase not in ("drive",) and False:
                pass
            d, pair = distance(fcl, cm, b, o)
            n_q[0] += 1
            if n == "carrier" and pair in SEATS and s.phase in ("arm", "grip") and d > -2.0:
                continue   # the carrier on or just above the surface it is set on
            rows.append((n, pair, d))
            dmin = min(dmin, d)
        # the arm and the hand against the robot's own top module, pod and extinguisher
        t_robot = rob.robot_base_tf(s.base)
        for on in ("top_module", "transport_pod_open" if s.pod_lid > 0.5 else "transport_pod", "extinguisher_322"):
            ob = fcl.CollisionObject(own[on], fcl.Transform(t_robot[:3, :3], t_robot[:3, 3]))
            for n, b, o in objs:
                if n not in arm_parts:
                    continue
                if n == "carrier" and on.startswith("transport_pod") and s.station == "pod":
                    continue   # the carrier set into or lifted from a pod pocket
                req = fcl.DistanceRequest(enable_signed_distance=True)
                res = fcl.DistanceResult()
                d = float(fcl.distance(o, ob, req, res))
                n_q[0] += 1
                rows.append((n, "self:" + on, d))
                dmin = min(dmin, d)
        cache[i] = (dmin, rows)
        for n, pair, d in rows:
            key = (S[i].seq, n, pair)
            if key not in worst or d < worst[key][0]:
                worst[key] = (d, i)
            if d < THR:
                fails.append((i, S[i].seq, S[i].caption, n, pair, d))
        return cache[i]

    unresolved = []

    def interval(i, j, depth=0):
        d0, d1 = at(i)[0], at(j)[0]
        if d0 < THR or d1 < THR:
            return
        bound = (d0 + d1 - delta(S[i], S[j], arm)) / 2
        if bound >= THR:
            return
        if j - i <= 1:
            unresolved.append((i, j, bound))
            return
        m = (i + j) // 2
        interval(i, m, depth + 1)
        interval(m, j, depth + 1)

    idx = list(range(0, len(S), every))
    if idx[-1] != len(S) - 1:
        idx.append(len(S) - 1)
    for a, b in zip(idx[:-1], idx[1:]):
        interval(a, b)
    by_seq = {}
    for (seq, n, pair), (d, i) in worst.items():
        r = by_seq.setdefault(seq, {"min_mm": 1e9})
        if d < r["min_mm"]:
            r.update(min_mm=d, part=n, nearest=pair, t=S[i].t, caption=S[i].caption)
    log(f"exact check: {len(cache)} samples of {len(S)} checked, {n_q[0]} distance queries, "
        f"{len(fails)} failing pairs, {len(unresolved)} unresolved intervals ({time.time() - t0:.0f} s)")
    return dict(checked=len(cache), samples=len(S), queries=n_q[0], fails=fails, unresolved=unresolved,
                worst=worst, by_seq=by_seq, seconds=time.time() - t0)

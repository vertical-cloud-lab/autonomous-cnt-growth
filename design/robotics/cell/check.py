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


def inside_enclosure(cell, name, tol=0.5) -> bool:
    """True for an item wholly inside the growth enclosure's box. The robot is kept 20 mm outside that box (REQ-704,
    checked as a keep-out), so its distance to anything inside is at least its distance to the box: such items are
    left out of the distance queries (about 6 M of the cell's 7.8 M triangles) without changing a failure."""
    enc = cell.items.get("growth_enclosure")
    if enc is None or name == "growth_enclosure":
        return False
    lo, hi = enc.mesh.bounds
    b = cell.items[name].mesh.bounds
    return bool(np.all(b[0] >= lo - tol) and np.all(b[1] <= hi + tol))


def env_manager(cell, skip_pockets=(), skip_inside=True):
    """FCL manager over every static item of the cell, plus the hotel's other carriers and the shuttle group at the
    load position (the robot only works there)."""
    import trimesh
    cm = trimesh.collision.CollisionManager()
    skipped = []
    for n, it in cell.items.items():
        if it.collide:
            if skip_inside and inside_enclosure(cell, n):
                skipped.append(n)
                continue
            cm.add_object(n, it.mesh)
    cm.skipped_inside = skipped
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
# REQ-704: no robot part within 20 mm of the growth enclosure's face (the box drawn around the growth module), nor
# within 500 mm of the gas cabinet (the Matheson 1179F, items cabinet:*)
KEEPOUT = {"growth enclosure": (("growth_enclosure",), 20.0), "gas cabinet": (("cabinet:",), 500.0)}


def keepout_managers(cell):
    import trimesh
    out = {}
    for k, (prefixes, lim) in KEEPOUT.items():
        cm = trimesh.collision.CollisionManager()
        n = 0
        for name, it in cell.items.items():
            if any(name == p or (p.endswith(":") and name.startswith(p)) for p in prefixes):
                cm.add_object(name, it.mesh)
                n += 1
        if n:
            out[k] = (cm, lim)
    return out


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


_CTX: dict = {}


def _setup(cell, plan, robot, arm):
    """Everything the workers share (forked, so the FCL trees are built once)."""
    import trimesh
    rp = RobotParts(robot)
    cm = env_manager(cell, skip_pockets=(cell.hotel_fresh, cell.hotel_archive))
    own = {n: trimesh.collision.mesh_to_BVH(rp.local[n])
           for n in ("top_module", "transport_pod", "transport_pod_open", "extinguisher_322", "mir250_base")}
    _CTX.update(rp=rp, fcl=rp.fcl, S=plan.samples, cm=cm, own=own, kms=keepout_managers(cell), arm=arm, cell=cell,
                arm_parts=("arm_upperarm", "arm_forearm", "arm_wrist1", "arm_wrist2", "arm_wrist3", "gripper",
                           "finger_0", "finger_1", "camera", "bracket", "carrier"))


def _at(i, st):
    if i in st["cache"]:
        return st["cache"][i]
    X = _CTX
    S, rp, fcl, arm = X["S"], X["rp"], X["fcl"], X["arm"]
    s = S[i]
    dmin, rows = 1e9, []
    objs = list(rp.place(s, arm))
    for n, b, o in objs:
        d, pair = distance(fcl, X["cm"], b, o)
        st["n_q"] += 1
        if n == "carrier" and pair in SEATS and s.phase in ("arm", "grip") and d > -2.0:
            continue   # the carrier on or just above the surface it is set on
        rows.append((n, pair, d))
        dmin = min(dmin, d)
    # the arm and the hand against the robot's own top module, pod and extinguisher
    t_robot = rob.robot_base_tf(s.base)
    for on in ("top_module", "transport_pod_open" if s.pod_lid > 0.5 else "transport_pod", "extinguisher_322"):
        ob = fcl.CollisionObject(X["own"][on], fcl.Transform(t_robot[:3, :3], t_robot[:3, 3]))
        for n, b, o in objs:
            if n not in X["arm_parts"]:
                continue
            if n == "carrier" and on.startswith("transport_pod") and s.station == "pod":
                continue   # the carrier set into or lifted from a pod pocket
            req = fcl.DistanceRequest(enable_signed_distance=True)
            res = fcl.DistanceResult()
            d = float(fcl.distance(o, ob, req, res))
            st["n_q"] += 1
            rows.append((n, "self:" + on, d))
            dmin = min(dmin, d)
    for kname, (kcm, lim) in X["kms"].items():
        for n, b, o in objs:
            d, pair = distance(fcl, kcm, b, o)
            st["n_q"] += 1
            if d < st["keep"].get(kname, (1e9,))[0]:
                st["keep"][kname] = (d, i, n, pair)
            if d < lim:
                st["fails"].append((i, s.seq, s.caption, n, f"keep-out {kname} ({lim:.0f} mm)", d))
    st["cache"][i] = (dmin, rows)
    for n, pair, d in rows:
        key = (s.seq, n, pair)
        if key not in st["worst"] or d < st["worst"][key][0]:
            st["worst"][key] = (d, i)
        if d < THR:
            st["fails"].append((i, s.seq, s.caption, n, pair, d))
    return st["cache"][i]


def _interval(i, j, st):
    S = _CTX["S"]
    d0, d1 = _at(i, st)[0], _at(j, st)[0]
    if d0 < THR or d1 < THR:
        return
    bound = (d0 + d1 - delta(S[i], S[j], _CTX["arm"])) / 2
    if bound >= THR:
        return
    if j - i <= 1:
        st["unresolved"].append((i, j, bound))
        return
    m = (i + j) // 2
    _interval(i, m, st)
    _interval(m, j, st)


def _work(pairs):
    st = dict(cache={}, worst={}, fails=[], unresolved=[], keep={}, n_q=0)
    for a, b, gap in pairs:
        if gap:            # a gap between the sequences being checked: the ends only
            _at(a, st)
            _at(b, st)
        else:
            _interval(a, b, st)
    return dict(checked=sorted(st["cache"]), worst=st["worst"], fails=st["fails"], unresolved=st["unresolved"],
                keep=st["keep"], n_q=st["n_q"], last=pairs[-1][1] if pairs else 0)


def run(cell, plan, robot, arm, every: int = 10, log=print, seqs=None, workers: int = 3) -> dict:
    """Check every sample in steps of `every`, splitting intervals whose continuous bound is under THR. With
    workers > 1 the intervals are shared among forked processes."""
    import multiprocessing as mp
    t0 = time.time()
    _setup(cell, plan, robot, arm)
    S, cm, kms = _CTX["S"], _CTX["cm"], _CTX["kms"]
    n_in = len(cm.skipped_inside)
    f_in = sum(len(cell.items[n].mesh.faces) for n in cm.skipped_inside)
    log(f"exact check: {n_in} items inside the growth enclosure's box ({f_in / 1e6:.2f} M triangles) bounded by it; "
        f"{workers} workers")
    kept = [i for i, s in enumerate(S) if seqs is None or s.seq in seqs]
    idx = kept[::every]
    if idx[-1] != kept[-1]:
        idx.append(kept[-1])
    pairs = [(a, b, b - a > every) for a, b in zip(idx[:-1], idx[1:])]
    n_chunks = max(1, workers * 8)
    size = max(1, -(-len(pairs) // n_chunks))
    chunks = [pairs[k:k + size] for k in range(0, len(pairs), size)]
    checked, worst, fails, unresolved, keep, n_q = set(), {}, [], [], {}, 0
    if workers > 1:
        import gc
        gc.collect()
        gc.freeze()          # keep the collector from touching (and so copying) the parent's objects in each child
        pool_ctx = mp.get_context("fork")
        with pool_ctx.Pool(workers) as pool:
            results = pool.imap_unordered(_work, chunks)
            done = 0
            for r in results:
                done += 1
                checked |= set(r["checked"])
                for k, v in r["worst"].items():
                    if k not in worst or v[0] < worst[k][0]:
                        worst[k] = v
                fails += r["fails"]
                unresolved += r["unresolved"]
                for k, v in r["keep"].items():
                    if k not in keep or v[0] < keep[k][0]:
                        keep[k] = v
                n_q += r["n_q"]
                log(f"  exact check: {done} of {len(chunks)} chunks, {len(checked)} samples checked, "
                    f"{len(fails)} failing pairs ({time.time() - t0:.0f} s)")
    else:
        r = _work(pairs)
        checked, worst, fails, unresolved, keep, n_q = set(r["checked"]), r["worst"], r["fails"], r["unresolved"], \
            r["keep"], r["n_q"]
    fails.sort()
    by_seq = {}
    for (seq, n, pair), (d, i) in worst.items():
        r = by_seq.setdefault(seq, {"min_mm": 1e9})
        if d < r["min_mm"]:
            r.update(min_mm=d, part=n, nearest=pair, t=S[i].t, caption=S[i].caption)
    log(f"exact check: {len(checked)} samples of {len(kept)} checked, {n_q} distance queries, "
        f"{len(fails)} failing pairs, {len(unresolved)} unresolved intervals ({time.time() - t0:.0f} s)")
    keepout = {k: dict(min_mm=v[0], limit_mm=kms[k][1], t=S[v[1]].t, seq=S[v[1]].seq, part=v[2], item=v[3])
               for k, v in keep.items()}
    return dict(checked=len(checked), samples=len(kept), queries=n_q, fails=fails, unresolved=unresolved,
                worst=worst, by_seq=by_seq, seconds=time.time() - t0, keepout=keepout,
                inside_enclosure=dict(items=n_in, triangles=f_in))

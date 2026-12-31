#!/usr/bin/env python3
"""The robot at the sputter module's load lock: reach, joint limits and clearance, with ping A's model (issue 119).

Calculation from CAD, nothing built. Agent-proposed.

The same check as the e-beam module's (design/substrate/catalyst-module/fit/reach.py, unchanged), for the sputter
module (design/substrate/sputter-module/cad/model.py, read and not edited, built in the loading pose: sled at its load position,
lid open, gate valve shut, CNT_VENDOR_CAD=off). Ping A's mobile manipulator (design/robotics/cad/model.py: UR12e-1300 on
the MiR250 with the Hand-E and the D405) is loaded unchanged; its carrier and gripper gaps are set to the growth carrier
with the numbers design/growth/options/robot_check_c.py uses at the tube's shelf (44 x 32 x 1.6 mm fused quartz, DEC-201,
two 90 deg V-notches 3 mm deep on the 44 mm sides; holding gap 26.58 mm, arriving gap 36 mm). The robot places one
carrier, turned 90 deg (44 mm along the module's y, 32 mm along x), in the sled's pocket; the fingers close along the
module's x, across the 32 mm side, so the tool yaw is 90 deg plus the wrist yaw tried (0 or 180 deg).

Dock: as the lab fit docks it (fit/fit.py over the e-beam fit): heading along the sled's travel (+x), load lock on
the robot's left, the arm base over the pocket, the robot's docking axis DOCK_GAP = 700 mm from the module's face
(the load lock and gate valve's widest y plus the 40 mm T-slot frame). The script reads fit/out/fit.json and checks
that the lab plan's dock lands on the same pose. It solves the IK at the hub, the approach (160 mm above) and the
place, also with the base at the corners of three times MiR's docking tolerance (+-9 mm, +-1.5 deg), and replays a
place: stow -> hub 300 mm out from the pocket's axis at 1,250 mm (joint move; ping A's DEC-712 hub idea) -> over the
pocket -> straight down -> release -> straight up -> hub -> stow, measuring every robot part's distance to every module
part from the CAD (limit 1.5 mm, ping A's contact threshold), plus the arm and hand to the robot's own top module and
pod. The carrier being placed and its two pieces are left out of the module's parts; the carrier in the hand is not
checked against the sled it is set down on (as the e-beam check skips its tray).

Commands (repo root; a few minutes each):

    systemd-run --user --scope -p MemoryMax=5G -p MemorySwapMax=0 -q env CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python design/substrate/sputter-module/fit/reach.py
    systemd-run --user --scope -p MemoryMax=5G -p MemorySwapMax=0 -q env CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python design/substrate/sputter-module/fit/reach.py --dock-gap 1300 --role fault

The first (no flags) is the result: it writes out/reach.json and out/reach.md. A run with any flag is a variant: it
adds one entry to reach.json's "variants" (keyed by its flags) and one line to reach.md, and leaves the result alone.
--relief-in / --relief-out set the sled's finger reliefs (P["relief"]: drawn from 5 mm inside to 16 mm outside the
carrier's x edges) and --ll-in-y / --ll-in-z the load-lock cavity's width and height (P["ll_in"], drawn 110 and 34), in
memory; model.py is not edited. --role fault marks a planted fault, which must FAIL;
--role was-drawn reruns the first drawing (reliefs 4 and 14, cavity 40 mm tall), which failed and led to the present
sizes. Exit status 1 when any check fails.

(Python 3.12 with CadQuery, trimesh and python-fcl, as for design/robotics/cad/model.py.)
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

os.environ["CNT_VENDOR_CAD"] = "off"          # vendor STEP files are never used here
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
MODEL = ROOT / "design" / "substrate" / "sputter-module" / "cad" / "model.py"
ROBOT = ROOT / "design" / "robotics" / "cad" / "model.py"
RCC = ROOT / "design" / "growth" / "options" / "robot_check_c.py"
FIT_JSON = HERE / "out" / "fit.json"
sys.path.insert(0, str(ROOT / "design" / "robotics" / "cad"))
_spec = importlib.util.spec_from_file_location("robot_model_a", ROBOT)
R = importlib.util.module_from_spec(_spec)
sys.modules["robot_model_a"] = R
_spec.loader.exec_module(R)
# ping A's open meshes (UR's ROS 2 description, DFKI's MiR250, Intel's D405, each at the commit its library part pins)
# are fetched into /tmp, not into cad/vendor-cache/ (the lab's private vendor-CAD clone, which has its own manifest)
MESH_CACHE = Path(os.environ.get("ROBOT_MESH_CACHE", "/tmp/robot-mesh-cache"))
for _lib, _sub in ((R.UR, "universal-robots/ur12e-1300"), (R.MIR, "mobile-industrial-robots/mir250"),
                   (R.D405, "intel-realsense/82635dsd405")):
    _lib.CACHE = MESH_CACHE / _sub

TAG ="Calculation from CAD, nothing built. Agent-proposed."
CMD = ("systemd-run --user --scope -p MemoryMax=5G -p MemorySwapMax=0 -q env CNT_VENDOR_CAD=off "
       "/tmp/cadvenv/bin/python design/substrate/sputter-module/fit/reach.py")
# growth carrier at option C's shelf (robot_check_c.py CARRIER and its CARR.C.update): 44 x 32 x 1.6 mm, V-notches 3 mm
# deep on the 44 mm sides; holding gap = notch-apex width (32 - 2 x 3 = 26) + the 0.58 mm ping A keeps; arriving gap
# 36 mm (2 mm a side outside the carrier's edge). main() checks these against robot_check_c.py's text.
CARRIER = dict(carrier_l=44.0, carrier_w=32.0, carrier_t=1.6, grip_gap=26.58, open_gap=36.0)
CARR_PART = dict(l=44.0, w=32.0, t=1.6, pocket=15.6, pocket_depth=0.3, code=6.0, code_x=16.0)
CARRIER_YAW = 90.0      # model.py: the carrier turned 90 deg, its 44 mm (long) axis along the module's y
DOCK_GAP = 700.0        # fit/fit.py DOCK_GAP: docking axis 700 mm from the load lock's face (clears the SE arms' lane)
POST = 40.0             # catalyst-module/fit/fit.py POST (sputter fit reuses it): T-slot frame 40 mm outside the hardware
APPROACH = 160.0        # ping A's hotel approach height above the hand-off
HUB_Y = -300.0          # hub 300 mm out from the pocket's axis on the robot's side (the e-beam check's HUB_Y)
HUB_Z = 1250.0          # ping A's hub height above the floor (DEC-712)
HW_LIMITS = np.radians([360, 360, 180, 360, 360, 360])   # UR12e-1300 tech sheet (elbow +/-180)
# the module's sizes as first drawn (2026-12-31), before this check: reliefs 4 and 14 mm, cavity 40 mm tall; it failed
# there (the D405 on the -y wall, the open blades 0.45 mm from the relief walls) and model.py now draws 5, 16 and 34
FIRST_DRAWN = dict(relief=(4.0, 14.0), ll_in_z=40.0)
PAYLOAD = ("carrier", "piece_sample", "piece_twin")       # the carrier being placed and its two pieces


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rcc_numbers() -> dict:
    """CARRIER and the CARR.C.update keywords as written in robot_check_c.py (read as text, not imported)."""
    tree = ast.parse(RCC.read_text())
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CARRIER" for t in node.targets):
            out["CARRIER"] = {k.arg: ast.literal_eval(k.value) for k in node.value.keywords}
    car = out.get("CARRIER", {})

    def val(v):           # a literal, or CARRIER["key"]
        if isinstance(v, ast.Subscript) and isinstance(v.value, ast.Name) and v.value.id == "CARRIER":
            return car.get(ast.literal_eval(v.slice))
        return ast.literal_eval(v)
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "update"
                and "CARR" in ast.unparse(node.func)):
            out["CARR_PART"] = {k.arg: val(k.value) for k in node.keywords}
    return out


def load_module():
    spec = importlib.util.spec_from_file_location("sputter_model", MODEL)
    M = importlib.util.module_from_spec(spec)
    sys.modules["sputter_model"] = M
    spec.loader.exec_module(M)
    return M


def mesh_of(shape, tol=0.5):
    """Every solid of a CadQuery shape as one trimesh (the e-beam check's R.to_trimesh reads only the first)."""
    import trimesh
    ms = []
    for s in shape.vals():
        vs, fs = s.tessellate(tol)
        ms.append(trimesh.Trimesh(np.array([(v.x, v.y, v.z) for v in vs]), np.array(fs), process=False))
    return ms[0] if len(ms) == 1 else trimesh.util.concatenate(ms)


def module_meshes(M, r_in, r_out, ll_y=None, ll_z=None):
    """The module's parts in the loading pose as trimeshes in the world (frame lifted to z_center), minus the payload.
    r_in / r_out and ll_y / ll_z override the reliefs (P["relief"]) and the load-lock cavity's width and height
    (P["ll_in"]) in memory."""
    lx, ly, lz = M.V["ll_in"]
    M.V["ll_in"] = (lx, ly if ll_y is None else ll_y, lz if ll_z is None else ll_z)
    M.V["relief"] = (r_in, r_out)
    load, _ = M.sled_positions()
    parts = M.build(sled_x=load, lid_open=True, gate_open=False)
    bb = {k: v["shape"].val().BoundingBox() for k, v in parts.items()}
    env = {}
    for k, v in parts.items():
        if k in PAYLOAD:
            continue
        m = mesh_of(v["shape"], 0.5)
        m.apply_translation((0, 0, M.V["z_center"]))
        env["sput_" + k] = m
    return env, bb, load


def fit_dock() -> dict:
    """The lab plan's sputter dock (fit/out/fit.json, south wall: the module's frame turned 180 deg) in the module's
    frame, to compare with the dock this check computes."""
    if not FIT_JSON.exists():
        return {}
    f = json.loads(FIT_JSON.read_text())
    d = f.get("docks", {}).get("evaporator")
    org = next((n["evap_origin"] for n in f.get("notes", []) if "evap_origin" in n), None)
    if not d or not org:
        return {}
    return dict(dock=[round(-(d[0] - org[0]), 1), round(-(d[1] - org[1]), 1), round((d[2] - 180.0) % 360.0, 1)],
                face_y=f["module"]["face_y"], dock_gap=f["arrangement"]["params"].get("evap_dock_gap"))


def main() -> int:
    import trimesh
    M = load_module()
    relief_drawn, ll_drawn = tuple(M.V["relief"]), tuple(M.V["ll_in"])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dock-gap", type=float, default=DOCK_GAP, help="robot's docking axis from the module's face, mm")
    ap.add_argument("--dock-dx", type=float, default=0.0, help="arm base along x from the pocket (+ toward the arm)")
    ap.add_argument("--hub-y", type=float, default=HUB_Y, help="hub's y in the module's frame, mm")
    ap.add_argument("--hub-z", type=float, default=HUB_Z, help="hub's height above the floor, mm")
    ap.add_argument("--open-gap", type=float, default=CARRIER["open_gap"], help="V-apex gap at release, mm")
    ap.add_argument("--relief-in", type=float, default=relief_drawn[0], help="relief start inside the carrier's edge")
    ap.add_argument("--relief-out", type=float, default=relief_drawn[1], help="relief end outside the carrier's edge")
    ap.add_argument("--ll-in-y", type=float, default=None, help="load-lock cavity width, mm (P['ll_in'][1])")
    ap.add_argument("--ll-in-z", type=float, default=None, help="load-lock cavity height, mm (P['ll_in'][2])")
    ap.add_argument("--role", choices=("variant", "fix", "fault", "was-drawn"), default="variant",
                    help="label for a variant run (fault: a planted fault that must FAIL; was-drawn: the first drawing)")
    a = ap.parse_args()
    flags = []
    for k, d in (("dock_gap", DOCK_GAP), ("dock_dx", 0.0), ("hub_y", HUB_Y), ("hub_z", HUB_Z),
                 ("open_gap", CARRIER["open_gap"]), ("relief_in", relief_drawn[0]), ("relief_out", relief_drawn[1])):
        v = getattr(a, k)
        if abs(v - d) > 1e-9:
            flags.append(f"--{k.replace('_', '-')} {v:g}")
    for k in ("ll_in_y", "ll_in_z"):
        if getattr(a, k) is not None:
            flags.append(f"--{k.replace('_', '-')} {getattr(a, k):g}")
    variant = " ".join(flags)
    t0 = time.time()

    rcc = rcc_numbers()
    rcc_ok = rcc.get("CARRIER") == CARRIER and all(rcc.get("CARR_PART", {}).get(k) == v for k, v in CARR_PART.items())
    carrier = dict(CARRIER, open_gap=a.open_gap)
    for k, v in carrier.items():
        R.P[k] = v
    R.CARR.C.update(CARR_PART)
    thr = R.P["contact_threshold"]

    env, bb, sled_load = module_meshes(M, a.relief_in, a.relief_out, a.ll_in_y, a.ll_in_z)
    zc = M.V["z_center"]
    x_p = sled_load + M.V["pocket_x"]                     # pocket (carrier) center x
    cb = bb["carrier"]
    z_h = zc + cb.zmin                                     # carrier bottom above the floor at the place
    y_ll = max(-bb["load_lock"].ymin, bb["gate_valve"].ymax, bb["load_lock"].ymax, -bb["gate_valve"].ymin)
    face = -y_ll - POST
    dock = (x_p + a.dock_dx - R.P["arm_mount_x"], face - a.dock_gap, 0.0)
    plan = fit_dock()

    arm = R.Arm("ur12e")
    parts_tm = {k: R.to_trimesh(v) for k, v in R.cq_parts().items()}
    robot = R.Robot(arm, parts_tm)
    cm_env = trimesh.collision.CollisionManager()
    for n, m in env.items():
        cm_env.add_object(n, m)
    d_tol, yaw_tol = R.P["dock_tol_xy"] * 3, R.P["dock_tol_yaw_deg"] * 3

    def movel(q, p0, p1, yaw, t_arm, n, opening, in_hand, phase, frames, errs):
        for i in range(1, n + 1):
            u = 0.5 - 0.5 * math.cos(math.pi * i / n)
            pt = tuple(a_ + (b_ - a_) * u for a_, b_ in zip(p0, p1))
            q, pe, re_ = arm.ik(R.grip_target(pt, yaw), t_arm, [q])
            errs.append((pe, re_))
            frames.append((q.copy(), opening, in_hand, phase))
        return q

    def replay(wyaw):
        yaw = CARRIER_YAW + wyaw
        hand = (x_p, 0.0, z_h)
        hub = (x_p, a.hub_y, max(a.hub_z, z_h + APPROACH))
        vias = [hub, (x_p, 0.0, z_h + APPROACH), hand]
        recs = []
        for off in [(0, 0, 0)] + [(dx * d_tol, dy * d_tol, dyw * yaw_tol) for dx, dy, dyw in
                                  ((1, 1, 1), (-1, -1, -1), (1, -1, 1), (-1, 1, -1))]:
            t_arm = R.arm_base_tf(R.robot_base_tf((dock[0] + off[0], dock[1] + off[1], dock[2] + off[2])))
            q = np.array(R.STOW_Q)
            for v in vias:
                qv, perr, rerr = arm.ik(R.grip_target(v, yaw), t_arm, R.seeds_for(arm, q))
                fr = arm.frames(qv, t_arm)
                recs.append({"station": f"sputter load lock, wrist yaw {wyaw:.0f}", "via": [round(c, 1) for c in v],
                             "pos_err_mm": perr, "rot_err_deg": rerr, "q_deg": [round(math.degrees(c), 1) for c in qv],
                             "wrist_dist_mm": float(np.linalg.norm(fr[4][:3, 3] - fr[2][:3, 3])),
                             "tag": "" if off == (0, 0, 0) else f" (dock off {off[0]:+.0f},{off[1]:+.0f} mm, "
                                                                f"{off[2]:+.1f} deg)",
                             "margin_deg": float(np.degrees(np.min(HW_LIMITS - np.abs(qv)))),
                             "q_rad": [float(c) for c in qv]})
                q = qv
        # the place at the nominal dock (a pick is the same path with the fingers the other way)
        t_robot = R.robot_base_tf(dock)
        t_arm = R.arm_base_tf(t_robot)
        q_hub = np.array(recs[0]["q_rad"])
        frames, errs = [], []
        q0 = np.array(R.STOW_Q)
        g, o = carrier["grip_gap"], carrier["open_gap"]
        for i in range(1, 17):
            u = 0.5 - 0.5 * math.cos(math.pi * i / 16)
            frames.append((q0 + (q_hub - q0) * u, g, True, "to hub"))
        q = movel(q_hub, vias[0], vias[1], yaw, t_arm, 10, g, True, "over the pocket", frames, errs)
        q = movel(q, vias[1], vias[2], yaw, t_arm, 12, g, True, "down", frames, errs)
        for i in range(1, 7):
            frames.append((q.copy(), g + (o - g) * i / 6, False, "release"))
        q = movel(q, vias[2], vias[1], yaw, t_arm, 12, o, False, "up", frames, errs)
        q = movel(q, vias[1], vias[0], yaw, t_arm, 10, o, False, "back to hub", frames, errs)
        for i in range(1, 17):
            u = 0.5 - 0.5 * math.cos(math.pi * i / 16)
            frames.append((q + (q0 - q) * u, o, False, "stow"))
        carrier_world = parts_tm["carrier"].copy().apply_transform(R.carrier_tf(hand, yaw))
        cc = trimesh.collision.CollisionManager()
        cc.add_object("placed carrier", carrier_world)
        cmin, smin, seat = {}, {}, [1e9, -1]
        base = robot.posed(t_robot, np.array(R.STOW_Q), o, False)
        bpairs = []
        for n in ("mir250_base", "top_module", "transport_pod"):
            d, o_ = cm_env.min_distance_single(base[n], return_name=True)
            bpairs.append(dict(robot_part=n, nearest=o_, mm=round(float(d), 1)))
        sm = trimesh.collision.CollisionManager()      # the robot's own top module and pod (still while docked)
        sm.add_object("top_module", base["top_module"])
        sm.add_object("transport_pod", base["transport_pod"])
        jm = 1e9
        for i, (qq, op, in_hand, ph) in enumerate(frames):
            jm = min(jm, float(np.degrees(np.min(HW_LIMITS - np.abs(qq)))))
            meshes = robot.posed(t_robot, qq, op, in_hand)
            for n, m in meshes.items():
                if n in ("mir250_base", "top_module", "transport_pod"):
                    continue                        # docked and still: measured once above
                d, other = cm_env.min_distance_single(m, return_name=True)
                if n == "carrier" and other == "sput_sled":
                    if d < seat[0]:
                        seat = [float(d), i]
                    continue                        # the carrier is set down in its seat on the sled
                key = (n, other)
                if key not in cmin or d < cmin[key][0]:
                    cmin[key] = (float(d), i, ph)
            if not in_hand and ph != "release":     # the released carrier stays: the hand must clear it going up
                for n in ("finger_0", "finger_1", "gripper", "camera", "bracket"):
                    d = cc.min_distance_single(meshes[n])
                    key = (n, "placed carrier")
                    if key not in cmin or d < cmin[key][0]:
                        cmin[key] = (float(d), i, ph)
            for n in ("arm_upperarm", "arm_forearm", "arm_wrist1", "arm_wrist2", "arm_wrist3", "gripper", "finger_0",
                      "finger_1", "camera", "bracket", "carrier"):
                if n in meshes:
                    d, o_ = sm.min_distance_single(meshes[n], return_name=True)
                    key = (n, "self: " + o_)
                    if key not in smin or d < smin[key][0]:
                        smin[key] = (float(d), i, ph)
        pairs = [dict(robot_part=n, nearest=o_, mm=round(d, 1), frame=i, phase=ph)
                 for d, n, o_, i, ph in sorted((d, n, o_, i, ph) for (n, o_), (d, i, ph) in cmin.items())[:12]]
        spairs = [dict(robot_part=n, nearest=o_, mm=round(d, 1), frame=i, phase=ph)
                  for d, n, o_, i, ph in sorted((d, n, o_, i, ph) for (n, o_), (d, i, ph) in smin.items())[:4]]
        # where the fingers come closest to the sled: the points, relative to the pocket's center and the sled's top
        detail = []
        top = zc + bb["sled"].zmax
        for fn in ("finger_0", "finger_1"):
            if (fn, "sput_sled") not in cmin:
                continue
            d, i, ph = cmin[(fn, "sput_sled")]
            qq, op, in_hand, _ = frames[i]
            mf = robot.posed(t_robot, qq, op, in_hand)[fn]
            c1 = trimesh.collision.CollisionManager()
            c1.add_object("sled", env["sput_sled"])
            dd, data = c1.min_distance_single(mf, return_data=True)
            ps, pf = data.point("sled"), data.point("__external")
            detail.append(dict(finger=fn, mm=round(float(dd), 2), phase=ph, opening_mm=round(float(op), 2),
                               sled_point=[round(float(v), 2) for v in (ps[0] - x_p, ps[1], ps[2] - top)],
                               finger_point=[round(float(v), 2) for v in (pf[0] - x_p, pf[1], pf[2] - top)]))
        # the hand at the place (last frame of "down"), in the module's frame: x from the pocket's center
        i_place = max(i for i, f in enumerate(frames) if f[3] == "down")
        mp = robot.posed(t_robot, frames[i_place][0], g, True)
        at_place = {n: dict(x=[round(float(mp[n].bounds[0][0] - x_p), 1), round(float(mp[n].bounds[1][0] - x_p), 1)],
                            y=[round(float(mp[n].bounds[0][1]), 1), round(float(mp[n].bounds[1][1]), 1)],
                            z=[round(float(mp[n].bounds[0][2] - zc), 1), round(float(mp[n].bounds[1][2] - zc), 1)])
                    for n in ("camera", "bracket", "gripper", "finger_0", "finger_1")}
        return dict(recs=recs, pairs=pairs, bpairs=bpairs, spairs=spairs, frames=len(frames), joint_min_deg=jm,
                    at_place=at_place,
                    movel_max_pos_err=max(e[0] for e in errs), movel_max_rot_err=max(e[1] for e in errs),
                    seat_mm=round(seat[0], 2), seat_phase=frames[seat[1]][3] if seat[1] >= 0 else "",
                    finger_detail=detail)

    tried, best, runs = {}, None, {}
    for wyaw in (0.0, 180.0):
        r = replay(wyaw)
        runs[wyaw] = r
        dmin = min([p["mm"] for p in r["pairs"]] + [p["mm"] for p in r["bpairs"]])
        tried[f"wrist yaw {wyaw:.0f}"] = dict(min_mm=dmin, closest=r["pairs"][:3])
        if best is None or dmin > best[0]:
            best = (dmin, wyaw, r)
    dmin, wyaw, r = best
    r_other = runs[180.0 - wyaw]
    recs = r["recs"]
    ok_reach_v, reach_rows = R.check_reach(recs, arm, [])
    ok_lines = r["movel_max_pos_err"] < 0.1 and r["movel_max_rot_err"] < 0.1
    ok_reach = bool(ok_reach_v and ok_lines)
    jmin_via = min(x["margin_deg"] for x in recs)
    ok_joint = bool(jmin_via > 0 and r["joint_min_deg"] > 0)
    ok_motion = bool(dmin >= thr)
    smin = min(p["mm"] for p in r["spairs"])
    ok_self = bool(smin >= thr)
    worst = min(r["pairs"] + [dict(p, phase="docked, stowed") for p in r["bpairs"]], key=lambda p: p["mm"])
    reach_lim = 0.95 * (abs(arm.joint_origins[2][0, 3]) + abs(arm.joint_origins[3][0, 3]))
    res = dict(generated_by="design/substrate/sputter-module/fit/reach.py" + (f" {variant}" if variant else ""),
               tag=TAG, generated_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               seconds=round(time.time() - t0), flags=variant, role=a.role if variant else "result",
               robot_model="design/robotics/cad/model.py (unchanged)",
               module_model="design/substrate/sputter-module/cad/model.py (not edited; loading pose: sled at its load "
                            "position, lid open, gate valve shut; CNT_VENDOR_CAD=off)",
               inputs_sha256={"reach.py": sha(Path(__file__)), "sputter cad/model.py": sha(MODEL),
                              "robotics cad/model.py": sha(ROBOT), "robot_check_c.py": sha(RCC)},
               carrier=carrier, carrier_part=CARR_PART, carrier_source="design/growth/options/robot_check_c.py "
               "(CARRIER and CARR.C.update)", carrier_matches_source=bool(rcc_ok), carrier_yaw_deg=CARRIER_YAW,
               relief_mm=dict(inside_edge=a.relief_in, outside_edge=a.relief_out, drawn=list(relief_drawn)),
               ll_in_mm=dict(used=list(M.V["ll_in"]), drawn=list(ll_drawn)),
               load_lock_top_z=round(bb["load_lock"].zmax, 2), sled_top_z=round(bb["sled"].zmax, 2),
               load_lock_wall_y=[round(M.V["ll_in"][1] / 2, 2), round(M.V["ll_in"][1] / 2 + M.V["ll_wall"], 2)],
               lid_open_y=[round(bb["ll_lid"].ymin, 2), round(bb["ll_lid"].ymax, 2)],
               hand_at_place=r["at_place"], hand_at_place_other_yaw=r_other["at_place"],
               z_center_above_floor=zc, mesh_cache=str(MESH_CACHE),
               pocket_x=round(x_p, 2), sled_load_x=round(sled_load, 2), place_z_above_floor=round(z_h, 2),
               face_y=round(face, 2), dock_gap=a.dock_gap, dock_dx=a.dock_dx,
               dock_in_module_frame=[round(v, 2) for v in dock], lab_plan_dock=plan,
               hub=[round(x_p, 1), a.hub_y, max(a.hub_z, z_h + APPROACH)], approach_mm=APPROACH,
               reach_ok=ok_reach, reach_limit_mm=round(reach_lim, 1),
               max_wrist_dist_mm=round(max(x["wrist_dist_mm"] for x in recs), 1),
               max_pos_err_mm=round(max(x["pos_err_mm"] for x in recs), 4),
               max_rot_err_deg=round(max(x["rot_err_deg"] for x in recs), 4),
               line_max_pos_err_mm=round(r["movel_max_pos_err"], 4),
               line_max_rot_err_deg=round(r["movel_max_rot_err"], 4),
               joint_margin_deg=dict(vias=round(jmin_via, 1), replay=round(r["joint_min_deg"], 1)), joint_ok=ok_joint,
               motion_threshold_mm=thr, motion_min_mm=round(dmin, 1), motion_ok=ok_motion, worst=worst,
               self_min_mm=round(smin, 1), self_ok=ok_self, wrist_yaw_deg=wyaw, frames=r["frames"], tried=tried,
               closest=r["pairs"], closest_base=r["bpairs"], closest_self=r["spairs"],
               finger_detail=r["finger_detail"], carrier_to_seat_mm=r["seat_mm"],
               ik=[{k: v for k, v in x.items() if k != "q_rad"} for x in recs])
    res["ok"] = bool(ok_reach and ok_joint and ok_motion and ok_self)
    OUT.mkdir(exist_ok=True)
    path = OUT / "reach.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    if variant:
        if "result" not in old:
            raise SystemExit("run reach.py with no flags first: a variant adds to the result's reach.json")
        old.setdefault("variants", {})[variant] = res
        doc = old
    else:
        doc = dict(result=res, variants=old.get("variants", {}))
    path.write_text(json.dumps(doc, indent=1) + "\n")
    (OUT / "reach.md").write_text(render_md(doc))
    print(json.dumps({k: res[k] for k in ("flags", "seconds", "reach_ok", "joint_ok", "motion_ok", "self_ok",
                                           "motion_min_mm", "worst", "dock_in_module_frame")}, indent=1))
    return 0 if res["ok"] else 1


def _pf(ok) -> str:
    return "pass" if ok else "FAIL"


def variant_line(k: str, v: dict, ref: dict) -> str:
    role = {"fix": "the fix", "fault": "planted fault, must FAIL", "variant": "variant",
            "was-drawn": "the module as first drawn, before this check"}[v["role"]]
    w = v["worst"]
    s = (f"- `reach.py {k}` ({role}; {v['generated_utc'][:10]}, {v['seconds']} s): reach {_pf(v['reach_ok'])} "
         f"(worst {v['max_pos_err_mm']:.1f} mm, {v['max_rot_err_deg']:.1f} deg; shoulder to wrist "
         f"{v['max_wrist_dist_mm']:.0f} of {v['reach_limit_mm']:.0f} mm), joints {_pf(v['joint_ok'])}, place replay "
         f"{_pf(v['motion_ok'])} at wrist yaw {v['wrist_yaw_deg']:.0f} (closest {w['mm']} mm, {w['robot_part']} to "
         f"{w['nearest']}, {w['phase']}), self-clearance {_pf(v['self_ok'])}: **{'pass' if v['ok'] else 'FAIL'}**")
    if v["role"] == "fault":
        s += " (as it must)" if not v["ok"] else " (it should have failed: the check is blind to this fault)"
    if v["role"] == "fix":
        near = [p for p in v["closest"] if p["mm"] < 5.0]
        s += (". Under 5 mm: " + ", ".join(f"{p['robot_part']} to {p['nearest']} {p['mm']} ({p['phase']})" for p in near)
              + "; the other wrist yaw: " + "; ".join(f"{t} {x['min_mm']} mm ({x['closest'][0]['robot_part']} to "
                                                      f"{x['closest'][0]['nearest']})" for t, x in v["tried"].items()
                                                      if t != f"wrist yaw {v['wrist_yaw_deg']:.0f}"))
    if v.get("inputs_sha256") != ref.get("inputs_sha256"):
        s += " (inputs differ from the result's: rerun this line)"
    return s + "."


def render_md(doc: dict) -> str:
    res = doc["result"]
    thr = res["motion_threshold_mm"]
    d = res["dock_in_module_frame"]
    pd = res.get("lab_plan_dock") or {}
    w = res["worst"]
    md = ["# The robot at the sputter module's load lock (ping A's model)", "", f"**{TAG}**", "",
          "Commands (repo root; the first writes this result, each of the others adds its line under Variants):", "",
          "```", CMD, CMD + " --dock-gap 1300 --role fault",
          CMD + f" --relief-in {FIRST_DRAWN['relief'][0]:g} --relief-out {FIRST_DRAWN['relief'][1]:g} --ll-in-z "
                f"{FIRST_DRAWN['ll_in_z']:g} --role was-drawn", "```", "",
          f"Generated by `reach.py` ({res['generated_utc']}, {res['seconds']} s); `design/robotics/cad/model.py` and "
          f"`design/substrate/sputter-module/cad/model.py` read, not edited; units mm. Module frame: x along the sled's travel "
          f"(+x toward the load lock), z up, origin at the process cross's center, {res['z_center_above_floor']:.0f} mm "
          f"above the floor. Dock (robot center x, y, heading): {d}, the arm base over the pocket (x = "
          f"{res['pocket_x']}) {res['dock_dx']:+.0f} mm, docking axis {res['dock_gap']:.0f} mm from the module's face "
          f"(y = {res['face_y']})" + (f"; the lab plan (`fit/out/fit.json`, dock gap {pd.get('dock_gap')}) docks it "
                                      f"at {pd.get('dock')}" if pd else "") +
          f". Carrier bottom {res['place_z_above_floor']} mm above the floor at the place; hub {res['hub']}.", "",
          "| Check | Result | Value | Limit |", "|---|---|---|---|",
          f"| reach: every via solves (0.1 mm, 0.1 deg), also at 3x MiR's docking tolerance (+-9 mm, +-1.5 deg) | "
          f"{_pf(res['reach_ok'])} | worst {res['max_pos_err_mm']} mm, {res['max_rot_err_deg']} deg (straight-line "
          f"frames {res['line_max_pos_err_mm']} mm, {res['line_max_rot_err_deg']} deg); shoulder to wrist at most "
          f"{res['max_wrist_dist_mm']:.0f} mm | {res['reach_limit_mm']:.0f} mm |",
          f"| joint limits (UR12e-1300 hardware) | {_pf(res['joint_ok'])} | nearest limit {res['joint_margin_deg']['vias']:.0f} "
          f"deg at the vias, {res['joint_margin_deg']['replay']:.0f} deg in the replay | > 0 |",
          f"| place replay: every robot part to every module part (wrist yaw {res['wrist_yaw_deg']:.0f}) | "
          f"{_pf(res['motion_ok'])} | {w['mm']} mm, {w['robot_part']} to {w['nearest']} ({w['phase']}) | {thr} mm |",
          f"| arm and hand to the robot's own top module and pod | {_pf(res['self_ok'])} | {res['self_min_mm']} mm | "
          f"{thr} mm |", "",
          f"**Overall: {'pass' if res['ok'] else 'FAIL'}.** Wrist yaw: the carrier lies turned 90 deg (44 mm along y), "
          f"so the tool yaw is 90 deg plus the wrist yaw; the carrier is symmetric, so the hand may take it either "
          f"way, and the replay keeps the yaw with the larger clearance. Both tried: "
          + "; ".join(f"{k} {v['min_mm']:.1f} mm ({v['closest'][0]['robot_part']} to {v['closest'][0]['nearest']}, "
                      f"{v['closest'][0]['phase']})" for k, v in res["tried"].items()) + ".", "",
          "Closest approaches (chosen wrist yaw):", "", "| Robot part | Nearest | mm | Phase |", "|---|---|---|---|"]
    for p in res["closest"][:8]:
        md.append(f"| {p['robot_part']} | {p['nearest']} | {p['mm']} | {p['phase']} |")
    for p in res["closest_base"]:
        md.append(f"| {p['robot_part']} (docked) | {p['nearest']} | {p['mm']} | stowed |")
    for p in res["closest_self"][:2]:
        md.append(f"| {p['robot_part']} | {p['nearest']} | {p['mm']} | {p['phase']} |")
    if res["finger_detail"]:
        md += ["", "Where the fingers come closest to the sled (points relative to the pocket's center in x and y and to "
               "the sled's top face in z):", "", "| Finger | mm | Phase | V-apex gap | Sled point | Finger point |",
               "|---|---|---|---|---|---|"]
        for f in res["finger_detail"]:
            md.append(f"| {f['finger']} | {f['mm']} | {f['phase']} | {f['opening_mm']} | {f['sled_point']} | "
                      f"{f['finger_point']} |")
    hp, ho = res["hand_at_place"], res["hand_at_place_other_yaw"]
    wt, (ly0, ly1) = res["load_lock_top_z"], res["load_lock_wall_y"]
    oyaw = 180.0 - res["wrist_yaw_deg"]
    md += ["", "Reading (hand at the place, module frame, x from the pocket's center):", "",
           f"- Wrist yaw {res['wrist_yaw_deg']:.0f}: the D405 spans y = {hp['camera']['y']}, z = {hp['camera']['z']}; its "
           f"lowest point is {hp['camera']['z'][0] - res['sled_top_z']:.1f} mm above the sled's top and "
           f"{abs(hp['camera']['z'][0] - wt):.1f} mm {'above' if hp['camera']['z'][0] >= wt else 'below'} the top of "
           f"the load lock's walls (|y| = {ly0:g} to {ly1:g}, z up to {wt:g}).",
           f"- Wrist yaw {oyaw:.0f}: the camera sits on the lid's side (y = {ho['camera']['y']}, z = {ho['camera']['z']}), "
           f"the bracket at y = {ho['bracket']['y']}, z = {ho['bracket']['z']}, against the open lid (y = "
           f"{res['lid_open_y'][0]} to {res['lid_open_y'][1]}).",
           f"- Fingers: the blades come down in the sled's reliefs; holding (gap {res['carrier']['grip_gap']}) the "
           f"V-insert's apex is {res['carrier']['grip_gap'] / 2:.2f} mm from the pocket's center, open (gap "
           f"{res['carrier']['open_gap']}) the blade's outer face is {res['carrier']['open_gap'] / 2 + 11.55:.2f} mm "
           f"(apex + 3.2 V + 2.0 boss + 6.35 blade, fingers part), against relief walls at "
           f"{res['carrier']['carrier_w'] / 2 - res['relief_mm']['inside_edge']:g} and "
           f"{res['carrier']['carrier_w'] / 2 + res['relief_mm']['outside_edge']:g} mm."]
    if not res["ok"]:
        cam = hp["camera"]
        lz = res["ll_in_mm"]["used"][2]
        lz_max = lz - (wt - (cam["z"][0] - thr))
        ly_min = 2 * (max(abs(cam["y"][0]), abs(cam["y"][1])) + thr)
        md.append(f"- What would pass (agent-proposed; the fix line under Variants): at wrist yaw "
                  f"{res['wrist_yaw_deg']:.0f} (camera toward the robot), a load-lock cavity no taller than "
                  f"{lz_max:.1f} mm (P['ll_in'] z, drawn {res['ll_in_mm']['drawn'][2]:g}) and finger reliefs wide "
                  "enough for the open blades (P['relief']). Not run: a cavity wide enough for the "
                  f"camera to go inside the walls (P['ll_in'] y at least {ly_min:.0f} mm, drawn "
                  f"{res['ll_in_mm']['drawn'][1]:g}; widens the module and moves its face and the dock), or the D405 "
                  f"mounted higher on ping A's bracket. Wrist yaw {oyaw:.0f} stays blocked: its bracket reaches y = "
                  f"{ho['bracket']['y'][1]}, past the open lid's hinge line (y = {res['lid_open_y'][0]}).")
    md += ["", "## Variants", ""]
    md += [variant_line(k, v, res) for k, v in doc.get("variants", {}).items()] or ["(none run)"]
    c = res["carrier"]
    md += ["", "## Inputs", "",
           f"- Carrier and grip: {c['carrier_l']:g} x {c['carrier_w']:g} x {c['carrier_t']:g} mm, V-notches 3 mm deep on "
           f"the 44 mm sides; holding gap {c['grip_gap']} mm (notch-apex width 26 mm + the 0.58 mm ping A keeps), "
           f"arriving and release gap {c['open_gap']} mm; ping A's carrier part drawn at {res['carrier_part']}. Source: "
           f"{res['carrier_source']}"
           + (" (checked against its text: same numbers)." if res["carrier_matches_source"] else
              " (**differs from its text now**: re-check)."),
           "- The carrier is placed with its bottom on the floor of the sled's seat, where `model.py` draws it "
           f"(z = 10; the seat is cut P['seat_d'] = 0.8 mm deep into the sled's top at z = {res['sled_top_z']:g}, 1 mm "
           "a side larger than the carrier). The carrier and its two pieces are left out of the module's parts; the "
           "carrier in the hand is not checked against the sled it is set down on (closest "
           f"{res['carrier_to_seat_mm']} mm).",
           f"- Sled finger reliefs: from {res['relief_mm']['inside_edge']:g} mm inside to "
           f"{res['relief_mm']['outside_edge']:g} mm outside the carrier's x edges (P['relief'], drawn "
           f"{res['relief_mm']['drawn'][0]:g} and {res['relief_mm']['drawn'][1]:g}; first drawn "
           f"{FIRST_DRAWN['relief'][0]:g} and {FIRST_DRAWN['relief'][1]:g}), "
           f"|y| < 14, 6 mm deep. Load-lock cavity (P['ll_in']): {res['ll_in_mm']['used']} (drawn "
           f"{res['ll_in_mm']['drawn']}); its walls' top at z = {res['load_lock_top_z']}, the open lid at y = "
           f"{res['lid_open_y'][0]} to {res['lid_open_y'][1]}.",
           f"- Dock: heading +x along the sled's travel, load lock on the robot's left, arm base over the pocket; module "
           f"face y = -(the load lock's and gate valve's widest |y|) - 40 mm (the T-slot frame, as the lab fit); docking "
           f"axis {res['dock_gap']:.0f} mm from it (`fit/fit.py` DOCK_GAP, so the robot's lane clears the ellipsometer "
           "arms).",
           f"- Hub: 300 mm out from the pocket's axis on the robot's side at {HUB_Z:.0f} mm (the e-beam check's hub, "
           "ping A's DEC-712 idea); approach 160 mm above the place.",
           "", "## IK at every via (chosen wrist yaw)", ""] + R.check_reach(res["ik"], R.Arm("ur12e"), [])[1]
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())

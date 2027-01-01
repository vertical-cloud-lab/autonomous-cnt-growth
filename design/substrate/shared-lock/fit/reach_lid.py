#!/usr/bin/env python3
"""The robot at the shared lock's lid: reach, joint limits and clearance, with ping A's model (issue 119).

Calculation from CAD, nothing built. Agent-proposed.

The same check as the sputter module's (design/substrate/sputter-module/fit/reach.py, whose robot set-up, carrier numbers
and limits are imported unchanged), for the shared lock (../cad/model.py) in its "present" configuration: lid open,
the tube sled 45 mm aside, the carrier on the lift's four prongs 11 mm above the top flange's face. Ping A's UR12e on
the MiR250 with the Hand-E and the D405 (design/robotics/cad/model.py) docks in front of the lock, heading along +x
(the tube's axis), the arm base at the lock's x, its docking axis DOCK_GAP from the face line, and picks the carrier:
stow -> hub (300 mm in front of the lock, at least 160 mm above the carrier) -> over the carrier -> straight down with
the fingers open -> close -> straight up with the carrier -> hub -> stow. Every robot part's distance to every part of
the lock, the sputter module, the growth module's parts and the enclosure wall is measured from the CAD (limit 1.5 mm,
ping A's contact threshold), the IK is solved at the vias with the base at the corners of three times MiR's docking
tolerance, and the fingers' distance to the prongs is reported separately. The carrier's 44 mm side lies along x, so
the fingers close along y into its V-notches (tool yaw 0, or 180 with the wrist turned).

    systemd-run --user --scope -p MemoryMax=5G -p MemorySwapMax=0 -q env CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python design/substrate/shared-lock/fit/reach_lid.py
    ... reach_lid.py --dock-gap 1000 --role fault     # a planted fault: docked too far out, must FAIL
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

os.environ["CNT_VENDOR_CAD"] = "off"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


RS = _load(ROOT / "design" / "substrate" / "sputter-module" / "fit" / "reach.py", "shared_lock_reach_sputter")
R = RS.R                                    # ping A's robot model, with the mesh caches set as the sputter check sets them
M = _load(ROOT / "design" / "substrate" / "shared-lock" / "cad" / "model.py", "shared_lock_model")
Z0 = 1066.6                                 # tube axis above the floor (option C)
FACE_Y = -345.0                             # option C's enclosure face line (model_c.y_positions face), carried east
DOCK_GAP = 590.0                            # the lab plan's growth dock (design/lab-layout/layout.py: the station
                                            # face gap 300 plus half the robot's 580 mm width); at the sputter and
                                            # e-beam docks' 700 the via 160 mm over the carrier needs 1,140 mm of the
                                            # arm's 1,125 mm (95 %) reach (variant below)
HUB_OUT = 300.0                             # hub 300 mm in front of the carrier, as the sputter check's HUB_Y
PAYLOAD = ("carrier", "coupon")


def env_meshes(cfg):
    parts = M.build(cfg)
    env = {}
    for k, v in parts.items():
        if k in PAYLOAD or v["bom"] is None and k != "enclosure_east_wall":
            continue
        m = RS.mesh_of(v["shape"], 0.5)
        m.apply_translation((0, 0, Z0))
        env[k] = m
    return env, parts


def main() -> int:
    import trimesh
    ap = argparse.ArgumentParser()
    ap.add_argument("--dock-gap", type=float, default=DOCK_GAP)
    ap.add_argument("--dock-dx", type=float, default=0.0)
    ap.add_argument("--role", choices=("variant", "fault"), default="variant")
    a = ap.parse_args()
    variant = " ".join(f"--{k.replace('_', '-')} {getattr(a, k):g}" for k, d in (("dock_gap", DOCK_GAP), ("dock_dx", 0.0))
                       if abs(getattr(a, k) - d) > 1e-9)
    t0 = time.time()
    carrier = dict(RS.CARRIER)
    for k, v in carrier.items():
        R.P[k] = v
    R.CARR.C.update(RS.CARR_PART)
    thr = R.P["contact_threshold"]
    env, parts = env_meshes(M.CONFIGS["present"])
    cb = M.sol(parts, "carrier").BoundingBox()
    x_c, z_h = M.XLL, Z0 + cb.zmin
    dock = (x_c + a.dock_dx - R.P["arm_mount_x"], FACE_Y - a.dock_gap, 0.0)
    arm = R.Arm("ur12e")
    parts_tm = {k: R.to_trimesh(v) for k, v in R.cq_parts().items()}
    robot = R.Robot(arm, parts_tm)
    cm = trimesh.collision.CollisionManager()
    for n, m in env.items():
        cm.add_object(n, m)
    prong = trimesh.collision.CollisionManager()
    prong.add_object("lift_fork", env["lift_fork"])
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
        yaw = 0.0 + wyaw
        hand = (x_c, 0.0, z_h)
        above = (x_c, 0.0, z_h + RS.APPROACH)
        hub = (x_c, -HUB_OUT, max(RS.HUB_Z, z_h + RS.APPROACH))
        vias = [hub, above, hand]
        recs = []
        for off in [(0, 0, 0)] + [(dx * d_tol, dy * d_tol, dyw * yaw_tol) for dx, dy, dyw in
                                  ((1, 1, 1), (-1, -1, -1), (1, -1, 1), (-1, 1, -1))]:
            t_arm = R.arm_base_tf(R.robot_base_tf((dock[0] + off[0], dock[1] + off[1], dock[2] + off[2])))
            q = np.array(R.STOW_Q)
            for iv, v in enumerate(vias):
                # at a tolerance corner, seed with the nominal dock's solution for the same via first, so the solver
                # stays on the nominal branch (otherwise it can jump to a wrist-flipped one that reads as over-reach)
                seeds = ([np.array(recs[iv]["q_rad"])] if off != (0, 0, 0) else []) + list(R.seeds_for(arm, q))
                qv, perr, rerr = arm.ik(R.grip_target(v, yaw), t_arm, seeds)
                fr = arm.frames(qv, t_arm)
                recs.append({"station": f"shared lock lid, wrist yaw {wyaw:.0f}", "via": [round(c, 1) for c in v],
                             "pos_err_mm": perr, "rot_err_deg": rerr, "q_deg": [round(math.degrees(c), 1) for c in qv],
                             "wrist_dist_mm": float(np.linalg.norm(fr[4][:3, 3] - fr[2][:3, 3])),
                             "tag": "" if off == (0, 0, 0) else f" (dock off {off[0]:+.0f},{off[1]:+.0f} mm, {off[2]:+.1f} deg)",
                             "margin_deg": float(np.degrees(np.min(RS.HW_LIMITS - np.abs(qv)))),
                             "q_rad": [float(c) for c in qv]})
                q = qv
        t_robot = R.robot_base_tf(dock)
        t_arm = R.arm_base_tf(t_robot)
        q_hub = np.array(recs[0]["q_rad"])
        frames, errs = [], []
        q0 = np.array(R.STOW_Q)
        g, o = carrier["grip_gap"], carrier["open_gap"]
        for i in range(1, 17):
            u = 0.5 - 0.5 * math.cos(math.pi * i / 16)
            frames.append((q0 + (q_hub - q0) * u, o, False, "to hub"))
        q = movel(q_hub, vias[0], vias[1], yaw, t_arm, 10, o, False, "over the carrier", frames, errs)
        q = movel(q, vias[1], vias[2], yaw, t_arm, 12, o, False, "down, open", frames, errs)
        for i in range(1, 7):
            frames.append((q.copy(), o + (g - o) * i / 6, i == 6, "grip"))
        q = movel(q, vias[2], vias[1], yaw, t_arm, 12, g, True, "up with the carrier", frames, errs)
        q = movel(q, vias[1], vias[0], yaw, t_arm, 10, g, True, "back to hub", frames, errs)
        cmin, fmin, jm = {}, [1e9, ""], 1e9
        base = robot.posed(t_robot, np.array(R.STOW_Q), o, False)
        bpairs = []
        for n in ("mir250_base", "top_module", "transport_pod"):
            d, o_ = cm.min_distance_single(base[n], return_name=True)
            bpairs.append(dict(robot_part=n, nearest=o_, mm=round(float(d), 1)))
        for i, (qq, op, in_hand, ph) in enumerate(frames):
            jm = min(jm, float(np.degrees(np.min(RS.HW_LIMITS - np.abs(qq)))))
            meshes = robot.posed(t_robot, qq, op, in_hand)
            for n, m in meshes.items():
                if n in ("mir250_base", "top_module", "transport_pod"):
                    continue
                d, other = cm.min_distance_single(m, return_name=True)
                if n == "carrier" and other == "lift_fork":
                    continue                     # the carrier leaves the prongs it sits on
                key = (n, other)
                if key not in cmin or d < cmin[key][0]:
                    cmin[key] = (float(d), i, ph)
                if n in ("finger_0", "finger_1"):
                    dp = prong.min_distance_single(m)
                    if dp < fmin[0]:
                        fmin = [float(dp), f"{n}, {ph}"]
        pairs = [dict(robot_part=n, nearest=o_, mm=round(d, 1), frame=i, phase=ph)
                 for d, n, o_, i, ph in sorted((d, n, o_, i, ph) for (n, o_), (d, i, ph) in cmin.items())[:10]]
        return dict(recs=recs, pairs=pairs, bpairs=bpairs, joint_min_deg=jm, fingers_to_prongs=fmin,
                    movel_max_pos_err=max(e[0] for e in errs), movel_max_rot_err=max(e[1] for e in errs))

    best, tried = None, {}
    for wyaw in (0.0, 180.0):
        r = replay(wyaw)
        dmin = min([p["mm"] for p in r["pairs"]] + [p["mm"] for p in r["bpairs"]])
        tried[f"wrist yaw {wyaw:.0f}"] = dict(min_mm=dmin, closest=r["pairs"][:3])
        if best is None or dmin > best[0]:
            best = (dmin, wyaw, r)
    dmin, wyaw, r = best
    recs = r["recs"]
    ok_reach_v, _ = R.check_reach(recs, arm, [])
    ok_reach = bool(ok_reach_v and r["movel_max_pos_err"] < 0.1 and r["movel_max_rot_err"] < 0.1)
    jmin = min(x["margin_deg"] for x in recs)
    ok_joint = bool(jmin > 0 and r["joint_min_deg"] > 0)
    ok_motion = bool(dmin >= thr)
    reach_lim = 0.95 * (abs(arm.joint_origins[2][0, 3]) + abs(arm.joint_origins[3][0, 3]))
    res = dict(generated_by="design/substrate/shared-lock/fit/reach_lid.py" + (f" {variant}" if variant else ""),
               tag=RS.TAG, generated_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               seconds=round(time.time() - t0), role=a.role if variant else "result",
               carrier=carrier, carrier_bottom_above_floor_mm=round(z_h, 1),
               lid_face_above_floor_mm=round(Z0 + M.L6 + M.V["top_t"], 1),
               dock_in_growth_frame=[round(v, 1) for v in dock], dock_gap=a.dock_gap, face_y=FACE_Y,
               reach_ok=ok_reach, reach_limit_mm=round(reach_lim, 1),
               max_wrist_dist_mm=round(max(x["wrist_dist_mm"] for x in recs), 1),
               max_pos_err_mm=round(max(x["pos_err_mm"] for x in recs), 4),
               joint_margin_deg=dict(vias=round(jmin, 1), replay=round(r["joint_min_deg"], 1)), joint_ok=ok_joint,
               motion_threshold_mm=thr, motion_min_mm=round(dmin, 1), motion_ok=ok_motion, wrist_yaw_deg=wyaw,
               fingers_to_prongs_mm=round(r["fingers_to_prongs"][0], 2), fingers_to_prongs_at=r["fingers_to_prongs"][1],
               closest=r["pairs"], closest_base=r["bpairs"], tried=tried,
               ik=[{k: v for k, v in x.items() if k != "q_rad"} for x in recs])
    res["ok"] = bool(ok_reach and ok_joint and ok_motion and r["fingers_to_prongs"][0] >= thr)
    OUT.mkdir(exist_ok=True)
    path = OUT / "reach_lid.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    if variant:
        old.setdefault("variants", {})[variant] = res
        doc = old
    else:
        doc = dict(result=res, variants=old.get("variants", {}))
    path.write_text(json.dumps(doc, indent=1) + "\n")
    lines = ["# The robot at the shared lock's lid", "", f"{RS.TAG} Generated by `reach_lid.py` ({res['generated_utc']}).",
             "", "| Run | Reach | Joints | Closest (limit 1.5 mm) | Fingers to prongs | Wrist reach | OK |", "|---|---|---|---|---|---|---|"]
    for name, rr in [("result", doc.get("result"))] + sorted(doc.get("variants", {}).items()):
        if not rr:
            continue
        w = (rr["closest"] + [dict(p, phase="docked") for p in rr["closest_base"]])
        w = min(w, key=lambda p: p["mm"])
        lines.append(f"| {name} ({rr['role']}) | {'ok' if rr['reach_ok'] else 'FAIL'} | margin {rr['joint_margin_deg']['vias']} deg "
                     f"| {rr['motion_min_mm']} mm, {w['robot_part']} to {w['nearest']} ({w.get('phase', '')}) "
                     f"| {rr['fingers_to_prongs_mm']} mm | {rr['max_wrist_dist_mm']} of {rr['reach_limit_mm']} mm "
                     f"| {'pass' if rr['ok'] else 'FAIL'} |")
    lines += ["", "Dock: arm base at the lock's x, heading +x, docking axis `dock_gap` in front of option C's enclosure "
              "face line (y = -345 mm). Carrier presented 11 mm above the top flange's face, lid open 100 degrees."]
    (OUT / "reach_lid.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({k: res[k] for k in ("seconds", "reach_ok", "joint_ok", "motion_ok", "motion_min_mm",
                                           "fingers_to_prongs_mm", "max_wrist_dist_mm", "reach_limit_mm",
                                           "dock_in_growth_frame")}, indent=1))
    print(json.dumps(r["pairs"][:5], indent=1))
    ok = res["ok"]
    if variant and a.role == "fault":
        return 0 if not ok else 1
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

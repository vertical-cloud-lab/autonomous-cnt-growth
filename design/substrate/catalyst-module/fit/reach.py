#!/usr/bin/env python3
"""The robot at the evaporator's load lock: reach, joint limits and clearance, with ping A's model (issue 84).

Follows design/growth/options/robot_check_c.py: ping A's mobile manipulator (design/robotics/cad/model.py, UR12e-1300
on the MiR250 with the Hand-E and the D405) is loaded unchanged, its carrier and gripper gaps are set to the
deposition carrier (44 x 32 x 3 mm, V-notches 3 mm deep, design/substrate/cad/model.py), and the robot is docked
beside the evaporator's load lock the way fit.py docks it (heading along the tray, load lock on the robot's left,
docking axis 500 mm from the frame's face). For the near and the far tray slot (carriers 1 and 8, 48 mm pitch) it
solves the IK at the approach (160 mm above) and at the slot, also with the base at the corners of three times MiR's
docking tolerance, and replays a place: stow -> a hub 300 mm out from the load lock at 1,250 mm (joint move; ping A's
DEC-712 hub idea, agent-proposed here) -> over the slot -> straight down -> release -> straight up -> hub -> stow, with
the wrist at yaw 0 or 180 deg (whichever clears more), measuring every robot part's distance to every evaporator part
from the CAD (lid open, gate shut, the other seven carriers in the tray). --finger-detail finds the closest points
between the fingers and the tray at the bottom of the place (out/finger_detail.json).

    CNT_VENDOR_CAD=off python design/substrate/catalyst-module/fit/reach.py [--dock-dx 0]
    CNT_VENDOR_CAD=off python design/substrate/catalyst-module/fit/reach.py --finger-detail

(Python 3.12 with CadQuery, trimesh and python-fcl, as for design/robotics/cad/model.py.)
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
sys.path.insert(0, str(ROOT / "design" / "robotics" / "cad"))
_spec = importlib.util.spec_from_file_location("robot_model_a", ROOT / "design" / "robotics" / "cad" / "model.py")
R = importlib.util.module_from_spec(_spec)
sys.modules["robot_model_a"] = R
_spec.loader.exec_module(R)

# deposition carrier (design/substrate/cad/model.py dc_l, dc_w, dc_t, notch): holding gap = notch-apex width
# (32 - 2 x 3) + the 0.58 mm ping A keeps; arriving gap 36 mm (robot_check_c.py's numbers for the same outline)
CARRIER = dict(carrier_l=44.0, carrier_w=32.0, carrier_t=3.0, grip_gap=26.58, open_gap=36.0)
DOCK_GAP = 500.0        # fit.py: docking axis 500 mm from the frame's face (MiR's VL-marker wall spacing)
APPROACH = 160.0        # ping A's hotel approach height above the hand-off
HUB_Y = -300.0          # agent-proposed hub beside the load lock, between the robot and the lock (DEC-712's idea)
HUB_Z = 1250.0          # ping A's hub height (DEC-712)
HW_LIMITS = np.radians([360, 360, 180, 360, 360, 360])   # UR12e-1300 tech sheet (elbow +/-180)


def evaporator_meshes(skip):
    """Evaporator parts as trimeshes in the world (its frame lifted to z_center), minus the carrier being handled."""
    spec = importlib.util.spec_from_file_location("evap_model", ROOT / "design" / "substrate" / "cad" / "model.py")
    M = importlib.util.module_from_spec(spec)
    sys.modules["evap_model"] = M
    spec.loader.exec_module(M)
    load, _ = M.tray_positions()
    parts = M.build(tray_x=load, lid_open=True, gate_open=False)
    env = {}
    for k, v in parts.items():
        if k in skip:
            continue
        m = R.to_trimesh(v["shape"], 0.5)
        m.apply_translation((0, 0, M.V["z_center"]))
        env["evap_" + k] = m
    return env, M


def finger_detail(dock_dx: float = 0.0) -> int:
    """Closest points between the fingers and the tray with the carrier seated (the bottom of the place), at the slots
    and wrist yaws reach.json chose."""
    import trimesh
    for k, v in CARRIER.items():
        R.P[k] = v
    R.CARR.C.update(l=CARRIER["carrier_l"], w=CARRIER["carrier_w"], t=CARRIER["carrier_t"])
    fit = json.loads((OUT / "evap_parts.json").read_text())
    chosen = json.loads((OUT / "reach.json").read_text())["wrist_yaw"]
    face = -max(-fit["parts"]["load_lock"][2], fit["parts"]["gate_valve"][3], fit["parts"]["load_lock"][3]) - 40.0
    dock = (fit["tray_load_x"] + dock_dx - R.P["arm_mount_x"], face - DOCK_GAP, 0.0)
    zc = fit["z_center_above_floor"]
    z_h = zc + fit["carrier_bottom_z"]
    spec = importlib.util.spec_from_file_location("evap_model", ROOT / "design" / "substrate" / "cad" / "model.py")
    M = importlib.util.module_from_spec(spec)
    sys.modules["evap_model"] = M
    spec.loader.exec_module(M)
    load, _ = M.tray_positions()
    tray = R.to_trimesh(M.build(tray_x=load, lid_open=True, gate_open=False)["tray"]["shape"], 0.1)
    tray.apply_translation((0, 0, zc))
    top = zc + M.V["tray_z"]
    arm = R.Arm("ur12e")
    robot = R.Robot(arm, {k: R.to_trimesh(v) for k, v in R.cq_parts().items()})
    t_robot = R.robot_base_tf(dock)
    t_arm = R.arm_base_tf(t_robot)
    rows = []
    for label, k in (("near (carrier 1)", 0), ("far (carrier 8)", fit["n_pockets"] - 1)):
        x, yaw = fit["pocket_x"][k], chosen[label]["wrist_yaw_deg"]
        q = arm.ik(R.grip_target((x, 0.0, z_h), yaw), t_arm, R.seeds_for(arm, np.array(R.STOW_Q)))[0]
        meshes = robot.posed(t_robot, q, CARRIER["grip_gap"], True)
        cm = trimesh.collision.CollisionManager()
        cm.add_object("tray", tray)
        for n in ("finger_0", "finger_1"):
            d, data = cm.min_distance_single(meshes[n], return_data=True)
            pt, pf = data.point("tray"), data.point("__external")
            rows.append(dict(slot=label, wrist_yaw_deg=yaw, finger=n, mm=round(float(d), 2),
                             tray_point_rel_pocket=[round(pt[0] - x, 2), round(pt[1], 2), round(pt[2] - top, 2)],
                             finger_point_rel_pocket=[round(pf[0] - x, 2), round(pf[1], 2), round(pf[2] - top, 2)],
                             finger_bottom_below_tray_top=round(top - meshes[n].bounds[0][2], 2)))
    relief_y = M.V["dc_w"] / 2 - 4.0
    out = dict(generated_by="design/substrate/catalyst-module/fit/reach.py --finger-detail",
               frame="relative to the pocket's center: x along the tray, y across it, z from the tray's top face",
               rows=rows, relief_inner_wall_y=relief_y,
               reading=f"the fingers' V-inserts come {min(r['mm'] for r in rows):.2f} mm from the inner wall of the "
                       f"tray's finger reliefs (|y| = {relief_y:.0f} mm, 4 mm inside the carrier's edge) with the "
                       f"carrier seated; ping A counts under 1.5 mm as contact. Starting the reliefs 5 mm inside the "
                       f"carrier's edge (design/substrate/cad/model.py, tray_shape) would give "
                       f"{min(r['mm'] for r in rows) + 1.0:.2f} mm by geometry (not rerun; that file is outside "
                       f"this folder)")
    (OUT / "finger_detail.json").write_text(json.dumps(out, indent=1))
    print(out["reading"])
    return 0


def main() -> int:
    import trimesh
    ap = argparse.ArgumentParser()
    ap.add_argument("--dock-dx", type=float, default=0.0, help="arm base along the tray from its center (+ to the arm)")
    ap.add_argument("--finger-detail", action="store_true", help="closest points, fingers to tray, carrier seated")
    a = ap.parse_args()
    if a.finger_detail:
        return finger_detail(a.dock_dx)
    t0 = time.time()
    for k, v in CARRIER.items():
        R.P[k] = v
    R.CARR.C.update(l=CARRIER["carrier_l"], w=CARRIER["carrier_w"], t=CARRIER["carrier_t"])
    fit = json.loads((OUT / "evap_parts.json").read_text())
    face = -max(-fit["parts"]["load_lock"][2], fit["parts"]["gate_valve"][3], fit["parts"]["load_lock"][3]) - 40.0
    xc = fit["tray_load_x"]
    dock = (xc + a.dock_dx - R.P["arm_mount_x"], face - DOCK_GAP, 0.0)
    zc = fit["z_center_above_floor"]
    z_h = zc + fit["carrier_bottom_z"]
    slots = {"near (carrier 1)": 0, "far (carrier 8)": fit["n_pockets"] - 1}
    arm = R.Arm("ur12e")
    parts = R.cq_parts()
    parts_tm = {k: R.to_trimesh(v) for k, v in parts.items()}
    robot = R.Robot(arm, parts_tm)
    rec_all, joint_margin, worst_pairs, chosen, tried = [], {}, {}, {}, {}
    env_cache = {}

    def movel(q, p0, p1, yaw, t_arm, n, opening, in_hand, phase, frames):
        line = []
        for i in range(1, n + 1):
            u = 0.5 - 0.5 * math.cos(math.pi * i / n)
            pt = tuple(a_ + (b_ - a_) * u for a_, b_ in zip(p0, p1))
            q = arm.ik(R.grip_target(pt, yaw), t_arm, [q])[0]
            line.append(q.copy())
            frames.append((q.copy(), opening, in_hand, phase))
        return q, line

    def replay(label, k, x, yaw):
        hand = (x, 0.0, z_h)
        hub = (x, HUB_Y, max(HUB_Z, z_h + APPROACH))
        vias = [hub, (x, 0.0, z_h + APPROACH), hand]
        recs = []
        for off in [(0, 0, 0)] + [(dx * 9.0, dy * 9.0, dyw * 1.5) for dx, dy, dyw in
                                  ((1, 1, 1), (-1, -1, -1), (1, -1, 1), (-1, 1, -1))]:
            t_robot = R.robot_base_tf((dock[0] + off[0], dock[1] + off[1], dock[2] + off[2]))
            t_arm = R.arm_base_tf(t_robot)
            q = np.array(R.STOW_Q)
            for v in vias:
                qv, perr, rerr = arm.ik(R.grip_target(v, yaw), t_arm, R.seeds_for(arm, q))
                fr = arm.frames(qv, t_arm)
                recs.append({"station": f"evaporator {label}, wrist yaw {yaw:.0f}", "via": [round(c, 1) for c in v],
                             "pos_err_mm": perr, "rot_err_deg": rerr, "q_deg": [round(math.degrees(c), 1) for c in qv],
                             "wrist_dist_mm": float(np.linalg.norm(fr[4][:3, 3] - fr[2][:3, 3])),
                             "tag": "" if off == (0, 0, 0) else f" (dock off {off[0]:+.0f},{off[1]:+.0f} mm, "
                                                                f"{off[2]:+.1f} deg)",
                             "margin_deg": float(np.degrees(np.min(HW_LIMITS - np.abs(qv)))),
                             "q_rad": [float(c) for c in qv]})
                q = qv
        # motion replay at the nominal dock (a place; a pick is the same path with the fingers the other way):
        # stow -> hub beside the load lock (joint move) -> over the slot -> down -> release -> up -> hub -> stow
        t_robot = R.robot_base_tf(dock)
        t_arm = R.arm_base_tf(t_robot)
        q_hub = np.array(recs[0]["q_rad"])
        frames = []
        q0 = np.array(R.STOW_Q)
        g, o = CARRIER["grip_gap"], CARRIER["open_gap"]
        for i in range(1, 17):
            u = 0.5 - 0.5 * math.cos(math.pi * i / 16)
            frames.append((q0 + (q_hub - q0) * u, g, True, "to hub"))
        q, _ = movel(q_hub, vias[0], vias[1], yaw, t_arm, 10, g, True, "over the slot", frames)
        q, _ = movel(q, vias[1], vias[2], yaw, t_arm, 12, g, True, "down", frames)
        for i in range(1, 7):
            frames.append((q.copy(), g + (o - g) * i / 6, False, "release"))
        q, _ = movel(q, vias[2], vias[1], yaw, t_arm, 12, o, False, "up", frames)
        q, _ = movel(q, vias[1], vias[0], yaw, t_arm, 10, o, False, "back to hub", frames)
        for i in range(1, 17):
            u = 0.5 - 0.5 * math.cos(math.pi * i / 16)
            frames.append((q + (q0 - q) * u, o, False, "stow"))
        if k not in env_cache:
            env_cache[k] = evaporator_meshes({f"dc{k + 1}", f"coupon{k + 1}"})[0]
        cm = trimesh.collision.CollisionManager()
        for n, m in env_cache[k].items():
            cm.add_object(n, m)
        carrier_world = parts_tm["carrier"].copy().apply_transform(R.carrier_tf(hand, yaw))
        cmin = {}
        for i, (qq, op, in_hand, ph) in enumerate(frames):
            meshes = robot.posed(t_robot, qq, op, in_hand)
            for n, m in meshes.items():
                d, other = cm.min_distance_single(m, return_name=True)
                if n == "carrier" and other == "evap_tray":
                    continue        # the carrier is set down on the tray
                key = (n, other)
                if key not in cmin or d < cmin[key][0]:
                    cmin[key] = (d, i, ph)
            if not in_hand and ph != "release":   # the released carrier stays: the hand must clear it going up
                cc = trimesh.collision.CollisionManager()
                cc.add_object("placed_carrier", carrier_world)
                for n in ("finger_0", "finger_1", "gripper", "camera", "bracket"):
                    d = cc.min_distance_single(meshes[n])
                    key = (n, "placed carrier")
                    if key not in cmin or d < cmin[key][0]:
                        cmin[key] = (d, i, ph)
        pairs = [dict(robot_part=n, nearest=o_, mm=round(float(d), 1), frame=i, phase=ph)
                 for d, n, o_, i, ph in sorted((d, n, o_, i, ph) for (n, o_), (d, i, ph) in cmin.items())[:12]]
        base = robot.posed(t_robot, np.array(R.STOW_Q), 34.0, False)
        bpairs = []
        for n in ("mir250_base", "top_module", "transport_pod"):
            d, o_ = cm.min_distance_single(base[n], return_name=True)
            bpairs.append(dict(robot_part=n, nearest=o_, mm=round(float(d), 1)))
        return recs, pairs, bpairs, len(frames)

    for label, k in slots.items():
        x = fit["pocket_x"][k]
        best = None
        for yaw in (0.0, 180.0):
            recs, pairs, bpairs, nfr = replay(label, k, x, yaw)
            dmin = min(p_["mm"] for p_ in pairs)
            tried[f"{label}, wrist yaw {yaw:.0f}"] = dict(min_mm=dmin, closest=pairs[:3])
            if best is None or dmin > best[0]:
                best = (dmin, yaw, recs, pairs, bpairs, nfr)
        dmin, yaw, recs, pairs, bpairs, nfr = best
        chosen[label] = dict(wrist_yaw_deg=yaw, frames=nfr)
        rec_all += recs
        joint_margin[label] = min(r["margin_deg"] for r in recs)
        worst_pairs[label] = pairs
        worst_pairs[label + " base"] = bpairs
    ok_reach, reach_rows = R.check_reach(rec_all, arm, [])
    thr = R.P["contact_threshold"]
    min_motion = {lab: min(p["mm"] for p in worst_pairs[lab]) for lab in slots}
    ok_motion = bool(all(v >= thr for v in min_motion.values()))
    ok_joint = bool(all(v > 0 for v in joint_margin.values()))
    res = dict(generated_by="design/substrate/catalyst-module/fit/reach.py", seconds=round(time.time() - t0),
               robot_model="design/robotics/cad/model.py (unchanged)", carrier=CARRIER,
               dock_in_evaporator_frame=[round(v, 1) for v in dock], dock_dx=a.dock_dx,
               handoff_z_above_floor=round(z_h, 1), approach_mm=APPROACH, slots={k: fit["pocket_x"][v] for k, v in
                                                                              slots.items()},
               reach_ok=bool(ok_reach), reach_limit_mm=round(0.95 * (abs(arm.joint_origins[2][0, 3]) +
                                                               abs(arm.joint_origins[3][0, 3])), 1),
               max_wrist_dist_mm=round(max(r["wrist_dist_mm"] for r in rec_all), 1),
               max_pos_err_mm=round(max(r["pos_err_mm"] for r in rec_all), 4),
               max_rot_err_deg=round(max(r["rot_err_deg"] for r in rec_all), 4),
               joint_margin_deg={k: round(v, 1) for k, v in joint_margin.items()}, joint_ok=bool(ok_joint),
               motion_threshold_mm=thr, motion_min_mm={k: round(v, 1) for k, v in min_motion.items()},
               motion_ok=bool(ok_motion), closest=worst_pairs, wrist_yaw=chosen, tried=tried,
               ik=[{k: v for k, v in r.items() if k != "q_rad"} for r in rec_all])
    OUT.mkdir(exist_ok=True)
    (OUT / "reach.json").write_text(json.dumps(res, indent=1))
    md = ["# The robot at the evaporator's load lock (ping A's model)", "",
          f"Generated by `reach.py` in {res['seconds']} s; `design/robotics/cad/model.py` unchanged; units mm. Dock in "
          f"the evaporator's frame (x along the tray, origin at the process cross's center): {res['dock_in_evaporator_frame']} "
          f"(robot center x, y, heading), arm base {a.dock_dx:+.0f} mm from the tray's center. Carrier bottom "
          f"{z_h:.1f} mm above the floor.", "",
          "| Check | Result | Value | Limit |", "|---|---|---|---|",
          f"| reach: every via solves (0.1 mm, 0.1 deg), also at 3x MiR's docking tolerance | "
          f"{'pass' if ok_reach else 'FAIL'} | worst {res['max_pos_err_mm']} mm, {res['max_rot_err_deg']} deg; "
          f"shoulder to wrist at most {res['max_wrist_dist_mm']:.0f} mm | {res['reach_limit_mm']:.0f} mm |",
          f"| joint limits (UR12e-1300 hardware) | {'pass' if ok_joint else 'FAIL'} | nearest limit "
          + ", ".join(f"{k}: {v:.0f} deg" for k, v in res["joint_margin_deg"].items()) + " | > 0 |",
          f"| place replay: every robot part to every evaporator part | {'pass' if ok_motion else 'FAIL'} | "
          + ", ".join(f"{k}: {v:.1f} mm" for k, v in res["motion_min_mm"].items()) + f" | {thr} mm |", "",
          "Wrist yaw per slot (the carrier is symmetric, so the hand may take it turned 180 deg; the replay keeps "
          "the yaw with the larger clearance): " + ", ".join(f"{k}: {v['wrist_yaw_deg']:.0f} deg" for k, v in
                                                             chosen.items()) + ". Both tried: " +
          "; ".join(f"{k} {v['min_mm']:.1f} mm" for k, v in tried.items()) + ".", "",
          "Closest approaches:", "", "| Slot | Robot part | Nearest | mm | Phase |", "|---|---|---|---|---|"]
    for lab in slots:
        for p in worst_pairs[lab][:6]:
            md.append(f"| {lab} | {p['robot_part']} | {p['nearest']} | {p['mm']} | {p['phase']} |")
        for p in worst_pairs[lab + " base"]:
            md.append(f"| {lab}, docked base | {p['robot_part']} | {p['nearest']} | {p['mm']} | stowed |")
    md += ["", "## IK at every via", ""] + reach_rows
    (OUT / "reach.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:12]))
    return 0 if (ok_reach and ok_motion and ok_joint) else 1


if __name__ == "__main__":
    raise SystemExit(main())

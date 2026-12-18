#!/usr/bin/env python3
"""Write out/checks.md (reach, joint limits, cycle times, clearances, MuJoCo, charging spot, consumables routes and
planted faults) from out/results.json and out/planted_faults.json, both written by run.py.

    /tmp/cadvenv/bin/python design/robotics/cell/report.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# same folders as cell.py (OUT_DIR) without importing the 3-D cell: CNT_CELL_LAYOUT=lab writes to design/lab-layout
OUT = (HERE / "out" if __import__("os").environ.get("CNT_CELL_LAYOUT", "pingA") == "pingA"
       else HERE.parents[1] / "lab-layout" / "out" / "cell")

NAMES = {"S1": "S1 fresh coupon: hotel to growth tray", "S2": "S2 grown forest: growth tray to the at-line indenter",
         "S3": "S3 unloading: tested forest to the hotel archive", "S4": "S4 docking to charge"}
FAULT_TEXT = {
    "shuttle": ("IF-17 unfixed: no load shuttle, the seat stays under the parked punch", "exact check, S2"),
    "standoff": ("the at-line dock back at the robotics model's 100 mm gap from the enclosure front",
                 "exact check, S2"),
    "hub": ("no hub transfers: one joint move from a station's approach to the pod's", "exact check, S2"),
    "pod_lid": ("the transport pod's lid stays shut while the arm places into it", "exact check, S2"),
    "dock": ("the robot docks 30 mm deeper into the MiR Charge 48V", "exact check, S4"),
    "grip": ("the Hand-E's force limit is 2 N per finger instead of 60 N", "MuJoCo, S1"),
    "keepout": ("a 0.6 x 0.4 m cart parked in the charging lane", "charging-spot check"),
    "pads": ("the robot stops 10 mm short of MiR's docked pose", "charging-spot check (pads on contacts)"),
    "centered": ("the MiR Charge 48V drawn centered on the docking line, as before ping G",
                 "charging-spot check (pads on contacts)"),
}
PART = {"arm_upperarm": "upper arm", "arm_forearm": "forearm", "arm_wrist1": "wrist 1", "arm_wrist2": "wrist 2",
        "arm_wrist3": "wrist 3", "gripper": "Hand-E", "finger_0": "finger", "finger_1": "finger",
        "camera": "D405 camera", "bracket": "camera bracket", "carrier": "carrier", "mir250_base": "MiR250 base",
        "top_module": "ER-FLEX top module", "extinguisher_322": "Amerex 322 on the robot",
        "transport_pod": "transport pod", "transport_pod_open": "transport pod (lid open)", "arm_base": "UR12e base",
        "arm_shoulder": "shoulder"}


def f1(x, nd=1):
    return "n/a" if x is None else f"{x:.{nd}f}"


def main() -> int:
    r = json.loads((OUT / "results.json").read_text())
    pf = json.loads((OUT / "planted_faults.json").read_text()) if (OUT / "planted_faults.json").exists() else {}
    L = []
    A = L.append
    A("# Robot cell checks: the mobile manipulator's four sequences")
    A("")
    A(f"Written by `report.py` from `results.json` (commit `{r['commit']}`, {r['date']}). Units are millimeters, "
      "seconds and degrees. The plan, the exact check, the MuJoCo run and the renders all use the same samples "
      "(10 ms apart).")
    A("")
    ex, mj, dk, rt = r.get("exact", {}), r.get("mujoco", {}), r.get("dock", {}), r.get("routes", {})
    A(f"**Result: {r['result']}**" + (f" (failing: {', '.join(r['fails'])})" if r["fails"] else "") + ".")
    A("")
    A("| Check | Result | What was measured | Limit and source |")
    A("|---|---|---|---|")
    rc = r["reach"]
    pe = max((x["pos_err_mm"] for x in rc["log"]), default=0.0)
    A(f"| Reach | {'pass' if not rc['failed'] and rc['max_wrist_dist_mm'] < rc['limit_mm'] else 'FAIL'} | "
      f"{rc['ik_solves']} IK solves (hubs, approaches, picks and places); worst position error {pe:.3f} mm; "
      f"shoulder to wrist at most {rc['max_wrist_dist_mm']:.0f} mm | under {rc['limit_mm']:.0f} mm (95 % of the "
      f"upper arm plus forearm, UR12e-1300 kinematics); errors under 0.1 mm and 0.1 deg |")
    jt = r["joints"]
    jm = min(j["hw_margin_deg"] for j in jt)
    sp = max(j["max_speed_deg_s"] / j["speed_limit_deg_s"] for j in jt)
    A(f"| Joint limits | {'pass' if jm >= 0 and sp <= 1 else 'FAIL'} | smallest margin to a hardware limit "
      f"{jm:.0f} deg; fastest joint at {100 * sp:.0f} % of its limit | UR12e-1300: +/-360 deg (elbow +/-180), "
      f"120 deg/s base and shoulder, 180 deg/s elbow and wrists (tech sheet) |")
    if ex:
        mins = {k: v["min_mm"] for k, v in ex["by_seq"].items()}
        A(f"| Exact collision check | {'pass' if not ex['n_fail'] and not ex['unresolved'] else 'FAIL'} | "
          f"{ex['checked']:,} of {ex['samples']:,} samples checked ({ex['queries']:,} distance queries), the rest "
          f"covered by a continuous bound; {ex['n_fail']} failing pairs, {ex['unresolved']} unresolved intervals; "
          f"closest approach " + ", ".join(f"{k} {v:.1f}" for k, v in sorted(mins.items())) +
          f" | {ex['threshold_mm']} mm between any robot part and anything in the cell (DAL's motion-replay "
          f"threshold); the carrier may touch only the surface it is set on |")
    if ex and ex.get("keepout"):
        ko = ex["keepout"]
        okk = all(v["min_mm"] >= v["limit_mm"] for v in ko.values())
        A(f"| Keep-outs (REQ-704) | {'pass' if okk else 'FAIL'} | closest robot part to "
          + "; ".join(f"the {k}: {v['min_mm']:.0f} mm ({PART.get(v['part'], v['part'])}, {v['seq']})"
                      for k, v in ko.items())
          + " | growth enclosure 20 mm, gas cabinet 500 mm (REQ-704) |")
    if mj:
        slip = mj["carrier_slip_mm"]
        dev = mj["set_down_dev"]
        tq = mj["max_torque_nm"]
        tl = mj["torque_limit_nm"]
        A(f"| MuJoCo simulation | {'pass' if 'MuJoCo' not in r['fails'] else 'FAIL'} | carrier slip in the fingers "
          f"at most {max(slip.values(), default=0):.2f} mm; set down within {max((v['mm'] for v in dev.values()), default=0):.2f} mm "
          f"of the plan; resting in the pod and hotel pockets within "
          f"{max((v['mm'] for v in mj.get('in_pocket', {}).values()), default=0):.2f} mm per axis; joint torque at most "
          f"{max(a / b for a, b in zip(tq, tl)) * 100:.0f} % of its limit | slip "
          f"{mj['limits']['slip_mm'][0]} mm, set-down {mj['limits']['set_down_mm'][0]} mm (agent-proposed); in a "
          f"pocket {mj['limits']['pocket_mm'][0]} mm per axis (its 1.5 mm clearance plus MuJoCo's contact give); UR12e "
          f"torque limits {', '.join(str(x) for x in tl)} N m |")
    if dk:
        lim = dk.get("mir_limits", {})
        blocked = sorted(set(dk.get("front_blocked_by", []) + dk.get("side_blocked_by", []) + dk["lane_blocked_by"]))
        A(f"| Charging spot (MiR's rules) | {'pass' if dk['ok'] else 'FAIL'} | the four pads under the MiR250's front "
          f"rest on the station's four contacts, at least {dk['pad_margin_mm']:.1f} mm inside each strip's edge, and "
          f"{dk['pad_margin_worst_mm']:.1f} mm at MiR's worst docking error; front bumper {dk['gap_mm']:.1f} mm from the "
          f"station's face ({dk['gap_worst_mm']:.1f} mm at worst); the plate with its contacts "
          f"{dk.get('plate_top_mm', 0):.0f} mm high under the robot's {lim.get('ground_clearance', 25):.0f} mm ground "
          f"clearance ({dk.get('underside_over_plate_mm', 0):.0f} mm to spare; the plate's thickness is an estimate); "
          f"free space {lim.get('front_space', 2800):.0f} mm "
          f"in front and {dk['side_clear_mm']:.0f} mm each side: "
          f"{'clear' if not blocked else 'blocked by ' + ', '.join(blocked)}; marker {dk['marker_to_wall_mm'][0]} and "
          f"{dk['marker_to_wall_mm'][1]} mm from the walls to its right and left; charger camera sees the docked "
          f"robot: {'yes' if dk['camera_sees_dock'] else 'no'} | MiR250 Specifications (2023): docking to a "
          f"VL-marker +/-{lim.get('dock_acc_x', 3):.0f} mm in x and y (p. 4); {lim.get('front_space', 2800):.0f} mm in "
          f"front of chargers (p. 5); {lim.get('side_space', 550):.0f} mm to the sides (p. 8); "
          f"{lim.get('wall_right', 700):.0f} and {lim.get('wall_left', 350):.0f} mm to walls right and left of the "
          f"marker (p. 7); ground clearance 25 to 28 mm (p. 1); bumper gap over {ex.get('threshold_mm', 1.5)} mm |")
    if rt:
        ok = sum(x["ok"] for x in rt["rows"])
        e = rt["ext"]
        A(f"| Consumables routes (people) | {'pass' if ok == len(rt['rows']) else 'FAIL'} | {ok} of "
          f"{len(rt['rows'])} routes have a path at the clear width they need (table below) | 711 mm on foot "
          f"(OSHA 1910.37(a)(3)); 860 mm with a cylinder hand truck (agent-proposed) |")
        A(f"| Extinguisher distance | {'pass' if e['ok'] else 'FAIL'} | farthest walk to an extinguisher "
          f"{e['worst_mm'] / 1000:.1f} m | {e['limit_mm'] / 1000:.1f} m: NFPA 10 Table 6.3.1.1, a 10-B unit in an "
          f"ordinary Class B hazard |")
    if pf:
        n_ok = sum(v.get("result") == "FAIL" for v in pf.values())
        A(f"| Planted faults | {'pass' if n_ok == len(pf) else 'FAIL'} | {n_ok} of {len(pf)} planted faults "
          f"caught (table below) | each must make its check fail |")
    A("")
    # cycle times
    A("## Cycle times")
    A("")
    A("Plan time from the first motion of a sequence to its last. \"Robot\" counts driving, arm motion, gripping, "
      "fiducial reads and docking settles; \"stations\" counts the growth tray, the shuttle and the lids; "
      "\"waits\" are placeholders for the growth run and the test, which are not to scale here.")
    A("")
    A("| Sequence | Total | Robot | Driving | Arm | Gripping | Stations | Waits |")
    A("|---|---|---|---|---|---|---|---|")
    for k, v in r["times"].items():
        A(f"| {NAMES[k]} | {v['total_s']:.1f} | {v['robot_s']:.1f} | {v.get('drive_s', 0):.1f} | "
          f"{v.get('arm_s', 0):.1f} | {v.get('grip_s', 0):.1f} | {v.get('station_s', 0):.1f} | {v.get('wait_s', 0):.1f} |")
    tot = sum(v["total_s"] for v in r["times"].values())
    A(f"| All four | {tot:.1f} | {sum(v['robot_s'] for v in r['times'].values()):.1f} | | | | | |")
    A("")
    A("REQ-310 asks for a run every 45 min; the robot's share of one run (S1 to S4) is "
      f"{sum(v['robot_s'] for v in r['times'].values()) / 60:.1f} min of robot time, so transfers are not what "
      "limits the run rate. Speeds are agent-proposed and inside the makers' limits (results.json, params).")
    A("")
    # joints
    A("## Joint limits")
    A("")
    A("| Joint | Range used (deg) | Hardware limit (deg) | Margin (deg) | Fastest (deg/s) | Limit (deg/s) |")
    A("|---|---|---|---|---|---|")
    for j in jt:
        A(f"| {j['joint']} | {j['min_deg']:.0f} to {j['max_deg']:.0f} | {j['hw_lo']:.0f} to {j['hw_hi']:.0f} | "
          f"{j['hw_margin_deg']:.0f} | {j['max_speed_deg_s']:.0f} | {j['speed_limit_deg_s']} |")
    A("")
    A("The planner keeps the elbow-up branch (DEC-708): shoulder lift between -180 and 0 deg, elbow between 0 and "
      "180 deg.")
    A("")
    if ex:
        A("## Clearances (exact check)")
        A("")
        A("The 20 closest approaches over all four sequences, one row per robot part and cell item. Negative means "
          "overlap. The carrier's contact with the surface it is set on is allowed during the last 20 mm and not "
          "listed.")
        A("")
        A("| mm | Sequence | Robot part | Nearest item | t (s) | Step |")
        A("|---|---|---|---|---|---|")
        for w in ex["worst"][:20]:
            A(f"| {w['mm']:.1f} | {w['seq']} | {PART.get(w['part'], w['part'])} | `{w['nearest']}` | {w['t']:.1f} | "
              f"{w['caption']} |")
        A("")
    if mj:
        A("## MuJoCo")
        A("")
        A(f"MuJoCo {mj['mujoco_version']}, {mj['geoms']} geoms ({mj['meshes']} meshes), {mj['sim_s']:.0f} s simulated "
          f"at 1 ms in {mj['wall_s'] / 60:.0f} min. The MiR250's x, y and heading, the six UR joints, the two "
          "fingers, the growth tray and the at-line shuttle are position servos tracking the plan; the carrier is a "
          f"free body held by the fingers' PEEK V-inserts in its two 90 deg side notches (as drawn; the servo limits "
          f"the grip to {mj['grip_force_n']:.0f} N per finger, friction 0.6) and set on pads, pockets (walls as "
          "drawn, 1.5 mm clearance per side) and seats by contact.")
        A("")
        A("| Sequence | Carrier slip in the fingers (mm) | Set-down vs. plan (mm) | Resting in a pocket, per axis (mm) "
          "| Closest approach, convex hulls (mm) |")
        A("|---|---|---|---|---|")
        for k in ("S1", "S2", "S3", "S4"):
            c = mj["clearance"].get(k, {})
            d = mj["set_down_dev"].get(k, {})
            pk = mj.get("in_pocket", {}).get(k, {})
            A(f"| {NAMES[k]} | {f1(mj['carrier_slip_mm'].get(k), 2)} | {f1(d.get('mm'), 2)}"
              f"{' (' + d['where'] + ')' if d.get('where') else ''} | {f1(pk.get('mm'), 2)}"
              f"{' (' + pk['where'] + ')' if pk.get('where') else ''} | {f1(c.get('min_mm'))} |")
        A("")
        te = mj["tracking_err"]
        A(f"Tracking: base within {te['base_mm']:.2f} mm and {te['base_heading_deg']:.2f} deg of the plan, joints "
          f"within {max(te['joints_deg']):.2f} deg. Torques at most "
          + ", ".join(f"{a:.0f}" for a in mj["max_torque_nm"]) + " N m (limits "
          + ", ".join(str(b) for b in mj["torque_limit_nm"]) + "). MuJoCo measures distance between convex hulls, so "
          "its clearances are lower bounds of the exact ones; near a pocket or a tray the hull of a part with a "
          "notch or a relief reads as touching.")
        A("")
    if rt:
        A("## Consumables and transfers")
        A("")
        A("Every consumable and how it moves. The robot's transfers are the four checked sequences; people carry "
          "the rest with the robot parked on its charger (the cell's lockout while people work in it). Paths are on "
          "the floor plan: every cell item that reaches below 1.8 m is an obstacle (its convex footprint), and "
          "\"widest\" is the narrowest point of the widest route.")
        A("")
        A("| Consumable | Moved by | Route | How often | Checked by |")
        A("|---|---|---|---|---|")
        A("| Fresh catalyst coupon on its quartz carrier (60 x 30 x 3 mm) | robot | hotel fresh pocket -> growth "
          "load-lock tray | one a run | S1: exact check and MuJoCo |")
        A("| Grown forest on its carrier | robot | growth tray -> transport pod (lidded) -> at-line indenter's "
          "shuttle seat | one a run | S2: exact check and MuJoCo |")
        A("| Tested forest on its carrier | robot | shuttle seat -> pod -> hotel archive pocket | one a run | S3: "
          "exact check and MuJoCo |")
        A("| Battery charge | robot | any station -> MiR Charge 48V | when the battery is low | S4 and the "
          "charging-spot check |")
        for x in rt["rows"]:
            how = ((f"{x['length_m']:.1f} m, widest {x['width_mm']:.0f} mm (needs {x['limit_mm']:.0f})"
                    if x["width_mm"] is not None else f"{x['length_m']:.1f} m, the two ends within reach")
                   if x["ok"] else f"FAIL: widest {f1(x['width_mm'], 0)} mm, needs {x['limit_mm']:.0f}")
            A(f"| {x['what']} | person{' with a hand truck' if x['mover'] == 'cart' else ''} | {x['frm']} -> "
              f"{x['to']} | {x['freq']} | floor route: {how} |")
        A("")
        A("Where each person's route ends: " + "; ".join(f"**{k}**, {v[1]}" for k, v in rt["dest"].items()) + ".")
        A("")
    if pf:
        A("## Planted faults")
        A("")
        A("Each fault is planted in a copy of the cell or the plan, and the check that should catch it is run on the "
          "sequence it touches. Every one must fail.")
        A("")
        A("| Fault | Check | Result | What the check found |")
        A("|---|---|---|---|")
        for k, v in pf.items():
            A(f"| {FAULT_TEXT[k][0]} | {FAULT_TEXT[k][1]} | {'caught' if v['result'] == 'FAIL' else 'MISSED'} | "
              f"{v['found']} |")
        A("")
    A("## What these checks don't cover")
    A("")
    A("- The pod and hotel lids open and close as station events (2 s each), not as arm motions; who opens them "
      "(the arm's fingers or a small actuator) is open.")
    A("- The plan docks exactly. MiR docks to a VL-marker within +/-3 mm and +/-0.5 deg; the wrist D405 reads each "
      "station's AprilTag and corrects the hand-off (POC-702, DEC-705), which the plan shows as a 1.5 s wait.")
    A("- The environment is the integrated cell at this commit with vendor CAD off (reconstructions); the balance, "
      "optical station, room and door are other tasks' placeholders (IF-08).")
    A("- MuJoCo's robot has no contacts of its own in the dynamics: its clearances are measured, and only the "
      "carrier touches the fingers, pads, pockets and seats.")
    A("- MuJoCo's contacts are soft: a carrier resting in the pod creeps across the pocket floor while the robot drives "
      "(to the pocket wall, 1.8 mm), which a real carrier would not do at the MiR250's 0.4 m/s^2 with friction 0.6. "
      "The pocket walls bound it and the V-notch re-centers it at the next pick. The growth tray's and the seat's "
      "locating features are not drawn yet, so there the carrier rests on flat pads.")
    A("")
    (OUT / "checks.md").write_text("\n".join(L) + "\n")
    print(f"wrote {OUT / 'checks.md'} ({len(L)} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

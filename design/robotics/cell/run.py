#!/usr/bin/env python3
"""Run the robot cell's checks: plan S1 to S4, check every sample exactly against the cell's CAD (check.py), simulate
the sequences in MuJoCo (mujoco_sim.py), route the consumables people carry and check the charging spot (routes.py,
dock_check below), and write out/results.json. report.py turns it into out/checks.md.

    CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python design/robotics/cell/cache_layout.py   # once, about 6 min
    CNT_VENDOR_CAD=off MUJOCO_GL=egl /tmp/cadvenv/bin/python -u design/robotics/cell/run.py
    ... run.py --plant-fault shuttle --out /tmp/pf     # each planted fault must FAIL (out/planted_faults.json)

Planted faults (each run only on the sequences it touches):
  shuttle   IF-17 unfixed: the at-line seat stays under the parked punch (no load shuttle)        exact check, S2
  standoff  the at-line dock back at the robotics model's 100 mm gap from the enclosure front          exact check, S2
  hub       no hub transfers: one joint move from a station's approach to the pod's                exact check, S2
  pod_lid   the transport pod's lid stays shut while the arm places into it                     exact check, S2
  dock      the robot docks 30 mm deeper into the MiR Charge 48V                                 exact check, S4
  grip      the Hand-E's force limit set to 2 N per finger                                       MuJoCo, S1
  keepout   a 0.6 x 0.4 m cart parked in the charging lane                                      dock check
  pads      the robot stops 10 mm short of MiR's docked pose (pads off the CAN contacts)         dock check
  centered  the MiR Charge 48V drawn centered on the docking line (the plate is 192 mm right)    dock check
"""
from __future__ import annotations

import argparse
import json
import os
import math
import pickle
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check as CK  # noqa: E402
import mujoco_sim as MS  # noqa: E402
import robot_mjcf as RM  # noqa: E402
import cell as CM  # noqa: E402
from cell import C, CELL, P, ROOM, CAMS, build_cell, load_cache, rob, box_tm, Item  # noqa: E402
from plan import LIM, plan_all  # noqa: E402

OUT = CM.OUT_DIR
FAULTS = {"shuttle": ("exact", ["S2"]), "standoff": ("exact", ["S2"]), "hub": ("exact", ["S2"]),
          "pod_lid": ("exact", ["S2"]), "dock": ("exact", ["S4"]), "grip": ("mujoco", ["S1"]),
          "keepout": ("dock", []), "pads": ("dock", []), "centered": ("dock", [])}
SIM_LIMITS = {"slip_mm": (0.5, "agent-proposed: the carrier may shift at most 0.5 mm in the fingers during a transfer "
                                "(the hotel pocket's clearance is 1.5 mm per side)"),
              "set_down_mm": (1.0, "agent-proposed: where the simulation sets the carrier down, within 1 mm of the "
                                   "plan's pose during the first second after release, and throughout on the "
                                   "growth tray's and the seat's flat pads"),
              "pocket_mm": (2.0, "resting in a walled pocket (transport pod R10, hotel R9) while the robot drives: "
                                 "within the pocket's 1.5 mm clearance per side plus 0.5 mm for MuJoCo's soft "
                                 "contact (solimp width), along each axis, and never lifted more than 0.5 mm"),
              "torque_frac": (1.0, "UR12e-1300 joint torque limits (UR ROS 2 description, robot_mjcf.LIMITS)")}


def commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                              text=True).stdout.strip()
    except Exception:
        return "unknown"


def seq_times(pl) -> dict:
    out = {}
    for seq in ("S1", "S2", "S3", "S4"):
        ev = [e for e in pl.events if e[0] == seq]
        if not ev:
            continue
        t0, t1 = ev[0][1], ev[-1][2]
        by = {}
        for _, a, b, kind, cap in ev:
            by[kind] = by.get(kind, 0.0) + (b - a)
        robot = sum(v for k, v in by.items() if k in ("drive", "arm", "grip")) + \
            sum(b - a for _, a, b, kind, cap in ev if kind == "wait" and ("AprilTag" in cap or "Docked" in cap))
        out[seq] = dict(t0=t0, t1=t1, total_s=t1 - t0, robot_s=robot, **{f"{k}_s": v for k, v in by.items()})
    return out


def joint_stats(pl) -> list:
    Q = np.array([s.q for s in pl.samples])
    t = np.array([s.t for s in pl.samples])
    dq = np.abs(np.gradient(Q, t, axis=0))
    lo, hi = LIM["q_lo"], LIM["q_hi"]
    pol_lo = np.radians([p[0] for p in RM.LIMITS["policy_deg"]])
    pol_hi = np.radians([p[1] for p in RM.LIMITS["policy_deg"]])
    rows = []
    for j, n in enumerate(RM.LIMITS["names"]):
        rows.append(dict(joint=n, min_deg=float(np.degrees(Q[:, j].min())), max_deg=float(np.degrees(Q[:, j].max())),
                         hw_lo=float(np.degrees(lo[j])), hw_hi=float(np.degrees(hi[j])),
                         hw_margin_deg=float(np.degrees(min(Q[:, j].min() - lo[j], hi[j] - Q[:, j].max()))),
                         policy_margin_deg=float(np.degrees(min(Q[:, j].min() - pol_lo[j], pol_hi[j] - Q[:, j].max()))),
                         max_speed_deg_s=float(np.degrees(dq[:, j].max())),
                         speed_limit_deg_s=RM.LIMITS["vel_deg_s"][j]))
    return rows


def robot_top_z(robot, arm, s) -> float:
    """Highest point of the robot (base, module, pod, stowed arm and hand) at a plan sample, mm."""
    rp = CK.RobotParts(robot)
    poses = rp.poses(s, arm)
    z = 0.0
    for n, M in poses.items():
        if n in rp.local:
            v = np.asarray(rp.local[n].vertices) @ M[:3, :3].T + M[:3, 3]
            z = max(z, float(v[:, 2].max()))
    return z


def dock_check(cell, extra_obstacle=None, z_top=1300.0) -> dict:
    """The charging spot, by MiR's rules (dock.py): the robot's four pads on the station's four contacts at the docked
    pose and at MiR's +/-3 mm docking error, the bumper clear of the station's face, MiR's free space in front of and
    beside the station kept free of anything lower than z_top (the docked robot's highest point plus 100 mm; a wall
    camera above it doesn't block the floor), the marker's distance to the walls, the straight docking lane, and the
    charger camera seeing the docked robot."""
    from shapely.geometry import box as sbox, Point
    import routes as RT
    import dock as DK
    K = rob.CHG.K
    dock = rob.CHARGER_DOCK
    rx = P["room_x"]
    hw = P["mir_width"] / 2
    lane = sbox(dock[0] - P["mir_length"] / 2 - C["charger_front_clear"], dock[1] - hw - 100.0, rx - K["depth"],
                dock[1] + hw + 100.0)
    polys = RT.footprints(cell, z_max=z_top)
    polys.pop("charger", None)
    polys.pop("charging_plate", None)
    if extra_obstacle is not None:
        polys["planted_cart"] = extra_obstacle
    in_lane = sorted(n for n, p in polys.items() if p.intersects(lane))
    mir = DK.check(rob, dock, footprints=polys, thr=CK.THR)
    # charger camera: the docked robot's center inside its field of view
    cam = next(c for c in CAMS if c["name"] == "cam_charger")
    R = CM.look_rot(cam["pos"], cam["look"])
    v = R.T @ (np.array([dock[0], dock[1], 300.0]) - np.array(cam["pos"]))
    ang_h = math.degrees(math.atan2(abs(v[0]), v[2]))
    ang_v = math.degrees(math.atan2(abs(v[1]), v[2]))
    seen = v[2] > 0 and ang_h <= cam["fov"][0] / 2 and ang_v <= cam["fov"][1] / 2
    ext = cell.extinguishers[0]
    ext_clear = Point(ext["xyz"][0], ext["xyz"][1]).distance(lane)
    ok = mir["ok"] and not in_lane and seen and ext_clear > 0
    side_blocked = sorted(set(mir["blocked"].get("side_right", []) + mir["blocked"].get("side_left", [])))
    return dict(ok=bool(ok), gap_mm=mir["bumper_gap_mm"], gap_worst_mm=mir["bumper_gap_worst_mm"],
                pad_margin_mm=mir["pad_margin_nominal_mm"], pad_margin_worst_mm=mir["pad_margin_worst_mm"],
                pads=mir["pads"], over_contacts=bool(mir["pad_margin_worst_mm"] > 0),
                plate_top_mm=mir["plate_top_mm"], underside_over_plate_mm=mir["underside_over_plate_mm"],
                unit_y=mir["unit_y"], front_space=mir["front_space"],
                front_blocked_by=mir["blocked"].get("front", []), side_clear_mm=DK.V["side_space"],
                side_blocked_by=side_blocked, marker_to_wall_mm=[mir["marker_to_wall_right_mm"],
                                                                  mir["marker_to_wall_left_mm"]],
                lane=[round(float(x)) for x in lane.bounds], lane_blocked_by=in_lane, z_top_mm=float(z_top),
                robot_x=[round(float(dock[0] - P["mir_length"] / 2), 1), round(float(dock[0] + P["mir_length"] / 2), 1)],
                camera_sees_dock=bool(seen), camera_angles_deg=(round(ang_h, 1), round(ang_v, 1)),
                extinguisher_to_lane_mm=float(ext_clear), mir_limits=mir["limits"], mir_sources=mir["sources"])


def dump_atomic(path: Path, obj) -> None:
    """Write text or a pickle to a temporary file and rename it, so a render reading the file never sees half of it."""
    tmp = path.with_name(path.name + ".tmp")
    if isinstance(obj, str):
        tmp.write_text(obj)
    else:
        with open(tmp, "wb") as f:
            pickle.dump(obj, f)
    os.replace(tmp, path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plant-fault", choices=sorted(FAULTS), default=None)
    ap.add_argument("--no-mujoco", action="store_true")
    ap.add_argument("--no-exact", action="store_true")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--seqs", default=None, help="comma-separated sequences to check and simulate (tests)")
    ap.add_argument("--workers", type=int, default=3, help="processes for the exact check")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    fault = a.plant_fault
    kind, seqs = FAULTS.get(fault, (None, None))
    if a.seqs:
        seqs = a.seqs.split(",")
    official = fault is None and not a.seqs      # the run whose plan, simulation and routes the renders use
    run_exact = not a.no_exact and (fault is None or kind == "exact")
    run_mj = not a.no_mujoco and (fault is None or kind == "mujoco")
    cache = load_cache()
    if fault == "shuttle":
        CM.C["shuttle_offset"] = 0.0          # the seat left under the parked punch
    if fault == "standoff":
        CM.C["atline_standoff"] = 0.0          # the robotics model's 100 mm gap to the at-line front
    if fault == "hub":
        import plan as PL
        PL.HUBS = False
    if fault == "dock":
        rob.CHARGER_DOCK = (rob.CHARGER_DOCK[0] + 30.0, rob.CHARGER_DOCK[1], rob.CHARGER_DOCK[2])
    if fault == "pads":
        rob.CHARGER_DOCK = (rob.CHARGER_DOCK[0] - 10.0, rob.CHARGER_DOCK[1], rob.CHARGER_DOCK[2])
    if fault == "centered":
        rob.CHARGER_UNIT_Y = rob.CHARGER_Y
    cell = build_cell(cache)
    print(f"cell: {len(cell.items)} items ({time.time() - t0:.0f} s); " + "; ".join(cell.notes), flush=True)
    arm = rob.Arm("ur12e")
    robot = rob.Robot(arm, cell.parts_tm)
    pl = plan_all(cell, arm)
    if fault == "pod_lid":
        for s in pl.samples:
            s.pod_lid = 0.0
    print(f"plan: {len(pl.samples)} samples, {pl.samples[-1].t:.1f} s ({time.time() - t0:.0f} s)", flush=True)
    ik_bad = [r for r in pl.ik_log if r["pos_err_mm"] > 0.1 or r["rot_err_deg"] > 0.1]
    reach_lim = 0.95 * (abs(arm.joint_origins[2][0, 3]) + abs(arm.joint_origins[3][0, 3]))
    wd_max = max(r["wrist_dist_mm"] for r in pl.ik_log)
    times = seq_times(pl)
    jst = joint_stats(pl)
    res = dict(commit=commit(), date=time.strftime("%Y-%m-%d"), plant_fault=fault,
               params={k: v for k, v in CELL.items()}, room={k: v for k, v in ROOM.items()}, notes=cell.notes,
               reach=dict(ik_solves=len(pl.ik_log), failed=ik_bad, max_wrist_dist_mm=wd_max, limit_mm=reach_lim,
                          log=pl.ik_log),
               times=times, joints=jst, events=[list(e) for e in pl.events])
    fails = []
    if ik_bad or wd_max >= reach_lim:
        fails.append("reach")
    if any(j["hw_margin_deg"] < 0 or j["max_speed_deg_s"] > j["speed_limit_deg_s"] for j in jst):
        fails.append("joint limits")
    if run_exact:
        ck = CK.run(cell, pl, robot, arm, seqs=seqs, workers=a.workers)
        worst_rows = sorted(((d, seq, n, pair, pl.samples[i].t, pl.samples[i].caption) for (seq, n, pair), (d, i) in
                             ck["worst"].items()), key=lambda r: r[0])
        res["exact"] = dict(checked=ck["checked"], samples=ck["samples"], queries=ck["queries"],
                            n_fail=len(ck["fails"]), fails=[list(map(str, f)) for f in ck["fails"][:60]],
                            unresolved=len(ck["unresolved"]), unresolved_list=[list(map(float, u)) for u in
                                                                              ck["unresolved"][:40]],
                            by_seq=ck["by_seq"], seconds=ck["seconds"], threshold_mm=CK.THR, keepout=ck["keepout"],
                            inside_enclosure=ck["inside_enclosure"],
                            seqs=seqs or ["S1", "S2", "S3", "S4"],
                            worst=[dict(mm=round(r[0], 1), seq=r[1], part=r[2], nearest=r[3], t=round(r[4], 2),
                                        caption=r[5]) for r in worst_rows[:80]])
        if ck["fails"] or ck["unresolved"]:
            fails.append("exact check")
    if run_mj:
        if fault == "grip":
            RM.GRIP_FORCE_N = 2.0
        mb = MS.build_model(cell, robot, pl, **({} if official else {"out_dir": out / "mjcf"}))
        skip_env = {e[0] for e in mb["env_names"] if e[1] in MS.CLEARANCE_SKIP or not e[3]}
        sim = MS.simulate(mb["xml"], pl, robot, only_seqs=seqs, skip_env=skip_env)
        clr = sim["clr"]
        by = {}
        for t, dmin, g1, g2, seq in clr:
            r = by.setdefault(seq, dict(min_mm=1e9))
            if dmin * 1000 < r["min_mm"]:
                env_name = next((e[1] for e in mb["env_names"] if e[0] == g2), g2)
                r.update(min_mm=dmin * 1000, robot_geom=g1, env=env_name, t=t)
        slip, dev = {}, {}
        for t, mm, seq in sim["slip"]:
            slip[seq] = max(slip.get(seq, 0.0), mm)
        pocket = {}
        for t, mm, seq, where, dx, dy, dz, since in sim["place_dev"]:
            if where in ("pod", "hotel") and since > 1.0:
                r = pocket.setdefault(seq, dict(mm=0.0))
                mx = max(abs(dx), abs(dy))
                if mx > r["mm"] or dz > r.get("lift_mm", -1e9):
                    r.update(lift_mm=max(dz, r.get("lift_mm", -1e9)))
                    if mx > r["mm"]:
                        r.update(mm=mx, t=t, where=where, dx=dx, dy=dy)
                continue
            r = dev.setdefault(seq, dict(mm=0.0))
            if mm > r["mm"]:
                r.update(mm=mm, t=t, where=where)
        te = sim["track_err"]
        tq = [float(x) for x in sim["max_torque"]]
        xml = Path(mb["xml"])
        res["mujoco"] = dict(model=str(xml.relative_to(HERE)) if xml.is_relative_to(HERE) else str(xml),
                             geoms=int(sim["model"].ngeom),
                             meshes=int(sim["model"].nmesh), sim_s=float(sim["data"].time), wall_s=sim["wall_s"],
                             clearance=by, carrier_slip_mm=slip, set_down_dev=dev, in_pocket=pocket, grip_force_n=RM.GRIP_FORCE_N,
                             tracking_err=dict(base_mm=float(max(te[0], te[1]) * 1000),
                                               base_heading_deg=float(math.degrees(te[2])),
                                               joints_deg=[float(math.degrees(x)) for x in te[3:9]],
                                               fingers_mm=float(max(te[9], te[10]) * 1000)),
                             max_torque_nm=tq, torque_limit_nm=RM.LIMITS["effort_nm"], limits=SIM_LIMITS,
                             mujoco_version=sim["version"])
        bad_slip = max(slip.values(), default=0.0) > SIM_LIMITS["slip_mm"][0]
        bad_dev = (max((r["mm"] for r in dev.values()), default=0.0) > SIM_LIMITS["set_down_mm"][0]
                   or max((r["mm"] for r in pocket.values()), default=0.0) > SIM_LIMITS["pocket_mm"][0]
                   or max((r["lift_mm"] for r in pocket.values()), default=0.0) > 0.5)
        bad_tq = any(x > lim for x, lim in zip(tq, RM.LIMITS["effort_nm"]))
        if bad_slip or bad_dev or bad_tq:
            fails.append("MuJoCo")
        if official:
            dump_atomic(CM.BUILD_DIR / "sim_rec.pkl", dict(rec=sim["rec"], clr=clr, qpos_names=[
                sim["model"].joint(j).name for j in range(sim["model"].njnt)]))
    if official or kind == "dock":
        import routes as RT
        cart = None
        if fault == "keepout":
            from shapely.geometry import box as sbox
            cx = rob.CHARGER_DOCK[0] - P["mir_length"] / 2 - 600.0
            cart = sbox(cx - 300, rob.CHARGER_Y - 200, cx + 300, rob.CHARGER_Y + 200)
        dk = dock_check(cell, cart, z_top=robot_top_z(robot, arm, pl.samples[-1]) + 100.0)
        res["dock"] = dk
        if not dk["ok"]:
            fails.append("charging spot")
        if official:
            rt = RT.run(cell)
            res["routes"] = dict(rows=[{k: v for k, v in r.items() if k != "xy"} for r in rt["rows"]],
                                 ext=rt["ext"], points={k: list(v) for k, v in rt["points"].items()},
                                 dest={k: [list(v[0]), v[1]] for k, v in rt["dest"].items()},
                                 limits={k: list(v) for k, v in RT.LIMITS.items()}, ext_limit=list(RT.EXT_TRAVEL))
            dump_atomic(CM.BUILD_DIR / "routes.pkl", dict(rows=rt["rows"], occ=rt["grid"].occ,
                                                            polys=rt["grid"].polys))
            if rt["fails"]:
                fails.append("routes")
    res["fails"] = fails
    res["result"] = "PASS" if not fails else "FAIL"
    res["seconds"] = time.time() - t0
    dump_atomic(out / "results.json", json.dumps(res, indent=1, default=float))
    if official:
        dump_atomic(CM.BUILD_DIR / "plan.pkl", pl.samples)
    summ = dict(times={k: round(v["total_s"], 1) for k, v in times.items()},
                exact_min_mm={k: round(v["min_mm"], 1) for k, v in res.get("exact", {}).get("by_seq", {}).items()},
                exact_fails=res.get("exact", {}).get("n_fail"), unresolved=res.get("exact", {}).get("unresolved"),
                mujoco=res.get("mujoco", {}).get("carrier_slip_mm"), dock=res.get("dock", {}).get("ok"))
    print(json.dumps(summ, default=float))
    print("RESULT:", res["result"], fails, f"({time.time() - t0:.0f} s)", flush=True)
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())

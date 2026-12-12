#!/usr/bin/env python3
"""Run the robot cell: plan S1 to S4, check every sample exactly against the cell's CAD, simulate in MuJoCo, and
write out/results.json, out/checks.md and out/plan_summary.csv.

    CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python design/robotics/cell/cache_layout.py   # once, about 4 min
    CNT_VENDOR_CAD=off MUJOCO_GL=egl /tmp/cadvenv/bin/python design/robotics/cell/run.py
    ... run.py --plant-fault shuttle    # the IF-17 fix removed: the place under the parked punch must FAIL
"""
from __future__ import annotations

import argparse
import json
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
from cell import C, CELL, P, ROOM, build_cell, load_cache, rob  # noqa: E402
from plan import LIM, plan_all  # noqa: E402

OUT = HERE / "out"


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
            k = "station" if kind == "station" else kind
            by[k] = by.get(k, 0.0) + (b - a)
        robot = sum(v for k, v in by.items() if k in ("drive", "arm", "grip")) + \
            sum(b - a for _, a, b, kind, cap in ev if kind == "wait" and ("AprilTag" in cap or "Docked" in cap))
        out[seq] = dict(t0=t0, t1=t1, total_s=t1 - t0, robot_s=robot, **{f"{k}_s": v for k, v in by.items()})
    return out


def joint_stats(pl) -> dict:
    Q = np.array([s.q for s in pl.samples])
    t = np.array([s.t for s in pl.samples])
    dq = np.abs(np.gradient(Q, t, axis=0))
    lo, hi = LIM["q_lo"], LIM["q_hi"]
    pol_lo = np.radians([p[0] for p in RM.LIMITS["policy_deg"]])
    pol_hi = np.radians([p[1] for p in RM.LIMITS["policy_deg"]])
    rows = []
    for j, n in enumerate(RM.LIMITS["names"]):
        rows.append(dict(joint=n, min_deg=float(np.degrees(Q[:, j].min())), max_deg=float(np.degrees(Q[:, j].max())),
                         hw_margin_deg=float(np.degrees(min(Q[:, j].min() - lo[j], hi[j] - Q[:, j].max()))),
                         policy_margin_deg=float(np.degrees(min(Q[:, j].min() - pol_lo[j], pol_hi[j] - Q[:, j].max()))),
                         max_speed_deg_s=float(np.degrees(dq[:, j].max())),
                         speed_limit_deg_s=RM.LIMITS["vel_deg_s"][j]))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plant-fault", choices=["shuttle", "dock"], default=None)
    ap.add_argument("--no-mujoco", action="store_true")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cache = load_cache()
    cell = build_cell(cache)
    if a.plant_fault == "shuttle":
        # IF-17 unfixed: the seat stays under the parked punch (the station not moved back), so the hand-off is at the
        # test position
        import cell as CM
        CM.C["shuttle_offset"] = 0.0
        cell = build_cell(cache)
    print(f"cell: {len(cell.items)} items ({time.time() - t0:.0f} s); " + "; ".join(cell.notes))
    arm = rob.Arm("ur12e")
    robot = rob.Robot(arm, cell.parts_tm)
    pl = plan_all(cell, arm)
    if a.plant_fault == "dock":
        pass
    print(f"plan: {len(pl.samples)} samples, {pl.samples[-1].t:.1f} s ({time.time() - t0:.0f} s)")
    ik_bad = [r for r in pl.ik_log if r["pos_err_mm"] > 0.1 or r["rot_err_deg"] > 0.1]
    reach_lim = 0.95 * (abs(arm.joint_origins[2][0, 3]) + abs(arm.joint_origins[3][0, 3]))
    wd_max = max(r["wrist_dist_mm"] for r in pl.ik_log)
    times = seq_times(pl)
    jst = joint_stats(pl)
    ck = CK.run(cell, pl, robot, arm)
    res = dict(commit=commit(), date=time.strftime("%Y-%m-%d"), params={k: v for k, v in CELL.items()},
               room={k: v for k, v in ROOM.items()}, notes=cell.notes,
               reach=dict(ik_solves=len(pl.ik_log), failed=ik_bad, max_wrist_dist_mm=wd_max, limit_mm=reach_lim),
               times=times, joints=jst,
               exact=dict(checked=ck["checked"], samples=ck["samples"], queries=ck["queries"],
                          n_fail=len(ck["fails"]), fails=[list(map(str, f)) for f in ck["fails"][:40]],
                          unresolved=len(ck["unresolved"]), by_seq=ck["by_seq"], seconds=ck["seconds"],
                          threshold_mm=CK.THR))
    worst_rows = sorted(((d, seq, n, pair, pl.samples[i].t, pl.samples[i].caption) for (seq, n, pair), (d, i) in
                         ck["worst"].items()), key=lambda r: r[0])
    res["exact"]["worst"] = [dict(mm=round(r[0], 1), seq=r[1], part=r[2], nearest=r[3], t=round(r[4], 2),
                                  caption=r[5]) for r in worst_rows[:60]]
    if not a.no_mujoco:
        mb = MS.build_model(cell, robot, pl)
        sim = MS.simulate(mb["xml"], pl, robot)
        clr = sim["clr"]
        by = {}
        for t, dmin, g1, g2, seq in clr:
            r = by.setdefault(seq, dict(min_mm=1e9))
            if dmin * 1000 < r["min_mm"]:
                env_name = next((e[1] for e in mb["env_names"] if e[0] == g2), g2)
                r.update(min_mm=dmin * 1000, robot_geom=g1, env=env_name, t=t)
        slip = {}
        for t, mm, seq in sim["slip"]:
            slip[seq] = max(slip.get(seq, 0.0), mm)
        te = sim["track_err"]
        res["mujoco"] = dict(model=str(mb["xml"].relative_to(HERE)), geoms=int(sim["model"].ngeom),
                             meshes=int(sim["model"].nmesh), sim_s=float(sim["data"].time),
                             clearance=by, carrier_slip_mm=slip,
                             tracking_err=dict(base_mm=float(max(te[0], te[1]) * 1000),
                                               base_heading_deg=float(math.degrees(te[2])),
                                               joints_deg=[float(math.degrees(x)) for x in te[3:9]],
                                               fingers_mm=float(max(te[9], te[10]) * 1000)),
                             max_torque_nm=[float(x) for x in sim["max_torque"]],
                             torque_limit_nm=RM.LIMITS["effort_nm"])
        # carrier final positions: where the sim left it vs. the plan
        d = sim["data"]
        cb = sim["model"].body("carrier").id
        res["mujoco"]["carrier_final_mm"] = [float(x * 1000) for x in d.xpos[cb]]
        with open(HERE / "build" / "sim_rec.pkl", "wb") as f:
            pickle.dump(dict(rec=sim["rec"], clr=clr, qpos_names=[sim["model"].joint(j).name for j in
                                                                range(sim["model"].njnt)]), f)
    (out / "results.json").write_text(json.dumps(res, indent=1, default=float))
    with open(HERE / "build" / "plan.pkl", "wb") as f:
        pickle.dump(pl.samples, f)
    print(json.dumps(dict(times=times, exact_by_seq=ck["by_seq"], fails=len(ck["fails"]),
                          mujoco=res.get("mujoco", {}).get("clearance")), indent=1, default=float)[:4000])
    ok = (not ik_bad and wd_max < reach_lim and not ck["fails"] and not ck["unresolved"])
    print("RESULT:", "PASS" if ok else "FAIL", f"({time.time() - t0:.0f} s)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

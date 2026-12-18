"""Option C's robot hand-off, checked with ping A's mobile-manipulator model (issue 84, child 1).

Ping A's model (design/robotics/cad/model.py) plans the UR12e on the MiR250 through every station and checks reach,
motion clearance (1.5 mm) and the growth enclosure's face keep-out (20 mm, REQ-704). Its growth station is a
placeholder: a tray 150 mm out of the face with the carrier's long axis pointing into the enclosure (yaw 90 deg).
Option C presents the carrier on its quartz sled on a fixed PEEK shelf 75 mm out of the face, long axis along the
tube (yaw 0), at the same seat height (1059 mm above the floor). This script swaps ping A's tray for option C's
hardware (model_c.py at the hand-off: shelf, bracket, door valve, sled, alumina post, y-arm rod and key), turns the
carrier to yaw 0, sets ping A's carrier and gripper gaps to the growth carrier (44 x 32 x 1.6 mm, IF-01), and
re-runs ping A's reach, motion and keep-out checks on the growth station's frames. Nothing in ping A's file changes.

Run (CAD venv, after model_c.py):  python design/growth/options/robot_check_c.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "design" / "robotics" / "cad"))
_spec = importlib.util.spec_from_file_location("robot_model_a", ROOT / "design" / "robotics" / "cad" / "model.py")
R = importlib.util.module_from_spec(_spec)
sys.modules["robot_model_a"] = R
_spec.loader.exec_module(R)
sys.path.insert(0, str(HERE / "cad"))
import model_c as M  # noqa: E402

OUT = HERE / "cad" / "out"
# growth carrier (IF-01, DEC-201): 44 x 32 x 1.6 mm with two 90 deg V-notches 3 mm deep on the 44 mm sides.
# Ping A's gaps scale with it: holding gap = notch-apex width (32 - 2 x 3 = 26) + the 0.58 mm ping A keeps; arriving
# gap 36 mm keeps ping A's 2 mm per side outside the carrier's edge. Agent-proposed until the robot task re-runs it.
CARRIER = dict(carrier_l=44.0, carrier_w=32.0, carrier_t=1.6, grip_gap=26.58, open_gap=36.0)
C_PARTS = ["shelf", "shelf_bracket", "gate_door", "adapter_door", "y_arm_rod", "y_arm_key", "sled", "sled_post"]


def c_to_a(p: M.Params) -> np.ndarray:
    """Option C's frame to ping A's world: the face plane on ping A's FACE_Y, the hand-off on x = 2400, and the
    tube axis at the height info() gives above the floor."""
    xs, ys = M.x_positions(p), M.y_positions(p)
    info = M.info(p) if hasattr(M, "info") else json.loads((OUT / "info_c.json").read_text())
    z_axis = info.get("tube_axis_above_floor_mm", 1066.6)
    t = np.eye(4)
    t[:3, 3] = (2400.0 - xs["x_ll"], R.FACE_Y - ys["face"], z_axis)
    return t


def main() -> int:
    import trimesh
    t0 = time.time()
    for k, v in CARRIER.items():
        R.P[k] = v
    # ping A's carrier part (design/robotics/cad/parts/carrier) drawn at the growth carrier's size, pocket and notches
    R.CARR.C.update(l=CARRIER["carrier_l"], w=CARRIER["carrier_w"], t=CARRIER["carrier_t"], pocket=15.6, pocket_depth=0.3,
                    code=6.0, code_x=16.0)
    p = M.P0
    T = c_to_a(p)
    Pc = M.build(p, "handoff", 1.0, False)
    # option C's carrier in ping A's world: it must land on ping A's hand-off point
    cb = M.solid(Pc, "carrier").BoundingBox()
    c_bottom = T @ np.array([(cb.xmin + cb.xmax) / 2, (cb.ymin + cb.ymax) / 2, cb.zmin, 1.0])
    sts = {s.name: s for s in R.stations()}
    g = sts["growth"]
    miss = np.array(c_bottom[:3]) - np.array(g.handoff)
    g.carrier_yaw = 0.0
    g.boxes = [b for b in g.boxes if b.name not in ("loadlock_tray", "tray_support", "pads_growth")]
    extra = R.static_boxes()
    arm = R.Arm("ur12e")
    parts = R.cq_parts()
    parts_tm = {k: R.to_trimesh(v) for k, v in parts.items()}
    robot = R.Robot(arm, parts_tm)
    frames, ik = R.plan(arm, sts)
    pert = []
    for dx, dy, dyaw in ((1, 1, 1), (-1, -1, -1), (1, -1, 1), (-1, 1, -1)):
        off = (dx * R.P["dock_tol_xy"] * 3, dy * R.P["dock_tol_xy"] * 3, dyaw * R.P["dock_tol_yaw_deg"] * 3)
        _, ikp = R.plan(arm, sts, n_drive=2, n_arm=2, dock_offset=off)
        for r in ikp:
            r["tag"] = f" (dock off {off[0]:+.0f},{off[1]:+.0f} mm, {off[2]:+.1f} deg)"
        pert += ikp
    ik_g = [r for r in ik if r["station"] == "growth"]
    pert_g = [r for r in pert if r["station"] == "growth"]
    ok_reach, reach_rows = R.check_reach(ik_g, arm, pert_g)
    env = R.env_meshes(sts, extra, parts_tm)
    for k in C_PARTS:
        m = R.to_trimesh(_moved(M.solid(Pc, k), T))
        # the sled is named as ping A's pads so the placed carrier may rest on it (ping A ignores carrier-pad contact);
        # the fingers, gripper and arm are still checked against it
        env["pads_growth" if k == "sled" else f"optionC_{k}"] = (m, None)
    frames_g = [f for f in frames if f.station == "growth" and f.phase == "arm"]
    ok_motion, motion_rows, stats = R.check_motion(frames_g, robot, env, sts)
    ok_keep, keep_rows = R.check_keepout(stats)
    rows = [
        "# Option C hand-off, checked with ping A's robot model", "",
        f"Generated by `design/growth/options/robot_check_c.py` ({time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}, "
        f"{time.time() - t0:.0f} s) with `design/robotics/cad/model.py` unchanged; units mm. Ping A's growth tray is "
        "replaced by option C's shelf, door valve, sled, post and y-arm rod and key (`model_c.py`, configuration "
        "'handoff'), the carrier turns to yaw 0 (long axis along the tube) and ping A's carrier and gripper gaps are "
        f"set to the growth carrier ({CARRIER}). Only the growth station's arm frames are replayed.", "",
        f"Option C's carrier bottom lands {np.linalg.norm(miss):.2f} mm from ping A's hand-off point "
        f"({', '.join(f'{v:+.2f}' for v in miss)} mm in x, y, z).", "",
        "## Reach (IK at every via point; docking tolerance x3 at the corners)", ""] + reach_rows + [
        "", f"## Motion replay ({stats['frames']} frames at the growth station, threshold {R.P['contact_threshold']} mm)",
        "", "Closest approaches:", ""] + motion_rows[:14] + [""]
    if stats["fails"]:
        rows += ["Failures (first 20):", ""] + [f"- {x}" for x in stats["fails"]] + [""]
    rows += ["## Keep-out", ""] + keep_rows + ["", "## Summary", "", "| Check | Result |", "|---|---|",
             f"| carrier lands on ping A's hand-off point (limit 0.5 mm) | {'pass' if np.linalg.norm(miss) < 0.5 else 'FAIL'} |",
             f"| reach at yaw 0 | {'pass' if ok_reach else 'FAIL'} |",
             f"| motion replay against option C's hardware | {'pass' if ok_motion else 'FAIL'} |",
             f"| face keep-out (REQ-704) | {'pass' if ok_keep else 'FAIL'} |", ""]
    (OUT / "robot_check_c.md").write_text("\n".join(rows) + "\n")
    print("\n".join(rows[-8:]))
    return 0 if (ok_reach and ok_motion and ok_keep and np.linalg.norm(miss) < 0.5) else 1


def _moved(shape, T):
    """A CadQuery shape moved by the translation in T (no rotation between the two frames), as a trimesh."""
    import cadquery as cq
    return cq.Workplane("XY").newObject([shape.translate(cq.Vector(*T[:3, 3]))])


if __name__ == "__main__":
    raise SystemExit(main())

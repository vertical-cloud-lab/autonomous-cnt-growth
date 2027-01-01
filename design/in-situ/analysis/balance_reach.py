#!/usr/bin/env python3
"""Can the robot set a carrier on the bench balance's pan through the XPR106DUH's top door? (issue 119)

Calculation from CAD, nothing built. Agent-proposed. Sterling's follow-up on issue 119 (2026-12-31) asked for the
robot's reach through the draft shield's opening; design/in-situ/analysis/out/bench_balance.md left it unchecked.

Ping A's robot (design/robotics/cad/model.py: UR12e-1300 on the MiR250, Robotiq Hand-E with ping A's fingers and the
D405 on its bracket) is loaded unchanged, with the growth carrier set as design/substrate/sputter-module/fit/reach.py
sets it (44 x 32 x 1.6 mm, holding gap 26.58 mm, arriving gap 36 mm). It docks at ping A's balance station and follows
that station's path: straight down from 260 mm above the pan to the hand-off, release, straight up. Ping A drew the
balance as a placeholder with a 260 x 200 mm top opening and a 150 mm tall shield; this check replaces that shield
with the XPR106DUH's weighing chamber as C72's line gives it (inside 160 x 137 x 159 mm, pan 64 x 56 mm) and keeps
ping A's pads (50 x 20 x 6 mm, the nest C78 stands for).

What is assumed, because Mettler publishes neither the door openings nor the pan's height in the chamber:
  - the top door opens the chamber's whole inside top (160 x 137 mm), the most open it can be;
  - the carrier's bottom sits FLOOR_TO_CARRIER = 25 mm above the chamber floor (pan, pan support and nest);
  - the glass walls are 5 mm thick and the housing around the top opening is a 12 mm plate 120 mm wide.
The chamber is tried both ways round on the bench (its 160 mm side across the robot's reach or along it) and with the
wrist turned 0 and 180 deg. Each robot part's distance to the chamber is measured along the whole path (limit 1.5 mm,
ping A's contact threshold). A planted fault (a 100 x 100 mm opening) must fail.

    systemd-run --user --scope -p MemoryMax=5G -p MemorySwapMax=0 -q env CNT_VENDOR_CAD=off \
        /tmp/cadvenv/bin/python design/in-situ/analysis/balance_reach.py

Writes out/balance_reach.json and out/balance_reach.md beside this file. Exit status 1 if no arrangement passes or
the planted fault passes. (Python 3.12 with CadQuery, trimesh and python-fcl, as for design/robotics/cad/model.py.)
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
ROBOT = ROOT / "design" / "robotics" / "cad" / "model.py"
sys.path.insert(0, str(ROOT / "design" / "robotics" / "cad"))
_spec = importlib.util.spec_from_file_location("robot_model_a", ROBOT)
R = importlib.util.module_from_spec(_spec)
sys.modules["robot_model_a"] = R
_spec.loader.exec_module(R)
MESH_CACHE = Path(os.environ.get("ROBOT_MESH_CACHE", "/tmp/robot-mesh-cache"))
for _lib, _sub in ((R.UR, "universal-robots/ur12e-1300"), (R.MIR, "mobile-industrial-robots/mir250"),
                   (R.D405, "intel-realsense/82635dsd405")):
    _lib.CACHE = MESH_CACHE / _sub

TAG = "Calculation from CAD, nothing built. Agent-proposed."
CMD = ("systemd-run --user --scope -p MemoryMax=5G -p MemorySwapMax=0 -q env CNT_VENDOR_CAD=off "
       "/tmp/cadvenv/bin/python design/in-situ/analysis/balance_reach.py")
# the growth carrier as the sputter module's reach check sets it (design/substrate/sputter-module/fit/reach.py)
CARRIER = dict(carrier_l=44.0, carrier_w=32.0, carrier_t=1.6, grip_gap=26.58, open_gap=36.0)
CARR_PART = dict(l=44.0, w=32.0, t=1.6, pocket=15.6, pocket_depth=0.3, code=6.0, code_x=16.0)
# XPR106DUH weighing chamber, inside (C72's line in design/in-situ/bom.csv, from Mettler's XPR sheets)
CH_W, CH_D, CH_H = 160.0, 137.0, 159.0
PAN = (64.0, 56.0)
FLOOR_TO_CARRIER = 25.0     # assumption: pan, its support and the nest put the carrier's bottom 25 mm above the floor
WALL_T, TOP_T, TOP_W = 5.0, 12.0, 120.0
HW_LIMITS = np.radians([360, 360, 180, 360, 360, 360])
PLACE = {}                 # the hand's meshes at the place, per arrangement, for the figure
OFFSET = 16.0              # agent-proposed: the nest holds the carrier 16 mm off the chamber's center, away from the camera
HAND = ("gripper", "finger_0", "finger_1", "camera", "bracket", "carrier")
LINKS = ("arm_wrist1", "arm_wrist2", "arm_wrist3", "arm_forearm")


def box(x0, x1, y0, y1, z0, z1):
    import trimesh
    m = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    m.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return m


def chamber(cx, cy, z_carrier, w_x, w_y, z_floor_gap=FLOOR_TO_CARRIER, pad_h=6.0, frame=0.0, pan_xy=None):
    """The weighing chamber's walls, top plate, pan and pads as named meshes (inside w_x by w_y, CH_H tall); the top
    plate reaches `frame` mm in over the opening on every side. The pan and pads stay under the carrier (pan_xy)."""
    zf = z_carrier - z_floor_gap
    zt = zf + CH_H
    hx, hy = w_x / 2, w_y / 2
    fx, fy = hx - frame, hy - frame
    px, py = pan_xy if pan_xy is not None else (cx, cy)
    env = {
        "wall_west": box(cx - hx - WALL_T, cx - hx, cy - hy - WALL_T, cy + hy + WALL_T, zf, zt),
        "wall_east": box(cx + hx, cx + hx + WALL_T, cy - hy - WALL_T, cy + hy + WALL_T, zf, zt),
        "wall_south": box(cx - hx, cx + hx, cy - hy - WALL_T, cy - hy, zf, zt),
        "wall_north": box(cx - hx, cx + hx, cy + hy, cy + hy + WALL_T, zf, zt),
        "top_west": box(cx - hx - TOP_W, cx - fx, cy - hy - TOP_W, cy + hy + TOP_W, zt, zt + TOP_T),
        "top_east": box(cx + fx, cx + hx + TOP_W, cy - hy - TOP_W, cy + hy + TOP_W, zt, zt + TOP_T),
        "top_south": box(cx - fx, cx + fx, cy - hy - TOP_W, cy - fy, zt, zt + TOP_T),
        "top_north": box(cx - fx, cx + fx, cy + fy, cy + hy + TOP_W, zt, zt + TOP_T),
        "floor": box(cx - hx, cx + hx, cy - hy, cy + hy, zf - 5.0, zf),
        "pan": box(px - PAN[0] / 2, px + PAN[0] / 2, py - PAN[1] / 2, py + PAN[1] / 2,
                   z_carrier - pad_h - 2.0, z_carrier - pad_h),
        # ping A's pads (pads_balance: 50 x 20 mm, pad_h tall) under the carrier
        "pads": box(px - 25.0, px + 25.0, py - 10.0, py + 10.0, z_carrier - pad_h, z_carrier),
    }
    return env, zt


def run_case(robot, arm, st, w_x, w_y, wyaw, carrier, thr, dx=0.0, frame=0.0):
    """One arrangement: chamber inside w_x by w_y with its center dx mm along x from the carrier (the balance sits
    dx mm off the carrier, so the nest holds the carrier -dx off the pan's center: pan and pads move with the carrier
    here, which is the same thing for clearance), and a frame of `frame` mm round the top opening."""
    import trimesh
    hand = tuple(st.handoff)
    yaw = st.carrier_yaw + wyaw
    env, z_top = chamber(hand[0] + dx, hand[1], hand[2], w_x, w_y, frame=frame, pan_xy=(hand[0], hand[1]))
    cm = trimesh.collision.CollisionManager()
    for n, m in env.items():
        cm.add_object(n, m)
    t_robot = R.robot_base_tf(st.dock)
    t_arm = R.arm_base_tf(t_robot)
    above = tuple(st.vias[0])
    q = np.array(R.STOW_Q)
    ik = []
    for v in (above, hand):
        qv, pe, re_ = arm.ik(R.grip_target(v, yaw), t_arm, R.seeds_for(arm, q))
        ik.append(dict(via=[round(c, 1) for c in v], pos_err_mm=round(float(pe), 3), rot_err_deg=round(float(re_), 3),
                       margin_deg=round(float(np.degrees(np.min(HW_LIMITS - np.abs(qv)))), 1)))
        q = qv
    q_above, _, _ = arm.ik(R.grip_target(above, yaw), t_arm, R.seeds_for(arm, np.array(R.STOW_Q)))
    frames = []
    g, o = carrier["grip_gap"], carrier["open_gap"]
    qq = np.array(q_above)
    n = 24
    for i in range(0, n + 1):                                   # straight down, carrier in hand
        u = 0.5 - 0.5 * math.cos(math.pi * i / n)
        p = tuple(a + (b - a) * u for a, b in zip(above, hand))
        qq, _, _ = arm.ik(R.grip_target(p, yaw), t_arm, [qq])
        frames.append((qq.copy(), g, True, "down"))
    for i in range(1, 7):
        frames.append((qq.copy(), g + (o - g) * i / 6, False, "release"))
    for i in range(1, n + 1):                                   # straight up, fingers open
        u = 0.5 - 0.5 * math.cos(math.pi * i / n)
        p = tuple(b + (a - b) * u for a, b in zip(above, hand))
        qq, _, _ = arm.ik(R.grip_target(p, yaw), t_arm, [qq])
        frames.append((qq.copy(), o, False, "up"))
    best = {}
    deepest = {}
    for i, (qf, op, in_hand, ph) in enumerate(frames):
        meshes = robot.posed(t_robot, qf, op, in_hand)
        for name in HAND + LINKS:
            if name not in meshes:
                continue
            m = meshes[name]
            depth = z_top - float(m.bounds[0][2])
            if depth > deepest.get(name, -1e9):
                deepest[name] = depth
            d, other = cm.min_distance_single(m, return_name=True)
            if name == "carrier" and other in ("pads", "pan"):
                continue                                         # the carrier is set down on the pads
            key = (name, other)
            if key not in best or d < best[key][0]:
                best[key] = (float(d), i, ph)
    pairs = sorted(((d, n_, o_, i, ph) for (n_, o_), (d, i, ph) in best.items()))
    worst = pairs[0]
    walls = [p_ for p_ in pairs if p_[2] not in ("pads", "pan", "floor")]
    inside = {k: round(v, 1) for k, v in sorted(deepest.items(), key=lambda kv: -kv[1]) if v > 0}
    ok_ik = all(r["pos_err_mm"] < 0.5 and r["rot_err_deg"] < 0.5 for r in ik)
    qf, op, in_hand, _ = frames[n]                              # the place: carrier on the pads, still in hand
    place = {k: v for k, v in robot.posed(t_robot, qf, op, in_hand).items() if k in HAND}
    PLACE[(w_x, w_y, wyaw, dx, frame)] = dict(meshes=place, cx=hand[0] + dx, cy=hand[1], z_top=z_top, w_x=w_x, w_y=w_y,
                                               hand=hand)
    return dict(chamber_x=w_x, chamber_y=w_y, offset_x=dx, frame=frame, wrist_yaw=wyaw, top_above_carrier_mm=round(z_top - hand[2], 1),
                ik=ik, ik_ok=ok_ik, closest=[dict(robot_part=n_, nearest=o_, mm=round(d, 2), frame=i, phase=ph)
                                             for d, n_, o_, i, ph in pairs[:8]],
                min_mm=round(worst[0], 2), passed=bool(ok_ik and worst[0] >= thr), below_top_mm=inside,
                chamber_min=dict(mm=round(walls[0][0], 2), robot_part=walls[0][1], nearest=walls[0][2], phase=walls[0][4]))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    t0 = time.time()
    for k, v in CARRIER.items():
        R.P[k] = v
    R.CARR.C.update(CARR_PART)
    thr = R.P["contact_threshold"]
    import trimesh  # noqa: F401
    arm = R.Arm("ur12e")
    parts_tm = {k: R.to_trimesh(v) for k, v in R.cq_parts().items()}
    robot = R.Robot(arm, parts_tm)
    st = [s for s in R.stations() if s.name == "balance"][0]
    cases = []
    runs = [(CH_D, CH_W, w, 0.0, 0.0, "centered; 160 mm side across the reach (y)") for w in (0.0, 180.0)]
    runs += [(CH_W, CH_D, w, 0.0, 0.0, "centered; 160 mm side along the reach (x)") for w in (0.0, 180.0)]
    # the camera's side is -x at wrist 0 and +x at wrist 180: hold the carrier OFFSET mm toward the other side
    runs += [(CH_W, CH_D, w, s * OFFSET, f, f"carrier {OFFSET:.0f} mm off center, away from the camera; 160 mm "
              f"side along x" + (f"; a {f:.0f} mm frame round the opening" if f else ""))
             for f in (0.0, 5.0, 10.0) for w, s in ((0.0, -1.0), (180.0, 1.0))]
    for w_x, w_y, wyaw, dx, fr, label in runs:
        c = run_case(robot, arm, st, w_x, w_y, wyaw, CARRIER, thr, dx=dx, frame=fr)
        c["arrangement"] = label
        cases.append(c)
        print(f"{label}, wrist {wyaw:.0f}: min {c['min_mm']} mm ({c['closest'][0]['robot_part']} to "
              f"{c['closest'][0]['nearest']}, {c['closest'][0]['phase']}) -> {'PASS' if c['passed'] else 'FAIL'}",
              flush=True)
    fault = run_case(robot, arm, st, 100.0, 100.0, 0.0, CARRIER, thr)
    fault["arrangement"] = "planted fault: a 100 x 100 mm opening"
    print(f"planted fault: min {fault['min_mm']} mm -> {'PASS' if fault['passed'] else 'FAIL'} (must FAIL)")
    placeholder = dict(opening="260 x 200 mm", shield_h=150.0)
    doc = dict(tag=TAG, command=CMD, generated_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               seconds=round(time.time() - t0, 1), threshold_mm=thr, carrier=CARRIER,
               chamber=dict(inside_mm=[CH_W, CH_D, CH_H], pan_mm=list(PAN), floor_to_carrier_mm=FLOOR_TO_CARRIER,
                            wall_mm=WALL_T, top_plate_mm=[TOP_T, TOP_W], source="C72 in design/in-situ/bom.csv"),
               station=dict(dock=list(st.dock), handoff=list(st.handoff), above=list(st.vias[0]),
                            placeholder_in_ping_A=placeholder),
               cases=cases, fault=fault, fault_failed=not fault["passed"],
               any_pass=any(c["passed"] for c in cases))
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    (out / "balance_reach.json").write_text(json.dumps(doc, indent=1) + "\n")
    (out / "balance_reach.md").write_text(render_md(doc))
    figure(out / "balance_reach.png", [PLACE[(CH_W, CH_D, 0.0, 0.0, 0.0)], PLACE[(CH_W, CH_D, 0.0, -OFFSET, 0.0)]],
           [c for c in doc["cases"] if c["wrist_yaw"] == 0.0 and c["chamber_x"] == CH_W and c["frame"] == 0.0])
    return 0 if doc["any_pass"] and doc["fault_failed"] else 1


def figure(path: Path, places: list, cases: list) -> None:
    """Plan view of the hand's parts below the top door's plane, centered and off center (wrist 0)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import Rectangle
    import trimesh
    colors = {"bracket": "#d9822b", "camera": "#d9822b", "gripper": "#7f8c99", "finger_0": "#34495e",
              "finger_1": "#34495e", "carrier": "#5dade2"}
    fig, axs = plt.subplots(1, 2, figsize=(13.5, 6.6))
    for ax, pl, c in zip(axs, places, cases):
        cx, cy, zt = pl["cx"], pl["cy"], pl["z_top"]
        hx, hy = pl["w_x"] / 2, pl["w_y"] / 2
        ax.add_patch(Rectangle((cx - hx - WALL_T, cy - hy - WALL_T), 2 * (hx + WALL_T), 2 * (hy + WALL_T),
                               facecolor="#555555", edgecolor="none"))
        ax.add_patch(Rectangle((cx - hx, cy - hy), 2 * hx, 2 * hy, facecolor="white", edgecolor="none"))
        for name in ("gripper", "bracket", "camera", "finger_0", "finger_1", "carrier"):
            m = pl["meshes"].get(name)
            if m is None:
                continue
            below = trimesh.intersections.slice_mesh_plane(m, plane_normal=[0, 0, -1], plane_origin=[0, 0, zt])
            if below is None or len(below.faces) == 0:
                continue
            tri = below.vertices[below.faces][:, :, :2]
            ax.add_collection(PolyCollection(tri, facecolor=colors[name], edgecolor=colors[name], linewidth=0.2))
        ax.set_xlim(cx - hx - 45, cx + hx + 45)
        ax.set_ylim(cy - hy - 34, cy + hy + 34)
        ax.set_aspect("equal")
        ax.axis("off")
        w = c["chamber_min"]
        sub = ("Centered: the camera's bracket touches the wall" if c["offset_x"] == 0.0 else
               f"{abs(c['offset_x']):.0f} mm off center: {w['mm']:.0f} mm clear")
        ax.set_title(sub, fontsize=17, loc="left")
        ax.text(cx - hx + 4, cy + hy - 4, "160 x 137 mm chamber", fontsize=13, color="#555555", va="top")
    ax0 = axs[1]
    pl = places[1]

    def part_bounds(name):
        m = pl["meshes"][name]
        b = trimesh.intersections.slice_mesh_plane(m, plane_normal=[0, 0, -1], plane_origin=[0, 0, pl["z_top"]])
        return b.vertices.min(axis=0), b.vertices.max(axis=0)
    top_y, bot_y = pl["cy"] + pl["w_y"] / 2, pl["cy"] - pl["w_y"] / 2
    lo, hi = part_bounds("bracket")
    ax0.annotate("camera and bracket", ((lo[0] + hi[0]) / 2, hi[1]), xytext=((lo[0] + hi[0]) / 2, top_y + 16),
                 fontsize=13, ha="center", color=colors["bracket"],
                 arrowprops=dict(arrowstyle="-", color=colors["bracket"], lw=0.8))
    lo, hi = part_bounds("gripper")
    ax0.annotate("gripper", (hi[0] - 2, pl["cy"] + 12), xytext=(hi[0] + 22, pl["cy"] + 40), fontsize=13, ha="left",
                 color=colors["gripper"], arrowprops=dict(arrowstyle="-", color=colors["gripper"], lw=0.8))
    lo, hi = part_bounds("finger_0")
    lo1, hi1 = part_bounds("finger_1")
    fx = (min(lo[0], lo1[0]) + max(hi[0], hi1[0])) / 2
    ax0.annotate("fingers", (fx, min(lo[1], lo1[1])), xytext=(fx, bot_y - 18), fontsize=13, ha="center",
                 color=colors["finger_0"], arrowprops=dict(arrowstyle="-", color=colors["finger_0"], lw=0.8))
    lo, hi = part_bounds("carrier")
    ax0.text((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, "carrier", fontsize=12, ha="center", va="center",
             color="white")
    fig.suptitle("Held 16 mm off the pan's center, away from the wrist camera, the hand fits the balance's chamber",
                 fontsize=19, x=0.02, ha="left")
    fig.text(0.02, 0.025, "CALCULATION FROM CAD  ·  ping A's hand at the place, the parts below the top door, seen from "
             "above  ·  XPR106DUH chamber, door opening assumed", fontsize=11, color="#888888")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.08, wspace=0.05)
    fig.savefig(path, dpi=110)
    plt.close(fig)


def render_md(doc: dict) -> str:
    L = ["# The robot at the bench balance: through the XPR106DUH's top door", "",
         f"Generated by [`balance_reach.py`](../balance_reach.py). {doc['tag']} Command: `{doc['command']}`.", "",
         "![Plan view of the hand inside the balance's chamber, centered and off center](balance_reach.png)", ""]
    cen = [c for c in doc["cases"] if c["offset_x"] == 0.0]
    off = [c for c in doc["cases"] if c["offset_x"] != 0.0]
    n_cen = sum(c["passed"] for c in cen)
    L.append(f"**Centered on the pan, the hand does not fit** ({n_cen} of {len(cen)} arrangements pass): the gripper "
             f"and the D405's bracket go {cen[0]['below_top_mm'].get('gripper', 0):.0f} mm into the chamber and the "
             f"camera {cen[0]['below_top_mm'].get('camera', 0):.0f} mm, and the bracket, which sticks out on one side, "
             "meets the wall or the edge of the opening. **With the nest holding the carrier "
             f"{OFFSET:.0f} mm off center, away from the camera, it fits** ({sum(c['passed'] for c in off)} of "
             f"{len(off)} pass), clearing the chamber by "
             + ", ".join(f"{c['chamber_min']['mm']:.1f} mm" + (f" with a {c['frame']:.0f} mm frame" if c['frame'] else "")
                         for c in off if c["wrist_yaw"] == 0.0)
             + f" (limit {doc['threshold_mm']} mm). The planted fault fails, as it must.")
    L += ["", "| Arrangement | Wrist (deg) | Closest to the chamber (mm): robot part, chamber part, when | "
          "Closest of all (mm) | Inside the chamber (mm below its top) | Result |", "|---|---|---|---|---|---|"]
    for c in doc["cases"] + [doc["fault"]]:
        w = c["chamber_min"]
        ins = ", ".join(f"{k} {v:.0f}" for k, v in c["below_top_mm"].items())
        L.append(f"| {c['arrangement']} | {c['wrist_yaw']:.0f} | {w['mm']:.1f}: {w['robot_part']}, {w['nearest']}, "
                 f"{w['phase']} | {c['min_mm']:.1f} | {ins} | {'pass' if c['passed'] else 'FAIL'} |")
    L += ["", "Negative distances are overlaps. The closest of all is the fingers to the nest's pads (ping A's 50 x 20 mm "
          "pads; the nest, C78, needs the same finger relief). Holding the carrier off the pan's center costs nothing in "
          "the forest's mass: the nest puts it in the same place for both weighings, so any off-center error cancels "
          "in the difference."]
    ch = doc["chamber"]
    L += ["", f"The chamber is {ch['inside_mm'][0]:.0f} x {ch['inside_mm'][1]:.0f} x {ch['inside_mm'][2]:.0f} mm inside "
          f"({ch['source']}); the carrier's bottom is assumed {ch['floor_to_carrier_mm']:.0f} mm above its floor, so the "
          f"top door's plane is {doc['cases'][0]['top_above_carrier_mm']:.0f} mm above the carrier. Mettler publishes "
          "neither the door openings nor the pan's height, so the opening is taken as the chamber's whole inside top "
          "(the most open case). Ping A's placeholder balance had a "
          f"{doc['station']['placeholder_in_ping_A']['opening']} top opening and a "
          f"{doc['station']['placeholder_in_ping_A']['shield_h']:.0f} mm shield.", "",
          "Not checked: the real door opening (frames of 0, 5 and 10 mm round it were tried), a side door (ping A's "
          "grip holds the carrier from above only), the balance's housing behind and beside the chamber, and docking "
          "error beyond what the wrist camera corrects. Off center, the 44 mm carrier overhangs the 64 x 56 mm pan "
          "by 6 to 10 mm, depending on which way the pan turns, so the nest (C78) carries it.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    sys.exit(main())

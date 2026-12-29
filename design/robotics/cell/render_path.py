#!/usr/bin/env python3
"""S1 again under the planned-path rule (issue 112; cad-and-visualization skill, section 5.2): a fresh coupon from the
sample hotel to the growth module's load-lock tray, on the lab layout, with

- the planned path drawn in 3D: the tool center point's path from plan.pkl (between the finger tips), the part already
  run dark blue and the part still to come orange, the grip and the place marked, and the MiR250's path on the floor;
- the robot as the checks pose it: UR's own UR12e meshes (BSD-3), Intel's D405 mesh (Apache-2.0), this project's
  fingers, camera bracket and carrier (rev B), with the approximations labeled in the frame: the Hand-E and its
  coupling (envelope models from Robotiq's drawings; Robotiq's STEP may not be published, DEC-707) and the MiR250 (DFKI's
  community mesh, wheels drawn from MiR's drawing). The growth tray is the growth module's placeholder and says so;
- a camera that follows the hand: close at the grip and the place, wide while the base drives, with whatever stands
  between it and the hand made see-through (section 5.1's look: 15 % opacity, eased over 9 frames);
- checks before any frame is drawn: run.py's results for the whole plan must pass, and every frame this clip draws is
  checked again with check.py's exact distances (the same FCL trees and allowed contacts), its reach (shoulder to wrist)
  and its joint limits. `frames` refuses to start unless `check` passed. Each frame shows its closest approach; the
  problems found are in out/cell/path/problems.md and on the last card.

    export CNT_VENDOR_CAD=off CNT_CELL_LAYOUT=lab PY=/tmp/cadvenv/bin/python
    $PY design/robotics/cell/run.py                                          # plan and checks (build/lab/plan.pkl)
    $PY design/robotics/cell/render_path.py check                            # frame checks, camera, see-through, labels
    xvfb-run -a $PY design/robotics/cell/render_path.py frames --part 0/3   # and 1/3, 2/3 at the same time
    $PY design/robotics/cell/render_path.py finish                           # end card, MP4, contact sheet, still

Units: millimeters and seconds. Frames go to build/lab/frames/S1_path/ (ignored), the MP4 to out/cell/clips/ (ignored,
uploaded to YouTube), the checks, problems, contact sheet and still to out/cell/path/ (committed).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import pickle
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("MUJOCO_GL", "egl")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render as R  # noqa: E402
from cell import P, rob, BUILD_DIR, OUT_DIR, LAYOUT  # noqa: E402

SEQ = "S1"
FPS = 30
R.FPS = FPS                      # render.timeline reads it when called
CLIP = f"{SEQ}_path"
OUTP = OUT_DIR / "path"
FRAMES = BUILD_DIR / "frames" / CLIP
TRACK = BUILD_DIR / f"{CLIP}_track.pkl"
W, H, TOP, SH = R.W, R.H, R.TOP, R.SH
GHOST_ENV, GHOST_ROBOT = 0.15, 0.25
EASE = 9                         # frames over which a see-through change eases in or out
SIGMA_S = 0.7                    # s: Gaussian smoothing of the camera track (centered: the whole track is known)
COL_DONE, COL_TODO = "#1f4e79", "#e67e22"
DIST = {"drive": 4600.0, "wait": 1700.0, "station": 1700.0, "arm": 1350.0, "grip": 750.0}
GRIP_PAD_S = 1.2                 # s of video either side of a grip or a place filmed at the grip distance
# view directions (azimuth, elevation) are render.py's shots for the layout (the lab layout patches them on import):
# each station's own direction near it, the room shot's while the base drives
END_CARD_S = 6.0
LABEL_PX = 40
THR = P["contact_threshold"]

# what each robot part's geometry is, for the labels and the README (cad/library part.yaml files)
SOURCES = {
    "UR12e-1300": "UR's own link meshes, Universal_Robots_ROS2_Description at d2d53bb (BSD-3-Clause)",
    "Robotiq Hand-E and GRP-ES-CPL-077 coupling": "approximate: envelope and mating models from Robotiq's manual and "
                                                    "drawings (Robotiq's STEP may not be published, DEC-707)",
    "RealSense D405": "Intel's mesh, realsense-ros at 9603068 (Apache-2.0)",
    "Fingers, V-inserts, camera bracket, carrier, hotel, pod": "this project's design, rev B (design/robotics/cad/parts)",
    "MiR250 and ER-FLEX top module": "approximate: DFKI's community MiR250 mesh with wheels drawn from MiR's drawing; the "
                                     "top module reconstructed from Enabled Robotics' drawings",
    "Load-lock tray and growth module": "the growth module's model; the tray is a placeholder (no locating features)",
}


def nice(name: str) -> str:
    n = str(name or "")
    if n.startswith("self:"):
        return "its own " + nice(n[5:])
    for pre in ("env:", "lab:", "mech:", "growth:", "cabinet:"):
        if n.startswith(pre):
            n = n[len(pre):]
    if n.startswith("vl_"):
        return f"{n[3:].replace('_', ' ')} VL-marker"
    n = n.replace("arm_", "").replace("_", " ")
    return {"wrist3": "wrist 3", "wrist2": "wrist 2", "wrist1": "wrist 1", "gripper": "Hand-E", "finger 0": "finger",
            "finger 1": "finger", "upperarm": "upper arm", "mir250 base": "MiR250", "loadlock tray": "load-lock tray",
            "pads growth": "growth tray pads", "outlets": "wall outlets", "shield wall s": "balance draft shield",
            "shield wall w": "balance draft shield", "shield wall e": "balance draft shield",
            "shield wall n": "balance draft shield"}.get(n, n)


# ---------------------------------------------------------------------------------------------------------------
# Geometry along the plan
# ---------------------------------------------------------------------------------------------------------------
def tcp_of(s, arm):
    t_robot = rob.robot_base_tf(s.base)
    fr = arm.frames(s.q, rob.arm_base_tf(t_robot))
    t0 = fr[-1] @ arm.t_tool0
    return fr, t0, (t0 @ arm.t_tcp)[:3, 3]


def carrier_world(s, robot, arm, t0, cell):
    if s.carrier == "hand":
        return (t0 @ arm.t_tcp @ robot.t_carrier_tool)[:3, 3]
    M = np.asarray(s.carrier_tf, float)
    if s.carrier == "pod":
        M = rob.robot_base_tf(s.base) @ M
    elif s.carrier == "tray":
        M = rob.tf((0.0, (1.0 - s.tray) * P["tray_protrusion"], 0.0)) @ M
    return M[:3, 3]


def smooth(x, sigma):
    """Centered Gaussian smoothing along axis 0, edges held."""
    x = np.asarray(x, float)
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    pad = np.concatenate([np.repeat(x[:1], r, 0), x, np.repeat(x[-1:], r, 0)], 0)
    if x.ndim == 1:
        return np.convolve(pad, k, mode="valid")
    return np.stack([np.convolve(pad[:, j], k, mode="valid") for j in range(x.shape[1])], 1)


def seg_box(p0, p1, lo, hi):
    """Which axis-aligned boxes (lo, hi: n x 3) the segment p0-p1 passes through (slab test)."""
    d = p1 - p0
    tmin = np.zeros(len(lo))
    tmax = np.ones(len(lo))
    hit = np.ones(len(lo), bool)
    for a in range(3):
        if abs(d[a]) < 1e-9:
            hit &= (p0[a] >= lo[:, a]) & (p0[a] <= hi[:, a])
            continue
        t0 = (lo[:, a] - p0[a]) / d[a]
        t1 = (hi[:, a] - p0[a]) / d[a]
        tmin = np.maximum(tmin, np.minimum(t0, t1))
        tmax = np.minimum(tmax, np.maximum(t0, t1))
    return hit & (tmax >= tmin)


# ---------------------------------------------------------------------------------------------------------------
# check: every drawn frame through check.py, then the camera, see-through and labels, saved for the frame workers
# ---------------------------------------------------------------------------------------------------------------
_W: dict = {}


def _frame_check(idx):
    import check as CK
    st = dict(cache={}, worst={}, fails=[], unresolved=[], keep={}, n_q=0)
    out = []
    for i in idx:
        dmin, rows = CK._at(i, st)
        n, pair, d = min(rows, key=lambda r: r[2]) if rows else ("", "", 1e9)
        out.append((i, float(dmin), n, pair))
    return out, st["fails"], st["keep"]


def cmd_check(a) -> int:
    import multiprocessing as mp
    import check as CK
    t0 = time.time()
    res = json.loads((OUT_DIR / "results.json").read_text())
    samples = pickle.loads((BUILD_DIR / "plan.pkl").read_bytes())
    cell = R.build_cell(R.load_cache())
    R.DOCKS.update({k: s.dock for k, s in cell.sts.items()})
    R.DOCKS["charger"] = rob.CHARGER_DOCK
    arm = rob.Arm("ur12e")
    robot = rob.Robot(arm, cell.parts_tm)
    frames = R.timeline(samples, SEQ)
    n = len(frames)
    print(f"{SEQ}: {n} frames at {FPS} fps ({n / FPS:.1f} s), {len(set(frames))} plan samples", flush=True)

    # 1. the whole plan's checks (run.py: reach, joints, exact collisions, keep-outs, MuJoCo, docking) must have passed
    failed = list(res.get("fails", [])) + ([] if res.get("result") == "PASS" else [f"result {res.get('result')}"])
    # 2. every drawn frame again, exact distances (forked workers share the FCL trees)
    CK._setup(cell, SimpleNamespace(samples=samples), robot, arm)
    uniq = sorted(set(frames))
    chunks = [uniq[k::a.workers] for k in range(a.workers)]
    with mp.get_context("fork").Pool(a.workers) as pool:
        parts = pool.map(_frame_check, chunks)
    per, fails, keep = {}, [], {}
    for out, f, k in parts:
        for i, d, nm, pair in out:
            per[i] = (d, nm, pair)
        fails += f
        for kn, v in k.items():
            if kn not in keep or v[0] < keep[kn][0]:
                keep[kn] = v
    # 3. reach and joint limits at every drawn frame
    lo_hw = np.radians([-360, -360, -180, -360, -360, -360])
    hi_hw = -lo_hw
    reach_lim = float(res["reach"]["limit_mm"])          # 95 % of the upper arm plus forearm (plan.py, model.py)
    rows, worst_reach, worst_margin = [], (0.0, None), (1e9, None, None)
    for f, i in enumerate(frames):
        s = samples[i]
        fr, t0_, tcp = tcp_of(s, arm)
        sw = float(np.linalg.norm(fr[4][:3, 3] - fr[2][:3, 3]))          # shoulder to wrist 1, as plan.py measures it
        q = np.asarray(s.q, float)
        marg = np.degrees(np.minimum(q - lo_hw, hi_hw - q))
        jm = int(np.argmin(marg))
        if sw > worst_reach[0]:
            worst_reach = (sw, f)
        if marg[jm] < worst_margin[0]:
            worst_margin = (float(marg[jm]), f, jm)
        d, nm, pair = per[i]
        rows.append(dict(frame=f, sample=i, t=round(s.t - samples[frames[0]].t, 3), phase=s.phase,
                         closest_mm=round(d, 2), robot_part=nm, cell_item=pair, shoulder_to_wrist_mm=round(sw, 1),
                         joint_margin_deg=round(float(marg[jm]), 1), caption=s.caption))
    ok_frames = all(r["closest_mm"] >= THR for r in rows) and not fails
    ok_reach = worst_reach[0] <= reach_lim
    ok_joints = worst_margin[0] > 0.0
    OUTP.mkdir(parents=True, exist_ok=True)
    with open(OUTP / "frame_checks.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    closest = min(rows, key=lambda r: r["closest_mm"])
    summary = dict(
        seq=SEQ, layout=LAYOUT, frames=n, fps=FPS, plan_samples_drawn=len(uniq), threshold_mm=THR,
        whole_plan_checks_failed=failed,
        whole_plan=dict(result=res.get("result"), commit=res.get("commit"), exact_by_seq=res["exact"]["by_seq"],
                        exact_checked=res["exact"]["checked"], exact_samples=res["exact"]["samples"],
                        ik_solves=res["reach"]["ik_solves"], ik_failed=len(res["reach"]["failed"]),
                        ik_max_wrist_mm=round(res["reach"]["max_wrist_dist_mm"], 1),
                        joint_margin_deg=round(min(j["hw_margin_deg"] for j in res["joints"]), 1)),
        frames_pass=ok_frames, frame_fails=[list(map(str, x)) for x in fails[:20]],
        closest=dict(mm=closest["closest_mm"], frame=closest["frame"], t=closest["t"], robot_part=closest["robot_part"],
                     cell_item=closest["cell_item"], caption=closest["caption"]),
        keepouts={k: dict(mm=round(v[0], 1), robot_part=v[2], item=v[3]) for k, v in keep.items()},
        reach=dict(pass_=ok_reach, worst_shoulder_to_wrist_mm=round(worst_reach[0], 1), limit_mm=round(reach_lim, 1),
                   frame=worst_reach[1]),
        joints=dict(pass_=ok_joints, smallest_margin_deg=round(worst_margin[0], 1), frame=worst_margin[1],
                    joint=int(worst_margin[2]) + 1),
        leftover_material="not applicable: no cutting in this clip",
        seconds=round(time.time() - t0, 1))
    summary["pass"] = bool(not failed and ok_frames and ok_reach and ok_joints)
    (OUTP / "checks.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("pass", "closest", "reach", "joints", "keepouts")}, indent=1), flush=True)

    # 4. the camera, the see-through items, the path and the labels, for the frame workers
    track = plan_track(samples, frames, cell, robot, arm, per)
    track |= dict(summary=summary)
    TRACK.write_bytes(pickle.dumps(track))
    print(f"track: {TRACK.relative_to(HERE)}; check {'PASS' if summary['pass'] else 'FAIL'} in "
          f"{time.time() - t0:.0f} s", flush=True)
    return 0 if summary["pass"] else 1


def plan_track(samples, frames, cell, robot, arm, per):
    n = len(frames)
    idx_seq = [i for i, s in enumerate(samples) if s.seq == SEQ]
    # the planned paths: the TCP and the base, every 4th plan sample (40 ms)
    path_idx = idx_seq[::4] + ([idx_seq[-1]] if idx_seq[-1] % 4 else [])
    tcp_path = np.array([tcp_of(samples[i], arm)[2] for i in path_idx])
    base_path = np.array([[samples[i].base[0], samples[i].base[1], 4.0] for i in path_idx])
    # grip and place points (TCP at the end of each grip run)
    events, k = [], 0
    while k < len(idx_seq):
        if samples[idx_seq[k]].phase != "grip":
            k += 1
            continue
        g = k
        while g + 1 < len(idx_seq) and samples[idx_seq[g + 1]].phase == "grip":
            g += 1
        s0, s1 = samples[idx_seq[k]], samples[idx_seq[g]]
        events.append(dict(kind="grip" if s1.opening < s0.opening else "place", sample=idx_seq[g],
                           tcp=tcp_of(s1, arm)[2].tolist(), station=s1.station))
        k = g + 1
    # per frame: phase, station, TCP, base center, carrier, workholding point
    ph, st_, tcp, basec, carr = [], [], [], [], []
    for i in frames:
        s = samples[i]
        fr, t0, p = tcp_of(s, arm)
        ph.append(s.phase)
        st_.append(R.station_at(s) or "room")
        tcp.append(p)
        basec.append(np.array([s.base[0], s.base[1], 650.0]))
        carr.append(carrier_world(s, robot, arm, t0, cell))
    tcp, basec, carr = np.array(tcp), np.array(basec), np.array(carr)
    near = np.array([p != "drive" for p in ph])
    # grip zones: GRIP_PAD_S either side of every grip frame
    gz = np.zeros(n, bool)
    pad = int(GRIP_PAD_S * FPS)
    for f, p in enumerate(ph):
        if p == "grip":
            gz[max(0, f - pad):f + pad + 1] = True
    dist = np.array([DIST["grip"] if gz[f] else DIST.get(ph[f], 1700.0) for f in range(n)])
    # each frame's shot: the station's own direction near it, the room's while driving; the camera and its look point
    # are then smoothed in space (as the lab layout's straight blends move them), not in angle, so a change of direction
    # never swings the camera round behind the drawn walls
    shot = [R.SHOTS.get(st_[f], R.SHOTS["room"]) if near[f] else R.SHOTS["room"] for f in range(n)]
    az = np.radians([sh[2] for sh in shot])
    el = np.radians([sh[3] for sh in shot])
    fwd = np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], 1)
    look = np.where(near[:, None], tcp, basec)
    cam = look - dist[:, None] * fwd
    sig = SIGMA_S * FPS
    look_s, cam_s = smooth(look, sig), smooth(cam, sig)
    cams = []
    for f in range(n):
        v = look_s[f] - cam_s[f]
        d = float(np.linalg.norm(v))
        v /= d
        cams.append((tuple(map(float, look_s[f])), d, float(np.degrees(np.arctan2(v[1], v[0]))),
                     float(np.degrees(np.arcsin(np.clip(v[2], -1.0, 1.0))))))
    dist_s = np.array([c[1] for c in cams])

    # see-through: cell items and robot links between the camera and the hand (and the carrier's seat)
    env_keys, env_lo, env_hi, env_base = [], [], [], {}
    for nme, it in cell.items.items():
        if nme == "floor":
            continue
        b = it.mesh.bounds
        env_keys.append("env:" + nme)
        env_lo.append(b[0])
        env_hi.append(b[1])
        env_base["env:" + nme] = it.opacity if nme not in ("wall_north", "wall_west") else 0.5
    env_lo, env_hi = np.array(env_lo), np.array(env_hi)
    import check as CK
    rp = CK.RobotParts(robot)
    ghostable = ["arm_base", "arm_shoulder", "arm_upperarm", "arm_forearm", "mir250_base", "top_module",
                 "extinguisher_322"]
    loc_bounds = {}
    for k in ghostable:
        m = rp.local.get(k)
        if m is None and k == "mir250_base":
            m = robot.base_mesh
        if m is not None:
            loc_bounds[k] = m.bounds
    env_flag = np.zeros((n, len(env_keys)), bool)
    rob_flag = {k: np.zeros(n, bool) for k in loc_bounds}
    for f, i in enumerate(frames):
        s = samples[i]
        cam_pos, look, _ = R.cam_vectors(cams[f])
        ends = [tcp[f], carr[f]]
        poses = rp.poses(s, arm)
        for e in ends:
            v = e - cam_pos
            L = float(np.linalg.norm(v))
            p1 = cam_pos + v * max(0.0, (L - 40.0) / L)          # stop 40 mm short of the hand or the carrier
            env_flag[f] |= seg_box(cam_pos, p1, env_lo, env_hi)
            for k, (lo, hi) in loc_bounds.items():
                M = poses.get(k)
                if M is None:
                    continue
                Mi = np.linalg.inv(M)
                a0 = (Mi @ np.append(cam_pos, 1.0))[:3]
                a1 = (Mi @ np.append(p1, 1.0))[:3]
                if seg_box(a0, a1, lo[None, :], hi[None, :])[0]:
                    rob_flag[k][f] = True

    def ease(flag):
        k = np.ones(EASE) / EASE
        return np.convolve(np.pad(flag.astype(float), (EASE // 2, EASE // 2), mode="edge"), k, mode="valid")[:n]
    env_op = {}
    for j, key in enumerate(env_keys):
        if env_flag[:, j].any():
            u = ease(env_flag[:, j])
            env_op[key] = env_base[key] + (min(GHOST_ENV, env_base[key]) - env_base[key]) * u
    rob_op = {}
    for k, fl in rob_flag.items():
        if fl.any():
            rob_op["rob:" + k] = 1.0 + (GHOST_ROBOT - 1.0) * ease(fl)
    ghosted = sorted({nice(k) for k in env_op} | {nice(k[4:]) for k in rob_op})

    # labels: placed in frame order by one Labeler (so a split render matches a whole one), steadied as render.py does
    hotel_xy = rob.hotel_pocket(cell.hotel_fresh)
    hotel_pt = (hotel_xy[0], hotel_xy[1], P["bench_h"] + rob.HOTEL.carrier_floor_z())
    place_ev = [e for e in events if e["kind"] == "place"]
    tray_pt = tuple(place_ev[-1]["tcp"]) if place_ev else None
    mode = ["near" if dist_s[f] < 3000.0 else "wide" for f in range(n)]
    path_t = np.array([samples[i].t for i in path_idx])

    def labels(s, name, arm_, shot):
        f = labels.f
        fr, t0, p = tcp_of(s, arm_)
        items = []
        if name == "wide":
            items += [(tuple(fr[3][:3, 3]), "UR12e: UR's meshes"),
                      (tuple(basec[f] - np.array([0, 0, 350.0])), "MiR250, approximate")]
            ahead = np.searchsorted(path_t, s.t + 6.0)
            if ahead < len(base_path) and np.linalg.norm(base_path[ahead][:2] - basec[f][:2]) > 600:
                items.append((tuple(base_path[ahead]), "Planned base path"))
            items += [(pt, t) for pt, t in R.STATION_LABELS.get("room", []) if t in ("Sample hotel", "Growth module")]
        else:
            items += [(tuple((t0 @ np.array([0, 0, 70.0, 1.0]))[:3]), "Hand-E, approximate"),
                      (tuple(fr[3][:3, 3]), "UR12e: UR's meshes")]
            items.append((tuple(carr[f]), "Carrier and coupon"))
            st = st_[f]
            if st == "hotel":
                items.append((hotel_pt, "Hotel pocket"))
            elif st == "growth" and tray_pt is not None:
                items.append(((tray_pt[0], tray_pt[1], tray_pt[2] - 40.0), "Load-lock tray, placeholder"))
            ahead = np.searchsorted(path_t, s.t + 1.5)
            if ahead < len(tcp_path) and np.linalg.norm(tcp_path[ahead] - p) > 120:
                items.append((tuple(tcp_path[ahead]), "Planned tool path"))
        return items

    ov = PathOverlay()
    raw = []
    from PIL import Image, ImageDraw
    draw = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    for f, i in enumerate(frames):
        labels.f = f
        raw.append(ov.lab.place(draw, labels(samples[i], mode[f], arm, cams[f]), cams[f]))
    placed = steady(raw, n)
    # labels fade out over 8 frames before a change between the near and wide sets, and back in after it
    alpha = np.ones(n)
    ch = [f for f in range(1, n) if mode[f] != mode[f - 1]]
    for c in ch:
        for f in range(max(0, c - 8), min(n, c + 8)):
            alpha[f] = min(alpha[f], abs(f - c + 0.5) / 8.0)
    # the readout under the legend: closest approach now
    readout = []
    for f, i in enumerate(frames):
        d, nm, pair = per[i]
        readout.append(f"Closest now: {d:.1f} mm, {nice(nm)} to {nice(pair)} (limit {THR:g} mm)")
    return dict(frames=frames, cams=cams, tcp_path=tcp_path, base_path=base_path, path_idx=path_idx, events=events,
                env_op=env_op, rob_op=rob_op, ghosted=ghosted, placed=placed, alpha=alpha, readout=readout,
                mode=mode)


def steady(raw, n, hold=8):
    """render.label_track's steadying on precomputed placements: a label's change that lasts `hold` frames or fewer
    is undone."""
    offs = {}
    for f, out in enumerate(raw):
        for (u, v), box, txt in out:
            offs.setdefault(txt, [None] * n)[f] = (box, (u, v))
    final = [list(out) for out in raw]
    for txt, seq in offs.items():
        sides = [None if x is None else (round(x[0][0] - x[1][0]), round(x[0][1] - x[1][1])) for x in seq]
        f = 0
        cur = None
        while f < n:
            g = f
            while g + 1 < n and sides[g + 1] == sides[f]:
                g += 1
            if f == 0 or g == n - 1 or g - f + 1 > hold:
                cur = sides[f]
            elif sides[f] != cur:
                for k in range(f, g + 1):
                    final[k] = [it for it in final[k] if it[2] != txt]
            f = g + 1
    return final


# ---------------------------------------------------------------------------------------------------------------
# frames
# ---------------------------------------------------------------------------------------------------------------
class PathLabeler(R.Labeler):
    """render.Labeler with a reserved box (the legend and readout, top left) that no label may cover."""

    RESERVED = (0, 0, 1330, 200)

    def __init__(self):
        super().__init__()
        from PIL import ImageFont
        self.f = ImageFont.truetype(R.FONT_B, LABEL_PX)

    def place(self, draw, items, shot):
        uv = R.project([p for p, _ in items], shot)
        boxes, out = [self.RESERVED], []
        anchors = [u for u in uv if u is not None]
        for (p, txt), a in zip(items, uv):
            if a is None:
                continue
            u, v = a
            if not (8 < u < W - 8 and 8 < v < SH - 8):
                continue
            tw = draw.textlength(txt, font=self.f)
            bw, bh = tw + 28, LABEL_PX + 18
            order = [self.prev[txt]] + [o for o in self.OFFS if o != self.prev.get(txt)] if txt in self.prev \
                else list(self.OFFS)
            best = None
            for dist in (70, 120, 180, 250):
                for sx, sy in order:
                    x0 = u + (dist * 0.6 if sx > 0 else -dist * 0.6 - bw)
                    y0 = v + (dist * 0.5 if sy > 0 else -dist * 0.5 - bh)
                    box = (x0, y0, x0 + bw, y0 + bh)
                    if box[0] < 10 or box[2] > W - 10 or box[1] < 10 or box[3] > SH - 10:
                        continue
                    if any(box[0] < b[2] + 8 and box[2] > b[0] - 8 and box[1] < b[3] + 8 and box[3] > b[1] - 8
                           for b in boxes):
                        continue
                    if any(box[0] - 6 < au < box[2] + 6 and box[1] - 6 < av < box[3] + 6 for au, av in anchors):
                        continue
                    best = (box, (sx, sy))
                    break
                if best:
                    break
            if best is None:
                continue
            box, side = best
            self.prev[txt] = side
            boxes.append(box)
            out.append((a, box, txt))
        return out


class PathOverlay(R.Overlay):
    def __init__(self):
        super().__init__()
        self.lab = PathLabeler()
        from PIL import ImageFont
        self.fr = ImageFont.truetype(R.FONT, 34)

    def legend(self, frame, readout):
        """The path legend, the closest approach and what is approximate, top left of the scene, on a 97 % opaque
        box."""
        from PIL import Image, ImageDraw
        im = Image.fromarray(frame).convert("RGBA")
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        x0, y0 = 14, TOP + 14
        d.rounded_rectangle((x0, y0, x0 + 1300, y0 + 168), 10, fill=(255, 255, 255, 247), outline=(150, 150, 150, 255),
                            width=2)
        y = y0 + 12
        head = "Planned path, tool (thick) and base (floor):"
        d.text((x0 + 16, y), head, font=self.fr, fill=(20, 20, 20, 255))
        x = x0 + 16 + d.textlength(head, font=self.fr) + 18
        for col, txt in ((COL_DONE, "run"), (COL_TODO, "to come"), ("#c8a000", "grip, place")):
            if txt.startswith("grip"):
                d.ellipse((x, y + 8, x + 22, y + 30), fill=col)
                x += 32
            else:
                d.line((x, y + 19, x + 54, y + 19), fill=col, width=9)
                x += 66
            d.text((x, y), txt, font=self.fr, fill=(20, 20, 20, 255))
            x += d.textlength(txt, font=self.fr) + 26
        d.text((x0 + 16, y + 50), readout, font=self.fr, fill=(20, 20, 20, 255))
        d.text((x0 + 16, y + 100), "Approximate: Hand-E, MiR250, the stations' bought parts (makers' drawings)",
               font=self.fr, fill=(184, 92, 0, 255))
        return np.asarray(Image.alpha_composite(im, lay).convert("RGB"))


def cmd_frames(a) -> int:
    import pyvista as pv
    from PIL import Image
    tr = pickle.loads(TRACK.read_bytes())
    if not tr["summary"]["pass"]:
        raise SystemExit("render_path: the checks did not pass (out/cell/path/checks.json); no frames drawn")
    samples, res, cell, arm, sc = R._setup("cad")
    frames, cams = tr["frames"], tr["cams"]
    pl = sc.pl
    # the planned paths: one polyline each, colored per point by whether the plan has run past it
    tcp_poly = pv.lines_from_points(tr["tcp_path"])
    base_poly = pv.lines_from_points(tr["base_path"])
    tcp_poly.point_data["run"] = np.zeros(len(tr["tcp_path"]))
    base_poly.point_data["run"] = np.zeros(len(tr["base_path"]))
    polys = []
    for poly, wdt in ((tcp_poly, 7), (base_poly, 5)):
        act = pl.add_mesh(poly, scalars="run", cmap=[COL_TODO, COL_DONE], clim=(0, 1), render_lines_as_tubes=True,
                          line_width=wdt, show_scalar_bar=False, lighting=False)
        polys.append(act.mapper.dataset)
    ev = [pv.Sphere(radius=11.0, center=e["tcp"]) for e in tr["events"]]
    if ev:
        pl.add_mesh(ev[0].merge(ev[1:]) if len(ev) > 1 else ev[0], color="#c8a000", lighting=False)
    path_s = np.array(tr["path_idx"])
    ov = PathOverlay()
    title = f"S1 as planned, path drawn: hotel to growth tray in {res.get('times', {}).get(SEQ, {}).get('total_s', 0):.0f} s"
    tag = "RENDER: plan samples, every frame checked"
    FRAMES.mkdir(parents=True, exist_ok=True)
    k0, nn = (int(x) for x in a.part.split("/"))
    todo = [f for f in range(len(frames)) if f % nn == k0]
    if a.only:
        keep = {int(x) for x in a.only.split(",")}
        todo = [f for f in todo if f in keep]
    t0 = time.time()
    base_op = {k: act.GetProperty().GetOpacity() for k, act in sc.act.items()}
    for c, f in enumerate(todo):
        s = samples[frames[f]]
        k = int(np.searchsorted(path_s, frames[f], side="right"))
        for poly in polys:
            poly.point_data["run"] = (np.arange(len(path_s)) < k).astype(float)
            poly.Modified()
        for key, act in sc.act.items():
            op = tr["env_op"].get(key, tr["rob_op"].get(key))
            act.GetProperty().SetOpacity(float(op[f]) if op is not None else base_op[key])
        img = sc.frame(s, cams[f])
        sp = R.SPEED.get(s.phase, 1.0)
        clock = f"t = {s.t - samples[frames[0]].t:5.1f} s" + (f", {sp:g}× speed" if sp != 1 else "")
        fr = ov.compose(img, title, R.step_text(s), tag, clock, None, cams[f], placed=tr["placed"][f],
                        label_alpha=float(tr["alpha"][f]))
        fr = ov.legend(fr, tr["readout"][f])
        Image.fromarray(fr).save(FRAMES / f"{f:05d}.jpg", quality=92)
        if c % 60 == 0:
            print(f"{CLIP} part {k0}/{nn}: {c + 1}/{len(todo)} frames ({time.time() - t0:.0f} s)", flush=True)
    print(f"{CLIP} part {k0}/{nn}: {len(todo)} frames in {time.time() - t0:.0f} s", flush=True)
    return 0


# ---------------------------------------------------------------------------------------------------------------
# finish: end card, problems, MP4, contact sheet, still
# ---------------------------------------------------------------------------------------------------------------
def problems(summary, rows) -> list[tuple[str, str]]:
    """(kind, text) for every problem found: from the checks, then the approximations and the plan's known gaps."""
    out = []
    c = summary["closest"]
    spare = c["mm"] - THR
    out.append(("tight", f"A {nice(c['robot_part'])} passes {c['mm']:.1f} mm from the {nice(c['cell_item'])} at "
                         f"t = {c['t']:.1f} s ({c['step']}): {spare:.1f} mm over the {THR:g} mm threshold, less than "
                         f"MiR's 3 mm docking error, so the hand-off relies on the wrist D405 reading the station's "
                         f"AprilTag and correcting the hand-off (POC-702, DEC-705)"))
    tray = [r for r in rows if r["cell_item"] in ("loadlock_tray", "pads_growth")]
    if tray:
        t_ = min(tray, key=lambda r: float(r["closest_mm"]))
        out.append(("tight", f"At the place, a {nice(t_['robot_part'])} passes {float(t_['closest_mm']):.1f} mm from "
                             f"the {nice(t_['cell_item'])}, a placeholder: the margin is provisional until the tray "
                             f"is designed"))
    for k, v in summary.get("keepouts", {}).items():
        lim = {"growth enclosure": 20.0, "gas cabinet": 500.0}.get(k)
        if lim and v["mm"] - lim < max(10.0, 0.2 * lim):
            out.append(("tight", f"Keep-out, {k}: {nice(v['robot_part'])} passes {v['mm']:.0f} mm from it, against "
                                 f"{lim:.0f} mm (REQ-704)"))
    if summary.get("ghosted"):
        g = sorted(set(summary["ghosted"]))
        out.append(("view", "Drawn see-through while they hid the hand or the carrier: " + ", ".join(g)))
    out += [
        ("approximate", "The Hand-E and its coupling are envelope models from Robotiq's manual and drawings "
                        "(Robotiq's STEP may not be published); their insides, cables and lettering are not drawn"),
        ("approximate", "The MiR250's body is DFKI's community mesh (its origin is not stated) with wheels drawn from "
                        "MiR's drawing; the ER-FLEX top module is reconstructed from Enabled Robotics' drawings"),
        ("placeholder", "The load-lock tray is the growth module's placeholder with no locating features, so the "
                        "carrier is set on flat pads (IF-01, the carrier format, is open)"),
        ("not simulated", "The hotel lid opens as a 2 s station event, not an arm motion; what opens it is open"),
        ("not simulated", "The base docks exactly at each station; MiR docks within 3 mm and 0.5 deg, which the "
                          "wrist D405's AprilTag reading corrects (POC-702), not drawn here"),
    ]
    return out


def card(summary, probs, commit):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    ft = ImageFont.truetype(R.FONT_B, 56)
    fh = ImageFont.truetype(R.FONT_B, 40)
    fs = ImageFont.truetype(R.FONT, 30)
    d.text((60, 40), "Checked before any frame was drawn, and the problems found", font=ft, fill=(15, 15, 15))
    wp = summary["whole_plan"]
    c = summary["closest"]
    s1 = wp["exact_by_seq"][SEQ]
    lines = [
        f"Whole plan, S1 to S4 (run.py at {wp['commit']}): {wp['result']}. Exact collisions at {wp['exact_checked']:,} of "
        f"{wp['exact_samples']:,} samples plus a continuous bound between them (S1 closest {s1['min_mm']:.1f} mm); "
        f"{wp['ik_solves']} IK solves, {wp['ik_failed']} failed; keep-outs, MuJoCo and docking",
        f"All {summary['frames']} frames here checked again: closest {c['mm']:.1f} mm ({nice(c['robot_part'])} to "
        f"{nice(c['cell_item'])}), threshold {THR:g} mm",
        f"Reach: shoulder to wrist at most {summary['reach']['worst_shoulder_to_wrist_mm']:.0f} mm of "
        f"{summary['reach']['limit_mm']:.0f} mm; smallest joint margin {summary['joints']['smallest_margin_deg']:.0f} deg",
        "Leftover material: none to check (no cutting)",
    ]
    y = 140
    d.text((60, y), "Checks", font=fh, fill=(31, 78, 121))
    y += 56
    for ln in lines:
        y = wrap(d, ln, fs, 80, y, W - 140) + 10
    y += 14
    d.text((60, y), "Problems found", font=fh, fill=(184, 92, 0))
    y += 54
    shown = 0
    for kind, txt in probs:
        need = len(wrap_lines(d, f"{kind}: {txt}", fs, W - 140)) * (fs.size + 8) + 8
        if y + need > H - 80:
            break
        y = wrap(d, f"{kind}: {txt}", fs, 80, y, W - 140) + 8
        shown += 1
    if shown < len(probs):
        d.text((80, y), f"... and {len(probs) - shown} more in problems.md", font=fs, fill=(120, 120, 120))
    d.text((60, H - 60), f"RENDER card | commit {commit} | out/cell/path/problems.md has the full list",
           font=ImageFont.truetype(R.FONT, 28), fill=(120, 120, 120))
    return im


def wrap_lines(d, text, font, width):
    words, line, lines = text.split(), "", []
    for w_ in words:
        t = (line + " " + w_).strip()
        if d.textlength(t, font=font) > width and line:
            lines.append(line)
            line = w_
        else:
            line = t
    if line:
        lines.append(line)
    return lines


def wrap(d, text, font, x, y, width):
    for line in wrap_lines(d, text, font, width):
        d.text((x, y), line, font=font, fill=(25, 25, 25))
        y += font.size + 8
    return y


def cmd_finish(a) -> int:
    from PIL import Image
    tr = pickle.loads(TRACK.read_bytes())
    summary = tr["summary"] | {"ghosted": sorted({nice(g) for g in tr["ghosted"]})}
    samples = pickle.loads((BUILD_DIR / "plan.pkl").read_bytes())
    summary["closest"] = summary["closest"] | {"step": R.step_text(samples[tr["frames"][summary["closest"]["frame"]]])
                                               .replace("The Hand-E lifts", "the Hand-E lifting").rstrip(".")}
    commit = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
    with open(OUTP / "frame_checks.csv") as fh:
        rows = list(csv.DictReader(fh))
    probs = problems(summary, rows)
    n = len(tr["frames"])
    files = sorted(FRAMES.glob("[0-9]*.jpg"))
    have = {int(f.stem) for f in files}
    missing = sorted(set(range(n)) - have)
    if missing:
        raise SystemExit(f"{CLIP}: missing frames {missing[:10]}")
    cimg = card(summary, probs, commit)
    for k in range(int(END_CARD_S * FPS)):
        cimg.save(FRAMES / f"{n + k:05d}.jpg", quality=92)
    clips = OUT_DIR / "clips"
    clips.mkdir(parents=True, exist_ok=True)
    mp4 = clips / f"{CLIP}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(FRAMES / "%05d.jpg"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", "-movflags",
                    "+faststart", str(mp4)], check=True)
    sha = hashlib.sha256(mp4.read_bytes()).hexdigest()
    # contact sheet (12 frames) and two stills: the grip and the place
    pick = [int(round(i * (n - 1) / 11)) for i in range(12)]
    tw, th = W // 4, H // 4
    sh = Image.new("RGB", (4 * tw + 5 * 8, 3 * th + 4 * 8), (255, 255, 255))
    for j, f in enumerate(pick):
        im = Image.open(FRAMES / f"{f:05d}.jpg").resize((tw, th), Image.LANCZOS)
        sh.paste(im, (8 + (j % 4) * (tw + 8), 8 + (j // 4) * (th + 8)))
    OUTP.mkdir(parents=True, exist_ok=True)
    sh.save(OUTP / f"{CLIP}_sheet.jpg", quality=88)
    stills = []
    for e in tr["events"]:
        f = next((k for k, i in enumerate(tr["frames"]) if i >= e["sample"]), None)
        if f is not None:
            p = OUTP / f"{CLIP}_{e['kind']}.jpg"
            Image.open(FRAMES / f"{f:05d}.jpg").save(p, quality=90)
            stills.append(p.name)
    cimg.save(OUTP / f"{CLIP}_card.png")
    md = ["# S1 as planned: problems found before and while rendering (issue 112)", "",
          f"Clip `{CLIP}.mp4`: {n} frames at {FPS} fps plus a {END_CARD_S:g} s card, sha256 `{sha}`, from commit "
          f"`{commit}` (lab layout). Check: **{'PASS' if summary['pass'] else 'FAIL'}** "
          f"([`checks.json`](checks.json), per frame in [`frame_checks.csv`](frame_checks.csv)).", "",
          "| Kind | Problem |", "|---|---|"]
    md += [f"| {k} | {t} |" for k, t in probs]
    (OUTP / "problems.md").write_text("\n".join(md) + "\n")
    meta = dict(clip=CLIP, mp4_sha256=sha, mp4_bytes=mp4.stat().st_size, frames=n, fps=FPS, card_s=END_CARD_S,
                commit=commit, stills=stills, ghosted=summary["ghosted"])
    (OUTP / "clip.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta, indent=1))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--workers", type=int, default=3)
    fr = sub.add_parser("frames")
    fr.add_argument("--part", default="0/1")
    fr.add_argument("--only", default=None, help="comma-separated frame numbers (previews)")
    sub.add_parser("finish")
    a = ap.parse_args()
    if LAYOUT != "lab":
        raise SystemExit("render_path: run with CNT_CELL_LAYOUT=lab (v5's S1 is the lab layout's)")
    return {"check": cmd_check, "frames": cmd_frames, "finish": cmd_finish}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())

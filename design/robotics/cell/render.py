#!/usr/bin/env python3
"""Renders and clips of the robot cell: the overview, the charging dock, and each sequence (S1 to S4) twice, as the
MuJoCo simulation (the physics state: the carrier where the sim put it) and as a CAD render of the same plan (the
exact geometry the collision check used). Both use the same shots, so the two clips of a sequence match frame for
frame. Every frame is 1920 x 1080 with the whole scene in view, a title bar, tool names on leader lines and a
caption band; drives, waits and station moves play faster than real time, and the clock shows plan time.

    CNT_VENDOR_CAD=off MUJOCO_GL=egl xvfb-run -a -s "-screen 0 1920x1080x24" \
        /tmp/cadvenv/bin/python design/robotics/cell/render.py --what stills
    ... --what mujoco --seq S1     # one clip; --what cad --seq S1; --what all
"""
from __future__ import annotations

import argparse
import math
import os
import pickle
import sys
import time
from pathlib import Path

os.environ.setdefault("MUJOCO_GL", "egl")
os.environ.setdefault("PYOPENGL_PLATFORM", "egl")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cell import C, P, rob  # noqa: E402

OUT = HERE / "out"
W, H = 1920, 1080
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TITLES = {"S1": "S1  Fresh coupon: sample hotel to the growth module",
          "S2": "S2  Grown forest: growth module to the custom at-line indenter",
          "S3": "S3  Unloading: tested forest to the hotel's archive",
          "S4": "S4  Docking to charge: MiR Charge 48V"}
SPEED = {"drive": 4.0, "wait": 5.0, "station": 4.0, "arm": 1.5, "grip": 1.0}
FPS = 15

# shots: (lookat xyz mm, distance mm, azimuth deg, elevation deg); MuJoCo free-camera convention
SHOTS = {
    "room": ((3400.0, 2450.0, 400.0), 9800.0, -62.0, -42.0),
    "hotel": ((900.0, 3050.0, 850.0), 3300.0, -28.0, -30.0),
    "growth": ((2350.0, 3900.0, 1000.0), 3200.0, -55.0, -26.0),
    "mechanical": ((3000.0, 1000.0, 950.0), 3300.0, 62.0, -28.0),
    "charger": ((6050.0, 1250.0, 500.0), 3400.0, -118.0, -30.0),
    "pod": None,   # follows the robot: chosen per frame from its dock
}


def cam_pose(shot):
    (lx, ly, lz), dist, az, el = shot
    a, e = math.radians(az), math.radians(el)
    fwd = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    pos = np.array([lx, ly, lz]) - dist * fwd
    return pos, np.array([lx, ly, lz]), fwd


def project(pts, pos, fwd, fovy_deg=40.0, w=W, h=H):
    up0 = np.array([0, 0, 1.0])
    right = np.cross(fwd, up0)
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    t = math.tan(math.radians(fovy_deg) / 2)
    out = []
    for p in pts:
        v = np.asarray(p, float) - pos
        z = v @ fwd
        if z <= 1:
            out.append(None)
            continue
        xn = (v @ right) / z / (t * w / h)
        yn = (v @ up) / z / t
        out.append((w / 2 * (1 + xn), h / 2 * (1 - yn)))
    return out


def shot_for(s):
    """Which shot a sample is shown in."""
    if s.phase == "drive":
        return "room"
    st = s.station
    if st == "pod":
        # the pod picks happen at the dock the robot is at
        for k, sh in (("hotel", "hotel"), ("growth", "growth"), ("mechanical", "mechanical")):
            if math.dist(s.base[:2], DOCKS[k][:2]) < 5:
                return sh
        return "room"
    return st if st in SHOTS and SHOTS[st] else "room"


DOCKS = {}


def timeline(samples, seq):
    """Sample indices for each video frame of one sequence, with the playback speed of each phase."""
    idx = [i for i, s in enumerate(samples) if s.seq == seq]
    frames, vt, nxt = [], 0.0, 0.0
    for k in range(1, len(idx)):
        s0, s1 = samples[idx[k - 1]], samples[idx[k]]
        sp = SPEED.get(s1.phase, 1.0)
        vt += (s1.t - s0.t) / sp
        while vt >= nxt:
            frames.append(idx[k])
            nxt += 1.0 / FPS
    return frames


def labels_for(s, cell, sh):
    """Tool names in view: (xyz, text)."""
    t_robot = rob.robot_base_tf(s.base)
    def rp(x, y, z):
        return tuple((t_robot @ np.array([x, y, z, 1.0]))[:3])
    arm = rob.Arm("ur12e")
    fr = arm.frames(s.q, rob.arm_base_tf(t_robot))
    tcp = (fr[-1] @ arm.t_tool0)[:3, 3]
    elbow = fr[3][:3, 3]
    L = [(rp(150, 0, 330), "MiR250 base + ER-FLEX 250 top module"),
         (tuple(elbow), "UR12e-1300 arm"),
         (tuple(tcp + np.array([0, 0, 60.0])), "Robotiq Hand-E + RealSense D405"),
         (rp(150, -195, 520), "Amerex 322 CO2 (on the robot)"),
         (rp(235, 60, 420), "Transport pod (lidded)")]
    near = {"hotel": [((450.0, 3200.0, 960.0), "Sample hotel (24 pockets)"),
                      ((210.0, 1260.0, 470.0), "Sealed CNT waste"), ((260.0, 550.0, 920.0), "Consumables cabinet")],
            "growth": [((2400.0, 4180.0, 1080.0), "Load-lock tray (growth module)"),
                       ((2950.0, 4230.0, 1800.0), "Load-lock camera (Pi 5 + HQ)")],
            "mechanical": [((3100.0, 470.0, 1080.0), "Custom at-line indenter"),
                           ((3100.0, 560.0, 900.0), "X-LSM150A load shuttle"),
                           ((3420.0, 160.0, 1540.0), "Indenter camera")],
            "charger": [((6900.0, 1110.0, 380.0), "MiR Charge 48V"),
                        ((5150.0, 140.0, 1100.0), "Amerex 330 CO2 (wall, by exit)"),
                        ((6960.0, 1600.0, 1500.0), "Charger camera")],
            "room": [((6450.0, 4700.0, 2050.0), "Gas cabinet 1179F (H2, C2H4)"),
                     ((2400.0, 4600.0, 1500.0), "Growth module"), ((3100.0, 450.0, 1400.0), "Custom at-line indenter"),
                     ((450.0, 3200.0, 1000.0), "Sample hotel"), ((6900.0, 1110.0, 420.0), "MiR Charge 48V"),
                     ((150.0, 4850.0, 2350.0), "Overview camera"), ((5150.0, 140.0, 1150.0), "Amerex 330 CO2"),
                     ((4835.0, 4950.0, 1400.0), "Safety and control panel"),
                     ((6550.0, 3000.0, 900.0), "Microbalance")]}
    return L + near.get(sh, [])


def overlay(img, title, caption, clock, labels, shot, note="Render of a concept, not a photo"):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(img).convert("RGB")
    dr = ImageDraw.Draw(im, "RGBA")
    f_t = ImageFont.truetype(FONT_B, 34)
    f_c = ImageFont.truetype(FONT, 28)
    f_l = ImageFont.truetype(FONT, 22)
    f_s = ImageFont.truetype(FONT, 20)
    dr.rectangle((0, 0, W, 62), fill=(255, 255, 255, 225))
    dr.text((24, 12), title, font=f_t, fill=(20, 20, 20))
    dr.text((W - 24, 18), clock, font=f_c, fill=(60, 60, 60), anchor="ra")
    dr.rectangle((0, H - 70, W, H), fill=(255, 255, 255, 225))
    dr.text((24, H - 54), caption, font=f_c, fill=(20, 20, 20))
    dr.text((W - 24, H - 46), note, font=f_s, fill=(110, 110, 110), anchor="ra")
    pos, look, fwd = cam_pose(shot)
    pts = project([p for p, _ in labels], pos, fwd)
    placed = []
    for (p3, txt), uv in zip(labels, pts):
        if uv is None:
            continue
        u, v = uv
        if not (0.03 * W < u < 0.97 * W and 0.08 * H < v < 0.86 * H):
            continue
        tw = dr.textlength(txt, font=f_l)
        lx = min(max(u + 40, 20), W - tw - 30)
        ly = v - 46
        for _ in range(12):   # avoid overlapping label boxes
            if any(abs(ly - py) < 32 and lx < px + pw + 10 and px < lx + tw + 10 for px, py, pw in placed):
                ly -= 34
            else:
                break
        ly = min(max(ly, 70), H - 110)
        placed.append((lx, ly, tw))
        dr.line((u, v, lx, ly + 14), fill=(30, 30, 30, 230), width=2)
        dr.ellipse((u - 4, v - 4, u + 4, v + 4), fill=(200, 40, 40, 255))
        dr.rectangle((lx - 6, ly - 2, lx + tw + 6, ly + 28), fill=(255, 255, 255, 215), outline=(60, 60, 60, 200))
        dr.text((lx, ly), txt, font=f_l, fill=(15, 15, 15))
    return np.asarray(im)


def write_video(frames_iter, path: Path, fps=FPS):
    import imageio.v2 as imageio
    path.parent.mkdir(parents=True, exist_ok=True)
    w = imageio.get_writer(str(path), fps=fps, codec="libx264", quality=7, macro_block_size=8,
                           ffmpeg_params=["-pix_fmt", "yuv420p"])
    n = 0
    for fr in frames_iter:
        w.append_data(fr)
        n += 1
    w.close()
    return n

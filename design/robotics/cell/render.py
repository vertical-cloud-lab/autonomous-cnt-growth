#!/usr/bin/env python3
"""Renders and clips of the robot cell: the overview, the charging dock, and each sequence (S1 to S4) twice, as the
MuJoCo simulation (the physics state: the carrier where the simulation put it) and as a CAD render of the same plan
(the robot's exact meshes posed as the collision check posed them). Both use the same frame timeline and the same
camera track, so the two clips of a sequence match frame for frame.

Every frame is 1920 x 1080: a title band (64 px, the clip's one message), the scene (1920 x 830, never covered by
text), and a bottom band with the step (48 px) and the tag (48 px, gray: SIMULATED or RENDER, the plan time and the
playback speed). Tool names sit in 48 px boxes on leader lines (doumont-figures skill). Drives, waits and station
moves play faster than real time; the clock shows plan time.

    export CNT_VENDOR_CAD=off MUJOCO_GL=egl
    /tmp/cadvenv/bin/python design/robotics/cell/render.py stills
    /tmp/cadvenv/bin/python design/robotics/cell/render.py clip --kind mujoco --seq S1 [--part 0/3]
    /tmp/cadvenv/bin/python design/robotics/cell/render.py clip --kind cad --seq S1 [--part 0/3]   (under xvfb-run)
    /tmp/cadvenv/bin/python design/robotics/cell/render.py encode --clip S1_mujoco
    /tmp/cadvenv/bin/python design/robotics/cell/render.py sheet --clip S1_mujoco    (contact sheet for the audit)

Inputs: build/plan.pkl, build/sim_rec.pkl and build/mjcf/cell.xml from run.py; out/results.json for the numbers in
the titles. Frames go to build/frames/<clip>/ (ignored), clips to out/clips/<clip>.mp4.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pickle
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("MUJOCO_GL", "egl")
os.environ.setdefault("PYOPENGL_PLATFORM", "egl")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cell import C, P, rob, build_cell, load_cache, CAMS  # noqa: E402

from cell import OUT_DIR as OUT, BUILD_DIR as BUILD, LAYOUT as CM_LAYOUT  # noqa: E402
W, H = 1920, 1080
TOP, BOT = 100, 150                   # title band; step + tag bands
SH = H - TOP - BOT                    # scene height, 830 px
FOVY = 40.0                           # vertical field of view of both renderers (deg)
FPS = 15
TRUNCATED: set = set()     # texts fit() had to cut (render log warnings)
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
if not Path(FONT).exists():
    FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PX_TITLE, PX_TEXT = 64, 48
SPEED = {"drive": 4.0, "wait": 4.0, "station": 3.0, "arm": 1.5, "grip": 1.0}
HOLD = 1.5                            # s of video held on the first and last frame of a clip

COLORS = dict(rob.COLORS) | {"extinguisher_322": "#c0392b", "pod_lid": "#d6eaf8", "coupon": "#7f8c8d",
                             "forest": "#111111"}

# ---------------------------------------------------------------------------------------------------------------
# Shots: (lookat xyz mm, distance mm, azimuth deg, elevation deg), MuJoCo's free-camera convention:
# forward = (cos el cos az, cos el sin az, sin el), camera = lookat - distance * forward
# ---------------------------------------------------------------------------------------------------------------
SHOTS = {
    "room": ((3300.0, 2350.0, 350.0), 10400.0, 118.0, -48.0),
    "hotel": ((700.0, 3250.0, 950.0), 2700.0, 153.4, -28.4),
    "growth": ((2250.0, 3920.0, 820.0), 3600.0, 128.0, -22.0),
    "mechanical": ((2950.0, 950.0, 780.0), 3500.0, -118.0, -24.0),
    "charger": ((6300.0, 1150.0, 380.0), 3300.0, -32.0, -22.0),
    "dock_close": ((6450.0, 1200.0, 800.0), 3700.0, -55.0, -19.0),
    "overview": ((3300.0, 2400.0, 300.0), 10600.0, 125.0, -42.0),
}
TITLE_FMT = {
    "S1": "S1: fresh coupon, hotel to growth tray in {t:.0f} s",
    "S2": "S2: grown forest to the at-line indenter in {t:.0f} s",
    "S3": "S3: tested forest back to the hotel archive in {t:.0f} s",
    "S4": "S4: back onto the MiR Charge 48V in {t:.0f} s, 44 s of it docking",
}


def cam_vectors(shot):
    (lx, ly, lz), dist, az, el = shot
    a, e = math.radians(az), math.radians(el)
    fwd = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    look = np.array([lx, ly, lz], float)
    return look - dist * fwd, look, fwd


def project(pts, shot, w=W, h=SH):
    """Pixel coordinates (scene image) of world points (mm) for a shot; None behind the camera."""
    pos, _, fwd = cam_vectors(shot)
    right = np.cross(fwd, np.array([0, 0, 1.0]))
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    t = math.tan(math.radians(FOVY) / 2)
    out = []
    for p in pts:
        v = np.asarray(p, float) - pos
        z = v @ fwd
        if z <= 1:
            out.append(None)
            continue
        out.append((w / 2 * (1 + (v @ right) / z / (t * w / h)), h / 2 * (1 - (v @ up) / z / t)))
    return out


def blend_shot(a, b, u):
    u = 0.5 - 0.5 * math.cos(math.pi * min(max(u, 0.0), 1.0))
    (la, da, aa, ea), (lb, db, ab, eb) = a, b
    daz = (ab - aa + 180.0) % 360.0 - 180.0
    return (tuple(np.array(la) + (np.array(lb) - np.array(la)) * u), da + (db - da) * u, aa + daz * u,
            ea + (eb - ea) * u)


# ---------------------------------------------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------------------------------------------
def load_inputs():
    with open(BUILD / "plan.pkl", "rb") as f:
        samples = pickle.load(f)
    res = json.loads((OUT / "results.json").read_text()) if (OUT / "results.json").exists() else {}
    return samples, res


DOCKS = {}


def station_at(s):
    for k, d in DOCKS.items():
        if math.dist(s.base[:2], d[:2]) < 5.0:
            return k
    return None


def shot_for(s) -> str:
    if s.phase == "drive":
        return "room"
    st = s.station
    if st == "pod":
        st = station_at(s) or "room"
    if st in ("hotel", "growth", "mechanical", "charger"):
        return st
    return "room"


def timeline(samples, seq):
    """[(sample index, shot name)] for each video frame of one sequence, with HOLD seconds at both ends."""
    idx = [i for i, s in enumerate(samples) if s.seq == seq]
    frames = [idx[0]] * int(HOLD * FPS)
    vt, nxt = 0.0, 0.0
    for k in range(1, len(idx)):
        s0, s1 = samples[idx[k - 1]], samples[idx[k]]
        vt += (s1.t - s0.t) / SPEED.get(s1.phase, 1.0)
        while vt >= nxt:
            frames.append(idx[k])
            nxt += 1.0 / FPS
    frames += [idx[-1]] * int(HOLD * FPS)
    return frames


def camera_track(samples, frames, blend_frames=int(1.2 * FPS)):
    """One camera per frame: the frame's shot, blended over blend_frames after every change of shot."""
    names = [shot_for(samples[i]) for i in frames]
    # a drive that lasts under 2 s of video keeps the station shot (no whip pan to the room and back)
    k = 0
    while k < len(names):
        j = k
        while j < len(names) and names[j] == names[k]:
            j += 1
        if names[k] == "room" and (j - k) < 2 * FPS and k > 0 and j < len(names) and names[k - 1] == names[j]:
            for m in range(k, j):
                names[m] = names[k - 1]
        k = j
    cams, cur, start, frm = [], SHOTS[names[0]], 0, SHOTS[names[0]]
    for f, n in enumerate(names):
        tgt = SHOTS[n]
        if tgt != cur:
            frm, cur, start = cams[-1] if cams else tgt, tgt, f
        u = (f - start) / blend_frames
        cams.append(blend_shot(frm, cur, u) if u < 1.0 else cur)
    return cams, names


# ---------------------------------------------------------------------------------------------------------------
# Zoom at each grip and place (issue 84; Sterling at 4:59 of the v4 video: "these kinds of pick and place workflows
# could really use a step where it zooms in and then zooms back out for the cross module transfer"). With --zoom, the
# camera comes in along its own line of sight to the gripper before the fingers close on a carrier (or open to set it
# down), holds while they move, and goes back out to the station shot: one smooth path, the same direction throughout,
# so nothing alternates between framings (check_flicker.py in media/narrated/2026-12-13-v4/).
# ---------------------------------------------------------------------------------------------------------------
ZOOM_DIST = 900.0                     # mm from the gripper at the closest (the station shots are 2,700 to 3,600 mm)
ZOOM_IN_S, ZOOM_OUT_S = 1.8, 1.8      # s of video coming in before a grip or a place, and going back out after it
ZOOM_HOLD_S = 0.5                     # s held close before the fingers move and after they stop


def grip_events(samples, frames, arm):
    """[(first frame, last frame, gripper xyz, 'grip' or 'place')] for each run of grip frames. A run whose opening
    closes is a grip; one whose opening widens is a place. Runs closer together than a zoom out and back in are one
    event (the camera stays in)."""
    runs, f = [], 0
    while f < len(frames):
        if samples[frames[f]].phase != "grip":
            f += 1
            continue
        g = f
        while g + 1 < len(frames) and samples[frames[g + 1]].phase == "grip":
            g += 1
        s0, s1 = samples[frames[f]], samples[frames[g]]
        kind = "grip" if s1.opening < s0.opening else "place"
        tcp = np.array(robot_points(s1, arm)["hand"], float)
        runs.append([f, g, tcp, kind])
        f = g + 1
    gap = int(round((ZOOM_IN_S + ZOOM_OUT_S + 2 * ZOOM_HOLD_S) * FPS))
    out = []
    for r in runs:
        if out and r[0] - out[-1][1] < gap and np.linalg.norm(r[2] - out[-1][2]) < 400.0:
            out[-1][1] = r[1]
            out[-1][3] = out[-1][3] + "+" + r[3]
        else:
            out.append(r)
    return [tuple(r) for r in out]


def zoom_track(samples, frames, cams, arm):
    """cams with each grip and place zoomed into: a weight from 0 to 1 per frame (linear ramps; blend_shot eases
    them), and the zoom shot looking at the gripper from the base shot's own direction, ZOOM_DIST away"""
    w = np.zeros(len(frames))
    tgt = [None] * len(frames)
    n_in, n_out, n_hold = (int(round(x * FPS)) for x in (ZOOM_IN_S, ZOOM_OUT_S, ZOOM_HOLD_S))
    events = grip_events(samples, frames, arm)
    for f0, f1, tcp, _ in events:
        a0, a1 = f0 - n_hold - n_in, f0 - n_hold
        b0, b1 = f1 + n_hold, f1 + n_hold + n_out
        for f in range(max(0, a0), min(len(frames), b1 + 1)):
            u = (f - a0) / n_in if f < a1 else (1.0 if f <= b0 else 1.0 - (f - b0) / n_out)
            if u > w[f]:
                w[f], tgt[f] = u, tcp
    out = []
    for f, c in enumerate(cams):
        if w[f] <= 0.0:
            out.append(c)
            continue
        _, _, az, el = c
        out.append(blend_shot(c, (tuple(tgt[f]), ZOOM_DIST, az, el), float(w[f])))
    return out, events, w


# ---------------------------------------------------------------------------------------------------------------
# Tool names on screen
# ---------------------------------------------------------------------------------------------------------------
STATION_LABELS = {
    "hotel": [((412.0, 3060.0, 925.0), "Sample hotel (24 pockets)"),
              ((80.0, 2620.0, 1650.0), "Hotel camera: Pi 5 + HQ Camera")],
    "growth": [((2400.0, 4190.0, 1050.0), "Growth load-lock tray"),
               ((2950.0, 4230.0, 1790.0), "Load-lock camera: Pi 5 + HQ"),
               ((2000.0, 4600.0, 1750.0), "Growth module enclosure")],
    "mechanical": [((3110.0, 470.0, 1200.0), "Custom at-line indenter"),
                   ((3100.0, 600.0, 935.0), "Zaber X-LSM150A load shuttle"),
                   ((3420.0, 160.0, 1520.0), "Indenter camera: Pi 5 + HQ")],
    "charger": [((6910.0, 1110.0, 330.0), "MiR Charge 48V"),
                ((6960.0, 1600.0, 1920.0), "Charger camera: Pi 5 + HQ"),
                ((5150.0, 150.0, 1000.0), "Amerex 330 CO₂, 10 lb"),
                ((5300.0, 1110.0, 5.0), "Keep-clear floor tape")],
    "room": [((2400.0, 4500.0, 1900.0), "Growth module"),
             ((3100.0, 470.0, 1500.0), "At-line indenter"),
             ((412.0, 3233.0, 1000.0), "Sample hotel"),
             ((6600.0, 4700.0, 2050.0), "Gas cabinet"),
             ((6910.0, 1110.0, 360.0), "MiR Charge 48V")],
}


def robot_points(s, arm, cam_pos=None):
    t_robot = rob.robot_base_tf(s.base)
    fr = arm.frames(s.q, rob.arm_base_tf(t_robot))

    def rp(x, y, z):
        return tuple((t_robot @ np.array([x, y, z, 1.0]))[:3])
    tcp = (fr[-1] @ arm.t_tool0)[:3, 3]
    # the MiR250's body: the middle of whichever side faces the camera, at mid-height (not the deck's load)
    sides = [rp(0.0, -P["mir_width"] / 2, 150.0), rp(0.0, P["mir_width"] / 2, 150.0),
             rp(P["mir_length"] / 2, 0.0, 150.0), rp(-P["mir_length"] / 2, 0.0, 150.0)]
    base = rp(330.0, 0.0, 250.0) if cam_pos is None else min(sides, key=lambda p: math.dist(p, cam_pos))
    return {"base": base, "arm": tuple(fr[3][:3, 3]), "hand": tuple(tcp),
            "ext": rp(150.0, -195.0, 440.0), "pod": rp(235.0, 60.0, 400.0)}


def labels_for(s, shot_name, arm, shot=None):
    rp = robot_points(s, arm, cam_vectors(shot or SHOTS.get(shot_name, SHOTS["room"]))[0])
    if shot_name == "room":
        robot = [(rp["base"], "UR12e on MiR250")]
    elif shot_name in ("charger", "dock_close"):
        robot = [(rp["base"], "MiR250 base"), (rp["ext"], "Amerex 322 CO₂, 5 lb")]
    else:
        robot = [(rp["arm"], "UR12e arm"), (rp["hand"], "Robotiq Hand-E + D405"), (rp["base"], "MiR250 base")]
        if s.pod_lid > 0.5 or s.station == "pod":
            robot.append((rp["pod"], "Transport pod"))
    return robot + STATION_LABELS.get(shot_name if shot_name != "dock_close" else "charger", [])


class Labeler:
    """Places label boxes beside their anchors without overlaps, keeping each label's side between frames."""

    OFFS = [(1, -1), (-1, -1), (1, 1), (-1, 1)]

    def __init__(self):
        from PIL import ImageFont
        self.f = ImageFont.truetype(FONT_B, PX_TEXT)
        self.prev = {}

    def place(self, draw, items, shot):
        uv = project([p for p, _ in items], shot)
        boxes, out = [], []
        anchors = [u for u in uv if u is not None]
        for (p, txt), a in zip(items, uv):
            if a is None:
                continue
            u, v = a
            if not (8 < u < W - 8 and 8 < v < SH - 8):
                continue
            tw = draw.textlength(txt, font=self.f)
            bw, bh = tw + 28, PX_TEXT + 18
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


LABEL_HOLD = 4     # frames (0.27 s at 15 fps): a label change that lasts this long or less is undone


def label_track(ov, samples, frames, names, arm, cams, hold=LABEL_HOLD):
    """Every frame's label boxes for a whole clip, placed in frame order and then steadied (issue 84).

    Placing them all in order first means a clip rendered in parts matches one rendered whole: each label keeps its
    side from one frame to the next (Labeler.prev), so the processes of a split render, each seeing every n-th
    frame, used to put labels on alternate sides on alternate frames. Then, per label, any change that lasts `hold`
    frames or fewer (a hop to another place beside its anchor, a brief drop-out or a brief appearance) is undone: the
    label stays as it was until a change lasts longer. The moving arm's labels crowd the station's for a frame or
    two. Both were the A-B-A flicker that media/narrated/2026-12-13-v4/check_flicker.py fails. A held box may
    overlap another for those few frames.
    Returns [[(anchor, box, text)] per frame]."""
    from PIL import Image, ImageDraw
    draw = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    n = len(frames)
    raw, anchors = [], []
    for f in range(n):
        items = labels_for(samples[frames[f]], names[f], arm, cams[f])
        anchors.append({txt: a for (_, txt), a in zip(items, project([p for p, _ in items], cams[f]))})
        raw.append(ov.lab.place(draw, items, cams[f]))
    offs, size = {}, {}
    for f, out in enumerate(raw):
        for (u, v), box, txt in out:
            offs.setdefault(txt, [None] * n)[f] = (round(box[0] - u, 2), round(box[1] - v, 2))
            size[txt] = (box[2] - box[0], box[3] - box[1])
    final = [list(out) for out in raw]
    for txt, seq in offs.items():
        cur, f = None, 0
        while f < n:
            g = f
            while g + 1 < n and seq[g + 1] == seq[f]:
                g += 1
            if f == 0 or g == n - 1 or g - f + 1 > hold:
                cur = seq[f]                      # a steady place (or a steady absence): taken as it is
            elif seq[f] != cur:
                for k in range(f, g + 1):         # a brief one: the label stays as it was (where it was, or hidden)
                    final[k] = [it for it in final[k] if it[2] != txt]
                    a = anchors[k].get(txt)
                    if cur is None or a is None or not (8 < a[0] < W - 8 and 8 < a[1] < SH - 8):
                        continue
                    box = (a[0] + cur[0], a[1] + cur[1], a[0] + cur[0] + size[txt][0], a[1] + cur[1] + size[txt][1])
                    if box[0] < 10 or box[2] > W - 10 or box[1] < 10 or box[3] > SH - 10:
                        continue
                    final[k].append((a, box, txt))
            f = g + 1
    return final


LABEL_FADE_W = 0.2     # labels fade out as the zoom weight rises to this (5 frames at 15 fps), and back in as it falls


def fade_labels(placed, w, wf=LABEL_FADE_W):
    """Labels out of the way while the camera zooms (issue 84): they fade out as a zoom begins and back in as it
    ends, held where they were on the last (or next) frame without zoom, and are hidden while the camera is in
    close. Following their anchors through the zoom, labels slid across the frame and then dropped out, the A-B-A
    that v4's check_flicker.py fails. Returns (placed, opacity per frame)."""
    n = len(w)
    out, alpha = list(placed), np.ones(n)
    for f in range(n):
        if w[f] <= 0.0:
            continue
        alpha[f] = max(0.0, 1.0 - w[f] / wf)
        if alpha[f] == 0.0:
            out[f] = []
            continue
        g, step = f, (-1 if f == 0 or w[f] >= w[f - 1] else 1)     # zooming in: the frame before; out: the one after
        while 0 < g < n - 1 and w[g] > 0.0:
            g += step
        out[f] = placed[g]
    return out, alpha


# ---------------------------------------------------------------------------------------------------------------
# Overlay
# ---------------------------------------------------------------------------------------------------------------
class Overlay:
    def __init__(self):
        from PIL import ImageFont
        self.ft = ImageFont.truetype(FONT_B, PX_TITLE)
        self.fs = ImageFont.truetype(FONT, PX_TEXT)
        self.fb = ImageFont.truetype(FONT_B, PX_TEXT)
        self.lab = Labeler()

    def fit(self, d, text, font, width):
        if d.textlength(text, font=font) <= width:
            return text
        if text not in TRUNCATED:          # a cut title or step breaks "frames whole": say so once per text
            TRUNCATED.add(text)
            print(f"WARNING: text cut to fit {width} px: {text!r}", flush=True)
        while text and d.textlength(text + "...", font=font) > width:
            text = text[:-1]
        return text.rstrip(" ,;:") + "..."

    def compose(self, scene, title, step, tag, clock, labels, shot, placed=None, label_alpha=1.0):
        """placed: the labels' boxes from label_track (a whole clip's labels, steadied); else placed here.
        label_alpha: the labels' opacity (fade_labels: they fade out while the camera zooms in)"""
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (W, H), (255, 255, 255))
        sc = Image.fromarray(np.asarray(scene)[:, :, :3])
        if sc.size != (W, SH):
            sc = sc.resize((W, SH))
        dr0 = ImageDraw.Draw(sc, "RGBA")
        items = placed if placed is not None else self.lab.place(dr0, labels, shot)
        lay = None
        if label_alpha < 1.0 and items:
            lay = Image.new("RGBA", sc.size, (0, 0, 0, 0))
            dr0 = ImageDraw.Draw(lay)
        for (u, v), box, txt in (items if label_alpha > 0.0 else []):
            cx = min(max(u, box[0]), box[2])
            cy = box[1] if v < box[1] else (box[3] if v > box[3] else (box[1] + box[3]) / 2)
            dr0.line((u, v, cx, cy), fill=(25, 25, 25, 255), width=4)
            dr0.ellipse((u - 8, v - 8, u + 8, v + 8), fill=(214, 84, 0, 255), outline=(255, 255, 255, 255), width=2)
            dr0.rounded_rectangle(box, 8, fill=(255, 255, 255, 232), outline=(40, 40, 40, 255), width=2)
            dr0.text((box[0] + 14, box[1] + 7), txt, font=self.lab.f, fill=(15, 15, 15))
        if lay is not None:
            lay.putalpha(lay.getchannel("A").point(lambda a_: int(round(a_ * label_alpha))))
            sc = Image.alpha_composite(sc.convert("RGBA"), lay).convert("RGB")
        im.paste(sc, (0, TOP))
        d = ImageDraw.Draw(im)
        d.text((28, (TOP - PX_TITLE) // 2 - 4), self.fit(d, title, self.ft, W - 56), font=self.ft, fill=(15, 15, 15))
        d.line((0, TOP - 1, W, TOP - 1), fill=(200, 200, 200), width=2)
        d.line((0, TOP + SH, W, TOP + SH), fill=(200, 200, 200), width=2)
        d.text((28, TOP + SH + 12), self.fit(d, step, self.fs, W - 56), font=self.fs, fill=(15, 15, 15))
        cw = d.textlength(clock, font=self.fs)
        d.text((28, TOP + SH + 80), self.fit(d, tag, self.fs, W - cw - 100), font=self.fs, fill=(120, 120, 120))
        d.text((W - 28 - cw, TOP + SH + 80), clock, font=self.fs, fill=(120, 120, 120))
        return np.asarray(im)


STEPS = [  # (caption starts with, phase or None, words on screen); first match wins
    ("S1: charging stops", None, "Charging stops; the MiR250 backs off its charger"),
    ("S4: drive to the MiR Charge 48V", "drive", "The MiR250 drives back to its charger"),
    ("Pads on the contacts", None, "Pads on the contacts: handshake, then charging"),
    ("Docked to the VL-marker", None, "Docked at the station's VL-marker"),
    ("S1: drive to the sample hotel", "drive", "The MiR250 drives to the sample hotel"),
    ("S1: drive to the growth module", "drive", "The MiR250 drives to the growth module"),
    ("S2: drive to the custom at-line indenter", "drive", "The MiR250 drives to the at-line indenter"),
    ("S3: drive to the sample hotel", "drive", "The MiR250 drives back to the sample hotel"),
    ("Sample hotel: lid opens", None, "The hotel lid opens"),
    ("Sample hotel: lid closes", None, "The hotel lid closes"),
    ("Pod and hotel lids open", None, "The pod and hotel lids open"),
    ("Lids close", None, "The pod and hotel lids close"),
    ("Transport pod: lid opens", None, "The transport pod's lid opens"),
    ("Transport pod: lid closes", None, "The pod's lid closes: forests travel covered"),
    ("Load-lock tray back in", None, "The empty tray goes back in; the pod lid opens"),
    ("Load-lock tray in", None, "Tray in: the growth run starts (not to scale)"),
    ("Load-lock tray out", None, "The growth module pushes the load-lock tray out"),
    ("S2: growth done", None, "Growth done; carrier cooled to 60 \u00b0C or less"),
    ("S3: indentation done", None, "Indentation done (not to scale)"),
    ("Shuttle to the test position", None, "The X-LSM150A shuttle carries the forest under the punch"),
    ("Shuttle back to the load position", None, "The shuttle brings the tested forest back out"),
    ("Arm folded over the deck", None, "The UR12e folds over the deck, carrier in hand"),
    ("Arm stowed; growth system pulls", None, "Arm stowed; the growth module pulls the tray in"),
    ("Arm stowed; shuttle", None, "Arm stowed, clear of the indenter"),
    ("Arm stowed", None, "The UR12e folds over the deck for driving"),
]
ACTS = [  # (label starts with, kind, words)
    ("Sample hotel (fresh", "pick", "The Hand-E lifts a fresh coupon's carrier from the hotel"),
    ("Sample hotel, archive", "place", "The Hand-E sets the tested forest in an archive pocket"),
    ("Growth load-lock tray (grown", "pick", "The Hand-E lifts the grown forest off the tray"),
    ("Growth load-lock tray", "place", "The Hand-E sets the carrier on the load-lock tray"),
    ("Transport pod", "place", "The Hand-E sets the carrier in the transport pod"),
    ("Transport pod", "pick", "The Hand-E lifts the carrier out of the pod"),
    ("Custom at-line indenter (tested", "pick", "The Hand-E lifts the tested forest off the shuttle seat"),
    ("Custom at-line indenter", "place", "The Hand-E sets the forest on the shuttle's seat"),
]


def step_text(s) -> str:
    """The step in plain words, at most 12 words, naming the tool that acts."""
    c = s.caption
    if "AprilTag" in c:
        return "The wrist D405 camera reads the station's AprilTag"
    if "(docking onto the contacts" in c:
        return "Docking: the pads slide onto the charger's four contacts"
    if "(docking at 0.1 m/s)" in c:
        return "Docking onto the VL-marker at 0.1 m/s" if "Charge" not in c else "Docking onto the charger at 0.1 m/s"
    for head, kind, words in ACTS:
        if c.startswith(head) and c.endswith(": " + kind):
            return words
    for head, phase, words in STEPS:
        if c.startswith(head) and (phase is None or s.phase == phase):
            return words
    w = c.replace(" (time not to scale)", "").split()
    return " ".join(w[:12])


# ---------------------------------------------------------------------------------------------------------------
# Scene renderers
# ---------------------------------------------------------------------------------------------------------------
class MjScene:
    """MuJoCo's own renderer on the simulated state (build/sim_rec.pkl)."""

    def __init__(self, xml=BUILD / "mjcf" / "cell.xml"):
        import mujoco
        self.mj = mujoco
        self.m = mujoco.MjModel.from_xml_path(str(xml))
        self.d = mujoco.MjData(self.m)
        self.r = mujoco.Renderer(self.m, SH, W)
        self.cam = mujoco.MjvCamera()
        self.cam.type = mujoco.mjtCamera.mjCAMERA_FREE
        self.opt = mujoco.MjvOption()
        self.opt.geomgroup[3] = 0
        with open(BUILD / "sim_rec.pkl", "rb") as f:
            rec = pickle.load(f)
        self.rec_t = np.array([t for t, _ in rec["rec"]])
        self.rec_q = np.array([q for _, q in rec["rec"]])
        self.alpha = {}
        for n in ("pod_lid", "pod_lid_open", "hotel_lid", "hotel_lid_open", "coupon", "forest"):
            try:
                g = self.m.geom(n).id
                self.alpha[n] = (g, float(self.m.geom_rgba[g, 3]))
            except KeyError:
                pass

    def frame(self, s, shot):
        mj = self.mj
        i = int(np.clip(np.searchsorted(self.rec_t, s.t), 0, len(self.rec_t) - 1))
        self.d.qpos[:] = self.rec_q[i]
        mj.mj_kinematics(self.m, self.d)
        vis = {"pod_lid": s.pod_lid < 0.5, "pod_lid_open": s.pod_lid >= 0.5, "hotel_lid": s.hotel_lid < 0.5,
               "hotel_lid_open": s.hotel_lid >= 0.5, "coupon": True, "forest": s.seq in ("S2", "S3", "S4")}
        for n, (g, a) in self.alpha.items():
            self.m.geom_rgba[g, 3] = a if vis.get(n, True) else 0.0
        (lx, ly, lz), dist, az, el = shot
        self.cam.lookat[:] = (lx * 1e-3, ly * 1e-3, lz * 1e-3)
        self.cam.distance = dist * 1e-3
        self.cam.azimuth = az
        self.cam.elevation = el
        self.r.update_scene(self.d, camera=self.cam, scene_option=self.opt)
        # no shadow maps or floor reflections: 3.6 times faster on software EGL (8.8 to 2.5 s a frame at 1080p)
        self.r.scene.flags[mj.mjtRndFlag.mjRND_SHADOW] = False
        self.r.scene.flags[mj.mjtRndFlag.mjRND_REFLECTION] = False
        return self.r.render()


def hotel_lid_meshes(parts_tm):
    """The hotel lid open (standing behind the plate, as the robotics model draws it) and closed (flat over the
    pockets, 2 mm above the carriers), in the room frame."""
    import trimesh
    lid_open = parts_tm["hotel_lid"].copy().apply_translation((rob.HOTEL_REF[0], rob.HOTEL_REF[1], P["bench_h"]))
    Hh = rob.HOTEL.H
    z0 = P["bench_h"] + Hh["t"] + 1.5 + 2.0
    m = trimesh.creation.box(extents=(Hh["lx"], Hh["ly"], Hh["lid_t"]))
    m.apply_translation((P["hotel_x"], P["hotel_y"], z0 + Hh["lid_t"] / 2))
    return lid_open, m


def coupon_meshes():
    """A 25 mm catalyst coupon in the carrier's pocket and the forest grown on it (1.5 mm, drawn to scale), in the
    carrier's frame (origin at its bottom-face center)."""
    import trimesh
    t = P["carrier_t"]
    cp = trimesh.creation.box(extents=(25.0, 25.0, 0.5))
    cp.apply_translation((0, 0, t - 1.0 + 0.25))
    fo = trimesh.creation.box(extents=(24.0, 24.0, 1.5))
    fo.apply_translation((0, 0, t - 0.5 + 0.75))
    return cp, fo


class CadScene:
    """pyvista render of the cell's CAD with the robot's exact meshes posed per plan sample."""

    MOVING = {"loadlock_tray", "pads_growth"}

    def __init__(self, cell, robot, arm, ssaa=False, max_faces_env=60000):
        import pyvista as pv
        import trimesh
        import check as CK
        pv.OFF_SCREEN = True
        self.pv, self.cell, self.robot, self.arm = pv, cell, robot, arm
        pl = pv.Plotter(off_screen=True, window_size=(W, SH))
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa" if ssaa else "fxaa")
        pl.enable_depth_peeling(4)
        self.pl = pl
        self.act = {}

        def pvm(m):
            faces = np.hstack([np.full((len(m.faces), 1), 3), m.faces]).ravel()
            return pv.PolyData(np.asarray(m.vertices, float), faces)

        def add(key, mesh, color, opacity=1.0, smooth=True):
            a = pl.add_mesh(pvm(mesh), color=color, opacity=opacity, smooth_shading=smooth,
                            split_sharp_edges=smooth)
            self.act[key] = a
            return a

        self.pvm = pvm
        for n, it in cell.items.items():
            if n == "floor":
                continue
            m = it.mesh
            if len(m.faces) > max_faces_env:
                try:
                    m = m.simplify_quadric_decimation(face_count=max_faces_env)
                except Exception:
                    pass
            op = it.opacity if n not in ("wall_north", "wall_west") else 0.5
            add("env:" + n, m, it.rgb, op, smooth=len(m.faces) > 500)
        # floor
        fl = trimesh.creation.box(extents=(P["room_x"], P["room_y"], 10.0))
        fl.apply_translation((P["room_x"] / 2, P["room_y"] / 2, -5.0))
        add("floor", fl, (0.93, 0.93, 0.92), 1.0, smooth=False)
        # the hotel's other carriers, the hotel lid both ways
        cars = []
        for i in range(rob.HOTEL.H["nx"]):
            for j in range(rob.HOTEL.H["ny"]):
                if (i, j) in (cell.hotel_fresh, cell.hotel_archive):
                    continue
                x, y = rob.hotel_pocket((i, j))
                cars.append(cell.parts_tm["carrier"].copy().apply_translation(
                    (x, y, P["bench_h"] + rob.HOTEL.carrier_floor_z())))
        add("hotel_cars", trimesh.util.concatenate(cars), COLORS["carrier"], 1.0)
        lo, lc = hotel_lid_meshes(cell.parts_tm)
        add("hotel_lid_open", lo, COLORS["pod_lid"], 0.45)
        add("hotel_lid", lc, COLORS["pod_lid"], 0.45)
        # shuttle's moving group
        for n, m in cell.shuttle["moving"].items():
            add("shuttle:" + n, m, (0.55, 0.6, 0.66) if n != "seat_pads" else (0.93, 0.93, 0.88), 1.0)
        # the robot: visual meshes in their own frames
        rp = CK.RobotParts(robot)
        self.rp = rp
        vis = dict(rp.local)
        vis["mir250_base"] = robot.base_mesh
        vis["top_module"] = robot.module_mesh
        for ln in ["base"] + rob.LINK_MESHES:
            vis["arm_" + ln] = robot.link_meshes_visual.get(ln, robot.link_meshes[ln])
        # the pod's plate and its lid apart, so the lid can be shown closed or open
        pod_plate = rob.to_trimesh(rob.POD.build("plate")).apply_translation(
            (rob.POD.POD_XY[0], rob.POD.POD_XY[1], P["deck_top_z"]))
        pod_lid = rob.to_trimesh(rob.POD.build("lid")).apply_translation(
            (rob.POD.POD_XY[0], rob.POD.POD_XY[1], P["deck_top_z"]))
        pod_lid_open = rob.to_trimesh(rob.POD.build("lid_open")).apply_translation(
            (rob.POD.POD_XY[0], rob.POD.POD_XY[1], P["deck_top_z"]))
        vis.pop("transport_pod", None)
        vis.pop("transport_pod_open", None)
        vis |= {"pod_plate": pod_plate, "pod_lid": pod_lid, "pod_lid_open": pod_lid_open}
        cp, fo = coupon_meshes()
        vis |= {"coupon": cp, "forest": fo}
        self.rvis = vis
        for k, m in vis.items():
            col = COLORS.get(k, COLORS.get("transport_pod") if k.startswith("pod") else "#9aa4ad")
            add("rob:" + k, m, col, 0.45 if k.startswith("pod_lid") else 1.0)
        self.tray_items = [k for k in self.act if k[4:] in self.MOVING]

    def frame(self, s, shot):
        pl, R = self.pl, rob
        poses = self.rp.poses(s, self.arm)
        t_robot = poses["mir250_base"]
        for k in self.rvis:
            a = self.act["rob:" + k]
            if k in poses:
                a.user_matrix = poses[k]
                a.SetVisibility(True)
            elif k in ("pod_plate",):
                a.user_matrix = t_robot
            elif k == "pod_lid":
                a.user_matrix = t_robot
                a.SetVisibility(s.pod_lid < 0.5)
            elif k == "pod_lid_open":
                a.user_matrix = t_robot
                a.SetVisibility(s.pod_lid >= 0.5)
        # the carrier where the plan has it
        if s.carrier == "hand":
            M = poses["carrier"]
        else:
            M = np.asarray(s.carrier_tf, float)
            if s.carrier == "pod":
                M = t_robot @ M
            elif s.carrier == "tray":
                M = R.tf((0.0, (1.0 - s.tray) * P["tray_protrusion"], 0.0)) @ M
            elif s.carrier == "seat":
                M = R.tf((0.0, -(1.0 - s.shuttle) * self.cell.shuttle["travel"], 0.0)) @ M
        ca = self.act["rob:carrier"]
        ca.user_matrix = M
        ca.SetVisibility(True)
        self.act["rob:coupon"].user_matrix = M
        self.act["rob:forest"].user_matrix = M
        self.act["rob:forest"].SetVisibility(s.seq in ("S2", "S3", "S4"))
        for k in ("transport_pod", "transport_pod_open"):
            if "rob:" + k in self.act:
                self.act["rob:" + k].SetVisibility(False)
        # station moves
        for k in self.tray_items:
            self.act[k].user_matrix = R.tf((0.0, (1.0 - s.tray) * P["tray_protrusion"], 0.0))
        for n in self.cell.shuttle["moving"]:
            self.act["shuttle:" + n].user_matrix = R.tf((0.0, -(1.0 - s.shuttle) * self.cell.shuttle["travel"], 0.0))
        self.act["hotel_lid"].SetVisibility(s.hotel_lid < 0.5)
        self.act["hotel_lid_open"].SetVisibility(s.hotel_lid >= 0.5)
        pos, look, _ = cam_vectors(shot)
        pl.camera_position = [tuple(pos), tuple(look), (0, 0, 1)]
        pl.camera.view_angle = FOVY
        pl.camera.clipping_range = (50.0, 60000.0)
        pl.render()
        return pl.screenshot(return_img=True)


# ---------------------------------------------------------------------------------------------------------------
# Clips
# ---------------------------------------------------------------------------------------------------------------
def clip_meta(seq, kind, res):
    t = res.get("times", {}).get(seq, {}).get("total_s", 0.0)
    title = TITLE_FMT[seq].format(t=t)
    if kind == "mujoco":
        tag = "SIMULATED in MuJoCo (physics)"
    else:
        tag = "RENDER: cell CAD posed as checked"
    return title, tag


def render_clip(kind, seq, part=(0, 1), only=None, zoom=False):
    samples, res, cell, arm, sc = _setup(kind)
    frames = timeline(samples, seq)
    cams, names = camera_track(samples, frames)
    w = np.zeros(len(frames))
    if zoom:
        cams, events, w = zoom_track(samples, frames, cams, arm)
        (BUILD / "frames").mkdir(parents=True, exist_ok=True)
        (OUT / "clips").mkdir(parents=True, exist_ok=True)
        (OUT / "clips" / f"{seq}_{kind}_zoom_track.json").write_text(json.dumps(dict(
            seq=seq, fps=FPS, frames=len(frames), zoom_dist_mm=ZOOM_DIST, zoom_in_s=ZOOM_IN_S, zoom_out_s=ZOOM_OUT_S,
            hold_s=ZOOM_HOLD_S, events=[dict(first=int(a), last=int(b), what=k, gripper_mm=[round(float(v), 1)
                                                                                         for v in p])
                                         for a, b, p, k in events],
            cams=[[list(map(float, c[0])), float(c[1]), float(c[2]), float(c[3])] for c in cams]), indent=0))
    title, tag = clip_meta(seq, kind, res)
    ov = Overlay()
    outd = BUILD / "frames" / (f"{seq}_{kind}" + ("_zoom" if zoom else ""))
    outd.mkdir(parents=True, exist_ok=True)
    k0, n = part
    todo = [f for f in range(len(frames)) if f % n == k0]
    if only is not None:
        todo = [f for f in todo if f in only]
    t0 = time.time()
    from PIL import Image
    placed, alpha = fade_labels(label_track(ov, samples, frames, names, arm, cams), w)
    for c, f in enumerate(todo):
        s = samples[frames[f]]
        img = sc.frame(s, cams[f])
        sp = SPEED.get(s.phase, 1.0)
        clock = f"t = {s.t - samples[frames[0]].t:5.1f} s" + (f", {sp:g}× speed" if sp != 1 else "")
        fr = ov.compose(img, title, step_text(s), tag, clock, None, cams[f], placed=placed[f],
                        label_alpha=float(alpha[f]))
        Image.fromarray(fr).save(outd / f"{f:05d}.jpg", quality=92)
        if c % 50 == 0:
            print(f"{seq} {kind} part {k0}/{n}: {c + 1}/{len(todo)} frames ({time.time() - t0:.0f} s)", flush=True)
    print(f"{seq} {kind} part {k0}/{n}: {len(todo)} frames in {time.time() - t0:.0f} s", flush=True)
    return len(frames)


OVERVIEW_LABELS = [((2400.0, 4500.0, 1900.0), "Growth module"),
                   ((3100.0, 470.0, 1500.0), "Custom at-line indenter"),
                   ((412.0, 3233.0, 1000.0), "Sample hotel"),
                   ((6600.0, 4700.0, 2050.0), "Gas cabinet"),
                   ((6910.0, 1110.0, 360.0), "MiR Charge 48V"),
                   ((260.0, 550.0, 900.0), "Consumables cabinet"),
                   ((220.0, 1260.0, 460.0), "Sealed CNT waste"),
                   ((5150.0, 120.0, 900.0), "Amerex 330 CO₂, 10 lb"),
                   ((4550.0, 0.0, 1900.0), "Exit door, swinging out")]


def _setup(kind):
    samples, res = load_inputs()
    cell = build_cell(load_cache())
    DOCKS.update({k: s.dock for k, s in cell.sts.items()})
    DOCKS["charger"] = rob.CHARGER_DOCK
    arm = rob.Arm("ur12e")
    if kind == "mujoco":
        sc = MjScene()
    else:
        robot = rob.Robot(arm, cell.parts_tm)
        sc = CadScene(cell, robot, arm)
    return samples, res, cell, arm, sc


def render_overview(part=(0, 1), only=None, seconds=16.0, az=(100.0, 160.0)):
    """A slow turn around the cell with the robot docked on its charger (CAD render)."""
    from PIL import Image
    samples, res, cell, arm, sc = _setup("cad")
    s = samples[-1]
    n, hold = int(seconds * FPS), int(HOLD * FPS)
    azs = [az[0]] * hold + [az[0] + (az[1] - az[0]) * (0.5 - 0.5 * math.cos(math.pi * k / (n - 1))) for k in range(n)] \
        + [az[1]] * hold
    ov = Overlay()
    title = "A UR12e on a MiR250 serves every station, then charges"
    step = "Docked on its charger between runs; stations and safety gear named"
    tag = "RENDER: cell CAD (vendor CAD off)"
    outd = BUILD / "frames" / "overview_cad"
    outd.mkdir(parents=True, exist_ok=True)
    k0, nn = part
    t0 = time.time()
    rp = robot_points(s, arm)
    labels = [(rp["base"], "UR12e on MiR250")] + OVERVIEW_LABELS
    todo = [f for f in range(len(azs)) if f % nn == k0 and (only is None or f in only)]
    for c, f in enumerate(todo):
        shot = ((3500.0, 2450.0, 500.0), 10600.0, azs[f], -38.0)
        img = sc.frame(s, shot)
        fr = ov.compose(img, title, step, tag, "", labels, shot)
        Image.fromarray(fr).save(outd / f"{f:05d}.jpg", quality=92)
        if c % 40 == 0:
            print(f"overview part {k0}/{nn}: {c + 1}/{len(todo)} frames ({time.time() - t0:.0f} s)", flush=True)
    return len(azs)


def _dock_detail(dk: dict):
    """dock.detail_scene at the clip's scene size, for render_dock's child process."""
    import dock as DK
    ov = Overlay()
    return DK.detail_scene(rob, dk, size=(W, SH), font_b=ov.fb, font=ov.fs)


def render_dock(kind="cad", part=(0, 1), only=None):
    """S4's last approach and docking onto the MiR Charge 48V, close up."""
    from PIL import Image
    samples, res, cell, arm, sc = _setup(kind)
    frames = timeline(samples, "S4")
    # from the moment the base enters the charger's lane (within 1.5 m of the dock) to the end
    d0 = next(k for k, i in enumerate(frames) if samples[i].phase == "drive" and
              math.dist(samples[i].base[:2], rob.CHARGER_DOCK[:2]) < 1500.0)
    frames = [frames[d0]] * int(HOLD * FPS) + frames[d0:] + [frames[-1]] * int(1.5 * FPS)
    ov = Overlay()
    dk = res.get("dock", {})
    pad = dk.get("pad_margin_mm", 0.0)
    title = f"Docked as MiR specifies: pads {pad:.1f} mm inside the contacts"
    tag = ("SIMULATED in MuJoCo (physics)" if kind == "mujoco" else
           "RENDER: cell CAD posed as checked")
    outd = BUILD / "frames" / f"dock_{kind}"
    outd.mkdir(parents=True, exist_ok=True)
    k0, nn = part
    t0 = time.time()
    shot = SHOTS["dock_close"]
    # then 5 s from above, the body hidden: the pads on the contacts, the margin and the bumper gap (dock.py)
    n_main, n_det = len(frames), int(5 * FPS)
    todo = [f for f in range(n_main + n_det) if f % nn == k0 and (only is None or f in only)]
    det = None
    if any(f >= n_main for f in todo):
        # drawn first, in a fresh process: its pyvista (GLX) windows fail with X_GLXMakeCurrent BadAccess in a
        # process that already holds MuJoCo's EGL context (and, under load, now and then after the cell's own window)
        import multiprocessing as mp
        with mp.get_context("spawn").Pool(1) as pool:
            img = pool.apply(_dock_detail, (dk,))
        det = ov.compose(img, title, "From above, robot body hidden: its four pads rest on the contacts",
                         "RENDER: cell CAD at the docked pose (dock.py)", "", [], shot)
    for c, f in enumerate(todo):
        if f >= n_main:
            Image.fromarray(det).save(outd / f"{f:05d}.jpg", quality=92)
            continue
        s = samples[frames[f]]
        img = sc.frame(s, shot)
        sp = SPEED.get(s.phase, 1.0)
        clock = f"t = {s.t - samples[frames[0]].t:5.1f} s" + (f", {sp:g}× speed" if sp != 1 else "")
        fr = ov.compose(img, title, step_text(s), tag, clock, labels_for(s, "dock_close", arm, shot), shot)
        Image.fromarray(fr).save(outd / f"{f:05d}.jpg", quality=92)
        if c % 40 == 0:
            print(f"dock {kind} part {k0}/{nn}: {c + 1}/{len(todo)} frames ({time.time() - t0:.0f} s)", flush=True)
    return n_main + n_det


def stills(kind="cad"):
    """One frame per shot, at a sample where that shot is in use, for framing checks (out/stills/)."""
    from PIL import Image
    samples, res, cell, arm, sc = _setup(kind)
    ov = Overlay()
    outd = OUT / "stills"
    outd.mkdir(parents=True, exist_ok=True)
    pick = {}
    for seq in ("S1", "S2", "S3", "S4"):
        fr = timeline(samples, seq)
        cams, names = camera_track(samples, fr)
        for k, (i, nm) in enumerate(zip(fr, names)):
            if samples[i].phase == "arm" and nm != "room" and nm not in pick:
                pick[nm] = (i, SHOTS[nm], seq)
            if nm == "room" and "room" not in pick and samples[i].phase == "drive":
                pick["room"] = (i, SHOTS["room"], seq)
    pick["dock_close"] = (len(samples) - 1, SHOTS["dock_close"], "S4")
    for nm, (i, shot, seq) in pick.items():
        s = samples[i]
        img = sc.frame(s, shot)
        title, tag = clip_meta(seq, kind, res)
        fr = ov.compose(img, title, step_text(s), tag, f"t = {s.t:5.1f} s", labels_for(s, nm, arm, shot), shot)
        Image.fromarray(fr).save(outd / f"{kind}_{nm}.jpg", quality=90)
        print(outd / f"{kind}_{nm}.jpg", flush=True)


def encode(clip, fps=FPS):
    d = BUILD / "frames" / clip
    out = OUT / "clips" / f"{clip}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(d.glob("*.jpg"))
    nums = [int(f.stem) for f in files]
    if nums != list(range(len(nums))):
        missing = sorted(set(range(max(nums) + 1)) - set(nums))
        raise SystemExit(f"{clip}: missing frames {missing[:10]}")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(d / "%05d.jpg"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
                    "-movflags", "+faststart", str(out)], check=True)
    print(f"{os.path.relpath(out, HERE)}: {len(files)} frames, {len(files) / fps:.1f} s, "
          f"{out.stat().st_size / 1e6:.1f} MB")
    return out


def contact_sheet(clip, n=12, cols=4):
    from PIL import Image
    d = BUILD / "frames" / clip
    files = sorted(d.glob("*.jpg"))
    pick = [files[int(round(i * (len(files) - 1) / (n - 1)))] for i in range(n)]
    tw, th = W // 4, H // 4
    rows = (n + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 8, rows * th + (rows + 1) * 8), (255, 255, 255))
    for i, f in enumerate(pick):
        im = Image.open(f).resize((tw, th), Image.LANCZOS)
        sheet.paste(im, (8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 8)))
    out = OUT / "clips" / f"{clip}_sheet.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    print(os.path.relpath(out, HERE))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("clip")
    c.add_argument("--kind", choices=["mujoco", "cad"], required=True)
    c.add_argument("--seq", choices=["S1", "S2", "S3", "S4"], required=True)
    c.add_argument("--part", default="0/1")
    c.add_argument("--only", default=None, help="comma-separated frame numbers (tests)")
    c.add_argument("--zoom", action="store_true", help="zoom in at each grip and place (clip <seq>_<kind>_zoom)")
    e = sub.add_parser("encode")
    e.add_argument("--clip", required=True)
    s = sub.add_parser("sheet")
    s.add_argument("--clip", required=True)
    o = sub.add_parser("overview")
    o.add_argument("--part", default="0/1")
    o.add_argument("--only", default=None)
    dk = sub.add_parser("dock")
    dk.add_argument("--kind", choices=["mujoco", "cad"], default="cad")
    dk.add_argument("--part", default="0/1")
    dk.add_argument("--only", default=None)
    st = sub.add_parser("stills")
    st.add_argument("--kind", choices=["mujoco", "cad"], default="cad")
    a = ap.parse_args()
    if a.cmd == "clip":
        k, n = (int(x) for x in a.part.split("/"))
        only = None if a.only is None else {int(x) for x in a.only.split(",")}
        render_clip(a.kind, a.seq, (k, n), only, zoom=a.zoom)
    elif a.cmd == "encode":
        encode(a.clip)
    elif a.cmd == "sheet":
        contact_sheet(a.clip)
    elif a.cmd in ("overview", "dock"):
        k, n = (int(x) for x in a.part.split("/"))
        only = None if a.only is None else {int(x) for x in a.only.split(",")}
        if a.cmd == "overview":
            render_overview((k, n), only)
        else:
            render_dock(a.kind, (k, n), only)
    elif a.cmd == "stills":
        stills(a.kind)
    return 0


# the lab layout's shots, tool names, labels, titles and overview (design/lab-layout/lab_cell.py), patched after every
# definition above so its replacements stick
if CM_LAYOUT == "lab":
    import cell as _cm
    _cm.LAB.patch_render(sys.modules[__name__])


if __name__ == "__main__":
    sys.exit(main())

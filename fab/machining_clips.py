#!/usr/bin/env python3
"""Machining clips: each of the reaction chamber's machined pieces cut from its stock by its own posted programs, setup
by setup, with the cutter where the program puts it (issue 84, child 3; Sterling at 1:33 of the v4 video: "you should be
showing the machining with OpenCAM or similar software, similar to the custom LPBF machining visualizations").

Made the way digital-alloy-lab showed the desktop LPBF's machining (desktop-lpbf/cad/render_machining.py, and the
stock-removal check analysis/machining/camotics_sim.py, on its claude/desktop-lpbf-fast-track branch, MIT): the stock as
bought, cut in program order, a machine clock, and the piece turned over between setups. The cuts here come straight
from the G-code FreeCAD 1.0.2's CAM workbench posted for each setup (fab/gcode/, ping E): every feed move sweeps the
tool through a voxel model of the stock with ping E's fab/sim.py (a flat end mill or face mill swept exactly along each
line and arc, drills with their cones), so what is left on screen is what the program would leave. Turned setups
(fab/lathe.py's programs) cut a revolved profile the same way: the tool's nose path trims the bar's radius.

Every frame is 1920 x 1080 in the doumont-figures layout: a one-message title (64 px), the view, the operation in
progress with its tool named (48 px, the emphasis color) and the tag (gray): SIMULATED, where the shape comes from, the
time-lapse and the machine clock. The posted path of the operation in progress is drawn thin (gray ahead of the tool,
orange behind it). Each operation's caption stays up at least MIN_CAPTION_S: the time-lapse slows down for a short
operation instead of flashing its caption (v4's 0.1 s caption at 3:07), and check_captions() verifies it on the frames
as written.

    xvfb-run -a /tmp/cadvenv/bin/python fab/machining_clips.py FP-07 [FP-02 ...]
      -> /tmp/cnt-fab/machining/<pid>.mp4 (not committed), fab/out/machining/<pid>.json (every caption's frames, the
         clip's checks), fab/img/machining-<pid>.png (one frame)
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re
import subprocess
import sys
import time

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gcodeutil as G  # noqa: E402
import pieces as P  # noqa: E402
import sim as S  # noqa: E402

SCR = pathlib.Path(os.environ.get("CNT_FAB_SCRATCH", "/tmp/cnt-fab")) / "machining"
OUT = HERE / "out" / "machining"
W, H = 1920, 1080
TOP, BOT = 170, 170                    # title band; operation and tag bands (px)
VH = H - TOP - BOT
FPS = 25
MIN_CAPTION_S = 2.5                    # shortest time any operation's caption is on screen
FLIP_S, HOLD_S = 2.6, 2.6              # turning the piece over between setups; the finished piece at the end
TARGET_S = 16.0                        # about how long the cutting takes on screen, which sets the time-lapse
MAX_VOX = 5.0e6
JAW_H, PARALLEL_H = 44.0, 12.0          # a 6 in. vise's jaw height; parallels under the stock
EMPH = (214, 96, 26)                   # the one emphasis color: the operation in progress and the cut behind the tool
INK, GRAYT = (20, 20, 20), (110, 110, 110)
STOCK_RGB = np.array([168, 173, 179], np.uint8)     # faces as bought (saw-cut or mill-finished bar)
CUT_RGB = np.array([214, 218, 223], np.uint8)       # faces the programs cut
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CHAMBER = ["FP-07", "FP-01", "FP-02", "FP-03", "FP-04", "FP-26"]
QUICK = "--quick" in sys.argv          # a layout check: three frames per operation
UP_WORDS = {"+Z": "top face up", "-Z": "turned over, bottom face up", "+X": "on its end, +X face up",
            "-X": "on its end, -X face up", "+Y": "on its side, +Y face up", "-Y": "on its side, -Y face up"}


def font(px, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, px)


def wrap(d, text, f, width):
    words, lines, cur = text.split(" "), [], ""   # plain spaces only: a no-break space keeps "4 x 4 in." together
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    lines.append(cur)
    return lines


def fit_line(d, text, sizes, width):
    """the largest font in sizes that fits the text on one line; else the smallest, with whole words dropped"""
    for px in sizes:
        f = font(px)
        if d.textlength(text, font=f) <= width:
            return f, text
    words = text.split()
    while d.textlength(" ".join(words), font=f) > width and len(words) > 1:
        words.pop()
    return f, " ".join(words).rstrip(",;:")


def compose(view, title, caption, tag, right=""):
    """one frame: the title band, the view, the operation (left, emphasis color) with the machine clock (right, gray),
    and the tag"""
    im = Image.new("RGB", (W, H), "white")
    im.paste(Image.fromarray(view), (0, TOP))
    d = ImageDraw.Draw(im)
    ft = font(64, True)
    lines_ = wrap(d, title, ft, W - 120)[:2]
    y = 16 if len(lines_) == 2 else 52
    for ln in lines_:
        d.text((60, y), ln, font=ft, fill=INK)
        y += 76
    fr_ = font(48)
    rw = d.textlength(right, font=fr_) if right else 0
    if right:
        d.text((W - 60 - rw, H - BOT + 18), right, font=fr_, fill=GRAYT)
    fc, cap = fit_line(d, caption, (48, 44, 40), int(W - 120 - rw - (40 if right else 0)))
    d.text((60, H - BOT + 18), cap, font=fc, fill=EMPH)
    fg, tg = fit_line(d, tag, (40, 36, 32), W - 120)
    d.text((60, H - 62), tg, font=fg, fill=GRAYT)
    return np.asarray(im), cap


def short_tool(name):
    name = re.sub(r"\(.*?\)", "", name or "")
    return " ".join(re.split(r",", name)[0].split())


def short_op(op):
    m = re.match(r"[Ff]ace top (-?[\d.]+) to z (-?[\d.]+)", op or "")
    if m:                                  # FreeCAD's label gives the heights; the caption says what comes off
        return f"face the top, {float(m.group(1)) - float(m.group(2)):.1f} mm off"
    op = (op or "").split(",")[0]
    op = re.sub(r"^Outside$", "outline", op)
    op = re.sub(r" at -?[\d.]+ -?[\d.]+$", "", op)
    return op[0].lower() + op[1:] if op else op


# ---------------------------------------------------------------- the cut, move by move
def mill_ops(su, tools):
    """[(op name, tool number, [(a, b, seconds, rapid)])] in program order; a and b in setup coordinates (mm)."""
    ops = []
    for mv in G.expand((HERE / su["gcode"]).read_text()):
        if mv["tool"] is None or mv["tool"] not in tools:
            continue
        pts = S.segments(mv)
        rate = G.RAPID_MM_MIN if mv["rapid"] else max(1.0, float(mv["feed"] or 100.0))
        if not ops or ops[-1][0] != mv["op"] or ops[-1][1] != mv["tool"]:
            ops.append((mv["op"], mv["tool"], []))
        for a, b in zip(pts[:-1], pts[1:]):
            L = float(np.linalg.norm(b - a))
            ops[-1][2].append((a, b, 60.0 * L / rate, bool(mv["rapid"])))
    return ops


def tool_mesh(tool, tip):
    """the cutter and its holder, tip at `tip` (setup coordinates), axis +z"""
    r = tool["d"] / 2
    x, y, z = map(float, tip)
    if tool["shape"] == "drill":
        k = S.tool_k(tool)
        cone_h = r * k
        flute = min(tool.get("length", 6 * tool["d"]), max(8 * tool["d"], 25.0))
        body = pv.Cylinder(center=(x, y, z + cone_h + flute / 2), direction=(0, 0, 1), radius=r, height=flute,
                           resolution=28)
        tipm = pv.Cone(center=(x, y, z + cone_h / 2), direction=(0, 0, -1), height=cone_h, radius=r, resolution=28)
        cut = body.merge(tipm)
        top = z + cone_h + flute
    else:
        flute = min(float(tool.get("length", 3 * tool["d"])), 2.5 * tool["d"] + 10.0) if r < 20 else 40.0
        cut = pv.Cylinder(center=(x, y, z + flute / 2), direction=(0, 0, 1), radius=r, height=flute, resolution=36)
        top = z + flute
    hr = max(1.5 * r, r + 5.0) if r < 20 else r * 0.7
    hold = pv.Cylinder(center=(x, y, top + HOLDER_H / 2), direction=(0, 0, 1), radius=hr, height=HOLDER_H,
                       resolution=36)
    return cut, hold, top + HOLDER_H


def contour(occ, g, rot, box_part, c_part, place):
    """the stock's surface (setup coordinates, moved by `place`): faces as bought darker than the faces cut"""
    pad = np.zeros(tuple(n + 2 for n in occ.shape), np.uint8)
    pad[1:-1, 1:-1, 1:-1] = occ
    img = pv.ImageData(dimensions=pad.shape, spacing=(g.h,) * 3, origin=tuple(g.lo - g.h / 2))
    img.point_data["o"] = pad.ravel(order="F").astype(np.float32)
    s = img.contour([0.5], scalars="o", method="flying_edges")
    if s.n_points == 0:
        return s
    p = np.asarray(s.points)
    x0, x1, y0, y1, z0, z1 = box_part
    dist = np.min(np.abs(np.stack([p[:, 0] - x0, p[:, 0] - x1, p[:, 1] - y0, p[:, 1] - y1, p[:, 2] - z0,
                                   p[:, 2] - z1], 1)), 1)
    s.point_data["rgb"] = np.where((dist < 0.75 * g.h)[:, None], STOCK_RGB, CUT_RGB)
    s.points = (p - c_part) @ rot.T + place
    return s


def rot_lerp(Ra, Rb, u):
    """rotation from Ra toward Rb (both 3 x 3), a fraction u of the way (axis-angle)"""
    Rr = Rb @ Ra.T
    ang = math.acos(max(-1.0, min(1.0, (np.trace(Rr) - 1) / 2)))
    if ang < 1e-6:
        return Ra
    if abs(ang - math.pi) < 1e-4:
        # a half turn: the axis from the symmetric part
        M = (Rr + np.eye(3)) / 2
        ax = M[:, int(np.argmax(np.diag(M)))]
    else:
        ax = np.array([Rr[2, 1] - Rr[1, 2], Rr[0, 2] - Rr[2, 0], Rr[1, 0] - Rr[0, 1]]) / (2 * math.sin(ang))
    ax = ax / np.linalg.norm(ax)
    a = ang * u
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    Ru = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
    return Ru @ Ra


class Writer:
    def __init__(self, path):
        self.n = 0
        self.ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                                    f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                    "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)],
                                   stdin=subprocess.PIPE)

    def write(self, fr):
        self.ff.stdin.write(np.ascontiguousarray(fr).tobytes())
        self.n += 1

    def close(self):
        self.ff.stdin.close()
        self.ff.wait()


def check_captions(log, min_s=MIN_CAPTION_S):
    """runs of one caption: every operation's must last at least min_s (a run at the clip's very start or end may
    hold a still frame instead, but is held as long)"""
    runs, start = [], 0
    for i in range(1, len(log) + 1):
        if i == len(log) or log[i] != log[start]:
            runs.append(dict(caption=log[start], frames=i - start, seconds=round((i - start) / FPS, 2), start_s=round(
                start / FPS, 2)))
            start = i
    short = [r for r in runs if r["seconds"] < min_s - 1e-9]
    return runs, short


# ---------------------------------------------------------------- one clip
AZ, EL, VIEW = -58.0, 28.0, 30.0       # camera: from the front left, above; vertical view angle (deg)
HOLDER_H = 32.0
CLEAR_Z = 12.0                         # the cutter is drawn no higher than this above the stock (retracts and tool
                                       # changes go higher on the machine), so the frame stays whole


def view_vectors():
    a, e = math.radians(AZ), math.radians(EL)
    v = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    right = np.cross(-v, (0, 0, 1.0))
    right /= np.linalg.norm(right)
    return v, right, np.cross(right, -v)


def fit_at(pts, focus, margin=1.06):
    """the camera distance that shows every point inside the view, looking at `focus` along -v"""
    v, right, up = view_vectors()
    q = np.asarray(pts, float) - focus
    x, y, z = q @ right, q @ up, q @ v
    tv = math.tan(math.radians(VIEW / 2))
    th = tv * W / VH
    return max(np.max(np.abs(x) * margin / th + z), np.max(np.abs(y) * margin / tv + z), 1.0)


def fit(pts, margin=1.06):
    """(focus, distance) that show every point inside the view with a margin, looking along -v"""
    v, right, up = view_vectors()
    pts = np.asarray(pts, float)
    c = (pts.min(0) + pts.max(0)) / 2
    x, y = (pts - c) @ right, (pts - c) @ up
    c = c + right * (x.max() + x.min()) / 2 + up * (y.max() + y.min()) / 2
    q = pts - c
    x, y, z = q @ right, q @ up, q @ v
    tv = math.tan(math.radians(VIEW / 2))
    th = tv * W / VH
    d = max(np.max(np.abs(x) * margin / th + z), np.max(np.abs(y) * margin / tv + z), 1.0)
    return c, d


def box_corners(box):
    return np.array([[x, y, z] for x in box[0:2] for y in box[2:4] for z in box[4:6]], float)


def vise_meshes(lo, hi, min_cut_z):
    """A 6 in. machine vise holding the stock by the skin the setup does not cut (ping E's programs hold each bar
    piece that way, fab/README.md item 11): two jaws on the stock's y faces, two parallels under it, and the vise
    body below. lo, hi: the placed stock's corners (mm). Returns (jaws, body and parallels)."""
    zb = float(lo[2])
    jaw_top = max(zb + 3.0, min(zb + JAW_H, float(min_cut_z) - 2.0))
    cx, L = float(lo[0] + hi[0]) / 2, min(152.0, float(hi[0] - lo[0]))
    jaws = pv.Box(bounds=(cx - L / 2, cx + L / 2, lo[1] - 22.0, lo[1], zb - PARALLEL_H, jaw_top)).merge(
        pv.Box(bounds=(cx - L / 2, cx + L / 2, hi[1], hi[1] + 22.0, zb - PARALLEL_H, jaw_top)))
    body = pv.Box(bounds=(cx - 105.0, cx + 105.0, lo[1] - 60.0, hi[1] + 60.0, zb - PARALLEL_H - 70.0,
                          zb - PARALLEL_H))
    for y0 in (lo[1] + 3.0, hi[1] - 9.0):
        body = body.merge(pv.Box(bounds=(cx - L / 2, cx + L / 2, y0, y0 + 6.0, zb - PARALLEL_H, zb)))
    return jaws, body


def run(pid):
    t_start = time.time()
    cam = json.loads((HERE / "out" / "cam" / f"{pid}.json").read_text())
    tools = {int(k[1:]): v for k, v in cam["tools"].items()}
    setups = [su for su in cam["setups"] if su.get("gcode")]
    box = cam["stock_part"]                                   # x0, x1, y0, y1, z0, z1 in the part frame
    lo = np.array(box[0::2], float) - 1.0
    hi = np.array(box[1::2], float) + 1.0
    res = float(np.clip((float(np.prod(hi - lo)) / MAX_VOX) ** (1 / 3), 0.2, 1.2))
    g = S.Grid(lo, hi, res)
    occ = S.voxelize(S.box_tris(*box), g)
    c_part = (np.array(box[0::2], float) + np.array(box[1::2], float)) / 2
    corners = box_corners(box) - c_part
    plans, total_s = [], 0.0
    for su in setups:
        ops = mill_ops(su, tools)
        rot = np.array(S.ROT[su["up"]], float)
        place = rot @ c_part
        top = place[2] + float(np.max((corners @ rot.T)[:, 2]))
        # the frame for this setup: the stock, and the tallest cutter and holder at CLEAR_Z over it
        tall = max(tool_mesh(tools[t], (0, 0, 0))[2] for _, t, _ in ops)
        placed = corners @ rot.T + place
        # the vise grips below the lowest cut (drills may run through into the gap between the parallels)
        zs = [min(a[2], b[2]) for _, t, segs in ops if tools[t].get("shape") != "drill" for a, b, _, rp in segs
              if not rp]
        vise = vise_meshes(placed.min(0), placed.max(0), min(zs) if zs else placed.max(0)[2])
        vb = np.array(vise[0].merge(vise[1]).bounds).reshape(3, 2)
        pts = np.vstack([placed, placed * [1, 1, 0] + [0, 0, top + CLEAR_Z + tall],
                         [[x, y, z] for x in vb[0] for y in vb[1] for z in vb[2]]])
        f_, d_ = fit(pts)
        plans.append(dict(su=su, ops=ops, rot=rot, place=place, top=top, focus_off=f_ - place, dist=d_, vise=vise))
        total_s += sum(t for _, _, segs in ops for *_, t, _ in segs)
    speed = max(10.0, round(total_s / TARGET_S / 10.0) * 10.0)
    SCR.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    mp4 = SCR / f"{pid}.mp4"
    wr = Writer(mp4)
    pl = pv.Plotter(off_screen=True, window_size=(W, VH))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    pl.enable_lightkit()
    vdir = view_vectors()[0]
    title = title_for(pid, cam, total_s)
    log, frames_meta = [], []
    clock = 0.0
    tag = (f"SIMULATED: FreeCAD 1.0.2 CAM's posted G-code cut on a voxel model of the stock ({g.h:.2f} mm), "
           f"{speed:.0f}x time-lapse")

    def shoot(mesh_list, focus, dist, caption, right=""):
        pl.clear_actors()
        for m, kw in mesh_list:
            if m is not None and m.n_points:
                pl.add_mesh(m, **kw)
        pl.camera.focal_point = tuple(focus)
        pl.camera.position = tuple(focus + vdir * dist)
        pl.camera.up = (0, 0, 1)
        pl.camera.view_angle = VIEW
        pl.camera.clipping_range = (dist * 0.05, dist * 4)
        img = pl.screenshot(return_img=True)
        fr, cap = compose(img, title, caption, tag, right)
        wr.write(fr)
        log.append(cap)
        return fr

    stock_kw = dict(scalars="rgb", rgb=True, smooth_shading=False, specular=0.25, diffuse=0.85, ambient=0.25)
    tool_kw = dict(color=(0.62, 0.65, 0.69), specular=0.5, smooth_shading=True)
    hold_kw = dict(color=(0.30, 0.32, 0.35), specular=0.3, smooth_shading=True)
    jaw_kw = dict(color=(0.55, 0.58, 0.62), specular=0.3, smooth_shading=False)
    vise_kw = dict(color=(0.40, 0.43, 0.47), specular=0.2, smooth_shading=False)
    longest = max(((pi, oi) for pi, p in enumerate(plans) for oi in range(len(p["ops"]))),
                  key=lambda k: sum(t for *_, t, _ in plans[k[0]]["ops"][k[1]][2]))
    key_frame, prev = None, None
    for si, pdat in enumerate(plans):
        su, ops, rot, place = pdat["su"], pdat["ops"], pdat["rot"], pdat["place"]
        letter = su["setup"].split("_")[-1]
        if prev is not None:
            # turn the piece over: the camera backs off, the piece turns to its next face up, the camera comes in
            n = int(round(FLIP_S * FPS)) if not QUICK else 3
            us = np.linspace(0, 1, 17)

            def state(ur):
                R_ = rot_lerp(prev["rot"], rot, ur)
                c_ = prev["place"] + (place - prev["place"]) * ur
                return R_, c_, c_ + prev["focus_off"] + (pdat["focus_off"] - prev["focus_off"]) * ur
            d_mid = max(fit_at(corners @ st[0].T + st[1], st[2]) for st in map(state, us))
            d_mid = max(d_mid, prev["dist"], pdat["dist"])
            cap = f"Setup {letter}: {UP_WORDS.get(su['up'], su['up'])}, clamped again"
            for f in range(n):
                u = f / max(1, n - 1)
                ur = 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, (u - 0.25) / 0.5)))
                if u < 0.25:
                    dist = prev["dist"] + (d_mid - prev["dist"]) * (0.5 - 0.5 * math.cos(math.pi * u / 0.25))
                elif u > 0.75:
                    dist = d_mid + (pdat["dist"] - d_mid) * (0.5 - 0.5 * math.cos(math.pi * (u - 0.75) / 0.25))
                else:
                    dist = d_mid
                R, ctr, foc = state(ur)
                s = contour(occ, g, R, box, c_part, ctr)
                shoot([(s, stock_kw)], foc, dist, cap, f"{clock / 60:.1f} of {total_s / 60:.1f} min")
        view = S.setup_view(occ, rot)
        cx, cy, cz = S.setup_coords(g, rot)
        Hf = np.full((len(cx), len(cy)), np.inf)
        focus, dist = place + pdat["focus_off"], pdat["dist"]
        for oi, (op, tnum, segs) in enumerate(ops):
            tool = tools[tnum]
            r = tool["d"] / 2
            k = S.tool_k(tool)
            op_s = sum(t for *_, t, _ in segs)
            n = max(int(round(MIN_CAPTION_S * FPS)), int(round(op_s / speed * FPS))) if not QUICK else 3
            ends = np.cumsum([t for *_, t, _ in segs])
            cap = f"Setup {letter}: {short_op(op)}, T{tnum} {short_tool(tool.get('name', ''))}"
            done_i = 0
            feed_idx = [i for i, sg in enumerate(segs) if not sg[3]]
            path_all = np.array([[segs[i][0], segs[i][1]] for i in feed_idx]).reshape(-1, 3)
            for f in range(n):
                t_target = op_s * (f + 1) / n
                # every feed move finished by now cuts; the one in progress cuts up to the tool
                while done_i < len(segs) and ends[done_i] <= t_target + 1e-9:
                    a, b, _, rp = segs[done_i]
                    if not rp:
                        S.stamp_segment(Hf, cx, cy, a, b, r, k)
                    done_i += 1
                if done_i < len(segs):
                    a, b, t_seg, rp = segs[done_i]
                    w = 0.0 if t_seg <= 0 else (t_target - (ends[done_i] - t_seg)) / t_seg
                    tip = a + (b - a) * max(0.0, min(1.0, w))
                    if not rp:
                        S.stamp_segment(Hf, cx, cy, a, tip, r, k)
                else:
                    tip = segs[-1][1]
                view[cz[None, None, :] > Hf[:, :, None]] = False
                s = contour(occ, g, rot, box, c_part, place)
                shown = np.array([tip[0], tip[1], min(float(tip[2]), pdat["top"] + CLEAR_Z)])
                cut_m, hold_m, _ = tool_mesh(tool, shown)
                meshes = [(s, stock_kw), (cut_m, tool_kw), (hold_m, hold_kw), (pdat["vise"][0], jaw_kw),
                          (pdat["vise"][1], vise_kw)]
                nd = int(np.searchsorted(feed_idx, done_i))
                if len(path_all):
                    ahead, behind = path_all[2 * nd:], path_all[:2 * nd]
                    if len(ahead) >= 2:
                        meshes.append((lines(ahead), dict(color=(0.60, 0.60, 0.60), line_width=1.0)))
                    if len(behind) >= 2:
                        meshes.append((lines(behind), dict(color=tuple(c / 255 for c in EMPH), line_width=2.0)))
                fr = shoot(meshes, focus, dist, cap, f"{(clock + t_target) / 60:.1f} of {total_s / 60:.1f} min")
                if key_frame is None and (si, oi) == longest and f == n // 2:
                    key_frame = fr
            clock += op_s
            frames_meta.append(dict(setup=su["setup"], op=op, tool=tnum, machine_s=round(op_s, 1), frames=n,
                                    shown_s=round(n / FPS, 2)))
        prev = pdat
    # the finished piece, held
    s = contour(occ, g, prev["rot"], box, c_part, prev["place"])
    q = len(plans)
    for f in range(int(round(HOLD_S * FPS)) if not QUICK else 2):
        shoot([(s, stock_kw)], prev["place"] + prev["focus_off"], prev["dist"],
              f"Done: {q} setup{'s' if q > 1 else ''}, {total_s / 60:.1f} min of machine time",
              f"{total_s / 60:.1f} of {total_s / 60:.1f} min")
    wr.close()
    pl.close()
    runs, short = check_captions(log)
    res = dict(pid=pid, name=cam["name"], clip=str(mp4), frames=wr.n, seconds=round(wr.n / FPS, 2), fps=FPS,
               time_lapse=speed, machine_min=round(total_s / 60, 2), voxel_mm=round(g.h, 3), grid=[int(v) for v in g.n],
               ops=frames_meta, captions=runs, min_caption_s=MIN_CAPTION_S, short_captions=short,
               render_s=round(time.time() - t_start, 1), quick=QUICK)
    (OUT / f"{pid}.json").write_text(json.dumps(res, indent=1))
    if key_frame is not None:
        Image.fromarray(key_frame).save(HERE / "img" / f"machining-{pid}.png")
    print(f"[{pid}] {wr.n} frames ({wr.n / FPS:.1f} s), time-lapse {speed:.0f}x, voxel {g.h:.2f} mm, "
          f"{len(short)} short captions, {time.time() - t_start:.0f} s", flush=True)
    return res


def lines(pts):
    """a PolyData of line segments from consecutive point pairs"""
    pts = np.asarray(pts, float)
    n = len(pts) // 2
    cells = np.column_stack([np.full(n, 2), np.arange(0, 2 * n, 2), np.arange(1, 2 * n, 2)]).ravel()
    return pv.PolyData(pts[:2 * n], lines=cells)


def title_for(pid, cam, total_s):
    name = cam["name"].split(",")[0]
    n = len([s for s in cam["setups"] if s.get("gcode")])
    return f"{name}: {n} mill setup{'s' if n > 1 else ''}, {total_s / 60:.0f} min of cutting from {stock_words(cam)}"


def stock_words(cam):
    st = cam.get("stock", "")
    m = re.search(r"(\d[\d\-/ .]* x [\d\-/ .]+ in\.)", st)
    return (f"{m.group(1)} {cam['mat']} bar".replace(" ", "\u00a0") if m else f"{cam['mat']} stock")


def main():
    ids = [a for a in sys.argv[1:] if not a.startswith("-")] or CHAMBER
    out = [run(pid) for pid in ids]
    bad = [r["pid"] for r in out if r["short_captions"]]
    print("captions shorter than %.1f s: %s" % (MIN_CAPTION_S, bad or "none"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

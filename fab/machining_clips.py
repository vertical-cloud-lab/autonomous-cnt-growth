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
      -> /tmp/cnt-fab/machining/<pid>.mp4 (not committed), fab/machining/out/<pid>.json (every caption's frames, the
         clip's checks), fab/machining/img/<pid>.png (one frame). fab/machining/ keeps its own MANIFEST.json, apart
         from ping E's fab/out and fab/img.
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
import lathe_sim as LS  # noqa: E402
import pieces as P  # noqa: E402
import sim as S  # noqa: E402

SCR = pathlib.Path(os.environ.get("CNT_FAB_SCRATCH", "/tmp/cnt-fab")) / "machining"
OUT = HERE / "machining" / "out"
IMG = HERE / "machining" / "img"
W, H = 1920, 1080
TOP, BOT = 170, 170                    # title band; operation and tag bands (px)
VH = H - TOP - BOT
FPS = 25
MIN_CAPTION_S = 2.5                    # shortest time any operation's caption is on screen
GHOST = 0.45                           # opacity of the tool where it was one frame before, when it moved far
GHOST_MOVE = 0.25                      # ... farther than this many tool diameters (mill) or nose-to-heel lengths
STOP_AT = int(os.environ.get("CNT_FAB_STOP_AT", "0"))   # tests: stop after this many frames (0: never)
FLIP_S, HOLD_S = 2.6, 2.6              # turning the piece over between setups; the finished piece at the end
TARGET_S = 16.0                        # about how long the cutting takes on screen, which sets the time-lapse
MAX_VOX = 5.0e6
PATH_SEGS = 400                         # path drawn this many moves behind and ahead of the tool (adaptive paths)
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


def first_fit(d, texts, f, width):
    """the first of texts (a string or a list, longest first) that fits on one line; else the last, words dropped"""
    texts = [texts] if isinstance(texts, str) else list(texts)
    for t_ in texts:
        if d.textlength(t_, font=f) <= width:
            return t_
    return fit_line(d, texts[-1], (f.size,), width)[1]


def compose(view, title, caption, tag, right=""):
    """one frame: the title band (64 px), the view, the operation (48 px, emphasis color) across the width, and the
    tag with the machine clock (48 px, gray). Every text is 48 px or more (doumont-figures skill): a caption or tag
    may be a list of wordings, longest first, and the first that fits is used"""
    im = Image.new("RGB", (W, H), "white")
    im.paste(Image.fromarray(view), (0, TOP))
    d = ImageDraw.Draw(im)
    ft = font(64, True)
    lines_ = wrap(d, title, ft, W - 120)[:2]
    y = 16 if len(lines_) == 2 else 52
    for ln in lines_:
        d.text((60, y), ln, font=ft, fill=INK)
        y += 76
    f48 = font(48)
    cap = first_fit(d, caption, f48, W - 120)
    d.text((60, H - BOT + 18), cap, font=f48, fill=EMPH)
    rw = d.textlength(right, font=f48) if right else 0
    if right:
        d.text((W - 60 - rw, H - 62), right, font=f48, fill=GRAYT)
    d.text((60, H - 62), first_fit(d, tag, f48, int(W - 120 - rw - (40 if right else 0))), font=f48, fill=GRAYT)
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


END_HOLD = 3                           # a setup's last frames: this many show one picture (see Writer.end_setup)


class Writer:
    """frames to ffmpeg, END_HOLD - 1 frames late, so that end_setup() can still replace the last ones"""

    def __init__(self, path):
        self.n = 0
        self.pending, self.prev = [], None
        self.ends = []                         # frame indices end_setup() replaced (recorded in the clip's JSON)
        self.ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                                    f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                    "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)],
                                   stdin=subprocess.PIPE)

    def _out(self, fr):
        self.ff.stdin.write(fr.tobytes())
        self.n += 1
        if self.n == STOP_AT:                  # tests: the first STOP_AT frames only
            self.ff.stdin.close()
            self.ff.wait()
            raise SystemExit(f"stopped after {STOP_AT} frames (CNT_FAB_STOP_AT)")

    def write(self, fr):
        self.pending.append(np.ascontiguousarray(fr))
        if len(self.pending) >= END_HOLD:
            self.prev = self.pending.pop(0)
            self._out(self.prev)

    def end_setup(self):
        """A setup's last frames show the tool's final retract: pictures on screen for a frame or two before the cut
        to the next card, which v4's check_flicker.py reads as flicker (FP-07 at 11.64 to 11.68 and 18.64 to
        18.68 s). The last END_HOLD frames show the picture from before the retract instead (0.12 s at 25 fps)."""
        if self.pending and self.prev is not None:
            self.ends += [self.n + i for i in range(len(self.pending))]
            self.pending = [self.prev] * len(self.pending)

    def close(self):
        for fr in self.pending:
            self._out(fr)
        self.pending = []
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
    # in whole frames, as the clips plan them: 2.5 s is 62 frames at 25 fps (2.48 s), the nearest frame
    short = [r for r in runs if r["frames"] < int(round(min_s * FPS))]
    return runs, short


# ---------------------------------------------------------------- one clip
AZ, EL, VIEW = -58.0, 28.0, 30.0       # camera: from the front left, above; vertical view angle (deg)
HOLDER_H = 32.0
CLEAR_Z = 12.0                         # the cutter is drawn no higher than this above the stock (retracts and tool
                                       # changes go higher on the machine), so the frame stays whole


_VDIR = [None]                          # a view direction other than AZ, EL (the lathe's, set by lathe_frames)
LATHE_VDIR = (0.15, -0.95, 0.27)        # across the spindle from the front, a little above: the section square on


def view_vectors():
    if _VDIR[0] is not None:
        v = np.asarray(_VDIR[0], float)
        v = v / np.linalg.norm(v)
    else:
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
    """A machine vise (6 in. for FP-07, smaller for small pieces) holding the stock by the skin the setup does not cut (ping E's programs hold each bar
    piece that way, fab/README.md item 11): two jaws on the stock's y faces, two parallels under it, and the vise
    body below. lo, hi: the placed stock's corners (mm). Returns (jaws, body and parallels)."""
    zb = float(lo[2])
    jaw_top = max(zb + 3.0, min(zb + JAW_H, float(min_cut_z) - 2.0))
    cx, L = float(lo[0] + hi[0]) / 2, min(152.0, float(hi[0] - lo[0]))
    wy = float(hi[1] - lo[1])
    # a 6 in. vise for the big pieces (FP-07), a smaller one for small pieces, so the piece is not lost in the frame
    jt = min(22.0, max(8.0, 0.5 * wy))                 # jaw thickness
    hx = min(105.0, L / 2 + 30.0)                      # half the body's length
    py = jt + min(38.0, 0.4 * hx)                      # the body past the stock on each side
    hz = min(70.0, max(25.0, 0.7 * hx))                # the body's height
    jaws = pv.Box(bounds=(cx - L / 2, cx + L / 2, lo[1] - jt, lo[1], zb - PARALLEL_H, jaw_top)).merge(
        pv.Box(bounds=(cx - L / 2, cx + L / 2, hi[1], hi[1] + jt, zb - PARALLEL_H, jaw_top)))
    body = pv.Box(bounds=(cx - hx, cx + hx, lo[1] - py, hi[1] + py, zb - PARALLEL_H - hz, zb - PARALLEL_H))
    rails = (lo[1] + 3.0, hi[1] - 9.0) if wy >= 20.0 else ((lo[1] + hi[1]) / 2 - 3.0,)   # one under a thin piece
    for y0 in rails:
        body = body.merge(pv.Box(bounds=(cx - L / 2, cx + L / 2, y0, y0 + 6.0, zb - PARALLEL_H, zb)))
    return jaws, body


# ---------------------------------------------------------------- turned setups (FP-01, FP-26 start on the lathe)
SECTION_RGB = np.array([236, 238, 241], np.uint8)     # the section face of the cutaway
LATHE_KW = dict(scalars="rgb", rgb=True, smooth_shading=False, specular=0.25, diffuse=0.85, ambient=0.25)
TH_GAP = (math.radians(90.0), math.radians(270.0))    # the front half cut away: a half-section, as lathe CAM shows it
TH_FACE = TH_GAP[0]                                   # the upper half of the section: tools and paths drawn on it
INSERT_RGB, SHANK_RGB, CHUCK_RGB = (0.25, 0.27, 0.30), (0.55, 0.58, 0.62), (0.40, 0.43, 0.47)


def lathe_plan(pid, cam):
    """the piece's turned setups (fab/out/lathe/<pid>.json), each as [(op label, tool, moves)], or None"""
    lp = HERE / "out" / "lathe" / f"{pid}.json"
    if not str(cam.get("process", "")).startswith("lathe") or not lp.exists():
        return None
    lt = json.loads(lp.read_text())
    tools = {int(k[1:]): v for k, v in lt["tools"].items()}
    setups = []
    for su in lt["setups"]:
        if su.get("machine") != "lathe":
            continue
        ops, cur = [], None
        for m in LS.parse((HERE / su["gcode"]).read_text(), tools):
            if m["marker"]:
                cur = [m["op"], None, []]
                ops.append(cur)
            elif cur is not None:
                cur[1] = m["tool"] if m["tool"] is not None else cur[1]
                cur[2].append(m)
        ops = [o for o in ops if any(not m["rapid"] for m in o[2]) or "by hand" in o[0]]
        setups.append(dict(su=su, ops=ops, second=su["setup"].endswith("2"),
                           seconds=sum(m["seconds"] for o in ops for m in o[2])))
    return dict(lt=lt, tools=tools, setups=setups, seconds=sum(s["seconds"] for s in setups))


def short_lathe_op(op):
    m = re.match(r"Face to Z0 \(([\d.]+) mm off\)", op)
    if m:
        return f"face the end, {m.group(1)} mm off"
    if op.startswith("Bore"):
        ds = [float(x) for x in re.findall(r"([\d.]+) x [\d.]+", op)]
        return f"bore {len(ds)} diameters, Ø{min(ds):.2f} to Ø{max(ds):.2f} mm" if len(ds) > 1 else op.lower()
    op = re.sub(r" by hand with the tailstock tap holder", " by hand", op)
    op = op.replace("Rough outside", "rough the outside").replace("Finish outside", "finish the outside")
    op = re.sub(r"^Drill ([\d.]+) mm", r"drill Ø\1 mm", op).replace(" (through)", ", through")
    return op[0].lower() + op[1:] if op else op


def slab(poly_rz, x_of_z, thick, th=TH_FACE):
    """a flat piece drawn in the section plane at angle th: the (r, z) polygon, thick mm across the plane"""
    pr = np.asarray(poly_rz, float)
    pts = np.column_stack([x_of_z(pr[:, 1]), pr[:, 0] * math.cos(th), pr[:, 0] * math.sin(th)])
    nrm = np.array([0.0, -math.sin(th), math.cos(th)])
    face = pv.PolyData(pts - nrm * thick / 2, faces=np.r_[len(pts), np.arange(len(pts))])
    return face.extrude(nrm * thick, capping=True).triangulate()


def lathe_tool(kind, name, nose, x_of_z, face_z, scale):
    """the tool at its nose center (r, z): [(mesh, color)]"""
    rn, zn = nose
    out = []
    if kind in ("drill", "center"):
        d = LS.drill_d(name)
        tip = float(x_of_z(np.array([zn]))[0])
        sgn = float(np.sign(x_of_z(np.array([zn + 1.0]))[0] - tip)) or 1.0     # toward the tailstock
        cone = (d / 2.0) / math.tan(math.radians(59.0 if kind == "drill" else 30.0))
        body = pv.Cylinder(center=(tip + sgn * (cone + 30.0), 0, 0), direction=(sgn, 0, 0), radius=d / 2,
                           height=60.0, resolution=36)
        out.append((body.merge(pv.Cone(center=(tip + sgn * cone / 2, 0, 0), direction=(-sgn, 0, 0), height=cone,
                                       radius=d / 2, resolution=36)), SHANK_RGB))
        return out
    if kind == "bore":
        e = 6.4 * scale
        out.append((slab([(rn, zn), (rn - 0.6 * e, zn + 0.9 * e), (rn - 1.1 * e, zn + 0.3 * e),
                          (rn - 0.5 * e, zn - 0.3 * e)], x_of_z, 3.0 * scale), INSERT_RGB))
        bar_hi = max(face_z, zn) + 40.0 * scale
        out.append((slab([(rn - 2.0 * e, zn + 0.6 * e), (rn - 0.5 * e, zn + 0.6 * e), (rn - 0.5 * e, bar_hi),
                          (rn - 2.0 * e, bar_hi)], x_of_z, 1.5 * e), SHANK_RGB))
        return out
    if kind == "groove":
        w = 3.0
        out.append((slab([(rn - w / 2, zn - w / 2), (rn - w / 2, zn + w / 2), (rn + 25.0 * scale, zn + w / 2),
                          (rn + 25.0 * scale, zn - w / 2)], x_of_z, 3.0 * scale), INSERT_RGB))
        return out
    # turning and finishing inserts: a rhombus with its nose at the path, the body out and toward the tailstock
    ang = 80.0 if "80" in name else 35.0
    e = (12.9 if ang == 80.0 else 16.6) * scale
    h1, h2 = math.radians(45.0 - ang / 2), math.radians(45.0 + ang / 2)
    v1 = (rn + e * math.cos(h1), zn + e * math.sin(h1))
    v3 = (rn + e * math.cos(h2), zn + e * math.sin(h2))
    v2 = (v1[0] + v3[0] - rn, v1[1] + v3[1] - zn)
    out.append((slab([(rn, zn), v1, v2, v3], x_of_z, 4.8 * scale), INSERT_RGB))
    c = (v2[0] + rn) / 2, (v2[1] + zn) / 2
    out.append((slab([(c[0] + 0.2 * e, c[1]), (c[0] + 2.2 * e, c[1]), (c[0] + 2.2 * e, c[1] + 1.2 * e),
                      (c[0] + 0.2 * e, c[1] + 1.2 * e)], x_of_z, 1.2 * e), SHANK_RGB))
    return out


def lathe_part_mesh(sec, x_of_z, R0, z_lo, z_hi, n=96, full=False, rot=None, about=None):
    """the bar as cut so far, revolved: the cutaway (or the whole of it), faces as bought darker, the section face
    lightest; rot turns it about `about` (a flip)"""
    th0, th1 = (0.0, 2 * math.pi) if full else (TH_GAP[1], TH_GAP[0] + 2 * math.pi)
    pts, tris, cap, rz = LS.revolve(sec.profile(), x_of_z, th0, th1, n, caps=not full)
    if not len(pts):
        return None
    m = pv.PolyData(pts, np.hstack([np.full((len(tris), 1), 3), tris]).ravel())
    h = sec.h
    bought = (rz[:, 0] >= R0 - 1.5 * h) | (rz[:, 1] >= z_hi - 1.5 * h) | (rz[:, 1] <= z_lo + 1.5 * h)
    m.point_data["rgb"] = np.where(cap[:, None], SECTION_RGB, np.where(bought[:, None], STOCK_RGB, CUT_RGB))
    if rot is not None:
        m.points = (np.asarray(m.points) - about) @ rot.T + about
    return m


def chuck_meshes(x_of_z, r_grip, z0, z1, scale):
    """jaws gripping the bar from z0 to z1 (A frame of the setup), and the chuck's face behind them, cut away like the
    bar"""
    th0, th1 = TH_GAP[1], TH_GAP[0] + 2 * math.pi
    jaw = np.array([(r_grip, z0), (r_grip + 14.0 * scale, z0), (r_grip + 14.0 * scale, z1), (r_grip, z1)])
    zb = min(z0, z1)
    body = np.array([(0.0, zb - 22.0 * scale), (r_grip + 16.0 * scale, zb - 22.0 * scale),
                     (r_grip + 16.0 * scale, zb), (0.0, zb)])
    out = []
    for loop, col in ((jaw, SHANK_RGB), (body, CHUCK_RGB)):
        pts, tris, _, _ = LS.revolve([loop], x_of_z, th0, th1, 72, caps=True)
        out.append((pv.PolyData(pts, np.hstack([np.full((len(tris), 1), 3), tris]).ravel()), col))
    return out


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
    lp = lathe_plan(pid, cam)                                  # turned first (FP-01, FP-26): the lathe's setups
    if lp:
        total_s += lp["seconds"]
    speed = max(10.0, round(total_s / TARGET_S / 10.0) * 10.0)
    SCR.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    mp4 = SCR / f"{pid}.mp4"
    wr = Writer(mp4)
    pl = pv.Plotter(off_screen=True, window_size=(W, VH))
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    pl.enable_lightkit()
    title = title_for(pid, cam, total_s, lp)
    log, frames_meta = [], []
    clock = 0.0
    tag = [f"SIMULATED: FreeCAD 1.0.2 CAM's G-code, {speed:.0f}x time-lapse",       # the voxel size is in the JSON
           f"SIMULATED: FreeCAD CAM's G-code, {speed:.0f}x time-lapse", f"SIMULATED: FreeCAD CAM's G-code, {speed:.0f}x"]

    last_v = [None]

    def shoot(mesh_list, focus, dist, caption, right="", tag_=None):
        pl.clear_actors()
        for m, kw in mesh_list:
            if m is not None and m.n_points:
                pl.add_mesh(m, **kw)
        v = view_vectors()[0]
        pl.camera.focal_point = tuple(focus)
        pl.camera.position = tuple(focus + v * dist)
        pl.camera.up = (0, 0, 1)
        pl.camera.view_angle = VIEW
        pl.camera.clipping_range = (dist * 0.05, dist * 4)
        if last_v[0] is None or not np.allclose(v, last_v[0]):
            # the first frame after the view direction changes (lathe to mill) came back as a 2x close-up (FP-01's
            # first mill frame in a test); one extra render first settles it
            pl.render()
            last_v[0] = v
        img = pl.screenshot(return_img=True)
        fr, cap = compose(img, title, caption, tag_ or tag, right)
        wr.write(fr)
        log.append(cap)
        return fr

    shoot.end_setup = wr.end_setup

    stock_kw = dict(scalars="rgb", rgb=True, smooth_shading=False, specular=0.25, diffuse=0.85, ambient=0.25)
    tool_kw = dict(color=(0.62, 0.65, 0.69), specular=0.5, smooth_shading=True)
    hold_kw = dict(color=(0.30, 0.32, 0.35), specular=0.3, smooth_shading=True)
    jaw_kw = dict(color=(0.55, 0.58, 0.62), specular=0.3, smooth_shading=False)
    vise_kw = dict(color=(0.40, 0.43, 0.47), specular=0.2, smooth_shading=False)
    longest = max(((pi, oi) for pi, p in enumerate(plans) for oi in range(len(p["ops"]))),
                  key=lambda k: sum(t for *_, t, _ in plans[k[0]]["ops"][k[1]][2]))
    key_frame, prev = None, None
    if lp:
        occ, clock, lathe_key, lathe_meta = lathe_frames(pid, lp, g, shoot, speed, total_s)
        frames_meta += lathe_meta
        key_frame = lathe_key
    for si, pdat in enumerate(plans):
        su, ops, rot, place = pdat["su"], pdat["ops"], pdat["rot"], pdat["place"]
        letter = su["setup"].split("_")[-1]
        if prev is not None:
            wr.end_setup()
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
        last_tool = None                                  # (tool, where) at the end of the last operation
        for oi, (op, tnum, segs) in enumerate(ops):
            tool = tools[tnum]
            r = tool["d"] / 2
            k = S.tool_k(tool)
            op_s = sum(t for *_, t, _ in segs)
            n = max(int(round(MIN_CAPTION_S * FPS)), int(round(op_s / speed * FPS))) if not QUICK else 3
            ends = np.cumsum([t for *_, t, _ in segs])
            cap = [f"Setup {letter}: {short_op(op)}, T{tnum} {short_tool(tool.get('name', ''))}",
                   f"Setup {letter}: {short_op(op)}, T{tnum}"]
            done_i, ghost_at = 0, None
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
                # In the time-lapse a big cutter can move its own width from one frame to the next, so a patch of
                # the picture shows it for one frame only: the A-B-A that v4's check_flicker.py fails. A faint copy
                # where it was one frame before makes each patch fade instead (and reads as motion).
                if ghost_at is not None and np.linalg.norm(shown - ghost_at) > GHOST_MOVE * tool["d"]:
                    g_cut, g_hold, _ = tool_mesh(tool, ghost_at)
                    meshes += [(g_cut, dict(tool_kw, opacity=GHOST)), (g_hold, dict(hold_kw, opacity=GHOST))]
                elif f == 0 and last_tool is not None:          # the previous operation's tool, fading out
                    g_cut, g_hold, _ = tool_mesh(*last_tool)
                    meshes += [(g_cut, dict(tool_kw, opacity=GHOST)), (g_hold, dict(hold_kw, opacity=GHOST))]
                ghost_at = shown
                nd = int(np.searchsorted(feed_idx, done_i))
                if len(path_all):
                    ahead, behind = path_all[2 * nd:2 * (nd + PATH_SEGS)], path_all[max(0, 2 * (nd - PATH_SEGS)):2 * nd]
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
            last_tool = (tool, ghost_at) if ghost_at is not None else None
        prev = pdat
    # the finished piece, held
    wr.end_setup()
    s = contour(occ, g, prev["rot"], box, c_part, prev["place"])
    q = len(plans)
    done = (f"Done: {len(lp['setups'])} lathe and {q} mill setup{'s' if q > 1 else ''}" if lp else
            f"Done: {q} setup{'s' if q > 1 else ''}")
    for f in range(int(round(HOLD_S * FPS)) if not QUICK else 2):
        shoot([(s, stock_kw)], prev["place"] + prev["focus_off"], prev["dist"],
              f"{done}, {total_s / 60:.1f} min of machine time",
              f"{total_s / 60:.1f} of {total_s / 60:.1f} min")
    wr.close()
    pl.close()
    runs, short = check_captions(log)
    res = dict(pid=pid, name=cam["name"], clip=str(mp4), frames=wr.n, seconds=round(wr.n / FPS, 2), fps=FPS,
               time_lapse=speed, machine_min=round(total_s / 60, 2), voxel_mm=round(g.h, 3), grid=[int(v) for v in g.n],
               ops=frames_meta, captions=runs, min_caption_s=MIN_CAPTION_S, short_captions=short,
               render_s=round(time.time() - t_start, 1), quick=QUICK, setup_ends=wr.ends)
    (OUT / f"{pid}.json").write_text(json.dumps(res, indent=1))
    if key_frame is not None:
        IMG.mkdir(parents=True, exist_ok=True)
        Image.fromarray(key_frame).save(IMG / f"{pid}.png")
    print(f"[{pid}] {wr.n} frames ({wr.n / FPS:.1f} s), time-lapse {speed:.0f}x, voxel {g.h:.2f} mm, "
          f"{len(short)} short captions, {time.time() - t_start:.0f} s", flush=True)
    return res


def lines(pts):
    """a PolyData of line segments from consecutive point pairs"""
    pts = np.asarray(pts, float)
    n = len(pts) // 2
    cells = np.column_stack([np.full(n, 2), np.arange(0, 2 * n, 2), np.arange(1, 2 * n, 2)]).ravel()
    return pv.PolyData(pts[:2 * n], lines=cells)


def title_for(pid, cam, total_s, lp=None):
    name = cam["name"].split(",")[0]
    n = len([s for s in cam["setups"] if s.get("gcode")])
    if lp:
        nl = len(lp["setups"])
        m = re.search(r"([\d\-/.]+ in\.)", lp["lt"]["stock"])
        bar = (f"{m.group(1)} {lp['lt']['mat']} bar" if m else f"{lp['lt']['mat']} bar").replace(" ", "\u00a0")
        return f"{name}: {nl} lathe and {n} mill setup{'s' if n > 1 else ''}, {span(total_s)} of cutting from {bar}"
    return f"{name}: {n} mill setup{'s' if n > 1 else ''}, {span(total_s)} of cutting from {stock_words(cam)}"


def span(sec):
    """machine time in words: hours past 1.5 h, one decimal under 10 min (so the title agrees with the clock)"""
    return f"{sec / 3600:.1f} h" if sec >= 5400 else (f"{sec / 60:.1f} min" if sec < 600 else f"{sec / 60:.0f} min")


def lathe_frames(pid, lp, g, shoot, speed, total_s):
    """the turned setups, cut on the bar's half-section and drawn as a cutaway; returns the voxel stock for the mill
    setups (the turned piece, in the CAM's part frame), the clock, a key frame and each operation's record"""
    lt, tools = lp["lt"], lp["tools"]
    R0, Lf = lt["stock_d_mm"] / 2.0, lt["length_mm"]
    z_hi, z_lo = 1.5, -Lf - 1.5                    # the sawn blank: 1.5 mm to face off at each end (fab/lathe.py)
    sec = LS.Section(R0, z_lo, z_hi, h=max(R0, Lf) / 1200.0)
    scale = 1.0
    clock, meta, key, prev_view = 0.0, [], None, None
    tag_l = [f"SIMULATED: fab/lathe.py's G-code, {speed:.0f}x time-lapse",            # the section's grid is in the JSON
             f"SIMULATED: fab/lathe.py's G-code, {speed:.0f}x"]
    _VDIR[0] = LATHE_VDIR
    for li, ls in enumerate(lp["setups"]):
        su, second = ls["su"], ls["second"]
        letter = su["setup"].split("_")[-1]
        to_a1 = (lambda z: -Lf - z) if second else (lambda z: z)
        x_of_z = (lambda z: -Lf - np.asarray(z, float)) if second else (lambda z: np.asarray(z, float))
        hold = su.get("holding", "")
        m_out, m_grip = re.search(r"([\d.]+) mm out", hold), re.search(r"([\d.]+) mm of grip", hold)
        if second:
            gl = float(m_grip.group(1)) if m_grip else Lf / 3
            j0, j1 = -Lf, -Lf + gl                     # setup frame (the A1 face is at -Lf)
            cols = (sec.z >= to_a1(j1)) & (sec.z <= to_a1(j0))
            r_grip = float(sec.r[np.any(sec.occ[:, cols], axis=1)].max()) + 0.3 if cols.any() else R0
        else:
            st = float(m_out.group(1)) if m_out else Lf * 2 / 3
            j0, j1 = z_lo, -st
            r_grip = R0 + 0.3
        chuck = chuck_meshes(lambda z: np.asarray(z, float), r_grip, j0, j1, scale)
        last_lathe_tool = None
        face_z = 0.0
        # the frame: the bar, the chuck behind it and room for the tools beyond its face and over its top
        xs = [float(x_of_z(z_lo)), float(x_of_z(z_hi)), j0 - 22.0, 45.0]
        r_lo, r_hi = R0 + 18.0, R0 + 45.0              # the chuck below; the tools' shanks above
        pts = np.array([[x, y, z] for x in (min(xs), max(xs)) for y in (0.0, R0) for z in (-r_lo, r_hi)])
        focus, dist = fit(pts)
        if prev_view is not None:
            shoot.end_setup()
            # re-chucked end for end: the piece turns about the vertical through its middle
            n = int(round(FLIP_S * FPS)) if not QUICK else 3
            xc = -Lf / 2.0
            cap = f"Setup {letter}: turned end for end, {hold.split(',')[0]}"
            for f in range(n):
                u = f / max(1, n - 1)
                ur = 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, (u - 0.2) / 0.6)))
                ph = math.pi * ur
                Rz = np.array([[math.cos(ph), -math.sin(ph), 0], [math.sin(ph), math.cos(ph), 0], [0, 0, 1.0]])
                pm = lathe_part_mesh(sec, prev_view[2], R0, z_lo, z_hi, full=True, rot=Rz,
                                     about=np.array([xc, 0, 0]))
                fo = prev_view[0] + (focus - prev_view[0]) * ur
                di = max(prev_view[1], dist)
                shoot([(pm, LATHE_KW)], fo, di, cap, f"{clock / 60:.1f} of {total_s / 60:.1f} min", tag_l)
        for op, tnum, moves in ls["ops"]:
            name = tools.get(tnum, "") if tnum is not None else ""
            kind = LS.tool_kind(name) if name else "turn"
            feeds = [mv for mv in moves if not mv["rapid"]]
            op_s = sum(mv["seconds"] for mv in moves)
            n = max(int(round(MIN_CAPTION_S * FPS)), int(round(op_s / speed * FPS))) if not QUICK else 3
            ends = np.cumsum([mv["seconds"] for mv in moves]) if moves else np.array([])
            cap = ([f"Setup {letter}: {short_lathe_op(op)}, T{tnum} {short_tool(name)}",
                    f"Setup {letter}: {short_lathe_op(op)}, T{tnum}"] if feeds else f"Setup {letter}: {short_lathe_op(op)}")
            path = np.array([[mv["a"], mv["b"]] for mv in feeds]).reshape(-1, 2) if feeds else np.zeros((0, 2))
            nrm = np.array([0.0, -math.sin(TH_FACE), math.cos(TH_FACE)])

            def on_face(rz_):
                rz_ = np.asarray(rz_, float)
                return np.column_stack([rz_[:, 1], rz_[:, 0] * math.cos(TH_FACE),
                                        rz_[:, 0] * math.sin(TH_FACE)]) + nrm * 0.3   # setup frame: x is z
            done, ghost_nose = 0, None
            nose = moves[0]["a"] if moves and moves[0]["a"] else None
            for f in range(n):
                t_target = op_s * (f + 1) / n
                while done < len(moves) and ends[done] <= t_target + 1e-9:
                    mv = moves[done]
                    if not mv["rapid"]:
                        sec.cut(kind, (mv["a"][0], to_a1(mv["a"][1])), (mv["b"][0], to_a1(mv["b"][1])), name)
                    nose = mv["b"]
                    done += 1
                if done < len(moves):
                    mv = moves[done]
                    w = 0.0 if mv["seconds"] <= 0 else (t_target - (ends[done] - mv["seconds"])) / mv["seconds"]
                    w = max(0.0, min(1.0, w))
                    tip = (mv["a"][0] + (mv["b"][0] - mv["a"][0]) * w, mv["a"][1] + (mv["b"][1] - mv["a"][1]) * w)
                    if not mv["rapid"] and w > 0:
                        sec.cut(kind, (mv["a"][0], to_a1(mv["a"][1])), (tip[0], to_a1(tip[1])), name)
                    nose = tip
                pm = lathe_part_mesh(sec, x_of_z, R0, z_lo, z_hi) if not second else \
                    lathe_part_mesh(sec, lambda z: -Lf - np.asarray(z, float), R0, z_lo, z_hi)
                meshes = [(pm, LATHE_KW)] + [(cm, dict(color=c, specular=0.2)) for cm, c in chuck]
                if feeds and nose is not None:
                    for tm_, c in lathe_tool(kind, name, nose, lambda z: np.asarray(z, float), face_z, scale):
                        meshes.append((tm_, dict(color=c, specular=0.4, smooth_shading=False)))
                    # the faint copy where the tool was one frame before, as on the mill (GHOST)
                    if ghost_nose is not None and math.dist(nose, ghost_nose) > GHOST_MOVE * 12.9 * scale:
                        for tm_, c in lathe_tool(kind, name, ghost_nose, lambda z: np.asarray(z, float), face_z,
                                                 scale):
                            meshes.append((tm_, dict(color=c, specular=0.4, smooth_shading=False, opacity=GHOST)))
                    ghost_nose = tuple(nose)
                if f == 0 and last_lathe_tool is not None:      # the previous operation's tool, fading out
                    meshes += [(tm_, dict(color=c, specular=0.4, smooth_shading=False, opacity=GHOST))
                               for tm_, c in last_lathe_tool]
                if len(path):
                    nd = sum(1 for mv in moves[:done] if not mv["rapid"])
                    ahead, behind = path[2 * nd:2 * (nd + PATH_SEGS)], path[max(0, 2 * (nd - PATH_SEGS)):2 * nd]
                    if len(ahead) >= 2:
                        meshes.append((lines(on_face(ahead)), dict(color=(0.60, 0.60, 0.60), line_width=1.0)))
                    if len(behind) >= 2:
                        meshes.append((lines(on_face(behind)), dict(color=tuple(c_ / 255 for c_ in EMPH),
                                                                    line_width=2.0)))
                fr = shoot(meshes, focus, dist, cap, f"{(clock + t_target) / 60:.1f} of {total_s / 60:.1f} min",
                           tag_l)
                if key is None and kind == "turn" and "ough" in op and f == n // 2:
                    key = fr
            clock += op_s
            meta.append(dict(setup=su["setup"], op=op, tool=tnum, machine_s=round(op_s, 1), frames=n,
                             shown_s=round(n / FPS, 2)))
            last_lathe_tool = lathe_tool(kind, name, nose, lambda z: np.asarray(z, float), face_z, scale) \
                if feeds and nose is not None else None
        prev_view = (focus, dist, x_of_z)
    # off the lathe: the turned piece in the CAM's part frame (axis on z, the first end at the top), for the mill
    loops = sec.profile()
    pts, tris, _, _ = LS.revolve(loops, lambda z: np.asarray(z, float) + Lf, 0.0, 2 * math.pi, 144, caps=False)
    pts = pts[:, [1, 2, 0]]
    T = pts[tris]
    vol = float(np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6.0)
    if vol < 0:
        T = T[:, ::-1]
    occ = S.voxelize(T, g)
    n = int(round(HOLD_S * FPS)) if not QUICK else 2
    shoot.end_setup()
    pm = lathe_part_mesh(sec, prev_view[2], R0, z_lo, z_hi)
    for f in range(n):
        shoot([(pm, LATHE_KW)], prev_view[0], prev_view[1],
              f"Off the lathe after {clock / 60:.1f} min; the mill does the rest",
              f"{clock / 60:.1f} of {total_s / 60:.1f} min", tag_l)
    _VDIR[0] = None
    meta.append(dict(setup="lathe", op="turned piece", volume_mm3=round(abs(vol), 1),
                     left_on_section=[[round(float(v), 2) for v in (l_[:, 0].min(), l_[:, 0].max(), l_[:, 1].min(),
                                                                     l_[:, 1].max())] for l_ in loops]))
    return occ, clock, key, meta


def stock_words(cam):
    """the stock in the title's words: a bar by its section, a sheet or plate by its thickness"""
    st = cam.get("stock", "")
    pl = re.search(r"(\d[\d\-/.]*) in\. \d[\d\-/.]* x \d[\d\-/.]* in\.", st)      # "1/2 in. 18 x 18 in." plate
    m = re.search(r"(\d[\d\-/.]*(?: x [\d\-/.]+){1,2} in\.)", st)                 # "4 x 4 in.", "0.120 x 6 x 6 in."
    if pl:
        words = f"{pl.group(1)} in. {cam['mat']} plate"
    elif m and re.search(r"\bsheet\b", st):
        words = f"{m.group(1).split(' x ')[0]} in. {cam['mat']} sheet"           # FP-02: "0.120 in. 304 sheet"
    elif m:
        words = f"{m.group(1)} {cam['mat']} bar"
    else:
        return f"{cam['mat']} stock"
    return words.replace(" ", "\u00a0")


END_CARDS = ("clamped again", "turned end for end", "Done:", "Off the lathe")


def fix_ends(pid):
    """Apply Writer.end_setup()'s rule to a clip rendered before it existed: the last frame before each card (a flip,
    off the lathe, done) shows the frame before it again. Frame indices from the clip's caption runs in its JSON; the
    MP4 is decoded and re-encoded in yuv420p (no color conversion), with the same encoder settings."""
    jp = OUT / f"{pid}.json"
    res = json.loads(jp.read_text())
    if res.get("setup_ends"):
        print(f"[{pid}] already has its setup ends: {res['setup_ends']}")
        return 0
    src_of, k = {}, 0                          # replaced frame -> the frame it repeats (from before the retract)
    for r in res["captions"]:
        if k >= END_HOLD and any(c in r["caption"] for c in END_CARDS):
            for j in range(k - END_HOLD + 1, k):
                src_of[j] = k - END_HOLD
        k += r["frames"]
    ends = sorted(src_of)
    src = pathlib.Path(res["clip"])
    tmp = src.with_suffix(".fixed.mp4")
    n_px = W * H * 3 // 2
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", str(src), "-f", "rawvideo", "-pix_fmt", "yuv420p",
                            "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s",
                            f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
    kept, i = {}, 0                            # the frame each run of replaced frames repeats
    need = set(src_of.values())
    while True:
        buf = dec.stdout.read(n_px)
        if len(buf) < n_px:
            break
        if i in need:
            kept[i] = buf
        enc.stdin.write(kept[src_of[i]] if i in src_of else buf)
        i += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    if i != res["frames"]:
        raise SystemExit(f"[{pid}] decoded {i} frames, the JSON says {res['frames']}")
    tmp.replace(src)
    res["setup_ends"] = ends
    res["setup_ends_note"] = "applied after rendering (fix_ends), the same rule as Writer.end_setup()"
    jp.write_text(json.dumps(res, indent=1))
    print(f"[{pid}] {i} frames; the last {END_HOLD - 1} frames before each card repeat the one before them: {ends}")
    return 0


def main():
    if "--fix-ends" in sys.argv:
        return max(fix_ends(pid) for pid in [a for a in sys.argv[1:] if not a.startswith("-")])
    ids = [a for a in sys.argv[1:] if not a.startswith("-")] or CHAMBER
    out = [run(pid) for pid in ids]
    bad = [r["pid"] for r in out if r["short_captions"]]
    print("captions shorter than %.1f s: %s" % (MIN_CAPTION_S, bad or "none"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

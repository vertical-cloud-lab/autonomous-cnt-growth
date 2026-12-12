"""Toolpath clips for the reaction chamber's machined pieces (PR 70, ping E).

One short clip per piece: each lathe op as a half-section with the posted path drawn as it runs, then each mill setup
in 3D (the piece in its setup orientation inside its stock, the posted path drawn op by op). Titles and labels follow
.claude/skills/doumont-figures: one message per clip, numbers recounted from fab/out, the tool named on screen, a tag
in the bottom-left corner, 1920 x 1080 with every frame whole.

    xvfb-run -a /tmp/cadvenv/bin/python fab/cam_clips.py [pid ...]   -> /tmp/cnt-fab/clips/<pid>.mp4,
                                                                       fab/img/clip-<pid>.png (one frame)
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gcodeutil as G  # noqa: E402
import pieces as P  # noqa: E402
import sim as S  # noqa: E402

SCR = pathlib.Path("/tmp/cnt-fab")
W, H = 1920, 1080
TOP, BOT = 170, 150             # title band, label band (px)
FPS = 24
EMPH = (214, 96, 26)            # the one emphasis color (the cut in progress)
GRAY = (90, 90, 90)
LIGHT = (200, 200, 200)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CHAMBER = ["FP-01", "FP-02", "FP-03", "FP-04", "FP-07", "FP-26"]



def fit_view(pl, pts, frac):
    """zoom and pan so the projections of pts fill frac of the view: whole, centered"""
    ren = pl.renderer
    w, h = pl.window_size
    for _ in range(4):
        pl.render()
        xs, ys = [], []
        for p_ in pts:
            ren.SetWorldPoint(float(p_[0]), float(p_[1]), float(p_[2]), 1.0)
            ren.WorldToDisplay()
            x, y, _ = ren.GetDisplayPoint()
            xs.append(x)
            ys.append(y)
        s_ = max((max(xs) - min(xs)) / (w * frac), (max(ys) - min(ys)) / (h * frac))
        # pan: move the focal point and camera so the projected box center lands on the view center
        cxd, cyd = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        ren.SetDisplayPoint(w / 2, h / 2, 0.5)
        ren.DisplayToWorld()
        c0 = np.array(ren.GetWorldPoint()[:3]) / ren.GetWorldPoint()[3]
        ren.SetDisplayPoint(cxd, cyd, 0.5)
        ren.DisplayToWorld()
        c1 = np.array(ren.GetWorldPoint()[:3]) / ren.GetWorldPoint()[3]
        d = c1 - c0
        cam = pl.camera
        cam.focal_point = tuple(np.array(cam.focal_point) + d)
        cam.position = tuple(np.array(cam.position) + d)
        cam.zoom(1.0 / s_)

def font(px, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, px)


def wrap(draw, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    lines.append(cur)
    return lines


def frame(view, title, label, tag):
    """compose one 1920 x 1080 frame: title band, the view, a label band, the tag"""
    im = Image.new("RGB", (W, H), "white")
    v = view.resize((W, H - TOP - BOT)) if view.size != (W, H - TOP - BOT) else view
    im.paste(v, (0, TOP))
    d = ImageDraw.Draw(im)
    ft = font(58, True)
    lines = wrap(d, title, ft, W - 120)[:2]
    y = 18 if len(lines) == 2 else 52
    for ln in lines:
        d.text((60, y), ln, font=ft, fill=(20, 20, 20))
        y += 70
    # the label must fit whole: a smaller font first, then whole words off the end (the tool's description), never a
    # cut mid-word at the frame edge
    for size in (48, 44, 40):
        fl = font(size)
        if d.textlength(label, font=fl) <= W - 120:
            break
    words = label.split()
    while d.textlength(" ".join(words), font=fl) > W - 120 and len(words) > 1:
        words.pop()
    label = " ".join(words).rstrip(",;:")
    d.text((60, H - BOT + 14), label, font=fl, fill=EMPH)
    d.text((60, H - 52), tag, font=font(30), fill=(120, 120, 120))
    return im


def mill_paths(gpath, tools):
    """per op: list of (points (n, 3), rapid)"""
    ops = []
    for mv in G.expand(gpath.read_text()):
        if mv["tool"] is None:
            continue
        pts = S.segments(mv, chord=0.1)
        if not ops or ops[-1]["op"] != mv["op"]:
            ops.append(dict(op=mv["op"], tool=mv["tool"], segs=[]))
        ops[-1]["segs"].append((pts, mv["rapid"]))
    return [o for o in ops if any(not r for _, r in o["segs"])]


def lathe_paths(gpath):
    """lathe moves: per op, segments in (z, x/2)"""
    ops, cur, tool, pos = [], None, None, None
    for ln in gpath.read_text().splitlines():
        m = re.match(r"\(begin operation: (.*)\)", ln)
        if m:
            cur = dict(op=m.group(1), tool=None, segs=[])
            ops.append(cur)
            continue
        m = re.match(r"T(\d+) M6", ln)
        if m:
            tool = int(m.group(1))
            if cur:
                cur["tool"] = tool
            continue
        m = re.match(r"(G0|G1|G33) (?:X(-?[\d.]+) )?Z(-?[\d.]+)", ln)
        if m and cur is not None:
            x = float(m.group(2)) if m.group(2) else (pos[0] if pos else 0.0)
            z = float(m.group(3))
            if pos is not None:
                cur["segs"].append((np.array([[pos[1], pos[0] / 2], [z, x / 2]]), m.group(1) == "G0"))
            pos = (x, z)
            if cur["tool"] is None:
                cur["tool"] = tool
    return [o for o in ops if any(not r for _, r in o["segs"])]


def reveal(ops, n_frames):
    """split the feed length of all ops over n_frames: per frame, (op index, fraction of that op drawn)"""
    lens = [sum(float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()) for p, r in o["segs"] if not r) for o in ops]
    # every op gets at least 12 frames so short ones are seen
    w = np.array([max(L, 1e-6) for L in lens])
    alloc = np.maximum(12, np.round(w / w.sum() * n_frames)).astype(int)
    out = []
    for i, k in enumerate(alloc):
        for j in range(k):
            out.append((i, (j + 1) / k))
    return out


def clip_lathe(pid, lat, setup, title, n_frames, writer, tag):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pr = json.loads((SCR / "pieces" / (pid + "_profile.json")).read_text())
    z, ro, ri = np.array(pr["z"]), np.array(pr["r_out"]), np.array(pr["r_in"])
    L = pr["zmax"] - pr["zmin"]
    first_max = lat["first_end"] == "z max"
    a_end = setup.endswith("A1")
    # lathe z (0 at this op's face, piece toward -z) -> piece z
    sign = 1.0 if (first_max == a_end) else -1.0
    z0 = pr["zmax"] if first_max == a_end else pr["zmin"]
    ops = lathe_paths(HERE / "gcode" / (setup + ".ngc"))
    plan = reveal(ops, n_frames)
    rmax = lat["stock_d_mm"] / 2
    tools = {}
    for o in lat["ops"]:
        tools[o["tool"]] = o["tool_name"]
    # the larger of two layouts: the whole section with the axis across (long, slender pieces) or the upper half with
    # the axis up the screen (discs such as FP-26, which were drawn a few hundred pixels wide across)
    vw, vh = W * 0.86, (H - TOP - BOT) * 0.78
    zlo, zhi = min(z0, z0 - sign * (L + 6)) - 3, max(z0, z0 - sign * (L + 6)) + 3
    across = min(vw / (zhi - zlo), vh / (2 * rmax + 6))
    upright = min(vw / (rmax + 3), vh / (zhi - zlo))
    up = upright > across
    gray_fill = (0.80, 0.81, 0.83)
    for fi, (oi, frac) in enumerate(plan):
        fig = plt.figure(figsize=(W / 100, (H - TOP - BOT) / 100), dpi=100)
        ax = fig.add_axes([0.07, 0.17, 0.9, 0.8])
        zs0, zs1 = min(z0, z0 + sign * -(L + 4)), max(z0, z0 + sign * -(L + 4))
        if up:
            ax.fill_betweenx(z, ri, ro, color=gray_fill, lw=0, step="mid")
            ax.plot([0, rmax, rmax, 0], [zs0 - 2, zs0 - 2, zs1 + 2, zs1 + 2], color=(0.6, 0.6, 0.6), lw=1.0, ls="--")
            ax.axvline(0, color=(0.6, 0.6, 0.6), lw=1.0, ls="-.")
        else:
            ax.fill_between(z, ri, ro, color=gray_fill, lw=0, step="mid")
            ax.fill_between(z, -ro, -ri, color=gray_fill, lw=0, step="mid")
            ax.plot([zs0 - 2, zs1 + 2, zs1 + 2, zs0 - 2, zs0 - 2], [rmax, rmax, -rmax, -rmax, rmax],
                    color=(0.6, 0.6, 0.6), lw=1.0, ls="--")
        for k, o in enumerate(ops[:oi + 1]):
            segs = [s for s in o["segs"] if not s[1]]
            if k == oi:
                segs = segs[:max(1, int(round(frac * len(segs))))]
            col = tuple(c / 255 for c in (EMPH if k == oi else GRAY))
            for p, _ in segs:
                zz = z0 + sign * p[:, 0]
                if up:
                    ax.plot(p[:, 1], zz, color=col, lw=2.5 if k == oi else 1.2)
                else:
                    ax.plot(zz, p[:, 1], color=col, lw=2.5 if k == oi else 1.2)
                    ax.plot(zz, -p[:, 1], color=col, lw=2.5 if k == oi else 1.2, alpha=0.35)
        ax.set_aspect("equal")
        if up:
            ax.set_xlim(-3, rmax + 3)
            ax.set_ylim(zlo, zhi)
        else:
            ax.set_xlim(zlo, zhi)
            ax.set_ylim(-rmax - 3, rmax + 3)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.locator_params(nbins=4)
        ax.tick_params(labelsize=34, colors=(0.4, 0.4, 0.4))
        if up:
            ax.set_xlabel("radius (mm); the axis is the dash-dot line", fontsize=34, color=(0.4, 0.4, 0.4))
        else:
            ax.set_xlabel("along the axis (mm)", fontsize=34, color=(0.4, 0.4, 0.4))
        fig.canvas.draw()
        view = Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB")
        plt.close(fig)
        o = ops[oi]
        label = "Lathe %s: %s, T%d %s" % (setup.split("_")[-1], short_op(o["op"]), o["tool"] or 0,
                                          short_tool(tools.get(o["tool"], "")))
        writer(frame(view, title, label, tag))


def short_tool(name):
    name = re.sub(r"\(.*?\)", "", name)
    return " ".join(re.split(r",", name)[0].split())


def short_op(op):
    op = op.split(",")[0]
    op = re.sub(r"^Outside$", "outline", op)
    op = re.sub(r" at -?[\d.]+ -?[\d.]+$", "", op)
    return op[0].lower() + op[1:] if op else op


def clip_mill(pid, cam, su, title, n_frames, writer, tag):
    import pyvista as pv
    pv.global_theme.font.family = "arial"
    R = np.array(S.ROT[su["up"]], float)
    part = pv.read(str(SCR / "pieces" / (pid + ".stl")))
    part.points = part.points @ R.T
    x0, y0, z0, sl, sw, sh = su["stock_box_setup"]
    box = pv.Box(bounds=(x0, x0 + sl, y0, y0 + sw, z0, z0 + sh))
    tools = {int(k[1:]): v for k, v in cam["tools"].items()}
    ops = mill_paths(HERE / su["gcode"], tools)
    plan = reveal(ops, n_frames)
    pl = pv.Plotter(off_screen=True, window_size=(W, H - TOP - BOT))
    pl.set_background("white")
    pl.add_mesh(part, color=(0.78, 0.80, 0.83), smooth_shading=False, specular=0.1)
    pl.add_mesh(box, style="wireframe", color=(0.55, 0.55, 0.55), line_width=1.5)
    pl.add_mesh(box, color=(0.85, 0.85, 0.85), opacity=0.10)
    pl.camera_position = "iso"
    pl.camera.azimuth = -20
    # fit the stock box and every cutting move into 88 % of the view, both ways: a fixed zoom cut the box off at the
    # bottom edge on tall setups
    cut = np.array([q for o in ops for p_, r in o["segs"] if not r for q in p_], float).reshape(-1, 3)
    lo = np.array([x0, y0, z0], float)
    hi = lo + np.array([sl, sw, sh], float)
    if len(cut):
        lo, hi = np.minimum(lo, cut.min(axis=0)), np.maximum(hi, cut.max(axis=0))
    corners = [(a_, b_, c_) for a_ in (lo[0], hi[0]) for b_ in (lo[1], hi[1]) for c_ in (lo[2], hi[2])]
    pl.reset_camera(bounds=(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    fit_view(pl, corners, 0.88)
    done_actor = None
    cur_actor = None
    last_oi = -1
    for fi, (oi, frac) in enumerate(plan):
        if oi != last_oi:
            # the finished ops in gray
            if done_actor is not None:
                pl.remove_actor(done_actor)
            pts = [p for o in ops[:oi] for p, r in o["segs"] if not r]
            if pts:
                done_actor = pl.add_mesh(lines_of(pts), color=tuple(c / 255 for c in GRAY), line_width=1.2)
            last_oi = oi
        if cur_actor is not None:
            pl.remove_actor(cur_actor)
        segs = [p for p, r in ops[oi]["segs"] if not r]
        segs = segs[:max(1, int(round(frac * len(segs))))]
        cur_actor = pl.add_mesh(lines_of(segs), color=tuple(c / 255 for c in EMPH), line_width=3.0)
        img = pl.screenshot(return_img=True)
        view = Image.fromarray(img)
        o = ops[oi]
        tv = tools.get(o["tool"], {})
        label = "Setup %s: %s, T%d %s" % (su["setup"].split("_")[-1], short_op(o["op"]), o["tool"],
                                          short_tool(tv.get("name", "")))
        writer(frame(view, title, label, tag))
    pl.close()


def lines_of(segs):
    import pyvista as pv
    pts, cells, n = [], [], 0
    for p in segs:
        k = len(p)
        pts.append(p)
        cells.append(np.r_[k, np.arange(n, n + k)])
        n += k
    return pv.PolyData(np.vstack(pts), lines=np.hstack(cells))


STOCK_WORDS = {"FP-01": "1/4 in. 304 rod", "FP-02": "0.120 in. 304 sheet", "FP-03": "1/2 x 1 in. 304 bar",
               "FP-04": "1/2 x 1 in. 304 bar", "FP-07": "4 x 4 in. 6061 bar", "FP-26": "304L round bar"}


def title_for(pid, pc, cam, lat, hrs):
    n_l = len(lat["setups"]) if lat else 0
    n_m = len(cam.get("setups", []))
    mins = (sum(s["total_min"] for s in cam.get("setups", [])) + (sum(s["total_min"] for s in lat["setups"])
                                                                  if lat else 0))
    parts = []
    if n_l:
        parts.append("%d lathe op%s" % (n_l, "s" if n_l > 1 else ""))
    if n_m:
        parts.append("%d mill setup%s" % (n_m, "s" if n_m > 1 else ""))
    name = pc["name"].split(",")[0]
    if pid == "FP-26":
        return ("As modeled, the purge spacer's port boss needs 5-1/4 in. bar and %.0f min of cutting" % mins)
    q = " each" if pc["qty"] > 1 else ""
    return "%s: %s, %.0f min of cutting%s from %s" % (name, " and ".join(parts), mins, q,
                                                     STOCK_WORDS.get(pid, pc["mat"]))


def main():
    pids = sys.argv[1:] or CHAMBER
    out = SCR / "clips"
    out.mkdir(parents=True, exist_ok=True)
    (HERE / "img").mkdir(exist_ok=True)
    hours = {}
    hp = HERE / "out" / "hours.json"
    if hp.exists():
        hours = {r["pid"]: r for r in json.loads(hp.read_text())["pieces"]}
    for pid in pids:
        pc = next(p for p in P.PIECES if p["pid"] == pid)
        cam = json.loads((HERE / "out" / "cam" / (pid + ".json")).read_text())
        lf = HERE / "out" / "lathe" / (pid + ".json")
        lat = json.loads(lf.read_text()) if lf.exists() else None
        title = title_for(pid, pc, cam, lat, hours.get(pid))
        tag = "RENDER: CAD model and the posted G-code" + (" (FreeCAD 1.0.2 CAM; lathe: fab/lathe.py)" if lat else
                                                                 " (FreeCAD 1.0.2 CAM)")
        path = out / (pid + ".mp4")
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                 "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt",
                                 "yuv420p", "-crf", "20", str(path)], stdin=subprocess.PIPE)
        frames = []

        def writer(im):
            proc.stdin.write(im.tobytes())
            frames.append(1)
            if len(frames) == 60:
                im.save(HERE / "img" / ("clip-%s.png" % pid))

        # a 1.5 s hold on the first frame of the first segment, then the segments
        if lat:
            for s in lat["setups"]:
                clip_lathe(pid, lat, s["setup"], title, 72, writer, tag)
        for su in cam.get("setups", []):
            clip_mill(pid, cam, su, title, 96, writer, tag)
        proc.stdin.close()
        proc.wait()
        print("%s: %d frames (%.1f s) -> %s" % (pid, len(frames), len(frames) / FPS, path), flush=True)


if __name__ == "__main__":
    main()

"""Build the narrated status video: script.md + Kokoro narration + the repo's renders and plots.

    python build_video.py --audio work/audio --charts work/charts --work work --out work/video.mp4

Steps: fetch every visual from git at a pinned commit (no copies are committed here), lay each
shot on a 1920 x 1080 canvas under the scene's title (64 px) with its tag (48 px) below, give
each scene exactly the length of its narration (shots split it by weight), write one MP4 per
scene, then join them and lay the narration under them. Chapters come from the script's `##`
lines and are written to work/chapters.txt.

Shot kinds: still (slow push in, eased), frame (one frame of a video, then as a still), clip (a time range of an MP4, slowed up to 2x or held
on its last frame if short), gif (looped), chart (a PNG from charts.py, held still).
"""
import argparse
import concurrent.futures as cf
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from narrate import parse_script

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
W, H, FPS = 1920, 1080, 30
TITLE_PX, TAG_PX = 64, 48
TOP, BOT, SIDE = 128, 92, 60
BOX = (SIDE, TOP, W - SIDE, H - BOT)  # content area: 1800 x 860
INK, MUTED, BG = (26, 26, 26), (85, 85, 85), (255, 255, 255)
FONT_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

PR46 = "4a87ace"   # issue 41's visibility-planned assembly render (PR 46's outputs commit)
SIMW = "7820f96"   # PR 42's branch (simulation wave), head on 2026-12-12
MAIN = "09c3963"   # main on 2026-12-12

ASSETS = {
    "exploded": (PR46, "design/integrated/out/still_exploded.png"),
    "growth": (MAIN, "design/growth/cad/img/overview.png"),
    "insitu": (MAIN, "design/in-situ/cad/out/coldwall_closeup.png"),
    "growth_sim": (MAIN, "design/in-situ/cad/out/growth_sim.mp4"),
    "atline": (MAIN, "design/mechanical/cad/out/atline_station.png"),
    "mech_anim": (MAIN, "design/mechanical/cad/out/animation.mp4"),
    "robot_cell": (MAIN, "design/robotics/out/cell_overview.png"),
    "control_contact": (MAIN, "control/viz/out/baseline-contact.png"),
    "control_still": (MAIN, "control/viz/out/baseline-still.png"),
    "gas_alarm": (MAIN, "control/viz/out/gas-alarm-still.png"),
    "safety": (MAIN, "design/safety/out/cad/safety_layout_still.png"),
    "closed_loop": (MAIN, "simulation/growth-kinetics/out/closed_loop.png"),
    "kf40": (MAIN, "cad/library/kurt-j-lesker/kf_recon/kf40_joint.gif"),
    "thermal": (SIMW, "simulation/thermal-fea/out/figures/cut_h2ar60_950_bare.png"),
    "cfd": (SIMW, "simulation/cfd/figures/tube_exposure.png"),
    "chem": (SIMW, "simulation/gas-chemistry/out/figures/dose_vs_preheat.png"),
    "xcheck": (SIMW, "simulation/integration/xcheck-thermal-flow-power/out/fig_crosscheck.png"),
    "lu2012": (SIMW, "simulation/forest-mechanics/figures/indent_lu2012.png"),
    "fillmap": (SIMW, "simulation/infiltration/out/fig_fill_map.png"),
    "arrhenius": (SIMW, "simulation/md/runner/out/fig_arrhenius.png"),
    "discrim": (SIMW, "simulation/mesoscale/out/termination/discrimination.png"),
    "mlip": (SIMW, "simulation/mlip/results/benchmark_heatmap.png"),
}

R, S = "Render, not a photo", "Simulation, not validated"
# The 1080p re-film (assembly_1080.py) has no overlays, but its close-ups still keep the subject in the
# area left of where the parts table would be (animate_assembly.py safe(): x 0 to 0.62 W, y 0.11 to
# 0.91 H); wide shots use the whole frame.
ASM1080 = (0.0, 0.10, 0.63, 0.915)
NO_FOOT = (0.0, 0.0, 1.0, 0.925)  # a still without its small-print footer
# Per scene: shots in order. w = share of the scene's length. crop = fraction of the source
# (x0, y0, x1, y1). zoom = (start, end) scale of the push in. tag overrides the scene's tag.
SHOTS = {
    # 1 and 7: part B of the 1080p re-film (the cell); the robot's planned sample path is split
    # between them so no footage repeats
    1: [dict(kind="frame", file="asm1080/b.mp4", t=39.2, w=0.40, zoom=(1.0, 1.15),           # the room
             focus=(0.5, 0.55)),
        dict(kind="clip", file="asm1080/b.mp4", ss=43.0, len=7.3, w=0.60)],  # hotel, balance, growth
    2: [dict(kind="still", src="control_contact", w=0.6, zoom=(1.0, 1.04)),
        dict(kind="still", src="control_still", w=0.4, zoom=(1.0, 1.08), focus=(0.5, 0.45))],
    # 3 and 4: the 1080p re-film of PR 46's steps A8 and A15 (assembly_1080.py; README)
    3: [dict(kind="frame", file="asm1080/a8.mp4", t=4.0, w=0.19, zoom=(1.0, 1.12)),          # the room
        dict(kind="clip", file="asm1080/a15.mp4", ss=11.0, len=3.9, w=0.28, crop=ASM1080),  # see-through
        dict(kind="clip", file="asm1080/a8.mp4", ss=22.0, len=3.5, w=0.20, crop=ASM1080),   # cut open
        dict(kind="frame", file="asm1080/a15.mp4", t=35.3, w=0.33, zoom=(1.0, 1.06),        # the bench
             focus=(0.4, 0.5))],
    4: [dict(kind="still", src="growth", w=0.31, zoom=(1.0, 1.05), focus=(0.55, 0.45), crop=NO_FOOT),
        dict(kind="clip", file="asm1080/a8.mp4", ss=9.6, len=5.2, w=0.36, crop=ASM1080),   # substrate heater
        dict(kind="still", src="growth", w=0.33, zoom=(1.5, 1.7), focus=(0.25, 0.36),      # the five MFCs
             crop=NO_FOOT)],
    5: [dict(kind="still", src="insitu", w=0.6, zoom=(1.0, 1.08), focus=(0.45, 0.5)),
        dict(kind="clip", src="growth_sim", ss=0.0, len=5.0, w=0.4,
             tag="Simulation, illustrative growth curves")],
    6: [dict(kind="still", src="atline", w=0.5, zoom=(1.0, 1.07)),
        dict(kind="clip", src="mech_anim", ss=0.0, len=12.0, w=0.5)],
    7: [dict(kind="clip", file="asm1080/b.mp4", ss=40.3, len=2.2, w=0.2, crop=ASM1080),  # robot set down
        dict(kind="clip", file="asm1080/b.mp4", ss=50.3, len=5.8, w=0.8)],  # load lock, then the test station
    8: [dict(kind="still", src="safety", w=0.55, zoom=(1.0, 1.07)),
        dict(kind="still", src="gas_alarm", w=0.45, zoom=(1.0, 1.06), tag="Simulation")],
    9: [dict(kind="still", src="thermal", w=0.16, zoom=(1.0, 1.05)),
        dict(kind="chart", src="offset", w=0.22),
        dict(kind="chart", src="residence", w=0.40),
        dict(kind="still", src="chem", w=0.22, zoom=(1.0, 1.04))],
    10: [dict(kind="chart", src="cooldown", w=0.62),
         dict(kind="chart", src="runs_per_day", w=0.38)],
    11: [dict(kind="still", src="lu2012", w=0.55, zoom=(1.0, 1.04)),
         dict(kind="still", src="fillmap", w=0.45, zoom=(1.0, 1.04))],
    12: [dict(kind="still", src="arrhenius", w=0.18, zoom=(1.0, 1.03)),
         dict(kind="still", src="discrim", w=0.5, zoom=(1.0, 1.03)),
         dict(kind="still", src="mlip", w=0.32, zoom=(1.0, 1.05))],
    13: [dict(kind="chart", src="fidelity", w=0.6, tag="Check results (PR 57)"),
         dict(kind="gif", src="kf40", w=0.4, tag=R)],
    14: [dict(kind="still", src="exploded", w=0.30, zoom=(1.0, 1.06), tag=R),
         dict(kind="chart", src="modules", w=0.20, tag="From bom/cost.md, 2026-12-11"),
         dict(kind="chart", src="request", w=0.25, tag="From bom/cost.md, 2026-12-11"),
         dict(kind="chart", src="used", w=0.25, tag="From the used-market search (PR 54)")],
    15: [dict(kind="chart", src="gpu_hours")],
    16: [dict(kind="still", src="closed_loop", zoom=(1.0, 1.04))],
    17: [dict(kind="chart", src="request")],
    18: [dict(kind="still", src="robot_cell", zoom=(1.0, 1.08))],
    19: [dict(kind="still", src="atline", zoom=(1.0, 1.08), focus=(0.4, 0.5))],
    20: [dict(kind="chart", src="runs_per_day")],
}


def font(path, px):
    return ImageFont.truetype(path, px)


def canvas(title, tag):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((SIDE + 20, 30), title, font=font(FONT_B, TITLE_PX), fill=INK)
    d.text((SIDE + 20, H - BOT + 16), tag, font=font(FONT_R, TAG_PX), fill=MUTED)
    return im


def fetch(key, work):
    commit, path = ASSETS[key]
    out = Path(work) / "assets" / f"{key}{Path(path).suffix}"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        data = subprocess.run(["git", "-C", str(REPO), "show", f"{commit}:{path}"],
                              check=True, capture_output=True).stdout
        out.write_bytes(data)
    return out


def fit(w, h, bw, bh):
    s = min(bw / w, bh / h)
    return max(2, int(round(w * s / 2)) * 2), max(2, int(round(h * s / 2)) * 2)


def ease(t):
    return t * t * (3 - 2 * t)


def still_frames(img, n, zoom=(1.0, 1.06), focus=(0.5, 0.5), crop=None):
    img = img.convert("RGB")
    if crop:
        x0, y0, x1, y1 = crop
        img = img.crop((int(x0 * img.width), int(y0 * img.height),
                        int(x1 * img.width), int(y1 * img.height)))
    bw, bh = BOX[2] - BOX[0], BOX[3] - BOX[1]
    fw, fh = fit(img.width, img.height, bw, bh)
    # supersample the source so the push in stays sharp
    k = max(1.0, zoom[1] * fw / img.width)
    if k > 1.0:
        img = img.resize((int(img.width * k), int(img.height * k)), Image.LANCZOS)
    for i in range(n):
        z = zoom[0] + (zoom[1] - zoom[0]) * ease(i / max(1, n - 1))
        cw, ch = img.width / z, img.height / z
        cx = focus[0] * img.width
        cy = focus[1] * img.height
        x0 = min(max(cx - cw / 2, 0), img.width - cw)
        y0 = min(max(cy - ch / 2, 0), img.height - ch)
        yield img.resize((fw, fh), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def clip_frames(src, n, ss, length, crop=None):
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height", "-of", "csv=p=0", str(src)],
                           capture_output=True, text=True, check=True).stdout.strip().split(",")
    sw, sh = int(probe[0]), int(probe[1])
    pre = ""
    if crop:
        x0, y0, x1, y1 = crop
        cw, ch = int(sw * (x1 - x0)) // 2 * 2, int(sh * (y1 - y0)) // 2 * 2
        pre = f"crop={cw}:{ch}:{int(sw * x0)}:{int(sh * y0)},"
        sw, sh = cw, ch
    bw, bh = BOX[2] - BOX[0], BOX[3] - BOX[1]
    fw, fh = fit(sw, sh, bw, bh)
    dur = n / FPS
    slow = min(2.0, max(1.0, dur / length))
    vf = f"{pre}setpts={slow:.4f}*PTS,fps={FPS},scale={fw}:{fh}:flags=lanczos"
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss}", "-t", f"{length}", "-i", str(src), "-vf", vf,
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    nf = len(raw) // (fw * fh * 3)
    frames = np.frombuffer(raw[:nf * fw * fh * 3], np.uint8).reshape(nf, fh, fw, 3)
    for i in range(n):
        yield Image.fromarray(frames[min(i, nf - 1)])


def gif_frames(src, n):
    g = Image.open(src)
    frames, durs = [], []
    for i in range(getattr(g, "n_frames", 1)):
        g.seek(i)
        frames.append(g.convert("RGB"))
        durs.append(max(20, g.info.get("duration", 100)) / 1000)
    bw, bh = BOX[2] - BOX[0], BOX[3] - BOX[1]
    fw, fh = fit(frames[0].width, frames[0].height, bw, bh)
    frames = [f.resize((fw, fh), Image.LANCZOS) for f in frames]
    t_ends = np.cumsum(durs)
    period = t_ends[-1]
    for i in range(n):
        t = (i / FPS) % period
        yield frames[int(np.searchsorted(t_ends, t, side="right")) % len(frames)]


def shot_frames(shot, n, work, charts):
    kind = shot["kind"]
    if kind == "chart":
        img = Image.open(Path(charts) / f"{shot['src']}.png")
        return still_frames(img, n, zoom=(1.0, 1.0))
    # "file": made in this run (the 1080p assembly re-film), not fetched from git
    src = Path(work) / shot["file"] if "file" in shot else fetch(shot["src"], work)
    if kind == "still":
        return still_frames(Image.open(src), n, zoom=shot.get("zoom", (1.0, 1.06)),
                            focus=shot.get("focus", (0.5, 0.5)), crop=shot.get("crop"))
    if kind == "clip":
        return clip_frames(src, n, shot["ss"], shot["len"], crop=shot.get("crop"))
    if kind == "frame":
        png = Path(work) / "assets" / f"{shot.get('src', Path(shot.get('file', 'x')).stem)}_{shot['t']:.2f}.png"
        if not png.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{shot['t']}", "-i", str(src),
                            "-frames:v", "1", str(png)], check=True)
        return still_frames(Image.open(png), n, zoom=shot.get("zoom", (1.0, 1.06)),
                            focus=shot.get("focus", (0.5, 0.5)), crop=shot.get("crop"))
    if kind == "gif":
        return gif_frames(src, n)
    raise ValueError(kind)


def render_scene(sc, n_frames, work, charts):
    out = Path(work) / "scenes" / f"scene_{sc['id']:02d}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    shots = SHOTS[sc["id"]]
    ws = np.array([s.get("w", 1.0) for s in shots], float)
    bounds = np.round(np.cumsum(np.r_[0, ws / ws.sum()]) * n_frames).astype(int)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                            "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-threads", "2", str(out)], stdin=subprocess.PIPE)
    bw, bh = BOX[2] - BOX[0], BOX[3] - BOX[1]
    written = 0
    for k, shot in enumerate(shots):
        n = int(bounds[k + 1] - bounds[k])
        base = canvas(sc["title"], shot.get("tag", sc["tag"].split(" / ")[0]))
        for fr in shot_frames(shot, n, work, charts):
            im = base.copy()
            im.paste(fr, (BOX[0] + (bw - fr.width) // 2, BOX[1] + (bh - fr.height) // 2))
            enc.stdin.write(im.tobytes())
            written += 1
    enc.stdin.close()
    enc.wait()
    return sc["id"], written, n_frames


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", default=str(HERE / "script.md"))
    ap.add_argument("--audio", default="work/audio")
    ap.add_argument("--charts", default="work/charts")
    ap.add_argument("--work", default="work")
    ap.add_argument("--out", default="work/video.mp4")
    ap.add_argument("--only", type=int, nargs="*", help="re-render only these scenes")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()

    scenes = parse_script(a.script)
    meta = json.loads((Path(a.audio) / "durations.json").read_text())
    t = 0.0
    starts, frames = {}, {}
    for sc in scenes:
        d = meta[str(sc["id"])]["duration_s"]
        f0, f1 = round(t * FPS), round((t + d) * FPS)
        starts[sc["id"]], frames[sc["id"]] = t, f1 - f0
        t += d
    todo = [sc for sc in scenes if not a.only or sc["id"] in a.only]
    with cf.ProcessPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(render_scene, sc, frames[sc["id"]], a.work, a.charts) for sc in todo]
        for fu in cf.as_completed(futs):
            sid, wr, nf = fu.result()
            print(f"scene {sid:2d}: {wr} frames (planned {nf})", flush=True)

    work = Path(a.work)
    lst = work / "scenes.txt"
    lst.write_text("".join(f"file 'scenes/scene_{sc['id']:02d}.mp4'\n" for sc in scenes))
    alst = work / "audio.txt"
    alst.write_text("".join(f"file '{Path(a.audio).resolve()}/scene_{sc['id']:02d}.wav'\n"
                            for sc in scenes))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(alst),
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000",
                    str(work / "narration.wav")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-i", str(work / "narration.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)

    # chapters: first scene of each `##` section
    lines, seen = [], set()
    for sc in scenes:
        if sc["chapter"] not in seen:
            seen.add(sc["chapter"])
            s = int(starts[sc["id"]])
            lines.append(f"{s // 60}:{s % 60:02d} {sc['chapter']}")
    (work / "chapters.txt").write_text("\n".join(lines) + "\n")
    total = sum(meta[str(sc["id"])]["duration_s"] for sc in scenes)
    print("\n".join(lines))
    print(f"video {a.out}: {total:.1f} s ({int(total // 60)}:{int(total % 60):02d})")


if __name__ == "__main__":
    main()

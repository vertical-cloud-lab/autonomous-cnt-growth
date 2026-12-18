"""Build narrated status v3: script.md beats + Kokoro narration + the clips, figures and cards they name.

    python build_video.py --audio work/audio --cards work/cards --clips work/clips --work work --out work/video.mp4

Every shot is a whole 1920 x 1080 frame that already carries its own title, tool names and REAL, RENDER or
SIMULATED tag (pings A, B and C made them that way), so nothing is drawn over it, cropped or zoomed:

- `clip`: one or more segments of an MP4, played at a speed between `smin` and `smax` so they fill the beat;
  if they still end early, the last frame holds. `min=True` makes the beat at least as long as its segments
  (the build steps play out in full, with a pause in the narration); `min=False` cuts them at the beat's end.
  Ping A's robot clips print their own playback speed on screen, so they always play at 1x.
- `still`: a figure (media/figures-v3/out) or a card (cards.py), held for the beat.

Each beat lasts as long as its narration plus short pauses (or its clip, see `min`); its frames are cut from
the running time, so picture and narration stay within one frame of each other over the whole video. Writes
the video, work/chapters.txt (YouTube chapters from the script's `##` lines), work/timeline.json and
work/contact_sheet.jpg (one frame from the middle of every beat).

Sources: the robot clips (ping A) and build clips (ping B) are the lab's own unlisted uploads, fetched once
into --clips (their MP4s were never committed; see README); the close-up clips and figures (ping C) are read
from this repo at the commit this file is committed with.
"""
import argparse
import concurrent.futures as cf
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image

from narrate import parse_script

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
W, H, FPS, SR = 1920, 1080, 25, 24000
LEAD, GAP, TAIL = 0.35, 0.12, 0.55  # s of quiet before a scene, around beats, after a scene
FIG = "media/figures-v3/out"
CLOSE = "media/figures-v3/growth_closeup/out"


def dl(name, *segs, **kw):
    """Segments of a clip fetched from the lab's channel (ping A or B)."""
    return dict(kind="clip", src=f"dl:{name}", segs=list(segs), **kw)


def closeup(phase):
    # play each growth phase in full and never faster, so its plot finishes drawing; then hold
    return dict(kind="clip", src=f"repo:{CLOSE}/closeup_{phase}.mp4", segs=[(0, None)], smin=0.6, smax=1.0,
                min=True)


def fig(name):
    return dict(kind="still", src=f"repo:{FIG}/{name}.png")


def card(name):
    return dict(kind="still", src=f"card:{name}")


ROBOT = dict(smin=1.0, smax=1.0, min=False)   # ping A prints its own playback speed: keep it true
BUILD = dict(smin=0.85, smax=1.3, min=True)   # ping B: every chosen step plays out

SHOTS = {
    # 1-2: ping A's cell overview, then the base driving a grown forest to the custom indenter
    "overview": dl("overview_cad", (0, None), smin=0.7, smax=1.0, min=False),
    "s2_drive": dl("S2_cad", (27.2, 49.6), **ROBOT),
    # 3-11: ping C's close-up of one run, each phase followed by its figure
    "c1": closeup("1_coupon"), "thermal_cut_950": fig("thermal_cut_950"),
    "c2": closeup("2_heatup"), "offset": fig("offset"),
    "c3": closeup("3_gas"), "preheat_residence": fig("preheat_residence"), "preheat_methane": fig("preheat_methane"),
    "c4": closeup("4_growth"), "md_activation": fig("md_activation"), "infiltration_limit": fig("infiltration_limit"),
    "c5": closeup("5_imaging"), "insitu_height_error": fig("insitu_height_error"),
    "c6": closeup("6_termination"), "termination_discrimination": fig("termination_discrimination"),
    "c7": closeup("7_cooldown"), "cooldown": fig("cooldown"),
    # phase 8: ping C's close-up draws a fork on the robot reaching into the cell, which REQ-704 forbids (IF-02);
    # ping A's S2 shows the likely design instead: the growth module pushes its load-lock tray out to the robot
    "c8": dl("S2_cad", (2.2, 11.0), **ROBOT), "runs_per_day": fig("runs_per_day"),
    "c9": closeup("9_indent"), "indent_lu2012": fig("indent_lu2012"),
    # 12-15: ping A's sequences, CAD render and MuJoCo on one timeline (segment times are clip seconds)
    "s1_cad": dl("S1_cad", (12.4, 22.0), (33.4, 39.4), **ROBOT),
    "s1_mujoco": dl("S1_mujoco", (31.0, None), **ROBOT),
    "s2_pick": dl("S2_cad", (11.2, 15.0), (24.6, 28.6), **ROBOT),
    "s2_place": dl("S2_cad", (49.6, 56.0), (63.0, None), **ROBOT),
    "s2_mujoco": dl("S2_mujoco", (13.4, 27.2), **ROBOT),
    "s3_cad": dl("S3_cad", (53.2, None), **ROBOT),
    "dock_cad": dict(kind="clip", src="dl:dock_cad", segs=[(0, None)], extra=[("dl:dock_mujoco", 0, None)], **ROBOT),
    "checks": dict(kind="clip", src="dl:S3_mujoco", segs=[(7.4, 30.2)], extra=[("dl:S4_mujoco", 0, None)], **ROBOT),
    # 16: ping B's reaction chamber, chosen steps (step times read by step_titles.py; see README)
    "rc_stands": dl("reaction-chamber", (3.62, 15.80), **BUILD),
    "rc_stage": dl("reaction-chamber", (16.0, 22.5), (26.62, 30.3), **BUILD),
    "rc_gaskets": dl("reaction-chamber", (30.5, 43.0), **BUILD),
    "rc_inlet": dl("reaction-chamber", (68.25, 72.3), (79.88, 84.04), **BUILD),
    "rc_coil": dl("reaction-chamber", (90.75, 95.3), **BUILD),
    "rc_gate": dl("reaction-chamber", (111.75, 118.8), **BUILD),
    "rc_furnace": dl("reaction-chamber", (127.25, 133.92), **BUILD),
    "rc_gauges": dl("reaction-chamber", (141.88, 144.92), (148.12, 151.67), **BUILD),
    "rc_leak": dl("reaction-chamber", (164.0, 180.0), smin=0.85, smax=1.0, min=True),
    # 17: short cuts of the other custom pieces
    "b_heater": dl("heater-stage", (32.25, 38.55), **BUILD),
    "b_gas": dl("gas-panel", (22.25, 29.04), **BUILD),
    "b_imaging": dl("imaging-mounts", (74.5, 77.3), (101.12, 105.54), **BUILD),
    "b_atline": dl("atline-indenter", (28.12, 31.54), (39.75, 43.04), (48.62, 51.54), **BUILD),
    "b_probe": dl("insitu-probe", (38.0, 43.92), **BUILD),
    "b_fixtures": dl("robot-fixtures", (27.88, 32.17), **BUILD),
    "b_enclosures": dl("enclosures", (6.5, 12.8), **BUILD),
    # 18-22: figures; 19 and 23-24: cards
    "gas_alarm": fig("gas_alarm"),
    # the forests-per-year card, one more row each beat
    **{f"fpy_{i}": card(f"forests_per_year_{i}") for i in range(1, 7)},
    "closed_loop_vs_grid": fig("closed_loop_vs_grid"),
    "mlip_ranking": fig("mlip_ranking"), "gpu_hours": fig("gpu_hours"),
    "fidelity": fig("fidelity"),
    "modules": fig("modules"), "request": fig("request"), "used": fig("used"),
    "q1": card("q1"), "q2": card("q2"), "q3": card("q3"), "q4": card("q4"), "q5": card("q5"), "q6": card("q6"),
    "feedback": card("feedback"),
}


def resolve(src, a):
    kind, rest = src.split(":", 1)
    if kind == "dl":
        return Path(a.clips) / f"{rest}.mp4"
    if kind == "repo":
        return REPO / rest
    if kind == "card":
        return Path(a.cards) / f"{rest}.png"
    raise ValueError(src)


_DUR = {}


def duration(path):
    if path not in _DUR:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(path)], capture_output=True, text=True, check=True).stdout
        _DUR[path] = float(out.strip())
    return _DUR[path]


def segments(shot, a):
    """[(path, ss, length)] for a clip shot, with open ends resolved."""
    out = []
    for ss, end in shot["segs"]:
        p = resolve(shot["src"], a)
        out.append((p, ss, (end if end is not None else duration(p)) - ss))
    for src, ss, end in shot.get("extra", []):
        p = resolve(src, a)
        out.append((p, ss, (end if end is not None else duration(p)) - ss))
    return out


def plan(scenes, beats_meta, a):
    """Lay every beat on the time line; return a list of beat dicts with start, dur, speech offset."""
    t = 0.0
    rows = []
    for sc in scenes:
        n = len(sc["beats"])
        for k, b in enumerate(sc["beats"]):
            name = f"beat_{sc['id']:02d}_{k:02d}"
            m = beats_meta[name]
            shot = SHOTS[b["key"]]
            pre = LEAD if k == 0 else GAP
            post = TAIL if k == n - 1 else GAP
            dur = pre + m["speech_s"] + post
            speed = 1.0
            if shot["kind"] == "clip":
                seg_len = sum(L for _, _, L in segments(shot, a))
                speed = min(max(seg_len / dur, shot["smin"]), shot["smax"])
                if shot.get("min"):
                    dur = max(dur, seg_len / shot["smax"])
                    speed = min(max(seg_len / dur, shot["smin"]), shot["smax"])
            rows.append(dict(name=name, scene=sc["id"], chapter=sc["chapter"], scene_name=sc["name"], key=b["key"],
                             start=round(t, 4), dur=round(dur, 4), speech_at=round(t + pre, 4),
                             speech_s=m["speech_s"], speed=round(speed, 4), text=b["text"]))
            t += dur
    return rows, t


ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-g", "50", "-bf", "2", "-video_track_timescale", "12800", "-an"]


def render_beat(row, nframes, a):
    out = Path(a.work) / "beats" / f"{row['name']}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    shot = SHOTS[row["key"]]
    if shot["kind"] == "still":
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(resolve(shot["src"], a)),
               "-vf", f"scale={W}:{H}:flags=lanczos,format=yuv420p", "-frames:v", str(nframes), *ENC, str(out)]
    else:
        segs = segments(shot, a)
        cmd = ["ffmpeg", "-v", "error", "-y"]
        for p, ss, L in segs:
            cmd += ["-ss", f"{ss:.3f}", "-t", f"{L:.3f}", "-i", str(p)]
        s = row["speed"]
        parts = [f"[{i}:v]setpts=(PTS-STARTPTS)/{s:.5f},fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1[v{i}]"
                 for i in range(len(segs))]
        joined = "".join(f"[v{i}]" for i in range(len(segs)))
        parts.append(f"{joined}concat=n={len(segs)}:v=1:a=0[vc]")
        parts.append(f"[vc]tpad=stop_mode=clone:stop_duration={row['dur'] + 2:.2f},format=yuv420p[out]")
        cmd += ["-filter_complex", ";".join(parts), "-map", "[out]", "-frames:v", str(nframes), *ENC, str(out)]
    subprocess.run(cmd, check=True)
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                              "stream=nb_read_frames", "-of", "csv=p=0", str(out)],
                             capture_output=True, text=True, check=True).stdout.strip())
    return row["name"], got, nframes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", default=str(HERE / "script.md"))
    ap.add_argument("--audio", default="work/audio")
    ap.add_argument("--cards", default="work/cards")
    ap.add_argument("--clips", default="work/clips")
    ap.add_argument("--work", default="work")
    ap.add_argument("--out", default="work/video.mp4")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--plan-only", action="store_true")
    a = ap.parse_args()

    scenes = parse_script(a.script)
    meta = json.loads((Path(a.audio) / "beats.json").read_text())
    rows, total = plan(scenes, meta, a)
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    # frame boundaries from the running time, so the picture never drifts from the narration
    for r in rows:
        r["f0"], r["f1"] = round(r["start"] * FPS), round((r["start"] + r["dur"]) * FPS)
    (work / "timeline.json").write_text(json.dumps(rows, indent=1))
    holds = []
    for r in rows:
        shot = SHOTS[r["key"]]
        if shot["kind"] == "clip":
            seg_len = sum(L for _, _, L in segments(shot, a))
            hold = r["dur"] - seg_len / r["speed"]
            if hold > 4.0:
                holds.append(f"{r['name']} [{r['key']}] holds its last frame {hold:.1f} s")
    print(f"{len(rows)} beats, {total:.1f} s ({int(total // 60)}:{int(total % 60):02d})")
    print("\n".join(holds) or "no hold over 4 s")
    if a.plan_only:
        return

    with cf.ThreadPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(render_beat, r, r["f1"] - r["f0"], a) for r in rows]
        for fu in cf.as_completed(futs):
            name, got, want = fu.result()
            if got != want:
                raise SystemExit(f"{name}: {got} frames, planned {want}")

    # narration: every beat's speech at its place on the time line
    n = int(round(rows[-1]["f1"] / FPS * SR))
    track = np.zeros(n, np.float32)
    for r in rows:
        sp, _ = sf.read(Path(a.audio) / f"{r['name']}.wav", dtype="float32")
        i = int(round(r["speech_at"] * SR))
        track[i:i + len(sp)] += sp[: max(0, n - i)]
    sf.write(work / "narration_raw.wav", track, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(work / "narration_raw.wav"), "-af",
                    "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", str(work / "narration.wav")], check=True)
    lst = work / "beats.txt"
    lst.write_text("".join(f"file 'beats/{r['name']}.mp4'\n" for r in rows))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i",
                    str(work / "narration.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out], check=True)

    # chapters: the first beat of each `##` section
    lines, seen = [], set()
    for r in rows:
        if r["chapter"] not in seen:
            seen.add(r["chapter"])
            s = int(r["f0"] / FPS)
            lines.append(f"{s // 60}:{s % 60:02d} {r['chapter']}")
    (work / "chapters.txt").write_text("\n".join(lines) + "\n")

    # contact sheet: the middle frame of every beat
    tiles = []
    for r in rows:
        mid = (r["f0"] + r["f1"]) / 2 / FPS
        png = work / "_mid.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{mid:.3f}", "-i", a.out, "-frames:v", "1",
                        "-vf", "scale=384:216", str(png)], check=True)
        tiles.append(Image.open(png).convert("RGB"))
    cols = 8
    sheet = Image.new("RGB", (384 * cols, 216 * ((len(tiles) + cols - 1) // cols)), "white")
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * 384, (i // cols) * 216))
    sheet.save(work / "contact_sheet.jpg", quality=82)
    print("\n".join(lines))
    print(f"video {a.out}: {rows[-1]['f1'] / FPS:.1f} s")


if __name__ == "__main__":
    main()

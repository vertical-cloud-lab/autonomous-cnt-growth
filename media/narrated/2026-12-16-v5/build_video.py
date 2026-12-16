"""Build narrated status v4: script.md beats + Kokoro narration + the clips, figures and cards they name.

    python build_video.py --audio work/audio --cards work/cards --clips work/clips --work work --out work/video.mp4

Every shot is a whole 1920 x 1080 frame that already carries its own title, tool names and REAL, RENDER or
SIMULATED tag, so nothing is drawn over it, cropped or zoomed (a source of another shape would be letterboxed,
never cropped; all of v4's are 1920 x 1080):

- `clip`: one or more segments of an MP4, played at their own speed (1x). If they end before the narration
  does, the last frame holds; `min=True` makes the beat at least as long as its segments (a build step plays
  out in full, with a pause in the narration), `min=False` cuts them at the beat's end. Only the opening
  overview may slow down (to 0.7x), because its camera moves slowly and evenly.
- `still`: a figure from the runs on PR 70 or a card from cards.py, held for the beat; `mind` sets a
  shortest time on screen (each open question stays up at least 6 s).

Why 50 frames a second (Sterling's flicker comment at 4:49 of v3): v3 resampled everything to 25 fps, so ping
A's 15 fps robot clips played with an uneven 2-2-1 frame cadence, and ping A's renders themselves alternated
between two camera framings from frame to frame (check_flicker.py finds both). v4 uses ping F's re-rendered
robot clips, cuts only their steady-camera spans, and outputs 50 fps: the 25 fps build, kit and close-up clips
then show each frame exactly twice, the 15 fps robot clips 3-3-4 times (20 ms of unevenness instead of 40),
and no clip is sped up. check_flicker.py runs on the finished video and must report no flicker event.

Each beat lasts as long as its narration plus short pauses (or its clip, see `min`); its frames are cut from
the running time, so picture and narration stay within one frame of each other over the whole video. Writes
the video, work/chapters.txt (YouTube chapters from the script's `##` lines), work/timeline.json and
work/contact_sheet.jpg (one frame from the middle of every beat).

Sources: `dl:` clips are the lab's own unlisted uploads (pings B, E, F, G and J; their MP4s were not
committed), fetched once by fetch_clips.py; `repo:` files are read from this repository at the commit this
file is committed with; `card:` stills come from cards.py.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image

from narrate import parse_script

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
W, H, FPS, SR = 1920, 1080, 50, 24000
LEAD, GAP, TAIL = 0.35, 0.15, 0.6  # s of quiet before a scene, around beats, after a scene
FIG = "media/figures-v3/out"
CLOSE = "media/figures-v3/growth_closeup/out"
CHT = "simulation/coupled-cht/out/figures"
OPS = "operations/figures/out"
STRAT = "proposal/strategy/out"


def dl(name, *segs, smin=1.0, smax=1.0, min=True, **kw):
    """Segments of a clip fetched from the lab's channel."""
    return dict(kind="clip", src=f"dl:{name}", segs=list(segs), smin=smin, smax=smax, min=min, **kw)


def rclip(path, *segs, min=True, **kw):
    """Segments of a clip committed to this repo."""
    return dict(kind="clip", src=f"repo:{path}", segs=list(segs), smin=1.0, smax=1.0, min=min, **kw)


def closeup(phase):
    # ping C's growth close-up: each phase plays in full at 1x so its plot finishes drawing, then holds
    return rclip(f"{CLOSE}/closeup_{phase}.mp4", (0, None))


def still(path, **kw):
    return dict(kind="still", src=f"repo:{path}", **kw)


def card(name, **kw):
    return dict(kind="still", src=f"card:{name}", **kw)


ROBOT = dict(min=False)  # ping F's robot clips print their own playback speed: always 1x, cut at the beat's end
BUILD = dict(min=True)   # ping B's build clips: every chosen step plays out

SHOTS = {
    # 1: ping F's lab layout, the whole cell (slow, even camera move; may slow to 0.7x)
    # ping F's overview at 1x: its still opening frame holds while the first line starts, its still end holds after
    "lab_overview": dl("lab_overview", (0.0, 1.8, 3.6), (1.8, None), min=False),
    # 2-3: ping G's parts kit, unboxed (segment times from its box titles, read by step_titles.py)
    "kit_open": dl("kit_full", (0.0, 17.0), min=False),
    "kit_growth": dl("kit_full", (55.5, 60.0), (124.5, 129.5), (170.0, 176.0)),
    # the MC250 box holds while its line is spoken; the summary board is one held frame, because its
    # translucent MiR250 cover is drawn in a different depth order every frame (an A-B-A flicker in ping G's render)
    "kit_robot": dl("kit_full", (314.12, 316.0, 2.0), (316.0, 319.6), (365.60, 365.64, 4.0)),
    "kit_total": dl("kit_full", (513.5, 519.5)),
    "marks": dl("kit_marks", (0.0, None), min=False),
    # 4: ping B's reaction chamber, the steps v3 chose (re-read with step_titles.py; same upload)
    "rc_stands": dl("reaction-chamber", (3.62, 15.80), **BUILD),
    "rc_stage": dl("reaction-chamber", (16.0, 22.5), (26.62, 30.3), **BUILD),
    "rc_gaskets": dl("reaction-chamber", (30.5, 43.0), **BUILD),
    "rc_inlet": dl("reaction-chamber", (68.25, 72.3), (79.88, 84.04), **BUILD),
    "rc_coil": dl("reaction-chamber", (90.75, 95.3), **BUILD),
    "rc_gate": dl("reaction-chamber", (111.75, 118.8), **BUILD),
    "rc_furnace": dl("reaction-chamber", (127.25, 133.92), **BUILD),
    "rc_gauges": dl("reaction-chamber", (141.88, 144.92), (148.12, 151.67), **BUILD),
    "rc_leak": dl("reaction-chamber", (164.0, 180.0), **BUILD),
    # 5: ping E's shop programs and harness drawings
    # the cell stand plays through its first sentence and cuts before its 8.0 s view change; the stage post
    # starts as "This heater-stage post..." is spoken and ends before its 6.0 s change (no 0.1 s caption flash)
    "cam_post": dl("cam_FP-07", (0.0, 7.95), extra=[("dl:cam_FP-01", 0.0, 5.95)], min=False),
    "cam_spacer": dl("cam_FP-26", (0.0, None), min=False),
    "harness": dl("harness", (0.0, None), min=False),
    # 6: short cuts of the other custom pieces (ping B)
    "b_heater": dl("heater-stage", (32.25, 38.55), **BUILD),
    "b_gas": dl("gas-panel", (22.25, 29.04), **BUILD),
    "b_imaging": dl("imaging-mounts", (74.5, 77.3), (101.12, 105.54), **BUILD),
    "b_atline": dl("atline-indenter", (28.12, 31.54), (39.75, 43.04), (48.62, 51.54), **BUILD),
    "b_probe": dl("insitu-probe", (38.0, 43.92), **BUILD),
    "b_fixtures": dl("robot-fixtures", (27.88, 32.17), **BUILD),
    "b_enclosures": dl("enclosures", (6.5, 12.8), **BUILD),
    # 7-10: ping F's lab plan and its four robot trips, steady-camera spans only (check_flicker.py)
    "floor_area": still("design/lab-layout/out/floor_area_before_after.png"),
    "s1_cad": dl("lab_S1_cad", (13.7, 21.4), (31.7, 38.8), **ROBOT),
    "s1_mujoco": dl("lab_S1_mujoco", (13.7, 21.4), (31.7, 38.0), **ROBOT),
    "s2_tray": dl("lab_S2_cad", (2.0, 15.0), **ROBOT),
    "s2_seat": dl("lab_S2_cad", (50.8, 61.8), (62.7, 66.9), **ROBOT),
    "s3_cad": dl("lab_S3_cad", (51.4, 60.2), **ROBOT),
    "dock_cad": dl("dock_cad", (0.0, None), **ROBOT),
    "checks": dl("lab_S4_mujoco", (0.0, 18.9), **ROBOT),
    # 11-15: ping C's close-up of one run, each phase followed by its figure (pings C and J)
    "c1": closeup("1_coupon"), "coupon_sizes": still(f"{CHT}/coupon_sizes.png"),
    "c2": closeup("2_heatup"),
    "cht_heatup": dl("cht_heatup", (0.0, 6.0), (17.0, 24.0)),
    "viewport_stress": still(f"{CHT}/viewport_stress.png"),
    "c3": closeup("3_gas"), "chem_preheat": still(f"{CHT}/chem_preheat.png"),
    "inlet_seals": still(f"{CHT}/inlet_seals.png"),
    "c4": closeup("4_growth"),
    "c5": closeup("5_imaging"), "insitu_height_error": still(f"{FIG}/insitu_height_error.png"),
    "c6": closeup("6_termination"), "termination_discrimination": still(f"{FIG}/termination_discrimination.png"),
    "c7": closeup("7_cooldown"),
    "c9": closeup("9_indent"), "indent_lu2012": still(f"{FIG}/indent_lu2012.png"),
    # 16-18: ping I's coupons and evaporator, ping F-metrology's thickness station
    "evap_load": rclip("design/substrate/cad/out/clip/evaporator_concept.mp4", (0.0, 20.0), min=False),
    "evap_dep": rclip("design/substrate/cad/out/clip/evaporator_concept.mp4", (20.0, 37.0), min=False),
    "evap_cost": card("evap_cost"),
    "coupon_count": still("design/substrate/figs/out/coupon_count.png"),
    "metro_price": still("metrology/figures/precision_vs_price.png"),
    "metro_station": still("metrology/figures/station.png"),
    # 19-21: ping H's operations model
    **{f"fpy_{i}": still(f"{OPS}/cards/forests_per_year_{i}.png") for i in range(1, 10)},
    "typical_week": rclip(f"{OPS}/typical_week.mp4", (0.0, 9.0), (17.0, None)),
    "hotel_footprint": still(f"{OPS}/hotel_footprint.png"),
    "cost_breakdown": still(f"{OPS}/cost_breakdown.png"),
    # 22-23: models
    "mlip_why": card("mlip_why"),
    "mlip_ranking": still(f"{FIG}/mlip_ranking.png"), "md_activation": still(f"{FIG}/md_activation.png"),
    "gpu_hours": still(f"{FIG}/gpu_hours.png"),
    "closed_loop_vs_grid": still(f"{FIG}/closed_loop_vs_grid.png"),
    # 24: the digital twin's year against a hand-run furnace (issue 72, preliminary; cards from twin_numbers.json)
    "twin_1": card("twin_1"), "twin_3": card("twin_3"), "twin_2": card("twin_2"),
    # 25-27: cost and the proposal (cards from bom/cost.md; ping K's strategy figures)
    "cost_parts": card("cost_parts"), "cost_request": card("cost_request"),
    "indenter_cost": still(f"{STRAT}/indenter_cost.png"),
    "divisions_card": still(f"{STRAT}/divisions_card.png"),
    "setup_gantt": still(f"{STRAT}/setup_gantt.png"),
    # 28-29: the open questions, each at least 6 s on screen, and how to comment
    **{f"q{i}": card(f"q{i}", mind=6.0) for i in range(1, 12)},
    "feedback": card("feedback", mind=8.0),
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
    """[(path, ss, length, hold)] for a clip shot, with open ends resolved.

    A segment is (start, end) or (start, end, hold): hold is how long its last frame stays on screen
    before the next segment starts (a still of a steady frame, used where the clip itself flickers)."""
    out = []
    for ss, end, *hold in shot["segs"]:
        p = resolve(shot["src"], a)
        out.append((p, ss, (end if end is not None else duration(p)) - ss, hold[0] if hold else 0.0))
    for src, ss, end, *hold in shot.get("extra", []):
        p = resolve(src, a)
        out.append((p, ss, (end if end is not None else duration(p)) - ss, hold[0] if hold else 0.0))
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
                seg_len = sum(L + h for _, _, L, h in segments(shot, a))
                speed = min(max(seg_len / dur, shot["smin"]), shot["smax"])
                if shot.get("min"):
                    dur = max(dur, seg_len / speed)
            dur = max(dur, shot.get("mind", 0.0))
            rows.append(dict(name=name, scene=sc["id"], chapter=sc["chapter"], scene_name=sc["name"], key=b["key"],
                             start=round(t, 4), dur=round(dur, 4), speech_at=round(t + pre, 4),
                             speech_s=m["speech_s"], speed=round(speed, 4), text=b["text"]))
            t += dur
    return rows, t


ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-g", str(2 * FPS), "-bf", "2", "-video_track_timescale", "12800", "-an"]
FIT = f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:white"


def render_beat(row, nframes, a):
    out = Path(a.work) / "beats" / f"{row['name']}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    shot = SHOTS[row["key"]]
    if shot["kind"] == "still":
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(resolve(shot["src"], a)),
               "-vf", f"{FIT},setsar=1,format=yuv420p", "-frames:v", str(nframes), *ENC, str(out)]
    else:
        segs = segments(shot, a)
        cmd = ["ffmpeg", "-v", "error", "-y"]
        for p, ss, L, _ in segs:
            cmd += ["-ss", f"{ss:.3f}", "-t", f"{L:.3f}", "-i", str(p)]
        s = row["speed"]
        # each source frame is held for a whole number of output frames (nearest-frame mapping, no blending);
        # a segment with a hold keeps its last frame on screen that long (tpad clones it)
        parts = [f"[{i}:v]setpts=(PTS-STARTPTS)/{s:.5f},fps={FPS},{FIT},setsar=1"
                 + (f",tpad=stop_mode=clone:stop_duration={h:.3f}" if h > 0 else "") + f"[v{i}]"
                 for i, (_, _, _, h) in enumerate(segs)]
        joined = "".join(f"[v{i}]" for i in range(len(segs)))
        parts.append(f"{joined}concat=n={len(segs)}:v=1:a=0[vc]")
        parts.append(f"[vc]tpad=stop_mode=clone:stop_duration={row['dur'] + 2:.2f},format=yuv420p[out]")
        cmd += ["-filter_complex", ";".join(parts), "-map", "[out]", "-frames:v", str(nframes), *ENC, str(out)]
    # skip the encode when this exact command already made this beat from the same input files
    inputs = [cmd[i + 1] for i, c in enumerate(cmd[:-1]) if c == "-i"]
    key = hashlib.sha256(json.dumps([cmd, [(c, Path(c).stat().st_size, Path(c).stat().st_mtime_ns)
                                           for c in inputs]]).encode()).hexdigest()
    stamp = out.with_suffix(".key")
    if not (out.exists() and stamp.exists() and stamp.read_text() == key):
        stamp.unlink(missing_ok=True)
        subprocess.run(cmd, check=True)
        stamp.write_text(key)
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
    missing = sorted({b["key"] for sc in scenes for b in sc["beats"]} - set(SHOTS))
    if missing:
        raise SystemExit(f"no shot for {missing}")
    rows, total = plan(scenes, meta, a)
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    # frame boundaries from the running time, so the picture never drifts from the narration. Each beat ends
    # where the next one starts: rounding start and end separately let two v4 beats overlap by a frame, so the
    # beat files held 2 frames more than the time line and the picture ran up to 40 ms behind the speech
    for r in rows:
        r["f0"] = round(r["start"] * FPS)
    for r, nxt in zip(rows, rows[1:]):
        r["f1"] = nxt["f0"]
    rows[-1]["f1"] = round(total * FPS)
    (work / "timeline.json").write_text(json.dumps(rows, indent=1))
    holds = []
    for r in rows:
        shot = SHOTS[r["key"]]
        if shot["kind"] == "clip":
            seg_len = sum(L + h for _, _, L, h in segments(shot, a))
            hold = r["dur"] - seg_len / r["speed"]
            if hold > 3.0:
                holds.append(f"{r['name']} [{r['key']}] holds its last frame {hold:.1f} s")
    print(f"{len(rows)} beats, {total:.1f} s ({int(total // 60)}:{int(total % 60):02d})")
    print("\n".join(holds) or "no hold over 3 s")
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
    # the narration is padded and the cut is set to the planned length: -shortest dropped the last video frame
    # (the muxer ends at the audio's last packet), so v4's first complete cut had 53,893 of 53,894 frames
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i",
                    str(work / "narration.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "apad",
                    "-c:a", "aac", "-b:a", "192k", "-t", f"{rows[-1]['f1'] / FPS:.3f}", "-movflags", "+faststart",
                    a.out], check=True)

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

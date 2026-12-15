#!/usr/bin/env python3
"""Cut the per-note clips for the v5 re-cut (issue 84, child 2) from ping B's chamber build clip.

Reads the clip's steps.json, which records the frame each step starts on (`step_starts`, 25 fps), and cuts:

    1:58  supports       steps 1-7 (V-groove stands, locator posts and jack screws, the cross, the locator set),
                         39 (the quartz tube centered in its coupling) and 41-43 (the spring hold-down)
    2:15  cooling water  steps 23-26 (one-tube coil, the chiller on the floor, adapters and flow switch, hoses)
    2:21  gate valve     steps 31-34 (the valve rest, the valve on it, the claws, the rest out)
    4:26  site checklist two stills: out/site_plan.png (the lab plan with what Facilities must confirm), 8 s,
                         then out/site_checklist.png (open items per section), 6 s

It writes the MP4s to out/clips/ (not committed; they go up as unlisted uploads) and out/clips.json (committed):
each clip's steps, segments in the source clip, length and sha256, plus every step's start and end time, so the
v5 build script can cut the chamber beats from the new upload.

    python design/v4-mechanical-fixes/cut_clips.py          # after the chamber clip's full render
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC_DIR = ROOT / "design" / "build-animations" / "out" / "reaction-chamber"
OUT = HERE / "out"

CLIPS = [
    dict(key="v5_1m58_supports", note="1:58", steps=[(1, 7), (39, 39), (41, 43)],
         replaces="rc_gaskets, v4 1:49.6 to 2:02.1"),
    dict(key="v5_2m15_cooling", note="2:15", steps=[(23, 26)], replaces="rc_coil, v4 2:10.3 to 2:14.8"),
    dict(key="v5_2m21_gate", note="2:21", steps=[(31, 34)], replaces="rc_gate, v4 2:14.8 to 2:21.9"),
]
# v5's chamber beats (the SHOTS keys of media/narrated/2026-12-13-v4/build_video.py), as steps of the new clip;
# two keys are new: rc_supports (1:58) and rc_holddown (1:58, the bellows' pull)
BEATS = [
    ("rc_stands", [(1, 3)], "the stands, now with a V-groove"),
    ("rc_supports", [(4, 7)], "new for 1:58: locator posts and jack screws, the cross in its V-grooves, the locator set"),
    ("rc_stage", [(8, 9)], ""),
    ("rc_gaskets", [(11, 13)], ""),
    ("rc_inlet", [(19, 19), (21, 21)], ""),
    ("rc_coil", [(23, 26)], "2:15: one-tube coil, chiller on the floor, flow switch, hoses"),
    ("rc_gate", [(31, 34)], "2:21: the valve rest carries the valve while the claws go on"),
    ("rc_furnace", [(37, 39)], "the tube centered in its coupling"),
    ("rc_holddown", [(41, 43)], "new for 1:58: the spring hold-down on the inlet stand"),
    ("rc_gauges", [(44, 45)], ""),
    ("rc_leak", [(52, 52)], ""),
]
STILL = dict(key="v5_4m26_site", note="4:26", stills=[("out/site_plan.png", 8.0), ("out/site_checklist.png", 6.0)],
             replaces="floor_area, v4 4:22.1 to 4:47.2")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def title_change(src: Path, t0: float, fps: int) -> float | None:
    """First time after t0 + 0.5 s at which the title band (top 170 px) changes: the closing orbit's title."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", f"{t0:.3f}", "-i", str(src), "-vf",
                        "crop=1920:170:0:0,select='gt(scene,0.02)',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True)
    for m in re.finditer(r"pts_time:([0-9.]+)", r.stderr):
        t = float(m.group(1))
        if t > 0.5:
            return round(round((t0 + t) * fps) / fps, 2)
    return None


def main() -> None:
    meta = json.loads((SRC_DIR / "steps.json").read_text())
    fps, frames = meta["fps"], meta["frames"]
    starts = meta["step_starts"]
    src = SRC_DIR / "reaction-chamber.mp4"
    # each step runs from its start frame to the next step's start; the last one to the closing orbit's title
    last = starts[-1]["frame"] / fps
    orbit_s = title_change(src, last, fps) or round(frames / fps, 2)
    bounds = {}
    for i, s in enumerate(starts):
        end_s = round(starts[i + 1]["frame"] / fps, 2) if i + 1 < len(starts) else orbit_s
        bounds[s["step"]] = dict(title=s["title"], start_s=round(s["frame"] / fps, 2), end_s=end_s)
    (OUT / "clips").mkdir(parents=True, exist_ok=True)
    rows = []
    for c in CLIPS:
        segs = [(bounds[a]["start_s"], bounds[b]["end_s"]) for a, b in c["steps"]]
        dst = OUT / "clips" / f"{c['key']}.mp4"
        inputs, filt = [], []
        for k, (t0, t1) in enumerate(segs):
            inputs += ["-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", str(src)]
            filt.append(f"[{k}:v]setpts=PTS-STARTPTS[v{k}]")
        filt.append("".join(f"[v{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[out]")
        ffmpeg(*inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-c:v", "libx264", "-preset", "slow",
               "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps), "-movflags", "+faststart", str(dst))
        rows.append(dict(key=c["key"], note=c["note"], replaces=c["replaces"],
                         steps=[f"{a}-{b}" if a != b else f"{a}" for a, b in c["steps"]],
                         titles=[bounds[n]["title"] for a, b in c["steps"] for n in range(a, b + 1)],
                         segments_s=segs, seconds=round(sum(t1 - t0 for t0, t1 in segs), 2),
                         file=f"out/clips/{dst.name}", sha256=sha256(dst)))
    dst = OUT / "clips" / f"{STILL['key']}.mp4"
    inputs, filt = [], []
    for k, (still, secs) in enumerate(STILL["stills"]):
        inputs += ["-loop", "1", "-framerate", str(fps), "-t", f"{secs}", "-i", str(HERE / still)]
        filt.append(f"[{k}:v]scale=1920:1080,setsar=1,format=yuv420p[v{k}]")
    n = len(STILL["stills"])
    filt.append("".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0[out]")
    ffmpeg(*inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-c:v", "libx264", "-preset", "slow",
           "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps), "-movflags", "+faststart", str(dst))
    rows.append(dict(key=STILL["key"], note=STILL["note"], replaces=STILL["replaces"],
                     stills=[dict(file=f, seconds=t) for f, t in STILL["stills"]],
                     seconds=round(sum(t for _, t in STILL["stills"]), 2), file=f"out/clips/{dst.name}",
                     sha256=sha256(dst)))
    shots = {}
    for key, spans, why in BEATS:
        shots[key] = dict(segments_s=[(bounds[a]["start_s"], bounds[b]["end_s"]) for a, b in spans],
                          steps=[f"{a}-{b}" if a != b else f"{a}" for a, b in spans], why=why)
    shots["rc_orbit"] = dict(segments_s=[(orbit_s, round(frames / fps, 2))], steps=["closing orbit"],
                             why="the finished chamber, new supports and hold-down included")
    res = dict(source=dict(clip="design/build-animations/out/reaction-chamber/reaction-chamber.mp4",
                           sha256=sha256(src), fps=fps, frames=frames, seconds=round(frames / fps, 2),
                           orbit_start_s=orbit_s),
               clips=rows, v5_shots=shots, steps=bounds)
    def label(steps):
        if steps == ["closing orbit"]:
            return "closing orbit"
        return ("step " if len(steps) == 1 and "-" not in steps[0] else "steps ") + ", ".join(steps)
    lines = [f'    "{k}": dl("reaction-chamber", {", ".join(f"({a}, {b})" for a, b in v["segments_s"])}, **BUILD),'
             f'  # {label(v["steps"])}{": " + v["why"] if v["why"] else ""}' for k, v in shots.items()]
    (OUT / "v5_shots.txt").write_text("\n".join(lines) + "\n")
    (OUT / "clips.json").write_text(json.dumps(res, indent=1))
    for r in rows:
        print(f"{r['key']:20s} {r['seconds']:6.2f} s  replaces {r['replaces']}")


if __name__ == "__main__":
    main()

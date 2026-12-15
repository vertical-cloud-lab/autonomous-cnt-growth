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

Fast camera moves: where check_flicker.py (the v4 cut's flicker check) fails a cut clip, the failure is the frame
posts juddering through a long camera move (they shift more than their own width per frame). The camera move
around each failing event (the run of frames whose picture band changes by more than MOVE gray levels per frame)
is replaced by a DISSOLVE-second dissolve in the cut clip, and is left out of the v5 shot list's segments; both
are recorded in clips.json. The full chamber clip itself is unchanged.

    python design/v4-mechanical-fixes/cut_clips.py          # after the chamber clip's full render (needs numpy,
                                                            # for check_flicker.py)
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC_DIR = ROOT / "design" / "build-animations" / "out" / "reaction-chamber"
OUT = HERE / "out"
FLICKER = ROOT / "media" / "narrated" / "2026-12-13-v4" / "check_flicker.py"
MOVE = 2.0        # gray levels per frame (picture band at 192 x 108): above this the camera is moving
DISSOLVE = 0.6    # s: replaces a camera move that fails the flicker check, in the cut clips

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


def speeds(path: Path) -> list[float]:
    """Mean change of the picture band (title and footer bands left out) at 192 x 108, in gray levels; entry i is
    the change from frame i to frame i + 1."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf",
                        "scale=192:108,format=gray,crop=192:74:0:17,tblend=all_mode=difference,signalstats,"
                        "metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"],
                       capture_output=True, text=True, check=True)
    return [float(v) for v in re.findall(r"YAVG=([0-9.]+)", r.stdout)]


def flicker(path: Path) -> dict:
    """check_flicker.py's result for a video (its JSON: events, fails)."""
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "flicker.json"
        subprocess.run([sys.executable, str(FLICKER), str(path), "--out", str(out)], capture_output=True)
        return json.loads(out.read_text())


def judder_moves(path: Path, fps: int) -> tuple[list[tuple[int, int]], int]:
    """The camera moves in which check_flicker.py fails, as (last steady frame before, first steady frame after),
    and the video's frame count."""
    sp = speeds(path)
    spans = []
    for ev in flicker(path)["fails"]:
        a, b = round(ev["t0"] * fps), round(ev["t1"] * fps)
        while a > 0 and sp[a - 1] > MOVE:
            a -= 1
        while b < len(sp) and sp[b] > MOVE:
            b += 1
        if spans and a <= spans[-1][1]:
            spans[-1] = (spans[-1][0], max(b, spans[-1][1]))
        else:
            spans.append((a, b))
    return spans, len(sp) + 1


def bridge(src: Path, dst: Path, spans: list[tuple[int, int]], fps: int, frames: int) -> float:
    """Copy src to dst with frames a+1 .. b-1 of each span cut and a DISSOLVE-second dissolve across the cut.
    Returns dst's length in seconds."""
    pieces, s = [], 0
    for a, b in spans:
        pieces.append((s, a + 1))
        s = b
    pieces.append((s, frames))
    filt = [f"[0:v]split={len(pieces)}" + "".join(f"[s{k}]" for k in range(len(pieces)))]
    for k, (f0, f1) in enumerate(pieces):
        filt.append(f"[s{k}]trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS[p{k}]")
    cur, length = "p0", (pieces[0][1] - pieces[0][0]) / fps
    for k in range(1, len(pieces)):
        filt.append(f"[{cur}][p{k}]xfade=transition=fade:duration={DISSOLVE}:offset={length - DISSOLVE:.3f}[x{k}]")
        cur, length = f"x{k}", length + (pieces[k][1] - pieces[k][0]) / fps - DISSOLVE
    ffmpeg("-i", str(src), "-filter_complex", ";".join(filt), "-map", f"[{cur}]", "-c:v", "libx264", "-preset", "slow",
           "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps), "-movflags", "+faststart", str(dst))
    return round(length, 2)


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
        plain = dst.with_suffix(".plain.mp4")
        ffmpeg(*inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-c:v", "libx264", "-preset", "slow",
               "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps), "-movflags", "+faststart", str(plain))
        moves, n_frames = judder_moves(plain, fps)
        seconds = round(n_frames / fps, 2)

        def src_time(t):     # a time in the cut clip, as a time in the chamber clip
            for t0, t1 in segs:
                if t <= t1 - t0 + 1e-6:
                    return round(t0 + t, 2)
                t -= t1 - t0
            return round(segs[-1][1], 2)
        bridged = []
        if moves:
            seconds = bridge(plain, dst, moves, fps, n_frames)
            plain.unlink()
            bridged = [dict(cut_s=(round(a / fps, 2), round(b / fps, 2)),
                            source_s=(src_time(a / fps), src_time(b / fps)), dissolve_s=DISSOLVE) for a, b in moves]
        else:
            plain.replace(dst)
        fl = flicker(dst)
        rows.append(dict(key=c["key"], note=c["note"], replaces=c["replaces"],
                         steps=[f"{a}-{b}" if a != b else f"{a}" for a, b in c["steps"]],
                         titles=[bounds[n]["title"] for a, b in c["steps"] for n in range(a, b + 1)],
                         segments_s=segs, bridged_moves=bridged, seconds=seconds,
                         flicker=dict(events=len(fl["events"]), fails=len(fl["fails"])),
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
    # the full clip's camera moves that fail the flicker check, left out of the v5 shots' segments
    full_moves = [(round(a / fps, 2), round(b / fps, 2)) for a, b in judder_moves(src, fps)[0]]

    def skip(segs):
        out, skipped = [], []
        for t0, t1 in segs:
            for ma, mb in full_moves:
                if ma < t1 and mb > t0:
                    skipped.append((max(ma, t0), min(mb, t1)))
                    if ma - t0 >= 0.5:
                        out.append((t0, ma))
                    t0 = max(t0, mb)
            if t1 - t0 >= 0.5:
                out.append((t0, t1))
        return out, skipped
    shots = {}
    for key, spans, why in BEATS:
        segs, skipped = skip([(bounds[a]["start_s"], bounds[b]["end_s"]) for a, b in spans])
        shots[key] = dict(segments_s=segs, skipped_moves_s=skipped,
                          steps=[f"{a}-{b}" if a != b else f"{a}" for a, b in spans], why=why)
    segs, skipped = skip([(orbit_s, round(frames / fps, 2))])
    shots["rc_orbit"] = dict(segments_s=segs, skipped_moves_s=skipped, steps=["closing orbit"],
                             why="the finished chamber, new supports and hold-down included")
    res = dict(source=dict(clip="design/build-animations/out/reaction-chamber/reaction-chamber.mp4",
                           sha256=sha256(src), fps=fps, frames=frames, seconds=round(frames / fps, 2),
                           orbit_start_s=orbit_s, judder_moves_s=full_moves),
               clips=rows, v5_shots=shots, steps=bounds)
    def label(steps):
        if steps == ["closing orbit"]:
            return "closing orbit"
        return ("step " if len(steps) == 1 and "-" not in steps[0] else "steps ") + ", ".join(steps)
    def skipped(v):
        return ("; skips the camera move at " + ", ".join(f"{a}-{b} s" for a, b in v["skipped_moves_s"])
                if v["skipped_moves_s"] else "")
    lines = [f'    "{k}": dl("reaction-chamber", {", ".join(f"({a}, {b})" for a, b in v["segments_s"])}, **BUILD),'
             f'  # {label(v["steps"])}{": " + v["why"] if v["why"] else ""}{skipped(v)}' for k, v in shots.items()]
    (OUT / "v5_shots.txt").write_text("\n".join(lines) + "\n")
    (OUT / "clips.json").write_text(json.dumps(res, indent=1))
    for r in rows:
        fl = r.get("flicker")
        extra = (f"  flicker fails {fl['fails']}" if fl else "") + (
            f"  {len(r['bridged_moves'])} camera move(s) dissolved" if r.get("bridged_moves") else "")
        print(f"{r['key']:20s} {r['seconds']:6.2f} s  replaces {r['replaces']}{extra}")
    print("full clip: camera moves that fail the flicker check:", full_moves or "none")


if __name__ == "__main__":
    main()

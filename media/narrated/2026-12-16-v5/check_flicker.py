"""Find flicker and uneven frame cadence in a video: the check every v4 cut must pass.

    python check_flicker.py VIDEO.mp4 [--timeline work/timeline.json] [--out work/flicker.json] [--from S --to S]

Sterling saw "annoying flickering" at 4:49 of v3 and in other places. Flicker here means a patch of the picture
that changes to something else for a frame or two and then changes back: the A-B-A pattern of a label that
jumps between two places on alternate frames. The check decodes the video at 480 x 270 gray, splits each frame
into 15 x 15 px blocks (60 x 60 px at full size), and flags a block at frame t when it differs from both
neighbors (t-1 and t+1) by more than --thresh gray levels on average while t-1 and t+1 agree with each other
(their difference is under a third of either). Smooth motion, cuts and fades don't fire: in smooth motion t+1
moves on from t-1 instead of coming back, and a cut changes once and stays.

Held frames are collapsed first (see scan), so the test sees the distinct pictures whatever the output rate. It
also reports the cadence: how many output frames each moving picture is held (a 15 fps clip at 25 fps holds
2-2-1, unevenly; at 50 fps, 3-3-4; a 25 fps clip at 50 fps, exactly 2).

An event under --min-blocks (default 5 blocks, about a 300 x 60 px patch) is reported as "small": in the
build clips these are nuts and screws flying in fast, which differ from both neighbors because they moved,
not because they flickered (checked by eye on the reaction chamber clip at 0:40.56). With --timeline
(build_video.py's), each event is named by the beat and shot it falls in. Exit 1 if any event fails.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

W, H, B = 480, 270, 15


def frames(path, t0=None, t1=None):
    cmd = ["ffmpeg", "-v", "error"]
    if t0 is not None:
        cmd += ["-ss", f"{t0:.3f}"]
    cmd += ["-i", str(path)]
    if t1 is not None:
        cmd += ["-t", f"{t1 - (t0 or 0):.3f}"]
    cmd += ["-vf", f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(H, W).astype(np.int16)
    p.wait()


def blockmean(d):
    return d.reshape(H // B, B, W // B, B).mean(axis=(1, 3))


def fps_of(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=avg_frame_rate", "-of", "csv=p=0", str(path)], capture_output=True, text=True,
                         check=True).stdout.strip()
    a, b = out.split("/")
    return float(a) / float(b)


def scan(path, thresh=6.0, t0=None, t1=None):
    """A-B-A test on the distinct pictures, so it works at any output rate.

    A frame that repeats the last distinct picture (mean change under 0.35 gray levels and no block over 2) is a
    held frame, not a new picture; the middle picture of an A-B-A must last at most 0.1 s (a card held for seconds
    between two similar cards is not flicker): v4 outputs 50 fps, so a 25 fps clip shows each picture twice and a label that
    alternated A-B-A at 25 fps would read A-A-B-B-A-A here. Collapsing the repeats first finds it either way.
    The hold lengths of the distinct pictures in moving stretches are the cadence (2-2-2 is even; 2-2-1 is not).
    """
    fps = fps_of(path)
    off = t0 or 0.0
    uniq = []          # (frame index, picture) of the last three distinct pictures
    events, holds = [], {}
    run, i, moving = 0, -1, 0
    for i, f in enumerate(frames(path, t0, t1)):
        if uniq:
            d = np.abs(f - uniq[-1][1])
            if d.mean() < 0.35 and blockmean(d).max() < 2.0:
                run += 1
                continue
            if d.mean() > 0.5:
                moving += 1
                holds[run + 1] = holds.get(run + 1, 0) + 1
        run = 0
        uniq.append((i, f))
        if len(uniq) > 3:
            uniq.pop(0)
        # flicker shows its odd picture briefly: the middle one must last at most 0.1 s, or a card held for
        # seconds between two similar cards would count
        if len(uniq) == 3 and uniq[2][0] - uniq[1][0] <= max(1, round(0.1 * fps)):
            (_, u0), (k1, u1), (_, u2) = uniq
            a = blockmean(np.abs(u1 - u0))
            b = blockmean(np.abs(u2 - u1))
            c = blockmean(np.abs(u2 - u0))
            flick = (a > thresh) & (b > thresh) & (c < np.minimum(a, b) / 3)
            nb = int(flick.sum())
            if nb:
                events.append(dict(t=round(off + k1 / fps, 3), frame=k1, blocks=nb,
                                   peak=round(float(np.max(np.minimum(a, b)[flick])), 1)))
    return dict(fps=fps, frames=i + 1, moving=moving, holds=dict(sorted(holds.items())), events=events)


def group(events, gap=0.5):
    out = []
    for e in events:
        if out and e["t"] - out[-1]["t1"] <= gap:
            out[-1]["t1"] = e["t"]
            out[-1]["n"] += 1
            out[-1]["blocks"] = max(out[-1]["blocks"], e["blocks"])
        else:
            out.append(dict(t0=e["t"], t1=e["t"], n=1, blocks=e["blocks"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--timeline")
    ap.add_argument("--out")
    ap.add_argument("--thresh", type=float, default=6.0)
    ap.add_argument("--from", dest="t0", type=float)
    ap.add_argument("--to", dest="t1", type=float)
    ap.add_argument("--min-blocks", type=int, default=5,
                    help="an event fails the check from this many blocks up; smaller ones are fast small parts")
    a = ap.parse_args()
    r = scan(a.video, a.thresh, a.t0, a.t1)
    groups = group(r["events"])
    rows = json.loads(Path(a.timeline).read_text()) if a.timeline else []

    def where(t):
        for b in rows:
            if b["start"] <= t < b["start"] + b["dur"]:
                return f"{b['name']} [{b['key']}]"
        return ""
    mm = lambda s: f"{int(s // 60)}:{s % 60:05.2f}"
    fails = [g for g in groups if g["blocks"] >= a.min_blocks]
    print(f"{a.video}: {r['frames']} frames at {r['fps']:g} fps; {len(r['events'])} A-B-A pictures in {len(groups)} "
          f"events, {len(fails)} of them {a.min_blocks} blocks or more (fail); moving pictures held for n frames: "
          f"{r['holds']}")
    for g in groups:
        flag = "FAIL" if g["blocks"] >= a.min_blocks else "small"
        print(f"  {mm(g['t0'])}-{mm(g['t1'])}  {g['n']:4d} pictures, up to {g['blocks']:3d} blocks  {flag}  {where(g['t0'])}")
    if a.out:
        Path(a.out).write_text(json.dumps(dict(video=str(a.video), fps=r["fps"], frames=r["frames"], moving=r["moving"],
                                               holds=r["holds"], thresh=a.thresh, min_blocks=a.min_blocks,
                                               events=groups, fails=fails), indent=1))
    raise SystemExit(1 if fails else 0)


if __name__ == "__main__":
    main()

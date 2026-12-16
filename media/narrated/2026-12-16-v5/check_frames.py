"""Check every frame of a v4 cut, then make the sheets a person checks by eye.

    python check_frames.py work/video.mp4 --timeline work/timeline.json --out work/frames

Every frame (decoded at 480 x 270 gray, like check_flicker.py) is tested for:

- the size and count: the stream is 1920 x 1080 and has exactly the frames the timeline plans;
- black or blank frames: a mean under 8 gray levels, or almost no detail (standard deviation under 2) anywhere
  but a planned card, which is mostly white with text;
- frozen stretches: a picture held longer than the beat that holds it allows (a clip shot may hold its last frame
  only as long as build_video.py planned; a still holds for its whole beat by design);
- the narration: the audio stream is as long as the picture, within one frame.

Then, for the eye: the first, middle and last frame of every beat at 384 x 216, eight beats to a row, written
as sheets of 24 beats (`beats_1.jpg`, ...), each tile labeled with its time and shot. A cut's first and last
frames are where a stale frame, a caption flash or a cropped title would show. Exit 1 if any test fails.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W, H = 480, 270


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_type,width,height,avg_frame_rate,duration,nb_frames", "-of", "json",
                          str(path)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)["streams"]


def frames(path):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H}:flags=area,format=gray",
           "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(H, W).astype(np.int16)
    p.wait()


def grab(path, t, size=(384, 216), end=None, fps=50.0):
    """One frame at time t, by seeking (never select=eq(n,...), which decodes from the start every time).

    A seek to the very last frame can land past the stream's end and return nothing, so t is kept two frames
    inside `end` and, if a frame still does not come back, stepped back one frame at a time (at most ten)."""
    need = size[0] * size[1] * 3
    if end is not None:
        t = min(t, end - 2 / fps)
    for k in range(10):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t - k / fps):.3f}", "-i", str(path),
                              "-frames:v", "1", "-vf", f"scale={size[0]}:{size[1]}", "-f", "rawvideo",
                              "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        if len(raw) >= need:
            return Image.frombytes("RGB", size, raw[:need])
    raise RuntimeError(f"no frame near {t:.3f} s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--out", default="work/frames")
    ap.add_argument("--fps", type=float, default=50.0)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = json.loads(Path(a.timeline).read_text())
    fails, notes = [], []
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))

    streams = probe(a.video)
    v = next(s for s in streams if s["codec_type"] == "video")
    au = next((s for s in streams if s["codec_type"] == "audio"), None)
    want = rows[-1]["f1"]
    if (int(v["width"]), int(v["height"])) != (1920, 1080):
        fails.append(f"picture is {v['width']} x {v['height']}, not 1920 x 1080")
    vdur = float(v.get("duration") or 0)
    if au is None:
        fails.append("no audio stream")
    elif abs(float(au["duration"]) - vdur) > 1.5 / a.fps:
        fails.append(f"audio {float(au['duration']):.3f} s against picture {vdur:.3f} s")

    # which beat each frame belongs to, and how long a held picture may last there
    beat_of = np.zeros(want, int)
    for k, r in enumerate(rows):
        beat_of[r["f0"]:r["f1"]] = k
    # a still (figure or card) holds for its whole beat by design; a clip is judged frame by frame
    from build_video import SHOTS
    allowed = [r["f1"] - r["f0"] if SHOTS[r["key"]]["kind"] == "still" else None for r in rows]

    n, prev, run, run_start = 0, None, 0, 0
    black, blank, frozen = [], [], []
    stats = []
    for i, f in enumerate(frames(a.video)):
        n += 1
        m, sd = float(f.mean()), float(f.std())
        stats.append((m, sd))
        k = beat_of[min(i, want - 1)]
        if m < 8:
            black.append(i)
        elif sd < 2 and allowed[k] is None:
            blank.append(i)
        if prev is not None and np.abs(f - prev).mean() < 0.2:
            run += 1
        else:
            if prev is not None:
                kk = beat_of[min(run_start, want - 1)]
                r = rows[kk]
                # a held picture may last as long as the beat it starts in (a clip holds its last frame while
                # the narration finishes, as build_video.py plans); longer means a stale frame ran on
                lim = allowed[kk] if allowed[kk] is not None else r["f1"] - r["f0"]
                if run + 1 > lim + 2:
                    frozen.append((run_start, run + 1, r["key"]))
            run, run_start = 0, i
        prev = f
    if n != want:
        fails.append(f"{n} frames decoded, {want} planned")
    for name, lst in (("black", black), ("blank", blank)):
        if lst:
            spans = []
            for i in lst:
                if spans and i == spans[-1][1] + 1:
                    spans[-1][1] = i
                else:
                    spans.append([i, i])
            fails += [f"{name} frames {s / a.fps:.2f} to {e / a.fps:.2f} s ({rows[beat_of[s]]['key']})"
                      for s, e in spans]
    fails += [f"picture frozen {L / a.fps:.1f} s from {s / a.fps:.2f} s in {key}, longer than its beat"
              for s, L, key in frozen]

    rep = dict(frames=n, planned=want, width=int(v["width"]), height=int(v["height"]), video_s=vdur,
               audio_s=float(au["duration"]) if au else None, black=len(black), blank=len(blank),
               frozen=[dict(at_s=round(s / a.fps, 2), held_s=round(L / a.fps, 2), key=key) for s, L, key in frozen],
               fails=fails, notes=notes)
    # written before the sheets, so a failure while making them does not lose the frame tests
    (out / "frames.json").write_text(json.dumps(rep, indent=1))

    # sheets for the eye: first, middle and last frame of every beat
    per = 24
    for sheet_i in range(0, len(rows), per):
        chunk = rows[sheet_i:sheet_i + per]
        tw, th = 384, 216
        img = Image.new("RGB", (3 * 3 * tw, ((len(chunk) + 2) // 3) * (th + 18)), "white")
        d = ImageDraw.Draw(img)
        for j, r in enumerate(chunk):
            x0 = (j % 3) * 3 * tw
            y0 = (j // 3) * (th + 18)
            ts = [r["f0"] / a.fps + 0.001, (r["f0"] + r["f1"]) / 2 / a.fps, (r["f1"] - 1) / a.fps]
            for c, t in enumerate(ts):
                img.paste(grab(a.video, t, end=vdur, fps=a.fps), (x0 + c * tw, y0 + 18))
            d.text((x0 + 4, y0 + 3), f"{int(ts[0] // 60)}:{ts[0] % 60:05.2f}  {r['name']}  [{r['key']}]", fill="black")
            d.line([(x0, y0 + 17), (x0 + 3 * tw - 6, y0 + 17)], fill="red")
        img.save(out / f"beats_{sheet_i // per + 1}.jpg", quality=80)
    print(json.dumps({k: v for k, v in rep.items() if k != "frozen"}, indent=1))
    print(f"{len(frozen)} frozen stretches over their beat")
    print("PASS" if not fails else "FAIL")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())

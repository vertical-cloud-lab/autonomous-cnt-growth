"""Read when each step title (ping B's build clips), caption (the robot clips of pings A, F and G) or kit
box title (ping G's parts kit, band `kit`) is on screen. Copied from v3 with two more bands.

    python step_titles.py CLIP.mp4 [CLIP.mp4 ...] --band title|caption [--fps 2] [--out work/steps]

Decodes the clip in order (no seeking: the downloaded YouTube streams seek to stale frames), crops the
band where the text sits (title: y 40 to 130 px at 1080p; caption: y 935 to 1005 px), and reads it with
Tesseract whenever the binarized band changes. Consecutive samples with the same text make one run.
Writes <clip>_<band>.json as [[start_s, end_s, text], ...] and prints the table, so build_video.py's shot
table can cut whole steps and the cut can be checked against what the narration says.
"""
import argparse
import io
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

BANDS = {"title": (40, 130), "caption": (935, 1005), "top": (0, 150), "kit": (8, 100)}
X0, X1 = 20, 1900


def ocr(band):
    buf = io.BytesIO()
    Image.fromarray(band).resize((band.shape[1] // 2, band.shape[0] // 2), Image.LANCZOS).save(buf, "PNG")
    r = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "7"], input=buf.getvalue(),
                       capture_output=True, check=True)
    return " ".join(r.stdout.decode("utf-8", "replace").split())


def runs_for(clip, band, fps):
    y0, y1 = BANDS[band]
    w, h = X1 - X0, y1 - y0
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-vf",
                          f"fps={fps},crop={w}:{h}:{X0}:{y0},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    n = len(raw) // (w * h)
    frames = np.frombuffer(raw[:n * w * h], np.uint8).reshape(n, h, w)
    texts, last_ink, last_text = [], None, ""
    for f in frames:
        ink = f < 110
        if last_ink is None or (ink != last_ink).mean() > 0.002:
            last_text = ocr(f) if ink.mean() > 0.001 else ""
            last_ink = ink
        texts.append(last_text)
    runs = []
    for i, t in enumerate(texts):
        if runs and runs[-1][2] == t:
            runs[-1][1] = round((i + 1) / fps, 2)
        else:
            runs.append([round(i / fps, 2), round((i + 1) / fps, 2), t])
    return runs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clips", nargs="+")
    ap.add_argument("--band", default="title", choices=list(BANDS))
    ap.add_argument("--fps", type=float, default=2)
    ap.add_argument("--out", default="work/steps")
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    for clip in a.clips:
        runs = runs_for(clip, a.band, a.fps)
        out = Path(a.out) / (Path(clip).stem + f"_{a.band}.json")
        out.write_text(json.dumps(runs, indent=0, ensure_ascii=False))
        print(f"== {Path(clip).name} ({a.band}): {len(runs)} runs")
        for s, e, t in runs:
            if e - s >= 1.0:
                print(f"  {s:6.1f}-{e:6.1f}  {t}")


if __name__ == "__main__":
    main()

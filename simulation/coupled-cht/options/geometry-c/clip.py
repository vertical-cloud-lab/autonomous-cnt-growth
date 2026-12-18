#!/usr/bin/env python3
"""Option C's geometry study as one short clip (issue 84), made the way PR 89's sweep-c/clip.py makes its clip: each
figure from figures.py (1920 x 1080, its own one-sentence title, direct labels and the gray SIMULATED tag) is held for
HOLD seconds with a FADE-second cross-fade between them. Order: what a narrow preheat does to the chemistry, why it
does not grow taller forests, how it moves the window, the gap, then where the tar lands and how to move it.

    python options/geometry-c/clip.py   # out/clip/geomc_results.mp4 (H.264, 24 frame/s) and a contact sheet

Checked with media/narrated/2026-12-13-v4/check_flicker.py and check_frames.py before upload (unlisted, no notify).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
FIG = OUT / "figures"
FIGS = ["geomc_frontier.png", "geomc_map.png", "geomc_height.png", "geomc_window.png", "geomc_gap_history.png",
        "geomc_gap_height.png", "geomc_outlet.png", "geomc_outlet_options.png"]
HOLD, FADE, FPS = 5.0, 0.5, 24


def check(path: Path, n_figs: int) -> list[str]:
    """check_frames.py's tests that apply to a silent montage (that script also needs the narrated build's timeline
    and an audio track): 1920 x 1080, the planned frame count, no black or blank frame, and no picture held longer
    than one figure's hold (each figure is a still, so a hold is expected; a longer one means a stale frame)."""
    import numpy as np
    W, H = 480, 270
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
                                      capture_output=True, text=True, check=True).stdout)["streams"][0]
    fails = []
    if (int(probe["width"]), int(probe["height"])) != (1920, 1080):
        fails.append(f"picture is {probe['width']} x {probe['height']}")
    want = round((n_figs * HOLD - (n_figs - 1) * FADE) * FPS)
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H}:flags=area,format=gray",
                             "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    n, prev, run, longest = 0, None, 0, 0
    while True:
        buf = proc.stdout.read(W * H)
        if len(buf) < W * H:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W).astype(np.int16)
        if f.mean() < 8:
            fails.append(f"black frame {n}")
        elif f.std() < 2:
            fails.append(f"blank frame {n}")
        run = run + 1 if prev is not None and np.abs(f - prev).mean() < 0.2 else 0
        longest = max(longest, run + 1)
        prev, n = f, n + 1
    proc.wait()
    if abs(n - want) > 1:
        fails.append(f"{n} frames decoded, {want} planned")
    if longest > HOLD * FPS + 2:
        fails.append(f"a picture held {longest} frames, longer than one hold ({HOLD * FPS:.0f})")
    return fails


def main() -> int:
    out = OUT / "clip" / "geomc_results.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    paths = [FIG / f for f in FIGS]
    for p in paths:
        im = Image.open(p)
        assert im.size == (1920, 1080), f"{p.name} is {im.size}, not 1920 x 1080"
        meta = json.loads(p.with_suffix(".json").read_text())
        assert meta["checks"] == "pass", f"{p.name} failed its style checks: {meta['checks']}"
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p in paths:
        cmd += ["-loop", "1", "-framerate", str(FPS), "-t", str(HOLD), "-i", str(p)]
    chain, last = [], "[0:v]"
    for i in range(1, len(paths)):
        tag = f"[x{i}]"
        chain.append(f"{last}[{i}:v]xfade=transition=fade:duration={FADE}:offset={i * (HOLD - FADE):.3f}{tag}")
        last = tag
    chain.append(f"{last}format=yuv420p[v]")
    cmd += ["-filter_complex", ";".join(chain), "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-crf", "18",
            "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    # contact sheet: every figure at half size, two across, for checking by eye
    rows = (len(paths) + 1) // 2
    sheet = Image.new("RGB", (2 * 960, rows * 540), "white")
    for i, p in enumerate(paths):
        sheet.paste(Image.open(p).convert("RGB").resize((960, 540)), ((i % 2) * 960, (i // 2) * 540))
    sheet.save(out.with_name("geomc_results_sheet.png"))
    dur = len(paths) * HOLD - (len(paths) - 1) * FADE
    (out.with_suffix(".json")).write_text(json.dumps(dict(
        figures=FIGS, hold_s=HOLD, fade_s=FADE, fps=FPS, duration_s=dur, size=[1920, 1080],
        frame_checks="see check() and check_flicker.py; run by clip.py before upload",
        source="options/geometry-c/figures.py", note="each figure's own JSON lists its sources and numbers"),
        indent=1) + "\n")
    # SOURCES.md (provenance skill, media): what each file is and what made it
    lines = ["# Sources of the clip", "",
             "| File | Tag | What it shows | Made by |", "|---|---|---|---|",
             f"| `{out.name}` | Simulation (silent montage, {dur:.0f} s at {FPS} fps) | the figures "
             + ", ".join(f"`{f}`" for f in FIGS) + f", {HOLD:.0f} s each with {FADE} s fades | `clip.py` (ffmpeg) |",
             f"| `{out.stem}_sheet.png` | Simulation (contact sheet) | the same figures at half size | `clip.py` |", "",
             "Each figure's own JSON in `../figures/` lists its inputs and numbers. The upload (unlisted) is linked",
             "from the folder's README."]
    (out.parent / "SOURCES.md").write_text("\n".join(lines) + "\n")
    fails = check(out, len(paths))
    print(out, f"{dur:.1f} s", "frame checks:", "pass" if not fails else fails)
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())

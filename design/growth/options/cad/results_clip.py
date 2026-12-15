"""The heat-flow results of options A, B and C as one clip for the v5 re-cut (issue 84, child 1).

    python design/growth/options/cad/results_clip.py

Each figure from simulation/coupled-cht/options/figures.py (1920 x 1080, its own one-sentence title, direct labels and
the gray SIMULATED tag) is held for HOLD seconds, with a FADE-second cross-fade between them: the coupon's spread, the
gas's history in option C, then the windows. Output: clips/heatflow_results.mp4 (H.264, 24 frame/s) and
clips/heatflow_results_sheet.png (one frame per figure, for checking by eye).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
FIG = HERE.parents[3] / "simulation" / "coupled-cht" / "options" / "out" / "figures"
FIGS = ["options_coupons.png", "options_gas_history.png", "options_window.png"]
HOLD, FADE, FPS = 7.0, 0.5, 24


def main() -> int:
    out = HERE / "clips" / "heatflow_results.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    paths = [FIG / f for f in FIGS]
    for p in paths:
        im = Image.open(p)
        assert im.size == (1920, 1080), f"{p.name} is {im.size}, not 1920 x 1080"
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
    sheet = Image.new("RGB", (640 * len(paths), 360), "white")
    for i, p in enumerate(paths):
        sheet.paste(Image.open(p).convert("RGB").resize((640, 360)), (640 * i, 0))
    sheet.save(out.with_name("heatflow_results_sheet.png"))
    dur = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                   str(out)], text=True).strip()
    print(f"{out.name}: {float(dur):.2f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

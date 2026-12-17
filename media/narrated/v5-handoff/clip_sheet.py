"""A contact sheet of a machining clip: one frame from the middle of each caption run (each operation, flip and the
finished piece), from the clip's JSON (fab/machining_clips.py), 4 across at a quarter size.

    python media/narrated/v5-handoff/clip_sheet.py fab/machining/out/FP-07.json fab/machining/img/FP-07_sheet.jpg
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

W, H, COLS = 480, 270, 4


def main() -> int:
    js, out = Path(sys.argv[1]), Path(sys.argv[2])
    res = json.loads(js.read_text())
    fps = res["fps"]
    times, k = [], 0
    for r in res["captions"]:
        times.append((k + r["frames"] // 2) / fps)
        k += r["frames"]
    rows = (len(times) + COLS - 1) // COLS
    sheet = Image.new("RGB", (W * COLS, H * rows), "white")
    for i, t in enumerate(times):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", res["clip"], "-frames:v", "1",
                              "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        sheet.paste(Image.frombytes("RGB", (W, H), raw), ((i % COLS) * W, (i // COLS) * H))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    print(f"{out}: {len(times)} frames")
    return 0


if __name__ == "__main__":
    sys.exit(main())

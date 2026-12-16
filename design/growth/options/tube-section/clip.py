#!/usr/bin/env python3
"""A short clip comparing the image through each section (issue 84 tube-section study): the six sections, the
simulated frames, the height error, the stress under vacuum, the proposed section's render and an end card.
1920 x 1080, 30 fps, cross-fades; every frame keeps its REAL / RENDER / SIMULATED tag (doumont-figures skill).

    python clip.py      # out/end_card.png, out/tube_section_clip.mp4
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE))
import figures as F  # noqa: E402

SLIDES = [  # file, seconds on screen
    ("fig_sections.png", 6.0),
    ("fig_frames.png", 8.0),
    ("fig_imaging_front_back.png", 7.0),
    ("fig_stress_vacuum.png", 7.0),
    ("render_window_flats.png", 7.0),
    ("end_card.png", 6.0),
]
FADE = 0.6


def end_card():
    fig = F.frame("Proposed: keep the tube round and fuse a polished flat window into each side",
                  "SIMULATED and RENDER", "agent-proposed (DEC-390), not decided")
    fig.text(0.035, 0.55, "Next: a glassblower's quote and a check of the windows' flatness", fontsize=F.TEXT,
             color=F.DARK, ha="left", va="center")
    fig.text(0.035, 0.40, "Issue 84 tube-section study, PR 92", fontsize=F.TEXT, color=F.GRAY, ha="left",
             va="center")
    fig.savefig(OUT / "end_card.png")
    F.plt.close(fig)


def build() -> Path:
    end_card()
    args, filt, t = [], [], 0.0
    for i, (f, sec) in enumerate(SLIDES):
        args += ["-loop", "1", "-t", f"{sec}", "-i", str(OUT / f)]
    last = "[0:v]"
    for i in range(1, len(SLIDES)):
        t += SLIDES[i - 1][1] - FADE
        lab = f"[v{i}]"
        filt.append(f"{last}[{i}:v]xfade=transition=fade:duration={FADE}:offset={t:.2f}{lab}")
        last = lab
    out = OUT / "tube_section_clip.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex",
           ";".join(filt) + f";{last}scale=1920:1080,format=yuv420p[out]", "-map", "[out]", "-r", "30",
           "-c:v", "libx264", "-crf", "20", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return out


if __name__ == "__main__":
    print(build())

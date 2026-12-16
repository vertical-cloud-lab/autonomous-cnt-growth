#!/usr/bin/env python3
"""A short clip comparing the image through each section (issue 84 tube-section study): the six sections, the
simulated frames, a forest growing behind the round wall and the inset windows, the height error, the stress under
vacuum, the proposed section's render and an end card. 1920 x 1080, 30 fps, cross-fades; every frame keeps its
REAL / RENDER / SIMULATED tag (doumont-figures skill).

    python figures.py all && python anim_growth.py && python clip.py    # out/tube_section_clip.mp4
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE))
import figures as F  # noqa: E402

SLIDES = [  # file, seconds on screen (None: the video's own length)
    ("fig_sections.png", 6.0),
    ("fig_frames.png", 8.0),
    ("anim_growth.mp4", None),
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


def _seconds(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def build() -> Path:
    end_card()
    args, filt, t, secs = [], [], 0.0, []
    for i, (f, sec) in enumerate(SLIDES):
        if sec is None:                         # a video segment (anim_growth.mp4)
            secs.append(_seconds(OUT / f))
            args += ["-i", str(OUT / f)]
        else:
            secs.append(sec)
            args += ["-loop", "1", "-framerate", "30", "-t", f"{sec}", "-i", str(OUT / f)]
        # same rate, size, pixel format and time base on every input, so xfade can chain them
        filt.append(f"[{i}:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p,settb=AVTB[s{i}]")
    last = "[s0]"
    for i in range(1, len(SLIDES)):
        t += secs[i - 1] - FADE
        lab = f"[v{i}]"
        filt.append(f"{last}[s{i}]xfade=transition=fade:duration={FADE}:offset={t:.2f}{lab}")
        last = lab
    out = OUT / "tube_section_clip.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex",
           ";".join(filt) + f";{last}format=yuv420p[out]", "-map", "[out]", "-r", "30",
           "-c:v", "libx264", "-crf", "20", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return out


if __name__ == "__main__":
    print(build())

"""Animation of the transient 3D cell run: gas temperature and speed on the y = 0 plane (tube jet, stage, plume,
exhaust) and the x = 0 plane (gate-valve arm, stage, viewport arm, top nipple), one frame per 0.1 s of flow.

Usage: python animate_cell.py base-m4 [--work /tmp/cfd-runs/cell3d] [--fps 10] [--out ../figures/cell_base-m4.mp4]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from post_cell import _tri, outline, C, Y_GATE, Z_TOP  # noqa: E402


def frame(fdir: Path, t: float, meta: dict, png: Path, tri_cache: dict):
    fig, axs = plt.subplots(1, 4, figsize=(16, 6.6), gridspec_kw={"width_ratios": [1, 1, 1.05, 1.05]})
    specs = [("y0", "face_x", "face_z", "T"), ("y0", "face_x", "face_z", "speed"),
             ("x0", "face_y", "face_z", "T"), ("x0", "face_y", "face_z", "speed")]
    for ax, (pl, xa, ya, k) in zip(axs, specs):
        a = np.loadtxt(fdir / f"{pl}.xy", comments="#")
        x, y = a[:, {"face_x": 0, "face_y": 1}[xa]] * 1e3, a[:, 2] * 1e3
        v = a[:, 3] if k == "T" else np.linalg.norm(a[:, 4:7], axis=1) * 1e3
        # the face order of a cut plane depends on the decomposition, which changed between restarts: key the cached
        # triangulation on the coordinates themselves
        key = (pl, hashlib.md5(np.round(np.c_[x, y], 5).tobytes()).hexdigest())
        if key not in tri_cache:
            tri_cache[key] = _tri(x, y, 9.0)
        lim, cmap, lab, ticks = ((300, 1100), "inferno", "Gas temperature (K)", [300, 500, 700, 900, 1100]) \
            if k == "T" else ((0, 800), "viridis", "Speed (mm/s)", [0, 200, 400, 600, 800])
        cs = ax.tricontourf(tri_cache[key], np.clip(v, *lim), levels=np.linspace(*lim, 33), cmap=cmap)
        outline(ax, pl)
        ax.set_aspect("equal")
        if pl == "y0":
            ax.set_xlim(-C, C + 50); ax.set_ylim(-C, C)
            ax.set_xlabel("x (mm): tube jet from the left, exhaust to the right")
        else:
            ax.set_xlim(Y_GATE + 100, C); ax.set_ylim(-C, Z_TOP)
            ax.set_xlabel("y (mm): viewport arm to the right")
        ax.set_ylabel("z (mm), up")
        ax.set_title(f"{'y = 0' if pl == 'y0' else 'x = 0'} plane", fontsize=10, loc="left")
        fig.colorbar(cs, ax=ax, orientation="horizontal", pad=0.12, shrink=0.9, label=lab, ticks=ticks)
    fig.suptitle(f"Reaction cell, transient CFD: {meta['q']:g} sccm BYU recipe A, coupon at {meta['tsub'] - 273.15:.0f} °C, "
                 f"heater {meta['t_button_K'] - 273.15:.0f} °C   t = {t:4.1f} s", fontsize=12)
    fig.subplots_adjust(left=0.05, right=0.99, top=0.9, bottom=0.08, wspace=0.28)
    fig.savefig(png, dpi=90)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--work", default="/tmp/cfd-runs/cell3d")
    ap.add_argument("--fps", type=int, default=10)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    case = Path(a.work) / a.name
    meta = json.loads((case / "meta.json").read_text())
    # cell_case.py renames the transient run's postProcessing folder once the tracer stage starts
    pp = next(p for p in (case / "postProcessing_transient", case / "postProcessing") if (p / "frames").exists())
    fr = sorted((d for d in (pp / "frames").iterdir() if (d / "y0.xy").exists()), key=lambda d: float(d.name))
    out = Path(a.out) if a.out else HERE.parent / "figures" / f"cell_{a.name}.mp4"
    cache = {}
    with tempfile.TemporaryDirectory() as tmp:
        for i, d in enumerate(fr):
            frame(d, float(d.name), meta, Path(tmp) / f"f{i:04d}.png", cache)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", f"{tmp}/f%04d.png",
                        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "20", str(out)], check=True)
        # a still of the last frame for the README
        last = Path(tmp) / f"f{len(fr) - 1:04d}.png"
        subprocess.run(["cp", str(last), str(out.with_suffix(".png"))], check=True)
    print(f"{out} ({len(fr)} frames)")


if __name__ == "__main__":
    main()

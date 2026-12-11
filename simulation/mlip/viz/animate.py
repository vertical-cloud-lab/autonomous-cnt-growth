"""Render an MD trajectory (extxyz) to an MP4: atoms as shaded spheres, Fe gray, C dark, H light,
with a caption per frame. Matplotlib only (no display), encoded with imageio-ffmpeg's ffmpeg.

    ~/mlenv/mace/bin/python -I animate.py ../md/out/csupply_deepcnt-22_T1100_k1_s2.extxyz \
        --title "DeepCNT-22: carbon fed to Fe55 at 1100 K, 1 C per ps" --out csupply_k1.mp4 --dt-ps 4

Each frame is drawn twice: the full particle, and a cut-away of the front half (atoms with y below the
particle center hidden) so carbon inside the particle can be seen. Colors follow the dataviz skill's
neutral palette: Fe gray, C near-black, H a pale blue, dissolved carbon (4 or more Fe neighbors)
highlighted in orange.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import matplotlib
import numpy as np
from ase.io import iread
from ase.neighborlist import neighbor_list

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

COL = {"Fe": "#9aa0a6", "C": "#202124", "H": "#a8c7fa", "Cdis": "#e8710a"}
RAD = {"Fe": 1.26, "C": 0.70, "H": 0.38}


def dissolved(at):
    sym = np.array(at.get_chemical_symbols())
    if "C" not in sym:
        return np.zeros(len(at), bool)
    i, j = neighbor_list("ij", at, {("C", "Fe"): 2.3, ("Fe", "C"): 2.3, ("C", "C"): 1.75})
    nfe = np.zeros(len(at), int); ncc = np.zeros(len(at), int)
    for a, b in zip(i, j):
        if sym[a] == "C" and sym[b] == "Fe":
            nfe[a] += 1
        if sym[a] == "C" and sym[b] == "C":
            ncc[a] += 1
    return (sym == "C") & (nfe >= 4) & (ncc == 0)


def draw(ax, pos, sym, dis, center, cut, lim):
    r = pos - center
    # unwrap around the particle center (periodic box, particle never crosses half a box)
    order = np.argsort(r[:, 1])[::-1]  # far (large y) first; viewer looks along +y
    for k in order:
        if cut and r[k, 1] < 0:
            continue
        s = sym[k]
        c = COL["Cdis"] if dis[k] else COL[s]
        ax.add_patch(plt.Circle((r[k, 0], r[k, 2]), RAD[s] * 0.85, facecolor=c, edgecolor="white", linewidth=0.4))
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal"); ax.axis("off")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("traj")
    ap.add_argument("--title", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dt-ps", type=float, default=4.0, help="time between frames, ps")
    ap.add_argument("--fps", type=int, default=6)
    ap.add_argument("--lim", type=float, default=11.0)
    a = ap.parse_args()
    tmp = Path(a.out).with_suffix("")
    tmp.mkdir(parents=True, exist_ok=True)
    n = 0
    for k, at in enumerate(iread(a.traj, index=":")):
        sym = np.array(at.get_chemical_symbols())
        fe = sym == "Fe"
        center = at.positions[fe].mean(axis=0)
        pos = at.positions.copy()
        L = at.cell.lengths()
        pos = center + (pos - center) - L * np.round((pos - center) / L)
        dis = dissolved(at)
        fig, axs = plt.subplots(1, 2, figsize=(10, 5.4), dpi=110)
        draw(axs[0], pos, sym, dis, center, False, a.lim)
        draw(axs[1], pos, sym, dis, center, True, a.lim)
        axs[0].set_title("whole particle", fontsize=10)
        axs[1].set_title("front half cut away", fontsize=10)
        nC = int((sym == "C").sum()); nd = int(dis.sum())
        fig.suptitle(f"{a.title}\nt = {(k + 1) * a.dt_ps:.0f} ps   carbon atoms: {nC}   dissolved (orange): {nd}", fontsize=11)
        fig.text(0.5, 0.02, "Fe gray, carbon black, dissolved carbon orange, H pale blue. Simulation (run 11), not a measurement.",
                 ha="center", fontsize=8, color="#5f6368")
        fig.savefig(tmp / f"f{k:04d}.png"); plt.close(fig)
        n += 1
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(tmp / "f%04d.png"),
           "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", a.out]
    subprocess.run(cmd, check=True)
    print(f"wrote {a.out} from {n} frames")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Animate one forest's compression from its LAMMPS work directory (forest.py --work ...).

    python animate_forest.py --work /tmp/run9/forest/p100_a40_s1 --json ../out/forest/p100_a40_s1.json \
        --out ../out/forest/p100_a40_s1.mp4

Left: the tubes in 3-D (periodic images unwrapped along each tube), segments bent past the kink angle
of angle_style mesocnt (atan(seg / 275 A)) in orange, the punch plane in light gray and the substrate in
dark gray. Right: the punch stress
against strain, with the current point. Positions between the saved frames (every 1/20 of the loading)
are linearly interpolated for smooth motion; the caption says so. Labeled "simulation".
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.animation import FFMpegWriter  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Poly3DCollection  # noqa: E402

INK, MUTED = "#1f1f1f", "#6b6b6b"
TUBE, KINK, PLANE = "#257de0", "#f47230", "#9a9a9a"


def read_dump(p: Path):
    frames, f = [], open(p)
    while True:
        line = f.readline()
        if not line:
            break
        if line.startswith("ITEM: TIMESTEP"):
            step = int(f.readline())
            f.readline()
            n = int(f.readline())
            f.readline()
            box = [list(map(float, f.readline().split()[:2])) for _ in range(3)]
            cols = f.readline().split()[2:]
            a = np.loadtxt([f.readline() for _ in range(n)])
            a = a[np.argsort(a[:, cols.index("id")])]
            frames.append((step, box, a[:, cols.index("mol")].astype(int), a[:, [cols.index(c) for c in "x y z".split()]]))
    return frames


def unwrap(mol, xyz, box):
    out = xyz.copy()
    L = np.array([box[0][1] - box[0][0], box[1][1] - box[1][0]])
    for m in np.unique(mol):
        idx = np.where(mol == m)[0]
        d = np.diff(out[idx, :2], axis=0)
        d -= L * np.round(d / L)
        out[idx[1:], :2] = out[idx[0], :2] + np.cumsum(d, axis=0)
    return out


def segments(mol, xyz, seg):
    th_b = math.atan(seg / 275.0)
    segs, kink = [], []
    for m in np.unique(mol):
        c = xyz[mol == m]
        t = np.diff(c, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        ang = np.arccos(np.clip((t[1:] * t[:-1]).sum(axis=1), -1, 1))
        k = np.zeros(len(c) - 1, bool)
        k[1:] |= ang > th_b
        k[:-1] |= ang > th_b
        segs += [c[i:i + 2] for i in range(len(c) - 1)]
        kink += k.tolist()
    return np.array(segs), np.array(kink)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", required=True)
    ap.add_argument("--json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sub", type=int, default=6, help="interpolated frames between saved frames")
    ap.add_argument("--fps", type=int, default=24)
    a = ap.parse_args()
    work = Path(a.work)
    r = json.loads(Path(a.json).read_text())
    inp = (work / "in.forest").read_text()
    seg = float(r["inputs"]["seg"]) if "seg" in r["inputs"] else 20.0
    # loading starts after every `run N` that precedes the dump command
    pre = inp.split("dump            d")[0]
    start = sum(int(x) for x in re.findall(r"^run\s+(\d+)", pre, re.M))
    nload = int(re.findall(r"^run\s+(\d+)", inp.split("dump            d")[1], re.M)[0])
    H0 = r["H0_A"]
    z0 = H0 + 2.0
    v = H0 * r["inputs"]["max_strain"] / nload
    rel = read_dump(work / "relaxed.lammpstrj")[0]
    frames = read_dump(work / "load.lammpstrj")
    if frames[0][0] > start:  # dumps fall on multiples of N, so the relaxed state starts the loading
        frames = [(start, rel[1], rel[2], rel[3])] + frames
    box = frames[0][1]
    mol = frames[0][2]
    X = [unwrap(mol, f[3], box) for f in frames]
    steps = [f[0] for f in frames]
    e_l, s_l = np.array(r["load"]["strain"]), np.array(r["load"]["stress_MPa"])
    i_ = r["inputs"]
    title = (f"{r['n_tubes']} (10,10) CNTs, {H0 / 10:.0f} nm tall, pitch {i_['pitch']:g} Å "
             f"({r['areal_density_per_cm2']:.2g} cm⁻²), waviness {i_['amp']:g} Å, {i_['T']:g} K")
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax = fig.add_axes([0.0, 0.02, 0.58, 0.88], projection="3d")
    ax2 = fig.add_axes([0.66, 0.2, 0.31, 0.55])
    fig.text(0.02, 0.95, "Flat-punch compression of a mesoscale CNT forest (LAMMPS mesocnt; simulation)",
             fontsize=14, color=INK)
    fig.text(0.02, 0.915, title, fontsize=10.5, color=MUTED)
    speed = H0 * i_["max_strain"] / (i_["load_ns"] * 1e3) * 100.0  # A/ps to m/s
    fig.text(0.02, 0.045, f"Punch speed {speed:.2g} m/s ({i_['load_ns']:g} ns to {i_['max_strain']:.0%} strain), "
             f"Langevin damping {i_['damp_ps']:g} ps: faster than the tubes relax, so a dynamic test, not a "
             "quasi-static one (simulation/mesoscale/README.md).", fontsize=8.5, color=MUTED)
    fig.text(0.02, 0.02, "Run 9, autonomous CNT growth instrument. Waviness as built; positions between saved "
             "frames are interpolated; orange: segments bent past the kink angle.", fontsize=8.5, color=MUTED)
    Lx, Ly = box[0][1] - box[0][0], box[1][1] - box[1][0]
    ax2.plot(e_l, s_l, color=TUBE, lw=1.8)
    ax2.set_xlabel("engineering strain", fontsize=10)
    ax2.set_ylabel("punch stress (MPa)", fontsize=10)
    ax2.grid(True, color="#e6e6e6", lw=0.6)
    for s_ in ("top", "right"):
        ax2.spines[s_].set_visible(False)
    dot, = ax2.plot([], [], "o", ms=9, color=KINK, mec="white", mew=1.5)
    txt = ax2.text(0.03, 0.95, "", transform=ax2.transAxes, va="top", fontsize=10, color=INK)
    nfr = (len(X) - 1) * a.sub + 1
    hold = a.fps  # one second still at each end
    writer = FFMpegWriter(fps=a.fps, codec="libx264", extra_args=["-pix_fmt", "yuv420p", "-crf", "20"])
    with writer.saving(fig, a.out, dpi=100):
        for k in range(-hold, nfr + hold):
            kk = min(max(k, 0), nfr - 1)
            j, w = divmod(kk, a.sub)
            if j >= len(X) - 1:
                j, w = len(X) - 2, a.sub
            f = w / a.sub
            P = (1 - f) * X[j] + f * X[j + 1]
            st = (1 - f) * steps[j] + f * steps[j + 1]
            zp = z0 - v * (st - start)
            strain = (z0 - zp) / H0
            ax.cla()
            S, K = segments(mol, P, seg)
            ax.add_collection3d(Line3DCollection(S[~K], colors=TUBE, linewidths=1.1, alpha=0.75))
            if K.any():
                ax.add_collection3d(Line3DCollection(S[K], colors=KINK, linewidths=2.0, alpha=0.95))
            pl = [[(-0.1 * Lx, -0.1 * Ly, zp), (1.1 * Lx, -0.1 * Ly, zp), (1.1 * Lx, 1.1 * Ly, zp), (-0.1 * Lx, 1.1 * Ly, zp)]]
            ax.add_collection3d(Poly3DCollection(pl, facecolors=PLANE, alpha=0.25, edgecolors=MUTED, linewidths=0.8))
            base = [[(x, y, 0.0) for x, y in ((-0.1 * Lx, -0.1 * Ly), (1.1 * Lx, -0.1 * Ly), (1.1 * Lx, 1.1 * Ly), (-0.1 * Lx, 1.1 * Ly))]]
            ax.add_collection3d(Poly3DCollection(base, facecolors="#5a5a5a", alpha=0.35, edgecolors=MUTED, linewidths=0.8))
            ax.set_xlim(-0.1 * Lx, 1.1 * Lx)
            ax.set_ylim(-0.1 * Ly, 1.1 * Ly)
            ax.set_zlim(0, z0 * 1.05)
            ax.set_box_aspect((1.2 * Lx, 1.2 * Ly, z0 * 1.05))
            ax.view_init(elev=9, azim=-60 + 25 * (kk / max(nfr - 1, 1)))
            ax.set_axis_off()
            s_now = float(np.interp(strain, e_l, s_l))
            dot.set_data([strain], [s_now])
            txt.set_text(f"strain {strain:.3f}\nstress {s_now:.3g} MPa\nkinked segments {int(K.sum())}")
            writer.grab_frame()
    print("wrote", a.out, f"({nfr + 2 * hold} frames)")


if __name__ == "__main__":
    main()

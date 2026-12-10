#!/usr/bin/env python3
"""Animation: three CNT forests growing and terminating, from the fitted stretched model.

Three recipes from Einarsson et al. (2008) at 800 C: 370 Pa (supply-limited), 1800 Pa (near the
optimum) and 2900 Pa (past the lifetime cliff: fast start, early death). Each forest is drawn
in 3D as strands (cartoon: one strand stands for a bundle, not to scale) that rise together, as
in a collective growth mechanism; each strand's catalyst has its own lifetime drawn from the
fitted Weibull distribution (lam, k), and a strand turns gray when its catalyst dies. The forest
grows at beta times the active fraction, so its height is the stretched model H(t). Side panels:
the published in-situ points appearing as growth proceeds, the fits, and the active fraction
compared with the single-lifetime (exponential, k = 1) fit of the same curve.

    python animate_growth.py [--fps 25] [--seconds 14] [--out out/growth_animation.mp4]

Labeled "Simulation" on every frame. Needs matplotlib and ffmpeg.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kinetics import active_fraction, h_stretched, load  # noqa: E402

HERE = Path(__file__).resolve().parent
RECIPES = [(800, 370, "370 Pa: supply-limited"), (800, 1800, "1800 Pa: near the optimum"),
           (800, 2900, "2900 Pa: past the lifetime cliff")]
COLORS = ["#4c72b0", "#2ca02c", "#d62728"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--seconds", type=float, default=14.0)
    ap.add_argument("--strands", type=int, default=110)
    ap.add_argument("--out", type=Path, default=HERE / "out/growth_animation.mp4")
    ap.add_argument("--still", type=Path, default=HERE / "out/growth_animation_still.png")
    a = ap.parse_args(argv)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import FFMpegWriter
    from mpl_toolkits.mplot3d.art3d import Line3DCollection

    fits = json.loads((HERE / "out/kinetics.json").read_text())["per_curve"]
    data = load(HERE / "data/einarsson2008_fig3.csv")
    rng = np.random.default_rng(3)
    forests = []
    for (T, P, label), col in zip(RECIPES, COLORS):
        s = fits[f"{T}C_{P}Pa"]["stretched"]
        n = a.strands
        u = rng.random(n)
        life = s["lam"] * (-np.log(u)) ** (1.0 / s["k"])        # Weibull(lam, k) lifetimes
        xy = rng.uniform(-1, 1, (n, 2))
        phase = rng.uniform(0, 2 * np.pi, (n, 2))
        wav = rng.uniform(1.5, 3.5, n)
        forests.append({"T": T, "P": P, "label": label, "color": col, "beta": s["beta"], "lam": s["lam"],
                        "tau_exp": fits[f"{T}C_{P}Pa"]["exponential"]["tau"],
                        "k": s["k"], "life": life, "xy": xy, "phase": phase, "wav": wav,
                        "t": data[(T, P)][0], "h": data[(T, P)][1]})
    hmax = 16.5
    n_frames = int(a.fps * a.seconds)
    t_frames = np.linspace(0, 600, n_frames)
    hold = a.fps * 2                         # hold the last frame 2 s

    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    ax3 = [fig.add_axes([0.0 + 0.2 * i, 0.03, 0.21, 0.80], projection="3d") for i in range(3)]
    axh = fig.add_axes([0.665, 0.53, 0.315, 0.33])
    axs = fig.add_axes([0.665, 0.09, 0.315, 0.30])
    title = fig.text(0.5, 0.955, "", ha="center", va="center", fontsize=13)
    fig.text(0.5, 0.915, "Simulation: stretched-exponential growth fitted to in-situ data of Einarsson et al., "
             "Carbon 46, 923 (2008), Fig. 3 (alcohol CVD, VA-SWCNT, 800 °C)", ha="center", fontsize=9, color="0.25")
    fig.text(0.01, 0.015, "Strands are a cartoon (one strand per bundle, not to scale); color = catalyst still "
             "active, gray = catalyst dead. Points = published measurements; lines = fits.",
             fontsize=8, color="0.35")

    def draw(t):
        for ax, f in zip(ax3, forests):
            ax.cla()
            H = float(h_stretched(t, f["beta"], f["lam"], f["k"]))
            z = np.linspace(0, max(H, 1e-3), 14)
            alive = f["life"] > t
            segs_alive, segs_dead = [], []
            for i in range(len(f["life"])):
                x = f["xy"][i, 0] + 0.06 * np.sin(2 * np.pi * z / f["wav"][i] + f["phase"][i, 0])
                y = f["xy"][i, 1] + 0.06 * np.sin(2 * np.pi * z / (1.3 * f["wav"][i]) + f["phase"][i, 1])
                (segs_alive if alive[i] else segs_dead).append(np.column_stack([x, y, z]))
            if segs_dead:
                ax.add_collection3d(Line3DCollection(segs_dead, colors="0.62", linewidths=0.7, alpha=0.55))
            if segs_alive:
                ax.add_collection3d(Line3DCollection(segs_alive, colors=f["color"], linewidths=0.95, alpha=0.95))
            xx, yy = np.meshgrid([-1.15, 1.15], [-1.15, 1.15])
            ax.plot_surface(xx, yy, np.zeros_like(xx), color="0.80", alpha=0.6, shade=False)
            ax.set_xlim(-1.2, 1.2)
            ax.set_ylim(-1.2, 1.2)
            ax.set_zlim(0, hmax)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_zticks([0, 4, 8, 12, 16])
            ax.tick_params(axis="z", labelsize=7, pad=0)
            ax.set_zlabel("height (µm)", fontsize=8, labelpad=-2)
            ax.view_init(elev=14, azim=-60 + 0.03 * t)
            ax.set_box_aspect((1, 1, 2.1), zoom=1.1)
            ax.set_title(f"{f['label']}\nH = {H:5.2f} µm, active {alive.mean():4.0%}", fontsize=9, color=f["color"],
                         pad=4)
        axh.cla()
        axs.cla()
        tt = np.linspace(0, 600, 400)
        for f in forests:
            m = f["t"] <= t
            axh.plot(f["t"][m], f["h"][m], "o", ms=3.2, color=f["color"])
            axh.plot(tt[tt <= t], h_stretched(tt[tt <= t], f["beta"], f["lam"], f["k"]), "-", color=f["color"], lw=1.6)
            axs.plot(tt[tt <= t], active_fraction(tt[tt <= t], f["lam"], f["k"]), "-", color=f["color"], lw=1.6,
                     label=f"{f['P']} Pa: lam {f['lam']:.0f} s, k {f['k']:.2f}")
            axs.plot(tt[tt <= t], np.exp(-tt[tt <= t] / f["tau_exp"]), ":", color=f["color"], lw=1.0)
        axh.set_xlim(0, 600)
        axh.set_ylim(0, hmax)
        axh.set_ylabel("forest height (µm)", fontsize=9)
        axh.set_title("in-situ height: points measured, lines fitted", fontsize=9)
        axh.tick_params(labelsize=8)
        axs.set_xlim(0, 600)
        axs.set_ylim(0, 1.02)
        axs.set_xlabel("growth time (s)", fontsize=9)
        axs.set_ylabel("active catalyst fraction", fontsize=9)
        axs.set_title("stretched fit (solid) vs single-lifetime fit, k = 1 (dotted)", fontsize=9)
        axs.tick_params(labelsize=8)
        axs.legend(fontsize=7.5, frameon=False, loc="upper right")
        title.set_text(f"CNT forest growth and catalyst termination   t = {t:5.0f} s")

    writer = FFMpegWriter(fps=a.fps, codec="libx264", bitrate=2400, extra_args=["-pix_fmt", "yuv420p"])
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with writer.saving(fig, str(a.out), dpi=100):
        for i, t in enumerate(t_frames):
            draw(t)
            writer.grab_frame()
            if i % 50 == 0:
                print(f"frame {i}/{n_frames}", flush=True)
        for _ in range(hold):
            writer.grab_frame()
    fig.savefig(a.still, dpi=100)
    print(f"wrote {a.out} ({n_frames + hold} frames) and {a.still}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

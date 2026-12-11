#!/usr/bin/env python3
"""Animation of the published in-situ growth curves in Run 10's CSVs (re-plots, no new numbers).

    python simulation/validation-data/synthesis/animate_growth.py [out.mp4]

Six panels (the same studies as growth_insitu_small_multiples.png). Each panel's clock runs from
zero to the end of its own record over the same 20 s, so curves that last 2 min and 4 h play side
by side; the panel title shows that study's elapsed growth time. The point is the shapes the
instrument's height camera must resolve: steady growth, gradual slow-down, and abrupt stops
(self-terminated, gas removed, cooled), and how the gas preheat changes them.

Needs matplotlib and an ffmpeg binary (imageio-ffmpeg provides one: `pip install imageio-ffmpeg`).
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import animation  # noqa: E402

try:
    import imageio_ffmpeg

    plt.rcParams["animation.ffmpeg_path"] = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:  # fall back to an ffmpeg on PATH
    pass

VD = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "out" / "growth_insitu_animation.mp4"
FPS, SECONDS, HOLD = 30, 20, 3

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
CAT = ["#257de0", "#f47230", "#00b894"]
RAMP5 = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]
RAMP4 = ["#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
    "ytick.color": INK2, "axes.titlecolor": INK, "axes.titlesize": 10, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.fontsize": 8, "legend.labelcolor": INK2, "figure.facecolor": "white",
})


def read(rel: str) -> pd.DataFrame:
    return pd.read_csv(VD / rel, comment="#")


def panels() -> list[dict]:
    """Each panel: title, curves [(label, t_min array, h_mm array, color)]."""
    out = []
    h = read("growth/hart2006_insitu_kinetics.csv")
    h = h[h.figure.astype(str) == "7-13"]
    out.append(dict(title="Hart 2006 thesis: platform 810 C,\ntube-furnace preheat 720-800 C", curves=[
        (f"preheat {k:.0f} C", d.sort_values("time_min").time_min.values,
         d.sort_values("time_min").thickness_mm.values, RAMP5[i])
        for i, (k, d) in enumerate(sorted(h.groupby("pretreatment_T_C"), key=lambda kv: kv[0]))]))
    p = read("growth/plata2009_preheat_kinetics.csv")
    out.append(dict(title="Plata 2009 thesis: heated-pipe\npreheat 860-1200 C (about 0.13 s)", curves=[
        (f"pre-heater {k:.0f} C", d.sort_values("time_min").time_min.values,
         d.sort_values("time_min").height_mm.values, RAMP5[i])
        for i, (k, d) in enumerate(sorted(p.groupby("preheater_T_C"), key=lambda kv: kv[0]))]))
    m = read("growth/meshot2008_fig2_insitu_height.csv")
    out.append(dict(title="Meshot 2008: substrate 825 C,\nheated-pipe preheat 1010-1120 C", curves=[
        (f"preheat {k:.0f} C", d.sort_values("time_s").time_s.values / 60,
         d.sort_values("time_s").height_mm.values, RAMP4[i])
        for i, (k, d) in enumerate(sorted(m.groupby("preheat_T_C"), key=lambda kv: kv[0]))]))
    b = read("growth/bedewy2009_fig2b_insitu_height.csv")
    out.append(dict(title="Bedewy 2009: how growth stops\n(825 C, preheat 1040 C)", curves=[
        (c, b[b.curve == c].sort_values("time_min").time_min.values,
         b[b.curve == c].sort_values("time_min").height_mm.values, CAT[i])
        for i, c in enumerate(["self-termination", "gas-induced termination", "temperature-induced termination"])]))
    li = read("growth/li2016_fig3a.csv")
    d = li[li.panel == "main"].sort_values("time_min")
    out.append(dict(title="Li 2016: hot-wall tube 775 C,\nrapid insertion (6 sampled heights)",
                    curves=[("forest height", d.time_min.values, d.height_um.values / 1000, CAT[0])]))
    s = read("growth/meshot2020_fig6b.csv")
    out.append(dict(title="Meshot 2020 (SWCNT): 800 C,\n80 mbar C2H2/H2/H2O", curves=[
        (f"{c} catalyst", s[s.curve == c].sort_values("time_min").time_min.values,
         s[s.curve == c].sort_values("time_min").height_um.values / 1000, CAT[i])
        for i, c in enumerate(["Fe", "Fe/Mo"])]))
    return out


def main() -> int:
    P = panels()
    fig, axs = plt.subplots(2, 3, figsize=(12.8, 7.2), dpi=100)
    fig.subplots_adjust(left=0.06, right=0.985, top=0.86, bottom=0.12, hspace=0.58, wspace=0.25)
    fig.suptitle("Published in-situ CNT forest growth curves (Run 10 validation data, re-plotted)\n"
                 "each panel's clock runs from 0 to the end of its own record", color=INK, fontsize=12)
    artists = []
    for ax, pnl in zip(axs.flat, P):
        tmax = max(c[1].max() for c in pnl["curves"])
        hmax = max(c[2].max() for c in pnl["curves"])
        ax.set_xlim(0, tmax * 1.02)
        ax.set_ylim(0, hmax * 1.12)
        ax.set_xlabel("time (min)")
        ax.set_ylabel("forest height (mm)")
        lines = []
        for lab, t, hh, col in pnl["curves"]:
            (ln,) = ax.plot([], [], lw=2, color=col, label=lab)
            (pt,) = ax.plot([], [], "o", ms=5, color=col)
            lines.append((ln, pt, t, hh))
        if len(pnl["curves"]) > 1:
            ax.legend(loc="upper left")
        clock = ax.text(0.98, 0.04, "", transform=ax.transAxes, ha="right", va="bottom", color=INK2, fontsize=9)
        ax.set_title(pnl["title"])
        artists.append((tmax, lines, clock))
    fig.text(0.5, 0.01, "Sources: Hart 2006 (MIT thesis), Plata 2009 (MIT thesis), Meshot et al. 2008 and 2020, "
             "Bedewy et al. 2009, Li et al. 2016; digitized points in simulation/validation-data/growth/",
             ha="center", color=INK2, fontsize=8)
    n_frames = FPS * (SECONDS + HOLD)

    def update(k: int):
        f = min(1.0, k / (FPS * SECONDS))
        out = []
        for tmax, lines, clock in artists:
            tc = f * tmax
            for ln, pt, t, hh in lines:
                sel = t <= tc
                ln.set_data(t[sel], hh[sel])
                if sel.any():
                    pt.set_data([t[sel][-1]], [hh[sel][-1]])
                out += [ln, pt]
            clock.set_text(f"t = {tc:5.1f} min")
            out.append(clock)
        return out

    OUT.parent.mkdir(parents=True, exist_ok=True)
    ani = animation.FuncAnimation(fig, update, frames=n_frames, blit=False)
    ani.save(OUT, writer=animation.FFMpegWriter(fps=FPS, bitrate=2400, extra_args=["-pix_fmt", "yuv420p"]))
    print("wrote", OUT, f"{OUT.stat().st_size / 1e6:.1f} MB", n_frames, "frames")
    return 0


if __name__ == "__main__":
    sys.exit(main())

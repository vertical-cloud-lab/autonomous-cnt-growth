"""Figures for the preheat-tube results: temperature profiles along the tube, gas exposure against flow (REQ-302),
and the temperature field in the gas and quartz.

Usage: python plot_tube.py [--work /tmp/cfd-runs/tube]   (writes ../figures/tube_*.png)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import geometry as G  # noqa: E402

FIG = HERE.parent / "figures"
OUT = HERE / "out"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]  # fixed order
INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})


def zones_shade(ax, ymax, ylab=None):
    xc = G.X_FURNACE_C
    ax.axvspan(xc - G.CAP_HALF, xc + G.CAP_HALF, color="0.93", lw=0, zorder=0)
    ax.axvspan(xc - G.HEATED_HALF, xc + G.HEATED_HALF, color="0.86", lw=0, zorder=0)
    yl = ymax * 0.02 if ylab is None else ylab
    ax.text(xc, yl, "heated zone (200 mm)", ha="center", va="bottom", fontsize=8, color=INK2, clip_on=True)
    ax.text(xc + G.HEATED_HALF + 3, yl, "insulation,\nend cap", ha="left", va="bottom", fontsize=8, color=INK2,
            clip_on=True)
    for x, lab in ((G.X_SEAL0, "O-ring seal"), (-G.CROSS_C2F, "cell flange")):
        ax.axvline(x, color=INK2, lw=0.6, ls=":")
        ax.text(x + 4, ymax * 0.62, lab, rotation=90, fontsize=7.5, color=INK2, va="top", clip_on=True)


def profiles_fig(work: Path):
    sets = [600, 750, 900, 1000]
    fig, axs = plt.subplots(2, 1, figsize=(10, 8.2), constrained_layout=True)
    for i, t in enumerate(sets):
        n = f"byuA-1200sccm-{t}C"
        p = OUT / f"profile_{n}-{'fine' if t == 750 and (OUT / f'profile_{n}-fine.csv').exists() else 'medium'}.csv"
        if not p.exists():
            continue
        a = np.genfromtxt(p, delimiter=",", names=True)
        c = SERIES[i]
        for ax in axs:
            ax.plot(a["x_mm"], a["T_quartz_inner_K"] - 273.15, color=c, lw=1.2, ls="--")
            ax.plot(a["x_mm"], a["T_bulk_K"] - 273.15, color=c, lw=2.0, label=f"{t} °C setpoint")
        k = np.argmin(np.abs(a["x_mm"] - (G.X_FURNACE_C + 30)))
        axs[0].text(a["x_mm"][k], a["T_bulk_K"][k] - 273.15 + 14, f"{t} °C", color=INK, fontsize=8.5, ha="center")
    # MTI's published profile shape, scaled to the 750 C case
    m = np.genfromtxt(HERE.parent / "literature" / "mti_profile_digitized.csv", delimiter=",", names=True,
                      dtype=None, encoding=None)
    sel = m["setpoint_C"] == 600
    g = (m["T_C"][sel] - 25.0) / (600.0 - 25.0)
    axs[0].plot(G.X_FURNACE_C + m["x_mm_from_center"][sel], 25 + g * (750 - 25), "o", ms=4.5, mfc="white",
                mec=INK, mew=1.0, label="MTI chart (600 °C curve) scaled to 750 °C", zorder=6)
    axs[0].plot([], [], color=INK2, lw=1.2, ls="--", label="quartz inner wall")
    axs[0].plot([], [], color=INK2, lw=2.0, label="gas, mixing-cup (bulk)")
    zones_shade(axs[0], 1060)
    axs[0].set_xlim(G.X_TUBE_START, G.X_TUBE_END)
    axs[0].set_ylim(0, 1060)
    axs[0].set_ylabel("Temperature (°C)")
    axs[0].set_title("Preheat tube at 1200 sccm (BYU recipe A): gas and wall temperature along the tube", loc="left")
    h, l = axs[0].get_legend_handles_labels()
    axs[1].legend(h, l, loc="upper right", fontsize=8.5, ncol=1)
    zones_shade(axs[1], 400)
    axs[1].set_xlim(G.X_FURNACE_C + G.HEATED_HALF, G.X_TUBE_END)
    axs[1].set_ylim(0, 400)
    axs[1].set_xlabel("x along the tube (mm; cell center at 0, gas flows to the right)")
    axs[1].set_ylabel("Temperature (°C)")
    axs[1].set_title("Zoom: from the end of the heated zone to the tube outlet in the cell", loc="left")
    f = FIG / "tube_profiles.png"
    fig.savefig(f, dpi=130)
    plt.close(fig)
    return f


def exposure_fig():
    rows = []
    for j in OUT.glob("exposure_byuA-*-medium.json"):
        n = j.stem.replace("exposure_", "")
        r = json.loads((OUT / f"run_{n}.json").read_text())
        e = json.loads(j.read_text())
        rows.append((r["t_set_C"], r["q_sccm"], e))
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), constrained_layout=True, sharey=True)
    for ax, (key, lab) in zip(axs, (("w25", "within 25 K of the setpoint"), ("heated", "inside the 200 mm heated zone"))):
        for i, t in enumerate((750, 1000)):
            pts = sorted((q, e[key]) for tt, q, e in rows if tt == t)
            if not pts:
                continue
            q = np.array([p[0] for p in pts])
            mean = np.array([p[1]["mean"] for p in pts])
            lo = np.array([p[1]["p05"] for p in pts])
            hi = np.array([p[1]["p95"] for p in pts])
            ax.fill_between(q, lo, hi, color=SERIES[i], alpha=0.15, lw=0)
            ax.plot(q, mean, "-o", color=SERIES[i], lw=2, ms=6, mec="white", mew=1.2, label=f"{t} °C setpoint, mean")
        ax.axhline(1.0, color=INK, lw=1.0, ls="--")
        ax.text(205, 1.04, "REQ-302: at least 1 s", fontsize=8.5, color=INK)
        ax.axvline(1200, color=INK2, lw=0.8, ls=":")
        ax.text(1190, 0.03, "BYU flow\n1200 sccm", ha="right", fontsize=8, color=INK2, transform=ax.get_xaxis_transform())
        ax.set_xscale("log")
        ax.set_xticks([200, 400, 600, 800, 1200])
        ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
        ax.get_xaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xlabel("Total flow (sccm, BYU recipe A composition)")
        ax.set_title(f"Time {lab}", loc="left", fontsize=10.5)
    axs[0].set_ylabel("Time per gas parcel (s); band: 5th to 95th percentile")
    axs[0].legend(loc="upper right", fontsize=8.5)
    axs[0].set_yscale("log")
    axs[0].set_yticks([0.2, 0.3, 0.5, 1, 2, 3, 5])
    axs[0].get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    axs[0].get_yaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())
    f = FIG / "tube_exposure.png"
    fig.savefig(f, dpi=130)
    plt.close(fig)
    return f


def field_fig(work: Path, name="byuA-1200sccm-750C-medium"):
    d = np.load(work / name / "fields.npz")
    x, r, T = d["x"] * 1e3, np.r_[0.0, d["r"] * 1e3], d["T"] - 273.15
    T = np.column_stack([T[:, 0], T])
    xq, rq, Tq = d["xq"] * 1e3, d["rq"] * 1e3, d["Tq"] - 273.15
    fig, axs = plt.subplots(2, 1, figsize=(11, 5.4), constrained_layout=True)
    for ax, (xa, xb) in zip(axs, ((G.X_TUBE_START, -330), (-420, G.X_TUBE_END))):
        for xx, rr, TT in ((x, r, T), (xq, rq, Tq)):
            m = (xx >= xa) & (xx <= xb)
            X, Rr = np.meshgrid(xx[m], rr, indexing="ij")
            for sgn in (1, -1):
                cs = ax.pcolormesh(X, sgn * Rr, TT[m], cmap="inferno", vmin=20, vmax=760, shading="nearest")
        ax.set_xlim(xa, xb)
        ax.set_ylim(-G.TUBE_OD / 2, G.TUBE_OD / 2)
        ax.set_aspect(4)
        ax.set_ylabel("r (mm)")
        ax.grid(False)
        for xv in (G.X_FURNACE_C - G.HEATED_HALF, G.X_FURNACE_C + G.HEATED_HALF, G.X_SEAL0):
            if xa < xv < xb:
                ax.axvline(xv, color="white", lw=0.8, ls=":")
    axs[1].set_xlabel("x (mm), radial scale stretched 4x; quartz wall 2.25 mm thick at the top and bottom edges")
    fig.colorbar(cs, ax=axs, label="Temperature (°C)", shrink=0.9)
    axs[0].set_title("1200 sccm, 750 °C setpoint: gas and quartz temperature (inlet to the heated zone, then the "
                     "heated zone to the cell)", loc="left", fontsize=10)
    f = FIG / "tube_field.png"
    fig.savefig(f, dpi=130)
    plt.close(fig)
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="/tmp/cfd-runs/tube")
    a = ap.parse_args()
    FIG.mkdir(parents=True, exist_ok=True)
    for f in (profiles_fig(Path(a.work)), exposure_fig(), field_fig(Path(a.work))):
        print("figure", f)


if __name__ == "__main__":
    main()

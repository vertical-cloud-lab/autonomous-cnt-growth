"""Validation figure: Graetz heat-up (three meshes against the series solution), laminar residence-time distribution
without diffusion (against the exact segregated-flow F(t)), and Taylor-Aris dispersion (against the axial-dispersion
model with D_eff = D + U^2 R^2 / (48 D)).

Usage: python plot_validation.py   (reads out/, writes ../figures/validation.png)
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
FIG = HERE.parent / "figures"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]
INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True)
    # (a) Graetz
    gs = json.loads((OUT / "graetz_summary.json").read_text())
    ax = axs[0]
    for i, nr in enumerate((10, 20, 40)):
        a = np.genfromtxt(OUT / f"graetz_nr{nr}.csv", delimiter=",", names=True)
        err = gs["meshes"][str(nr)]["max_rel_err_theta_b_xstar_ge_0.005"] * 100
        ax.plot(a["xstar"], a["theta_b_openfoam"], color=SERIES[i], lw=1.6,
                label=f"OpenFOAM, {nr} cells across r (max error {err:.2f} %)")
    ax.plot(a["xstar"], a["theta_b_series"], "k--", lw=1.2, label="series solution (12 terms)")
    ax.set_xscale("log")
    ax.set_xlim(1e-3, 0.2)
    ax.set_xlabel("x* = x / (D Pe)")
    ax.set_ylabel("θ_b = (T_w - T_b) / (T_w - T_in)")
    ax.set_title("(a) Graetz heat-up in a tube, Pe 200", loc="left", fontsize=10.5)
    ax.legend(fontsize=8, loc="lower left")
    # (b) laminar RTD, no diffusion
    rs = json.loads((OUT / "rtd_summary.json").read_text())
    tau = rs["tau"]
    ax = axs[1]
    a = np.genfromtxt(OUT / "rtd_D0_foam.csv", delimiter=",", names=True)
    t, c = a["t_s"], a["c_outlet_fluxweighted"]
    Fc = np.cumsum(c) / np.sum(c) * rs["cases"]["D0"]["foam"]["recovered_fraction_outlet"]  # normalize by the injected amount
    th = np.linspace(0.5, 3, 300)
    ax.plot(th, 1 - 1 / (4 * th ** 2), "k--", lw=1.2, label="exact, segregated laminar flow")
    ax.plot((t - rs["pulse_s"] / 2) / tau, Fc, color=SERIES[0], lw=1.8, label="OpenFOAM (tracer pulse, outlet flux)")
    th6 = rs["cases"]["D0"]["theory"]
    ax.plot(th6["t_over_tau"], th6["F_walk"], "o", ms=6, mfc="white", mec=SERIES[1], mew=1.5,
            label="random walk (exposure.py method)")
    ax.set_xlim(0, 3)
    ax.set_xlabel("t / τ (τ = L / U_mean)")
    ax.set_ylabel("F(t), fraction of the gas out")
    ax.set_title("(b) Residence-time distribution, no diffusion", loc="left", fontsize=10.5)
    ax.legend(fontsize=8, loc="lower right")
    # (c) Taylor-Aris
    ax = axs[2]
    tay = rs["cases"]["Dtaylor"]
    a = np.genfromtxt(OUT / "rtd_Dtaylor_foam.csv", delimiter=",", names=True)
    t, c = a["t_s"], a["c_outlet_fluxweighted"]
    E = c / np.trapezoid(c, t)
    De, L, U = tay["theory"]["D_eff"], rs["L"], rs["Um"]
    tt = np.linspace(0.05, 3 * tau, 600)
    Em = L / np.sqrt(4 * np.pi * De * tt ** 3) * np.exp(-(L - U * tt) ** 2 / (4 * De * tt))
    ax.plot(tt / tau, Em * tau, "k--", lw=1.2, label="axial dispersion, D_eff (Taylor-Aris)")
    ax.plot(t / tau, E * tau, color=SERIES[0], lw=1.8, label="OpenFOAM, molecular D")
    f, w, th = tay["foam"], tay["walk"], tay["theory"]
    ax.text(0.98, 0.97, f"variance growth between planes (s²)\ntheory {th['dvar']:.3f}\nOpenFOAM {f['dvar']:.3f} "
            f"({(f['dvar'] / th['dvar'] - 1) * 100:+.1f} %)\nrandom walk {w['dvar']:.3f} "
            f"({(w['dvar'] / th['dvar'] - 1) * 100:+.1f} %)", transform=ax.transAxes, ha="right", va="top", fontsize=8.5,
            color=INK)
    ax.set_xlim(0.4, 1.8)
    ax.set_xlabel("t / τ")
    ax.set_ylabel("E(t) τ, outlet response")
    ax.set_title("(c) Taylor-Aris dispersion, D = 1.75 cm²/s", loc="left", fontsize=10.5)
    ax.legend(fontsize=8, loc="upper left")
    f = FIG / "validation.png"
    fig.savefig(f, dpi=130)
    print("figure", f)


if __name__ == "__main__":
    main()

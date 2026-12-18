"""Buoyancy in the horizontal preheat tube: compare the 3D runs with and without gravity (tube3d.py) with the
axisymmetric conjugate run of the same recipe, flow and set point (tube_cht.py).

The 3D runs take the quartz inner-wall temperature from the axisymmetric run, so they isolate the gas-side effect of
the buoyancy-driven secondary flow on the heat-up, the mixing-cup temperature and the plug-flow time within 10, 25 and
50 K of the set point. Writes tube/out/tube3d_compare_<case>.json and figures/tube3d_buoyancy.png.

Usage: python compare3d.py [--base byuA-1200sccm-750C] [--tset 750]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import geometry as G  # noqa: E402

FIG = HERE.parent / "figures"
X_HEATED_START = G.X_FURNACE_C - G.HEATED_HALF
X_HEATED_END = G.X_FURNACE_C + G.HEATED_HALF


def plug_times(x_mm, t_bulk, u_mean, t_set_k, heated=(X_HEATED_START, X_HEATED_END)):
    """Plug-flow times (s) at the mixing-cup mean speed: inside the heated zone and with the bulk gas within 10, 25
    and 50 K of the set point."""
    x = np.asarray(x_mm) * 1e-3
    dt = np.gradient(x) / np.asarray(u_mean)
    out = {"heated_s": float(np.sum(dt[(x_mm >= heated[0]) & (x_mm <= heated[1])]))}
    for k in (10, 25, 50):
        out[f"within_{k}K_s"] = float(np.sum(dt[np.abs(np.asarray(t_bulk) - t_set_k) <= k]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="byuA-1200sccm-750C")
    ap.add_argument("--tset", type=float, default=750.0)
    a = ap.parse_args()
    out_dir = HERE / "out"
    axi = np.genfromtxt(out_dir / f"profile_{a.base}-medium.csv", delimiter=",", names=True)
    t_set = a.tset + 273.15
    res = {"axisymmetric (no gravity, conjugate)": {
        **plug_times(axi["x_mm"], axi["T_bulk_K"], axi["u_mean_m_s"], t_set),
        "T_bulk_out_C": float(axi["T_bulk_K"][-1] - 273.15), "T_bulk_max_C": float(axi["T_bulk_K"].max() - 273.15)}}
    runs = {}
    for g in ("0", "1"):
        f = out_dir / f"profile_{a.base}-3d-g{g}.csv"
        if not f.exists():
            continue
        d = np.genfromtxt(f, delimiter=",", names=True)
        # u_mean from the axisymmetric mass flux scaled by the local bulk density (perfect gas at 1 atm: u ~ T_bulk)
        u_axi = np.interp(d["x_mm"], axi["x_mm"], axi["u_mean_m_s"])
        tb_axi = np.interp(d["x_mm"], axi["x_mm"], axi["T_bulk_K"])
        u = u_axi * d["T_bulk_K"] / tb_axi
        hz = (d["x_mm"] >= X_HEATED_START) & (d["x_mm"] <= X_HEATED_END)
        info = json.loads((out_dir / f"run_{a.base}-3d-g{g}.json").read_text())
        res[f"3D, gravity {'on' if g == '1' else 'off'}"] = {
            **plug_times(d["x_mm"], d["T_bulk_K"], u, t_set),
            "T_bulk_out_C": float(d["T_bulk_K"][-1] - 273.15), "T_bulk_max_C": float(d["T_bulk_K"].max() - 273.15),
            "top_minus_bottom_max_K_heated_zone": float(np.max(np.abs(d["T_top_K"] - d["T_bottom_K"])[hz])),
            "top_minus_bottom_max_K_anywhere": float(np.max(np.abs(d["T_top_K"] - d["T_bottom_K"]))),
            # the last 20 mm before the outlet boundary carry a cross-flow with no temperature difference behind it
            # (an artifact of the fixed-pressure outlet under gravity), so they are left out
            "secondary_speed_max_mm_s": float(d["u_secondary_max_m_s"][d["x_mm"] < G.X_TUBE_END - 20].max() * 1e3),
            "secondary_speed_max_mm_s_heated_zone": float(d["u_secondary_max_m_s"][hz].max() * 1e3),
            "secondary_speed_max_mm_s_last_20mm_outlet_artifact": float(
                d["u_secondary_max_m_s"][d["x_mm"] >= G.X_TUBE_END - 20].max() * 1e3),
            "bulk_age_out_s": float(d["age_bulk_s"][-1]),
            "cells": info.get("cells"), "iterations": info.get("iterations")}
        runs[g] = d
    (out_dir / f"tube3d_compare_{a.base}.json").write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        print(f"{k:40s} " + "  ".join(f"{kk} {vv:.3g}" for kk, vv in v.items() if isinstance(vv, float)))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pal = ["#257de0", "#f47230", "#00b894", "#f2a600"]   # validated categorical order (dataviz validator)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True)
    axs[0].plot(axi["x_mm"], axi["T_bulk_K"] - 273.15, color=pal[0], lw=2, label="axisymmetric, conjugate")
    for i, (g, d) in enumerate(sorted(runs.items())):
        axs[0].plot(d["x_mm"], d["T_bulk_K"] - 273.15, color=pal[1 + i], lw=2, ls="--" if g == "0" else "-",
                    label=f"3D, gravity {'on' if g == '1' else 'off'}")
    axs[0].axvspan(X_HEATED_START, X_HEATED_END, color="0.93", lw=0)
    axs[0].set_xlabel("x (mm), cell frame; gray band: 200 mm heated zone")
    axs[0].set_ylabel("Mixing-cup gas temperature (°C)")
    axs[0].set_title(f"{a.base}: bulk temperature", fontsize=11)
    if "1" in runs:
        d = runs["1"]
        axs[1].plot(d["x_mm"], d["T_top_K"] - 273.15, color=pal[1], lw=2, label="top of the bore, gravity on")
        axs[1].plot(d["x_mm"], d["T_bottom_K"] - 273.15, color=pal[2], lw=2, label="bottom of the bore, gravity on")
        if "0" in runs:
            axs[1].plot(runs["0"]["x_mm"], runs["0"]["T_centerline_K"] - 273.15, color=pal[3], lw=1.5,
                        label="centerline, gravity off")
        axs[1].axvspan(X_HEATED_START, X_HEATED_END, color="0.93", lw=0)
        axs[1].set_xlim(X_HEATED_START - 120, X_HEATED_END + 120)
    axs[1].set_xlabel("x (mm), cell frame")
    axs[1].set_ylabel("Gas temperature next to the wall (°C)")
    axs[1].set_title("Stratification across the bore (cells nearest the wall)", fontsize=11)
    for ax in axs:
        ax.grid(color="0.88", lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=9, frameon=False)
    FIG.mkdir(exist_ok=True)
    f = FIG / "tube3d_buoyancy.png"
    fig.savefig(f, dpi=120)
    print("figure", f)


if __name__ == "__main__":
    main()

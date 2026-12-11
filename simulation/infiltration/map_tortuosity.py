#!/usr/bin/env python3
"""Where does the fill stay uniform once the forest's gas tortuosity is uncertain? (labeled "Simulation")

The fill maps of run_cases.py (fill fraction when the top seals, over substrate temperature and
forest height) repeated at the ends of the tortuosity range diffusivity_check.py found: 0.54
(straight parallel fibers; what Song 2011's Si profile needs) and 4.4 (Kane 2018's TMA
diffusivity), besides the central 1. Three scenarios: BYU-like hot-wall furnace, and the
instrument's cold-wall cell with the gas preheater on and off; REQ-312 recipe at 86 kPa.

    python map_tortuosity.py [--out out] [--quick]

Writes out/map_tortuosity.json and out/fig_map_tortuosity.png. Run time about 2 min on 4 vCPUs.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

import cvi_model as cm
import params as P
import run_cases as rc

HERE = Path(__file__).resolve().parent
SCENS = ["hot-wall furnace (BYU-like)", "cold-wall, preheater on", "cold-wall, preheater off"]
TAUS = (0.54, 1.0, 4.4)


def row(args):
    scen, tau, H, T_list = args
    saved = P.FOREST["tau"]
    P.FOREST["tau"] = (tau,) + tuple(saved[1:])
    try:
        f = P.forest(H=H)
        out = []
        for T_C in T_list:
            p = rc.scenario_process(scen, T_C)
            res = cm.simulate(f, p, replace(rc.numerics(t_end=12 * 3600.0, N=60, n_out=61), stop_at_seal=True))
            s = cm.summarize(f, p, res)
            # NaN where the top had not sealed after 12 h (the slowest corner: 750 C, tallest forests)
            out.append(s.get("fill_fraction_at_seal", float("nan")))
        return out
    finally:
        P.FOREST["tau"] = saved


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    T_list = np.arange(750.0, 1001.0, 50.0 if a.quick else 25.0)
    H_list = np.geomspace(50e-6, 2000e-6, 6 if a.quick else 11)
    jobs = [(s, tau, H, T_list) for s in SCENS for tau in TAUS for H in H_list]
    with mp.get_context("fork").Pool(processes=min(4, mp.cpu_count())) as pool:
        rows = pool.map(row, jobs)
    fill = {}
    i = 0
    for s in SCENS:
        for tau in TAUS:
            fill[f"{s} | tau {tau:g}"] = np.array(rows[i:i + len(H_list)])
            i += len(H_list)

    # highest temperature at which the fill stays >= 0.9, per height (linear interpolation in T)
    def t90(F):
        out = []
        for fr in F:
            ok = np.where(fr >= 0.9)[0]
            if len(ok) == 0:
                out.append(None)
                continue
            j = ok[-1]
            if j == len(fr) - 1:
                out.append(float(T_list[-1]))
            else:
                out.append(float(np.interp(0.9, [fr[j + 1], fr[j]], [T_list[j + 1], T_list[j]])))
        return out
    t90s = {k: t90(v) for k, v in fill.items()}
    out = {"T_C": T_list.tolist(), "H_m": H_list.tolist(), "taus": list(TAUS),
           "fill_at_seal": {k: [[None if np.isnan(x) else x for x in r] for r in v.tolist()] for k, v in fill.items()},
           "T_max_for_fill_0p9_C": t90s, "cpu_s": round(time.time() - t0, 1)}
    (a.out / "map_tortuosity.json").write_text(json.dumps(out, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    PAL = {0.54: "#257de0", 1.0: "#f47230", 4.4: "#00b894"}
    LS = {0.54: "--", 1.0: "-", 4.4: ":"}
    fig, axs = plt.subplots(1, 3, figsize=(11.5, 4.0), sharey=True)
    for ax, s in zip(axs, SCENS):
        F1 = fill[f"{s} | tau 1"]
        ax.set_facecolor("0.82")  # cells left blank (NaN) show this gray: not sealed within 12 h
        pc = ax.pcolormesh(T_list, H_list * 1e6, np.ma.masked_invalid(F1), cmap="Blues", vmin=0, vmax=1, shading="nearest")
        for tau in TAUS:
            F = fill[f"{s} | tau {tau:g}"]
            ax.contour(T_list, H_list * 1e6, np.ma.masked_invalid(F), levels=[0.9], colors=[PAL[tau]], linestyles=LS[tau], linewidths=2.0)
            ax.plot([], [], color=PAL[tau], ls=LS[tau], lw=2.0, label=f"fill 0.9, tortuosity {tau:g}")
        ax.set_yscale("log")
        ax.set_title(s, fontsize=9)
        ax.set_xlabel("substrate temperature (C)")
        ax.grid(color="0.85", lw=0.5)
    axs[0].plot([], [], ls="none", marker="s", ms=8, color="0.82", label="not sealed within 12 h")
    axs[0].set_ylabel("forest height (µm)")
    axs[0].legend(fontsize=7, frameon=True, loc="upper right")
    fig.colorbar(pc, ax=axs, label="fill fraction when the top seals, tortuosity 1 (1 = uniform)", shrink=0.9)
    fig.suptitle("Simulation: the 0.9 fill boundary moves with the forest's tortuosity (REQ-312 recipe, 86 kPa)", fontsize=10)
    fig.savefig(a.out / "fig_map_tortuosity.png", dpi=150, bbox_inches="tight")

    md = ["# Uniform-fill boundary against the forest's tortuosity (simulation)", "",
          "Highest substrate temperature (C) at which the fill when the top seals stays at 0.9 or more, by forest height "
          "(none: below 0.9 at every temperature from 750 C). Runs whose top had not sealed after 12 h "
          "(750 C with the tallest cold-wall forests) are left out (null in the JSON).", ""]
    hdr = "| scenario | tortuosity | " + " | ".join(f"{h*1e6:.0f} µm" for h in H_list) + " |"
    md += [hdr, "|---|---|" + "---|" * len(H_list)]
    for s in SCENS:
        for tau in TAUS:
            vals = t90s[f"{s} | tau {tau:g}"]
            md.append(f"| {s} | {tau:g} | " + " | ".join("none" if v is None else (f">= {v:.0f}" if v >= T_list[-1] else f"{v:.0f}") for v in vals) + " |")
    md += ["", f"Run time {out['cpu_s']} s. Command: `python map_tortuosity.py`. Figure: out/fig_map_tortuosity.png."]
    (a.out / "map_tortuosity.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())

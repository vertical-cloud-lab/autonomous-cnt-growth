#!/usr/bin/env python3
"""Validation figure from the committed outputs (no model runs):
(a) BYU 200/250/300 um beam mean densities, model against measured (calibrate_byu.py), fit points
    and held-out points marked separately;
(b) Song 2011 Si depth profile in a 400 um BYU forest against the model at three spacings
    (validate_published.py, case V3).

    python fig_validation.py [--out out]

Writes out/fig_validation.png (labeled "Simulation").
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    cal = json.loads((a.out / "calibrate_byu.json").read_text())
    vp = json.loads((a.out / "validate_published.json").read_text())

    fig, axs = plt.subplots(1, 2, figsize=(10.0, 5.0))
    ax = axs[0]
    fit = cal["fit_table"]
    held = [h for h in cal["held_out"]["rows"] if not (h["width_um"] == 200.0 and abs(h["h2_sccm"] - 311) < 1)]
    marks = {200.0: "s", 250.0: "^", 300.0: "D"}
    for w in (200.0, 250.0, 300.0):
        sel = [h for h in held if h["width_um"] == w]
        ax.plot([h["rho_measured"] for h in sel], [h["rho_model"] for h in sel], marks[w], ms=5, mfc="white",
                mec="#f47230", mew=1.2, ls="none",
                label=f"held out: {w:.0f} um beams" + (", H2 396.5 and 492.4 sccm" if w == 200.0 else ", all H2 flows"))
    ax.plot([r["rho_measured"] for r in fit], [r["rho_model"] for r in fit], "o", ms=6, color="#257de0", ls="none",
            label="fit: 200 um beams, H2 311 sccm")
    ax.plot([0, 1500], [0, 1500], color="0.5", lw=0.8)
    ax.plot([0, 1500], [100, 1600], color="0.8", lw=0.6, ls="--")
    ax.plot([0, 1500], [-100, 1400], color="0.8", lw=0.6, ls="--")
    ax.set_xlim(0, 1500); ax.set_ylim(0, 1500)
    ax.set_xlabel("measured mean density (kg/m$^3$)")
    ax.set_ylabel("model mean density (kg/m$^3$)")
    f = cal["fit"]
    ax.set_title(f"(a) BYU carbon-infiltrated beams, 800-950 C\nfit RMS {f['rms_kg_m3']:.0f} kg/m$^3$; dashed: $\\pm$100 kg/m$^3$", fontsize=9)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    ax.grid(color="0.92")

    ax = axs[1]
    v3 = vp["V3_song2011"]
    depth = np.array(v3["depth_um"])
    ax.plot(v3["d_measured_nm"], depth, "o", color="0.15", ms=6, ls="none", label="measured (Song 2011, Fig. 2.10)")
    cols = {100.0: "#ee7fac", 125.0: "#f2a600", 150.0: "#257de0"}
    for r in v3["rows"]:
        if r["d0_nm"] != 8.0:
            continue
        ls = "-" if r["order"] == 0.5 else "--"
        ax.plot(r["d_model_nm"], depth, ls, color=cols[r["spacing_nm"]], lw=1.6,
                label=f"model, {r['spacing_nm']:.0f} nm spacing, order {r['order']:g} (RMS {r['rms_nm']:.1f} nm)")
    ax.invert_yaxis()
    ax.set_xlabel("coated tube diameter (nm)")
    ax.set_ylabel("depth below the forest top (um)")
    ax.set_title("(b) Si LPCVD into a 400 um BYU forest, 530 C, 150 mTorr, 40 min\n(top value fixes the rate; the profile tests transport)", fontsize=9)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2)
    ax.grid(color="0.92")
    fig.suptitle("Simulation: validation against BYU measurements", fontsize=10)
    fig.tight_layout()
    fig.savefig(a.out / "fig_validation.png", dpi=150)
    print(a.out / "fig_validation.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Figure: the Kodial viewport glass at a 950 C set point, with and without the fused-silica heat-shield disc
(simulation, medium cell mesh).

Left: the glass's radial temperature profile (thickness mean, azimuthal mean) from the steady cell fields.
Right: the glass's sleeve FE peak tension against SCHOTT's generic long-term 4-6 MPa; each bar spans the two ends of
that allowable. "No disc" takes its stress from the coarse field (the fine field is within 0.5 %); its temperature
profile is from the medium field like the others.

    python3 simulation/thermal-fea/viz/shield_figure.py      # writes out/figures/window_shield_disc.png
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "stress"))
sys.path.insert(0, str(HERE))
import viewport_stress as VS  # noqa: E402
from window_figure import C, GRID, INK, MUTED  # noqa: E402

# (cell case on the medium mesh, heat-shield mesh?, stress json, label)
CASES = [("h2ar60_950_bare", False, "h2ar60_950_bare", "no disc"),
         ("h2ar60_950_bare_hshield", True, "h2ar60_950_bare_hshield_medium", "disc, gray (stops all light)"),
         ("h2ar60_950_bare_hshield_sw35", True, "h2ar60_950_bare_hshield_sw35_medium", "disc clear to 3.5 um"),
         ("h2ar60_950_bare_hshield_sw40", True, "h2ar60_950_bare_hshield_sw40_medium", "disc clear to 4.0 um")]


def profile(case, heat_shield):
    z = np.load(ROOT / "out" / "cell" / "medium" / f"{case}_T.npz")
    cf = VS.CellField("medium", dict(zip(z["ids"].astype(int).tolist(), z["T"].astype(float))), heat_shield=heat_shield)
    r = np.linspace(0.0, VS.R_G, 81)
    th = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    out = {}
    for lab, yy in (("vac", VS.Y_VAC), ("mid", VS.Y_MID), ("air", VS.Y_AIR)):
        pts = np.array([(rr * math.cos(a), yy, rr * math.sin(a)) for rr in r for a in th])
        v, _ = cf(("VP_GLASS",), pts)
        out[lab] = v.reshape(len(r), len(th)).mean(1)
    return r, (out["vac"] + 4 * out["mid"] + out["air"]) / 6 - 273.15


def main():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw=dict(width_ratios=[1.15, 1.0]))
    offs = [5, 5, -12, 5]
    for i, (case, hs, _, lab) in enumerate(CASES):
        r, T = profile(case, hs)
        a1.plot(r, T, color=C[i], lw=2, label=lab)
        a1.annotate(f"{lab}  {T[0]:.0f} C", (r[0], T[0]), xytext=(4, offs[i]), textcoords="offset points",
                    fontsize=8.5, color=INK)
    a1.set_xlabel("radius from the glass center (mm)", color=INK)
    a1.set_ylabel("glass temperature, thickness mean (C)", color=INK)
    a1.set_title("Kodial glass at a 950 C set point", fontsize=11, color=INK, loc="left")
    a1.set_xlim(0, VS.R_G + 0.5)
    a1.legend(loc="upper right", frameon=False, fontsize=8, labelcolor=INK)
    y = np.arange(len(CASES))[::-1]
    for i, (_, _, sj, lab) in enumerate(CASES):
        pk = json.loads((ROOT / "out" / "stress" / f"{sj}.json").read_text())["headline"]["sleeve"]["peak_s1_MPa"]
        lo, hi = pk / 6.0, pk / 4.0
        a2.barh(y[i], hi - lo, left=lo, height=0.5, color=C[i])
        a2.annotate(f"{lab}: {pk:.1f} MPa", (hi, y[i]), xytext=(5, -3), textcoords="offset points", fontsize=8.5,
                    color=INK, bbox=dict(facecolor="white", edgecolor="none", pad=1.0), zorder=3)
    a2.axvline(1.0, color=MUTED, lw=1.2, ls="--")
    a2.annotate("allowable", (1.0, y[0] + 0.45), xytext=(4, 0), textcoords="offset points", fontsize=8.5, color=MUTED)
    a2.set_yticks([])
    a2.set_xlim(0, 2.9)
    a2.set_ylim(-0.6, len(CASES) - 0.3)
    a2.set_xlabel("peak tension / allowable (4-6 MPa)", color=INK)
    a2.set_title("Peak tension against the allowable", fontsize=11, color=INK, loc="left")
    for ax in (a1, a2):
        ax.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(MUTED)
        ax.tick_params(colors=MUTED, labelsize=9)
    fig.text(0.01, 0.01, "Simulation (run 1, medium cell mesh; steady). Sleeve FE peak against SCHOTT's generic 4-6 MPa; "
             "bars span that range. The heat-up was not run with the disc (it raised the bare glass's peak by 12 %).",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    out = ROOT / "out" / "figures" / "window_shield_disc.png"
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()

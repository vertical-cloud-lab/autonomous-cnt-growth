"""Figure: the viewport window at a 950 C set point, Kodial against sapphire (simulation).

Left: the window's radial temperature profile (thickness mean, azimuthal mean) from the steady cell fields.
Right: the window's peak tension as a share of its material's allowable. Kodial: sleeve FE peak against the generic
long-term 4-6 MPa (SCHOTT TIE-33); bars span the two ends of that allowable. Sapphire: free-disc rim hoop times the
Kodial sleeve FE's peak-to-free-disc factor (1.32), against the lower strength figure (300 MPa, Crystran). Sapphire
has no maker allowable; its bar spans the two ends of the makers' alpha E.

    python3 simulation/thermal-fea/viz/window_figure.py      # writes out/figures/window_kodial_sapphire.png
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
import viewport_stress as VS  # noqa: E402

# validated categorical palette (dataviz skill, light mode), fixed order
C = ["#257de0", "#f47230", "#00b894", "#f2a600"]
INK, MUTED, GRID = "#1f2328", "#59636e", "#d8dee4"
CASES = [("h2ar60_950_bare", "Kodial, opaque"), ("h2ar60_950_bare_gsw21", "Kodial, clear band passing"),
         ("h2ar60_950_bare_sapphire", "sapphire, gray"), ("h2ar60_950_bare_sapphire_sw", "sapphire, clear band passing")]
PEAK_FACTOR = 8.276 / 6.248      # Kodial sleeve FE: peak / rim hoop (h2ar60_950_bare.json, level 2)


def profile(case):
    z = np.load(ROOT / "out" / "cell" / "coarse" / f"{case}_T.npz")
    cf = VS.CellField("coarse", dict(zip(z["ids"].astype(int).tolist(), z["T"].astype(float))))
    r = np.linspace(0.0, VS.R_G, 81)
    th = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    out = {}
    for lab, yy in (("vac", VS.Y_VAC), ("mid", VS.Y_MID), ("air", VS.Y_AIR)):
        pts = np.array([(rr * math.cos(a), yy, rr * math.sin(a)) for rr in r for a in th])
        v, _ = cf(("VP_GLASS",), pts)
        out[lab] = v.reshape(len(r), len(th)).mean(1)
    return r, (out["vac"] + 4 * out["mid"] + out["air"]) / 6 - 273.15


def utilization():
    st = ROOT / "out" / "stress"
    rows = []
    for case, lab in CASES:
        if "sapphire" in case:
            d = json.loads((st / "analytic" / f"{case}_sapphire.json").read_text())
            hoops = [c["free_disc_thickness_mean"]["hoop_rim_MPa"] for c in d["cases"].values()]
            lo, hi = min(hoops) * PEAK_FACTOR / 300.0, max(hoops) * PEAK_FACTOR / 300.0
            note = f"{min(hoops) * PEAK_FACTOR:.1f}-{max(hoops) * PEAK_FACTOR:.1f} MPa of 300"
        else:
            d = json.loads((st / f"{case}.json").read_text())
            pk = d["headline"]["sleeve"]["peak_s1_MPa"]
            lo, hi = pk / 6.0, pk / 4.0
            note = f"{pk:.1f} MPa of 4-6"
        rows.append((lab, lo, hi, note))
    return rows


def main():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw=dict(width_ratios=[1.15, 1.0]))
    for i, (case, lab) in enumerate(CASES):
        r, T = profile(case)
        a1.plot(r, T, color=C[i], lw=2, label=lab)
        a1.annotate(f"{lab}  {T[0]:.0f} C", (r[0], T[0]), xytext=(4, 5 if i != 3 else -12), textcoords="offset points",
                    fontsize=8.5, color=INK)
    a1.set_xlabel("radius from the window center (mm)", color=INK)
    a1.set_ylabel("window temperature, thickness mean (C)", color=INK)
    a1.set_title("Window temperature at a 950 C set point", fontsize=11, color=INK, loc="left")
    a1.set_xlim(0, VS.R_G + 0.5)
    a1.legend(loc="center left", bbox_to_anchor=(0.0, 0.55), frameon=False, fontsize=8, labelcolor=INK)
    rows = utilization()
    y = np.arange(len(rows))[::-1]
    for i, (lab, lo, hi, note) in enumerate(rows):
        a2.barh(y[i], max(hi - lo, 0.03), left=lo, height=0.5, color=C[i])      # min width so the sapphire bars show
        a2.annotate(f"{lab}: {note}", (hi, y[i]), xytext=(5, -3), textcoords="offset points", fontsize=8.5, color=INK)
    a2.axvline(1.0, color=MUTED, lw=1.2, ls="--")
    a2.annotate("allowable", (1.0, y[0] + 0.45), xytext=(4, 0), textcoords="offset points", fontsize=8.5, color=MUTED)
    a2.set_yticks([])
    a2.set_xlim(0, 4.2)
    a2.set_ylim(-0.6, len(rows) - 0.3)
    a2.set_xlabel("peak tension / allowable", color=INK)
    a2.set_title("Peak tension against the allowable", fontsize=11, color=INK, loc="left")
    for ax in (a1, a2):
        ax.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(MUTED)
        ax.tick_params(colors=MUTED, labelsize=9)
    fig.text(0.01, 0.01, "Simulation (run 1, coarse cell mesh). Kodial: sleeve FE against SCHOTT's generic 4-6 MPa; "
             "sapphire: free disc x 1.32 against 300 MPa (no maker allowable). Bars span the allowable's or alpha E's range.",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    out = ROOT / "out" / "figures" / "window_kodial_sapphire.png"
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()

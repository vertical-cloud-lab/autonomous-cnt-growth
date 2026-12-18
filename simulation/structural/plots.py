#!/usr/bin/env python3
"""Figures for Run 4 from the committed result files (no model runs).

    /tmp/sv/bin/python simulation/structural/plots.py     # writes out/fig_options.png, fig_joint_sweep.png, fig_image_motion.png

Palette: the dataviz skill's validated categorical slots 1 to 4 (blue, orange, aqua, yellow; checked with its
validate_palette.js, light surface), each series also has its own marker shape and a direct label.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
C = ["#257de0", "#f47230", "#00b894", "#f2a600"]
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "text.color": TXT, "axes.spines.top": False, "axes.spines.right": False,
                     "font.family": "DejaVu Sans"})


def stamp(fig, note):
    fig.text(0.01, 0.005, note, fontsize=7, color=TXT2, ha="left", va="bottom")


def options():
    d = json.loads((OUT / "study.json").read_text())["design"]
    names = [r["name"] for r in d]
    f1 = [r["f_hz"][0] for r in d]
    # the first mode of the bench itself (not a part on its own mounts): skip modes whose main part is the pump
    f_bench = []
    for r in d:
        fb = next((q["f"] for q in r["modes"] if q["main"] not in ("pump",)), r["f_hz"][0])
        f_bench.append(fb)
    kg = [150.0 / r["H2_gate_dy_mm"] for r in d]
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 5.6), sharey=True, gridspec_kw=dict(wspace=0.08))
    y = list(range(len(names)))[::-1]
    for ax, vals, title, xl in ((axs[0], f_bench, "First mode (Hz)", "Hz"),
                                (axs[1], kg, "Gate face stiffness along Y (N/mm)", "N/mm")):
        ax.hlines(y, 0, vals, color=C[0], lw=2)
        ax.plot(vals, y, "o", color=C[0], ms=7, mec="white", mew=1.5)
        for yy, v in zip(y, vals):
            ax.text(v * 1.02 + (0.2 if xl == "Hz" else 10), yy, f"{v:.1f}" if xl == "Hz" else f"{v:.0f}", va="center", fontsize=8, color=TXT)
        ax.set_title(title, fontsize=9.5, loc="left", color=TXT)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.set_xlim(0, max(vals) * 1.18)
    axs[0].axvline(16.7, color=TXT2, lw=1, ls="--")
    axs[0].text(16.5, y[-1] - 0.45, "16.7 Hz: rigid\n(ASCE 7-22)", fontsize=7.5, color=TXT2, va="top", ha="right")
    axs[0].set_ylim(y[-1] - 1.4, y[0] + 0.6)
    axs[0].set_yticks(y)
    axs[0].set_yticklabels(names, fontsize=8)
    fig.suptitle("Growth bench: bracing, base and mounting options (simulation, not measured)", x=0.01, ha="left", fontsize=11)
    stamp(fig, "Run 4 study.py, plate mesh 30 mm, joints 3.5 kN m/rad. First mode: modes of the pump on its own mounts left out. "
               "R0 = diagonals in four panels + anchored feet\n+ gas panel knee braces + 30 x 60 rails under the cell stands.")
    fig.subplots_adjust(left=0.33, right=0.98, top=0.88, bottom=0.1)
    fig.savefig(OUT / "fig_options.png", dpi=150)
    plt.close(fig)


def joint_sweep():
    d = json.loads((OUT / "study.json").read_text())["sensitivity"]
    pts = []
    for r in d:
        n = r["name"]
        if n == "nominal":
            pts.append((3.5, r))
        elif n.startswith("joint ") and "kN" in n:
            pts.append((float(n.split()[1]), r))
    pts.sort(key=lambda t: t[0])
    rigid = next(r for r in d if r["name"] == "joint rigid")
    k = [t[0] for t in pts]
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.6), gridspec_kw=dict(wspace=0.3))
    for ax, key, title, fmt in ((axs[0], lambda r: r["f_hz"][0], "First mode (Hz)", "{:.1f}"),
                                (axs[1], lambda r: r["H2_substrate_dy_mm"], "Substrate motion under a 150 N push (mm)", "{:.2f}")):
        v = [key(t[1]) for t in pts]
        ax.plot(k, v, "-o", color=C[0], lw=2, ms=6, mec="white", mew=1.2)
        ax.axhline(key(rigid), color=TXT2, lw=1, ls="--")
        ax.text(k[0], key(rigid), "  rigid joints", fontsize=7.5, color=TXT2, va="bottom")
        ax.axvspan(0.15, 0.64, color=GRID, lw=0)
        ax.set_xscale("log")
        ax.set_xlim(0.12, 25)
        ax.set_xticks([0.2, 0.5, 1, 2, 5, 10, 20])
        ax.set_xticklabels(["0.2", "0.5", "1", "2", "5", "10", "20"])
        ax.minorticks_off()
        ax.set_xlabel("Bracket joint rotational stiffness (kN m/rad)")
        ax.set_title(title, fontsize=9.5, loc="left")
        ax.grid(color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for kk, vv in zip(k, v):
            if kk in (0.5, 3.5, 20.0):
                ax.annotate(fmt.format(vv), (kk, vv), textcoords="offset points", xytext=(4, 6), fontsize=7.5)
    axs[0].text(0.16, axs[0].get_ylim()[0] + 0.2, "Kopets'\nmeasured\nbrackets", fontsize=7, color=TXT2, va="bottom")
    fig.suptitle("Bench as designed: sensitivity to the bracket joints (simulation)", x=0.01, ha="left", fontsize=11)
    stamp(fig, "Run 4 study.py part 1. Nominal 3.5 kN m/rad (Kopets et al. 2022; Golewski and Sadowski 2019); shaded: "
               "0.15 to 0.64, back-calculated from Kopets' measured brackets.")
    fig.subplots_adjust(left=0.07, right=0.98, top=0.82, bottom=0.2)
    fig.savefig(OUT / "fig_joint_sweep.png", dpi=150)
    plt.close(fig)


def image_motion():
    v = json.loads((OUT / "vib.json").read_text())
    order = ["D: slab on grade, NIST-A", "C: slab on grade, VC-D", "B: upper floor, VC-B ambient",
             "A: upper floor, VC-A envelope", "E: poor upper floor, ISO operating theater"]
    short = ["NIST-A\n(quiet slab)", "VC-D\n(slab on grade)", "VC-B\n(upper floor)", "VC-A\n(upper floor,\nenvelope)",
             "ISO op. theater\n(poor upper floor)"]
    pick = [("as designed", "As designed"),
            ("braced and anchored bench, TR6 post as designed", "Braced and anchored, TR6 post"),
            ("recommended: braced and anchored bench, pump isolation, pedestal post", "Recommended, pedestal post on the deck"),
            ("as designed bench, pedestal post carried by the cell", "As designed, pedestal post on the cell")]
    marks = ["o", "s", "D", "^"]
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    x = list(range(len(order)))
    for i, (key, lab) in enumerate(pick):
        cfg = next(c for c in v["configs"] if c["config"] == key)
        y = []
        for fl in order:
            per = cfg["floor"][f"{fl} | zeta 0.02"]
            y.append(max(per[a]["image_z"] for a in "xyz") * 1e6)
        ax.plot(x, y, "-", color=C[i], lw=2, marker=marks[i], ms=7, mec="white", mew=1.2, label=lab)
        ax.annotate(lab, (x[-1], y[-1]), textcoords="offset points", xytext=(8, 0), fontsize=7.5, color=TXT, va="center")
    for val, txt, f in ((2.0, "REQ-401: 2 um (1 sigma)", 1.08), (0.5, "REQ-405: 0.5 um", 0.62)):
        ax.axhline(val, color=TXT2, lw=1, ls="--")
        ax.text(-0.1, val * f, txt, fontsize=7.5, color=TXT2)
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(short, fontsize=8)
    ax.set_xlim(-0.2, len(order) + 1.3)
    ax.set_ylabel("Image motion in the height direction, RMS (um)")
    ax.grid(axis="y", color=GRID, lw=0.8, which="both")
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", fontsize=7.5, frameon=False)
    ax.set_title("In-situ camera vs substrate under floor vibration, worst axis, 2 % damping (simulation)", fontsize=10.5, loc="left")
    stamp(fig, "Run 4 vib.py: the camera's aim point minus the substrate, 1 to 100 Hz; floor spectra are the generic "
               "one-third-octave criteria (Amick et al. 2005; ISO), each applied along X, Y and Z.")
    fig.subplots_adjust(left=0.08, right=0.98, top=0.92, bottom=0.2)
    fig.savefig(OUT / "fig_image_motion.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    options()
    joint_sweep()
    image_motion()
    print("written")

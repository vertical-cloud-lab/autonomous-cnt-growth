#!/usr/bin/env python3
"""Figure: run-to-run error in pore size for the three readings, from out/side_view.json (issue 122, 2027-01-01).

    python metrology/pore-structure/droplet/figure_side_view.py      # writes out/fig_side_view_errors.png
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
EMPH, GRAY, LIGHT, INK = "#C0392B", "#6B6B6B", "#C9C9C9", "#222222"
READINGS = [("C", "Needle, whole curve (proposed)"), ("B", "Needle, circular phase (PR 124)"),
            ("A", "Free drop from above (before)")]


def main():
    d = json.loads((OUT / "side_view.json").read_text())
    rows = [r for r in d["errors"] if r["wettable"]]
    forests = []
    for r in rows:
        if r["label"] not in forests:
            forests.append(r["label"])
    by = {(r["label"], r["reading"]): r for r in rows}
    model = d["noise"]["model_run"] * 100
    fig, ax = plt.subplots(figsize=(12.0, 7.4))
    fig.subplots_adjust(left=0.285, right=0.995, top=0.86, bottom=0.11)
    y, yt, ylab = 0.0, [], []
    for fi, fl in enumerate(forests):
        for k, (m, name) in enumerate(READINGS):
            r = by[(fl, m)]
            inst, run, after = 100 * r["gap_inst"], 100 * r["gap_run"], 100 * r["gap_after"]
            col = EMPH if m == "C" else GRAY
            ax.plot([inst, run], [y, y], color=LIGHT if m != "C" else "#E8A99F", lw=6, solid_capstyle="butt",
                    zorder=1)
            ax.plot(inst, y, "o", ms=8, mfc="white", mec=col, mew=2, zorder=3)
            ax.plot(run, y, "o", ms=8, color=col, zorder=3)
            ax.plot(after, y, "|", ms=14, mew=2, color=col, zorder=3)
            if fi == 0:
                ax.text(16.6, y, name, va="center", ha="left", fontsize=11, color=col)
            y -= 1.0
        yt.append(y + 2.0)
        ylab.append(fl)
        y -= 0.9
    ax.axvline(model, color=INK, lw=1, ls=(0, (4, 3)), zorder=0)
    ax.text(model + 0.15, y + 1.3, f"assumed {model:.0f} % model error", fontsize=11, color=INK, va="center")
    r0 = by[(forests[0], "C")]
    ax.annotate("instrument only", xy=(100 * r0["gap_inst"], 0), xytext=(0.4, 1.05), fontsize=11, color=INK,
                va="bottom", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
    ax.annotate("run to run", xy=(100 * r0["gap_run"], 0), xytext=(8.6, 1.05), fontsize=11, color=INK,
                va="bottom", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
    ax.annotate("after SEM calibration", xy=(100 * r0["gap_after"], 0), xytext=(12.0, 1.05), fontsize=11,
                color=INK, va="bottom", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
    ax.set_yticks(yt)
    ax.set_yticklabels(ylab, fontsize=11.5)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 24.2)
    ax.set_xticks(range(0, 17, 2))
    ax.spines["bottom"].set_bounds(0, 16)
    ax.set_ylim(y + 0.6, 2.2)
    ax.set_xlabel("Error in the gap between tubes, one standard deviation (%)", fontsize=12, x=16 / 24.2 / 2,
                  ha="center")
    ax.tick_params(axis="x", labelsize=11)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.suptitle("Instrument noise is 2 to 7 %; the assumed 8 % model error sets every reading near 9 %",
                 x=0.02, ha="left", fontsize=15, fontweight="bold")
    fig.text(0.02, 0.905, "Hexadecane on filled twins, 6 x 13 mm window; the same noise for all three readings. "
             "The mean pore size 4V/S gives the same within 2 points, usually 1.", fontsize=11, color=GRAY)
    try:
        sha = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                             cwd=HERE).stdout.strip()
    except Exception:
        sha = "?"
    fig.text(0.02, 0.02, f"SIMULATED ({d['n']} runs per forest, side_view.py at {sha}); not measured. "
             "Bars: instrument only (open) to run to run (filled); tick: after SEM calibration.",
             fontsize=10, color=GRAY)
    fig.savefig(OUT / "fig_side_view_errors.png", dpi=150)
    print("wrote", OUT / "fig_side_view_errors.png")


if __name__ == "__main__":
    main()

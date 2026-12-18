#!/usr/bin/env python3
"""Where the image motion comes from: cumulative RMS of the camera's height-direction image motion against frequency
(Run 4).

    /tmp/sv/bin/python simulation/structural/fig_spectrum.py    # writes out/fig_image_spectrum.png and .json

VC-A upper floor (vib.py's spectrum), 2 % damping, floor motion along X, Y and Z summed as uncorrelated, so the end
values are the root-sum-square numbers in parentheses in out/vib.md. Simulation, not measured. Palette and style
as plots.py (the dataviz skill's validated categorical slots 1 to 4), with direct labels.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "fe"))
from bench_model import build, BenchParams  # noqa: E402
import vib  # noqa: E402
import plots  # noqa: E402  (style and palette)

import matplotlib.pyplot as plt  # noqa: E402

FLOOR = "A: upper floor, VC-A envelope"
ZETA = 0.02
CONFIGS = [
    ("As designed (TR6 post on the deck)", vib.CONFIGS["as designed"]),
    ("Braced, TR6 post kept", vib.CONFIGS["braced and anchored bench, TR6 post as designed"]),
    ("Recommended (pedestal post on the deck)", vib.CONFIGS["recommended: braced and anchored bench, pump isolation, pedestal post"]),
    ("Recommended, post carried by the cell", vib.CONFIGS["recommended, with the pedestal post carried by the cell"]),
]


def main():
    f, Sa = vib.band_psd(vib.FC, vib.FLOORS[FLOOR])
    curves = []
    for name, kw in CONFIGS:
        m, info = build(BenchParams(h=30.0, **kw))
        S = vib.modal_setup(m, n_modes=80)
        pts = {"image_z": vib.point_set(info)["image_z"]}
        psd = np.zeros_like(f)
        for ax in range(3):
            _, res = vib.base_response(m, info, S, ax, ZETA, f, Sa, pts)
            psd += np.abs(res["image_z"]) ** 2 * Sa
        cum = np.sqrt(np.concatenate([[0.0], np.cumsum(0.5 * (psd[1:] + psd[:-1]) * np.diff(f))])) * 1e6
        curves.append(dict(name=name, overrides={k: (list(v) if isinstance(v, tuple) else v) for k, v in kw.items()},
                           total_um=float(cum[-1]), f_half_hz=float(f[np.searchsorted(cum, cum[-1] / np.sqrt(2))]),
                           cum=cum))
        print(name, round(float(cum[-1]), 3), flush=True)
    fig, ax = plt.subplots(figsize=(8.6, 4.9))
    for c, col, mk in zip(curves, plots.C, ("o", "s", "^", "D")):
        ax.plot(f, c["cum"], color=col, lw=2)
        ax.plot(f[-1], c["cum"][-1], mk, color=col, ms=8, mec="white", mew=1.5)
        ax.text(f[-1] * 1.04, c["cum"][-1], f"{c['name']}: {c['total_um']:.2f} um", va="center", fontsize=8, color=plots.TXT)
    ax.axhline(2.0, color=plots.TXT2, lw=1, ls="--")
    ax.text(1.0, 2.15, "REQ-401: 2 um", fontsize=7.5, color=plots.TXT2)
    ax.axhline(0.5, color=plots.TXT2, lw=1, ls=":")
    ax.text(1.0, 0.535, "REQ-405: 0.5 um", fontsize=7.5, color=plots.TXT2)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.9, 112)
    ax.set_ylim(0.01, 40)
    ax.set_xticks([1, 2, 5, 10, 20, 50, 100])
    ax.set_xticklabels(["1", "2", "5", "10", "20", "50", "100"])
    ax.set_yticks([0.01, 0.1, 1, 10])
    ax.set_yticklabels(["0.01", "0.1", "1", "10"])
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Image motion in height, RMS up to this frequency (um)")
    ax.grid(color=plots.GRID, lw=0.8, which="major")
    ax.set_axisbelow(True)
    ax.legend([plt.Line2D([], [], color=col, lw=2, marker=mk, mec="white") for col, mk in zip(plots.C, ("o", "s", "^", "D"))],
              [c["name"] for c in curves], loc="upper left", fontsize=8, frameon=False)
    fig.subplots_adjust(right=0.62, bottom=0.21, top=0.9)
    fig.suptitle("Where the camera's image motion comes from: VC-A upper floor (simulation, not measured)", x=0.01,
                 ha="left", fontsize=10.5)
    plots.stamp(fig, "Run 4 fig_spectrum.py: floor motion along X, Y and Z (uncorrelated), 2 % damping, 80 modes plus "
                     "the static correction. Steps in a curve are modes.\n"
                     "As designed: the sway at 4 Hz and the deck's vertical modes at 24 to 31 Hz. Braced with the TR6: "
                     "the cell's sway at 20.7 and 22.7 Hz meets the TR6 post's 22.6 Hz.\n"
                     "Recommended: the cell's sway at 21 Hz, then the pedestal post's own modes (55 to 61 Hz on the deck, "
                     "69 and 81 Hz on the cell).")
    fig.savefig(HERE / "out" / "fig_image_spectrum.png", dpi=150)
    out = dict(script="fig_spectrum.py", floor=FLOOR, zeta=ZETA,
               curves=[{k: v for k, v in c.items() if k != "cum"} for c in curves])
    (HERE / "out" / "fig_image_spectrum.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

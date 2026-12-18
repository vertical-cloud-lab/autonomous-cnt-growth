"""Figure: calibrated model (chain, final resolution) against the published compression data."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CAL = ROOT / "out" / "calibration"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
COLORS = {"S": "#4C72B0", "L": "#55A868", "M": "#C44E52", "D": "#8172B2"}


def main():
    fig, axes = plt.subplots(1, 4, figsize=(15, 3.8))
    for ax, cls in zip(axes, "SLMD"):
        d = json.loads((CAL / f"{cls}.json").read_text())
        e, s = np.loadtxt(CAL / f"{cls}_curve.csv", delimiter=",", skiprows=1).T
        col = COLORS[cls]
        ax.plot(e, s / 1e6, color=col, lw=1.6, label="model (simulation)")
        t = d["targets"]
        pts = np.array(t["points"])
        ax.plot(pts[:, 0], pts[:, 1] / 1e6, "ko", ms=5, mfc="white", label="published (read off)")
        if t.get("peak"):
            ax.axhline(t["peak"][1] / 1e6, color="0.5", ls=":", lw=1, label="published peak stress")
        if t.get("final_strain") is not None:
            ax.plot([t["final_strain"]], [0.0], "k^", ms=7, mfc="white", label="published residual strain")
        r = d["final_run"]
        txt = f"dissipated {r['dissipated_fraction'] * 100:.0f} %"
        if t.get("diss_frac"):
            txt += f" (published {t['diss_frac'] * 100:.0f} %)"
        txt += f"\nresidual strain {r['final_strain']:.2f}"
        if t.get("W_diss"):
            txt += f"\ndissipated {r['dissipated_J_per_m3'] / 1e6:.2f} MJ/m$^3$ (published {t['W_diss'] / 1e6:.2f})"
        ax.text(0.03, 0.97, txt, transform=ax.transAxes, va="top", fontsize=7.5)
        name, src = d["label"].split(" (", 1)
        ax.set_title(f"class {cls}: {name}\n({src}", fontsize=8.5)
        ax.set_xlabel("nominal strain")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("nominal stress (MPa)")
    axes[0].legend(fontsize=7, loc="center left")
    axes[1].legend(fontsize=7, loc="lower right")
    fig.suptitle("Forest classes: homogenized model calibrated to published uniaxial compression (simulation)", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "calibration.png", dpi=150)
    print("wrote", FIG / "calibration.png")


if __name__ == "__main__":
    main()

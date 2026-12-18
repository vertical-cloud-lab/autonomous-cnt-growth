#!/usr/bin/env python3
"""Animate two termination hypotheses that give the same areal-mass curve but different heights.

    python animate_termination.py --out /tmp/termination_m2_m4.mp4      # about 1 min

M2: tubes die one by one (Weibull lifetimes, tau_d, shape k); the live tubes keep growing at v0 and carry
the forest, so the height rises linearly and new slices get sparser (no collective stop within the run).
M4: tubes die one by one and stay where they stopped; the forest front slows with the live fraction.
With M4's lifetime set to tau_d * 2^(1/k), M4's areal mass equals M2's exactly (models.identities()), so
optical absorbance, which tracks areal mass, cannot tell them apart; height can. Root growth: the newest
material is at the bottom, so each column shows the density of every slice where it sits now.
Model curves from models.py; labeled "simulation".
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.animation import FFMpegWriter  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import G_UM_TO_UG_CM2, m2, m4  # noqa: E402

INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
C2, C4 = "#257de0", "#f47230"  # categorical order: M2 first, M4 second


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--seconds", type=float, default=12.0)
    a = ap.parse_args()
    v0, k, tau_d, rho0, T = 1.0, 0.6, 600.0, 0.03, 2400.0  # um/s, -, s, g/cm3, s (40 min)
    tau4 = tau_d * 2 ** (1 / k)
    t = np.linspace(0.0, T, 1201)
    H2, M2 = m2(t, v0, tau_d, k, 1e-12, rho0, 0.0)
    H4, M4 = m4(t, v0, tau4, k, rho0, 0.0)
    assert np.max(np.abs(M2 - M4)) / M2.max() < 1e-9, "mass curves should coincide"
    f2 = np.exp(-(t / tau_d) ** k)  # live fraction; density of each new slice = rho0 * f
    f4 = np.exp(-(t / tau4) ** k)
    zmax = 1.05 * H2.max()
    z = np.linspace(0.0, zmax, 400)
    cmap = plt.get_cmap("Greys")

    def column(H, f, i):
        """Density at each height at time t[i]: the slice made at t' sits at H(t) - H(t')."""
        zz = H[i] - H[: i + 1]  # height of each slice made so far, from the top (t' = 0) down to the base
        rho = rho0 * f[: i + 1]
        col = np.full(z.shape, np.nan)
        inside = z <= H[i]
        if i > 0:
            col[inside] = np.interp(z[inside], zz[::-1], rho[::-1])
        return col

    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.text(0.02, 0.95, "Same areal mass, different height: two termination hypotheses (model curves; simulation)",
             fontsize=14, color=INK)
    fig.text(0.02, 0.915, "M2: tubes die one by one and the live ones carry the forest up.   "
             "M4: dead tubes stay where they stopped and the front slows.", fontsize=10.5, color=MUTED)
    fig.text(0.02, 0.02, "Weibull lifetimes, k = 0.6 (Einarsson's median); M4's lifetime is M2's × 2^(1/k), which makes "
             "the mass curves identical. Absorbance tracks areal mass, so it cannot tell them apart; height can. "
             "Run 9.", fontsize=8.5, color=MUTED)
    axc = [fig.add_axes([0.06, 0.12, 0.13, 0.72]), fig.add_axes([0.21, 0.12, 0.13, 0.72])]
    axh = fig.add_axes([0.47, 0.53, 0.5, 0.31])
    axm = fig.add_axes([0.47, 0.12, 0.5, 0.31])
    ims = []
    for ax, lab, c in zip(axc, ("M2", "M4"), (C2, C4)):
        im = ax.imshow(np.full((len(z), 1), np.nan), extent=(0, 1, 0, zmax), origin="lower", aspect="auto",
                       cmap=cmap, vmin=0, vmax=rho0 * 1.05)
        ax.set_xticks([])
        ax.set_title(lab, fontsize=12, color=c, loc="center")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(colors=MUTED, labelcolor=INK, labelsize=8)
        ims.append(im)
    axc[0].set_ylabel("height above the substrate (µm)", fontsize=9)
    axc[1].set_yticklabels([])
    cb = fig.colorbar(ims[1], ax=axc, location="bottom", fraction=0.04, pad=0.03)
    cb.set_label("density of each slice (g/cm³)", fontsize=8.5)
    cb.ax.tick_params(labelsize=7.5)
    for ax, ylab in ((axh, "forest height (µm)"), (axm, "areal mass (mg/cm²)")):
        ax.set_xlim(0, T / 60)
        ax.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(colors=MUTED, labelcolor=INK, labelsize=8)
        ax.set_ylabel(ylab, fontsize=9)
    axm.set_xlabel("growth time (min)", fontsize=9)
    axh.set_ylim(0, zmax)
    axm.set_ylim(0, 1.05 * M2.max() / 1e3)
    lh2, = axh.plot([], [], color=C2, lw=2.2, label="M2")
    lh4, = axh.plot([], [], color=C4, lw=2.2, label="M4")
    lm2, = axm.plot([], [], color=C2, lw=2.2, label="M2")
    lm4, = axm.plot([], [], color=C4, lw=2.2, ls=(0, (4, 3)), label="M4 (dashed: on top of M2)")
    axh.legend(fontsize=8.5, frameon=False, loc="upper left")
    axm.legend(fontsize=8.5, frameon=False, loc="upper left")
    axh.set_title("Height: what a telecentric camera sees", fontsize=10, loc="left", color=INK)
    axm.set_title("Areal mass: what a balance, or optical absorbance, sees", fontsize=10, loc="left", color=INK)
    nfr = int(a.fps * a.seconds)
    hold = a.fps
    writer = FFMpegWriter(fps=a.fps, codec="libx264", extra_args=["-pix_fmt", "yuv420p", "-crf", "20"])
    with writer.saving(fig, a.out, dpi=100):
        for j in range(nfr + hold):
            i = min(int(round(j / max(nfr - 1, 1) * (len(t) - 1))), len(t) - 1)
            ims[0].set_data(column(H2, f2, i)[:, None])
            ims[1].set_data(column(H4, f4, i)[:, None])
            tm = t[: i + 1] / 60
            lh2.set_data(tm, H2[: i + 1])
            lh4.set_data(tm, H4[: i + 1])
            lm2.set_data(tm, M2[: i + 1] / 1e3)
            lm4.set_data(tm, M4[: i + 1] / 1e3)
            writer.grab_frame()
    print("wrote", a.out, f"({nfr + hold} frames); final heights {H2[-1]:.0f} and {H4[-1]:.0f} um, "
          f"mass {M2[-1] / 1e3:.2f} mg/cm2 (unit check: {G_UM_TO_UG_CM2} ug/cm2 per g/cm3 um)")


if __name__ == "__main__":
    main()

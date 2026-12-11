"""The viewport arm on the x = 0 plane for the purge cases: share of tube gas (s) and of gas that has touched the hot
stage (hz) in the time-mean flow, as maps of the arm's last 75 mm and as profiles along the arm's axis to the window.

Reads the tracer stage's cut plane (postProcessing/cuts/<time>/x0.xy) of each case in /tmp/cfd-runs/cell3d and the
summaries in cell3d/out; writes figures/cell_viewport_sleeve.png and cell3d/out/viewport_axis_profiles.csv.

Usage: python plot_viewport.py purge200-m4 sleeve5-purge200-m4 sleeve10-purge200-m4 [more cases for the profiles]
           [--maps purge200-m4 sleeve5-purge200-m4 sleeve10-purge200-m4]   (maps for these only; default: all)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts"))
sys.path.insert(0, str(HERE.parent / "tube"))
from make_geometry import C, R  # noqa: E402
from post_cell import read_xy, tracer_time, _tri  # noqa: E402

FIG = HERE.parent / "figures"
OUT = HERE / "out"
PAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]  # validated categorical order (dataviz)
DASH = ["-", "--", "-.", (0, (5, 1.5, 1, 1.5, 1, 1.5)), ":", (0, (8, 2))]  # second encoding besides color
TEXT = "0.15"


def label(meta: dict) -> str:
    if meta.get("sleeve_r", 0) > 0:
        return (f"{meta['purge']:g} sccm through a {2 * meta['sleeve_r']:g} mm bore, "
                f"{meta['sleeve_l']:g} mm long")
    return f"{meta['purge']:g} sccm over the open {2 * R:.0f} mm window"


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mp
    import matplotlib.tri as mtri
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("--work", default="/tmp/cfd-runs/cell3d")
    ap.add_argument("--maps", nargs="*", default=None, help="cases to map (default: all)")
    a = ap.parse_args()
    cases = []
    for nm in a.names:
        case = Path(a.work) / nm
        meta = json.loads((case / "meta.json").read_text())
        d = read_xy(case / "postProcessing" / "cuts" / tracer_time(case) / "x0.xy")
        summ = json.loads((OUT / f"summary_{nm}.json").read_text())
        cases.append((nm, meta, d, summ))
    mapped = [c for c in cases if a.maps is None or c[0] in a.maps]
    n = len(mapped)
    fig = plt.figure(figsize=(4.3 * n + 1.2, 12.2), constrained_layout=True)
    gs = fig.add_gridspec(3, 2 * n, height_ratios=[1, 1, 1.05])
    y_lo = C - 75.0
    yy = np.linspace(0.0, C - 0.3, 600)
    prof = {"y_mm": yy}
    for row, (k, lab, cmap) in enumerate([("s", "Share of tube (process) gas", "cividis"),
                                          ("hz", "Share of gas that has touched the hot stage", "magma")]):
        for i, (nm, meta, d, summ) in enumerate(mapped):
            ax = fig.add_subplot(gs[row, 2 * i: 2 * i + 2])
            y, z = d["face_y"] * 1e3, d["face_z"] * 1e3
            sel = y > y_lo - 10
            tri = _tri(y[sel], z[sel], 9.0)
            cs = ax.tricontourf(tri, np.clip(d[k][sel], 0, 1), levels=np.linspace(0, 1, 41), cmap=cmap)
            rs, ls = meta.get("sleeve_r", 0.0), meta.get("sleeve_l", 0.0)
            kw = dict(facecolor="0.62", edgecolor="0.25", lw=0.6, zorder=5)
            if rs > 0:
                ax.add_patch(mp.Rectangle((C - ls, rs), ls, R - rs, **kw))
                ax.add_patch(mp.Rectangle((C - ls, -R), ls, R - rs, **kw))
            ax.plot([C, C], [-rs if rs > 0 else -R, rs if rs > 0 else R], color="#257de0", lw=3, zorder=6,
                    solid_capstyle="butt")
            ax.set_xlim(y_lo, C + 2)
            ax.set_ylim(-R - 2, R + 2)
            ax.set_aspect("equal")
            ax.set_xlabel("y (mm) along the viewport arm; window at the right")
            ax.set_ylabel("z (mm), up")
            w = summ["window_s_areaavg"] if k == "s" else summ["window_hz_areaavg"]
            ws = "below 1e-6" if abs(w) < 1e-6 else (f"{100 * w:.2f} %" if w < 0.01 else f"{100 * w:.0f} %")
            ax.set_title(f"{label(meta)}\nat the window (area mean): {ws}", fontsize=10, color=TEXT)
            if i == n - 1:
                fig.colorbar(cs, ax=ax, shrink=0.9, label=lab, ticks=np.linspace(0, 1, 6))

    for nm, meta, d, summ in cases:
        # profile along the arm's axis (x = z = 0), interpolated on the full plane
        tri_all = _tri(d["face_y"] * 1e3, d["face_z"] * 1e3, 9.0)
        for kk in ("s", "hz"):
            f = mtri.LinearTriInterpolator(tri_all, d[kk])
            prof[f"{kk}_{nm}"] = np.ma.filled(f(yy, np.zeros_like(yy)), np.nan)
    for j, (k, lab) in enumerate([("s", "Share of tube (process) gas on the arm's axis"),
                                  ("hz", "Share of hot-contacted gas on the arm's axis")]):
        ax = fig.add_subplot(gs[2, j * n: (j + 1) * n])
        for i, (nm, meta, d, summ) in enumerate(cases):
            ax.plot(yy, prof[f"{k}_{nm}"], color=PAL[i], ls=DASH[i], lw=2, label=label(meta))
        ax.axvline(C, color="0.45", lw=1, ls=":")
        ax.text(C - 1, 1.02, "window", ha="right", va="bottom", fontsize=9, color=TEXT)
        for k_, sl in enumerate(sorted({m.get("sleeve_l", 0.0) for _, m, _, _ in cases if m.get("sleeve_r", 0) > 0})):
            ax.axvline(C - sl, color="0.45", lw=1, ls="--")
            ax.text(C - sl - 1, 1.02 + 0.05 * k_, f"mouth, {sl:g} mm sleeve", ha="right", va="bottom", fontsize=8.5,
                    color=TEXT)
        ax.set_xlim(0, C + 2)
        ax.set_ylim(0, 1.13)
        ax.set_xlabel("y (mm) from the cell's center along the viewport arm")
        ax.set_ylabel(lab.replace(" on the arm's axis", ""))
        ax.set_title(lab, fontsize=10, color=TEXT)
        ax.grid(color="0.88", lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=8.5, frameon=False, loc="lower left")
    fig.suptitle("Viewport arm, x = 0 plane, time-mean flow (1200 sccm BYU recipe A, coupon at 750 °C;\n"
                 "the purge gas is the feed mixture and enters over the window, blue)", fontsize=11.5)
    FIG.mkdir(parents=True, exist_ok=True)
    f = FIG / "cell_viewport_sleeve.png"
    fig.savefig(f, dpi=110)
    plt.close(fig)
    cols = [c for c in prof]
    np.savetxt(OUT / "viewport_axis_profiles.csv", np.column_stack([prof[c] for c in cols]), delimiter=",",
               fmt="%.6g", header=("tracer shares on the viewport arm's axis (x = z = 0) from the x = 0 cut plane of "
                                   "each case's time-mean flow; s: tube gas, hz: hot-contacted gas\n" + ",".join(cols)),
               comments="# ")
    print("figure", f)


if __name__ == "__main__":
    main()

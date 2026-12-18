#!/usr/bin/env python3
"""Figures for option C's furnace-profile study, in the Doumont frame (media/figures-v3/style.py).

    python options/transient-c/profile/figures.py      # writes out/figures/<name>.png and .json
"""
from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TC = HERE.parent
OPT = TC.parent
REPO = HERE.parents[4]
for p in (str(REPO / "media" / "figures-v3"), str(OPT / "sweep-c"), str(TC), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import style as S  # noqa: E402
import common as C  # noqa: E402
import c_gas1d as G1  # noqa: E402
import family as F  # noqa: E402
import prior as PR  # noqa: E402

S.HERE = HERE
OUT = HERE / "out"
FIG = OUT / "figures"
TAG = "SIMULATED  |  1D tube model, Cantera CRECK, twin growth truth"
SRC = lambda path, what: dict(commit="file", path=f"simulation/coupled-cht/options/transient-c/profile/{path}",  # noqa
                              what=what)


def probe(a, shape, set_C=750.0):
    """What a bead on the tube's axis reads (C) along the growth furnace, gas practically off (prior.probe_profile)."""
    base = G1.furnace_profile
    G1.furnace_profile = F.make(a, shape, 0.0)
    try:
        r = G1.solve(None, set_C, gas=C.mixture(1.4, 0.0, "Ar", 0.0), sccm=50.0)
    finally:
        G1.furnace_profile = base
    x, Tv = PR.probe_profile(r)
    return x, Tv - 273.15


def fig_profiles():
    pri = json.loads((OUT / "prior_inputs.json").read_text())
    W = {(z["a_mm"], z["shape"]): z for z in pri["zones"]}
    zm = W[(100.0, "cos2")]["zone_2K_mm"]
    title = (f"A probe on the axis would find the model's ±2\u00a0°C zone {zm:.0f}\u00a0mm long; MTI states "
             f"60\u00a0mm")
    fig, ax = S.frame(title, tag="SIMULATED  |  1D tube model, gas off, 600 °C; MTI OTF-1200X-S page",
                      rect=(0.10, 0.20, 0.55, 0.56))
    best = max(W.values(), key=lambda z: z["weight"])
    for (a, sh), z in sorted(W.items()):
        if (a, sh) == (100.0, "cos2"):
            continue
        x, T = probe(a, sh, 600.0)
        ax.plot(x, T, color=S.LIGHT, lw=2.5 + 6 * z["weight"] / best["weight"], zorder=2)
    x, T = probe(100.0, "cos2", 600.0)
    ax.plot(x, T, color=S.EMPH, lw=S.LW, zorder=4)
    ax.add_patch(__import__("matplotlib").patches.Rectangle((-30, 598), 60, 4, color=S.INK, zorder=5))
    ax.set_xlim(-250, 250)
    ax.set_ylim(300, 610)
    ax.set_xticks([-200, -100, 0, 100, 200])
    ax.set_yticks([300, 400, 500, 600])
    ax.set_xlabel("distance from the growth furnace's center (mm)", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("probe on the axis (°C)", fontsize=S.TEXT, color=S.DARK)
    ax.text(1.02, (600 - 300) / 310, "MTI: 60 mm within ±2 °C", transform=ax.transAxes, fontsize=S.TEXT,
            color=S.INK, va="center")
    ax.text(1.02, (510 - 300) / 310, "model's profile", transform=ax.transAxes, fontsize=S.TEXT, color=S.EMPH,
            va="center")
    ax.text(1.02, (400 - 300) / 310, "17 others; the thicker,\nthe closer to the spec", transform=ax.transAxes,
            fontsize=S.TEXT, color=S.GRAY, va="center", linespacing=1.1)
    nums = dict(modeled_zone_2K_mm_600C=zm, spec_zone_mm=60, best_a_mm=best["a_mm"], best_shape=best["shape"],
                best_zone_2K_mm=best["zone_2K_mm"])
    S.save(fig, "profile_family", out=FIG, numbers=nums,
           sources=[SRC("out/prior_inputs.json", "2 K zones at 600 C and the prior weights"),
                    SRC("family.py", "the profile family"), SRC("prior.py", "how the weights are set")],
           notes="Lines: what a bead on the tube's axis reads (the radiative mean of the bore it sees, from the 1D "
                 "model's wall at 600 C with 50 sccm, gas practically off) for each profile; line width grows with the "
                 "prior weight from MTI's spec (60 mm within +/-2 C at 600 C). The wall itself reads 10 to 30 mm "
                 "longer zones (prior_inputs.json, zone_2K_mm_wall).")


def fig_spread():
    P = json.loads((OUT / "profile_prior.json").read_text())["per_point"]
    pts = ["center", "low", "high725", "high775"]
    lab = {"center": "center recipe", "low": "650 °C preheat", "high725": "1,700 sccm, 725 °C",
           "high775": "1,700 sccm, 775 °C"}
    off = [P[p]["outputs"]["coupon_offset_K"] for p in pts]
    hs = [P[p]["outputs"]["H_species_um"] for p in pts]
    ht = [P[p]["outputs"]["H_twin_law_um"] for p in pts]
    c = P["center"]["outputs"]
    title = (f"With the furnace unmeasured, the coupon may sit {c['coupon_offset_K']['p05']:.0f} to "
             f"{c['coupon_offset_K']['p95']:.0f}\u00a0K below the set point")
    fig, ax = S.frame(title, tag=TAG, rect=(0.30, 0.26, 0.17, 0.48))
    ax2 = fig.add_axes((0.53, 0.26, 0.17, 0.48))
    ax3 = fig.add_axes((0.765, 0.26, 0.175, 0.48))
    S.style_axes(ax2)
    S.style_axes(ax3)
    for i, p in enumerate(pts):
        y = len(pts) - 1 - i
        for axx, d in ((ax, off[i]), (ax2, hs[i]), (ax3, ht[i])):
            axx.plot([d["p05"], d["p95"]], [y, y], color=S.EMPH_LIGHT, lw=S.LW * 1.6, solid_capstyle="butt", zorder=2)
            axx.plot([d["p16"], d["p84"]], [y, y], color=S.EMPH, lw=S.LW * 1.6, solid_capstyle="butt", zorder=3)
            axx.plot([d["modeled"]], [y], marker="|", ms=40, mew=5, color=S.INK, zorder=4)
        ax.text(-0.04, y, lab[p], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=S.TEXT,
                color=S.EMPH if p == "center" else S.DARK)
    for axx in (ax, ax2, ax3):
        axx.set_ylim(-0.6, len(pts) - 0.4)
        axx.set_yticks([])
        axx.spines["left"].set_visible(False)
    lo = min(d["p05"] for d in off)
    hi = max(d["p95"] for d in off)
    ax.set_xlim(np.floor(lo / 5) * 5, np.ceil(hi / 5) * 5)
    hl = min(d["p05"] for d in hs)
    hh = max(d["p95"] for d in hs)
    ax2.set_xlim(np.floor(hl / 100) * 100, np.ceil(hh / 100) * 100)
    tl = min(d["p05"] for d in ht)
    th = max(d["p95"] for d in ht)
    ax3.set_xlim(np.floor(tl / 100) * 100, np.ceil(th / 100) * 100)
    ax.set_xlabel("coupon below\nset point (K)", fontsize=S.TEXT, color=S.DARK, linespacing=1.1)
    ax2.set_xlabel("height, species\nlink (µm)", fontsize=S.TEXT, color=S.DARK, linespacing=1.1)
    ax3.set_xlabel("height, twin's\nown law (µm)", fontsize=S.TEXT, color=S.DARK, linespacing=1.1)
    ax.set_xticks([10, 20])
    ax2.set_xticks(np.linspace(np.floor(hl / 100) * 100, np.ceil(hh / 100) * 100, 3)[::2])
    ax3.set_xticks([np.floor(tl / 100) * 100, np.ceil(th / 100) * 100])
    fig.text(0.30, 0.765, "dark bar 16–84 %, light bar 5–95 %, tick: the model", fontsize=S.TEXT,
             color=S.GRAY, ha="left", va="bottom")
    nums = {f"{p}_offset_p05_p50_p95": [round(off[i][k], 1) for k in ("p05", "p50", "p95")] for i, p in enumerate(pts)}
    nums.update({f"{p}_offset_modeled": round(off[i]["modeled"], 1) for i, p in enumerate(pts)})
    nums.update({f"{p}_H_species_p05_p50_p95": [round(hs[i][k]) for k in ("p05", "p50", "p95")] for i, p in enumerate(pts)})
    nums.update({f"{p}_H_species_modeled": round(hs[i]["modeled"]) for i, p in enumerate(pts)})
    nums.update({f"{p}_H_twin_law_p05_p50_p95": [round(ht[i][k]) for k in ("p05", "p50", "p95")] for i, p in enumerate(pts)})
    nums.update({f"{p}_H_twin_law_modeled": round(ht[i]["modeled"]) for i, p in enumerate(pts)})
    S.save(fig, "profile_spread", out=FIG, numbers=nums,
           sources=[SRC("out/profile_prior.json", "percentiles over the prior, per point"),
                    SRC("out/spread_runs.csv", "every profile run with its coupon and growth"),
                    SRC("analyze.py", "coupon temperature and growth for each run; Monte Carlo over the prior")],
           notes="Coupon: PR 89's 3D-fitted offset at the channel's temperature plus the profile's radiative term "
                 "(alpha from PR 89's one 3D check). Height: the species link at best-fit constants.")


def main() -> int:
    which = sys.argv[1:] or ["profiles", "spread"]
    if "profiles" in which:
        fig_profiles()
    if "spread" in which:
        fig_spread()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Figures for the reactor options (A today's cell, B heated from both sides, C hot-wall tube), in ping C's Doumont
frame (media/figures-v3/style.py, through viz/figures.py): one message as the title, direct labels, gray plus one
emphasis color, 1920 x 1080 at display size (title 64 px, all other text at least 48 px), a SIMULATED tag naming the
tools. Every figure is a full video frame as drawn.

    python options/figures.py coupons      # coupon maps A, B, C on one scale
    python options/figures.py history      # option C gas thermal history, four preheat settings, A's preheater
    python options/figures.py window       # option C window temperature and stress, with A's and B's viewport

Writes options/out/figures/<name>.png and .json (sources, every number shown, the style checks).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "viz"))
import figures as F  # noqa: E402  (viz/figures.py: loads media/figures-v3/style.py as S, sets the color map)

S = F.S
plt = F.plt
OUT = HERE / "out" / "figures"
SRC = lambda path, what: dict(commit="file", path=f"simulation/coupled-cht/{path}", what=what)  # noqa: E731
TOOLS = "OpenFOAM v2412 chtMultiRegionSimpleFoam, gmsh, Cantera CRECK"


def _coupon(path_npz: Path):
    z = np.load(path_npz)
    T = z["T"] - 273.15 if np.nanmax(z["T"]) > 673 else z["T"]
    return z["gx"] * 1e3, z["gy"] * 1e3, T


def coupons(b_case="optB2_top950_pre0", c_case="c_pre750", name="options_coupons"):
    """A, B and C coupon top faces side by side, each as its departure from its own center on one shared scale."""
    a_js = json.loads((ROOT / "out" / "cht" / "byua_950_sub15.json").read_text())
    b_js = json.loads((HERE / "out" / "b" / f"{b_case}.json").read_text())
    c_js = json.loads((HERE / "out" / f"{c_case}.json").read_text())
    data = [("A, today's cell", _coupon(ROOT / "out" / "cht" / "byua_950_sub15_coupon.npz"), a_js),
            ("B, heated both sides", _coupon(HERE / "out" / "b" / f"{b_case}_coupon.npz"), b_js),
            ("C, hot-wall tube", _coupon(HERE / "out" / f"{c_case}_coupon.npz"), c_js)]
    rng = {lab: js["coupon_top"]["range_K"] for lab, _, js in data}
    lo = -max(js["coupon_top"]["center_C"] - js["coupon_top"]["min_C"] for _, _, js in data)
    hi = max(js["coupon_top"]["max_C"] - js["coupon_top"]["center_C"] for _, _, js in data)
    lo, hi = min(lo, -1.0), max(hi, 1.0)
    rb, rc = rng["B, heated both sides"], rng["C, hot-wall tube"]
    title = (f"Across the 15 mm coupon, B spans {rb:.1f} K and C {rc:.1f} K, against "
             f"{rng[chr(65) + ', today' + chr(39) + 's cell']:.1f} K in today's cell")
    w = 0.22
    x0 = 0.07
    fig, ax0 = S.frame(title, tag="SIMULATED, " + TOOLS.replace(", Cantera CRECK", ""), rect=(x0, 0.25, w, w * 16 / 9))
    axes = [ax0] + [fig.add_axes((x0 + i * (w + 0.045), 0.25, w, w * 16 / 9)) for i in range(1, 3)]
    nums = {}
    for ax, (lab, (gx, gy, T), js) in zip(axes, data):
        ct = js["coupon_top"]
        ax.set_aspect("equal")
        im = ax.pcolormesh(gx, gy, T - ct["center_C"], cmap=F.CMAP, shading="auto", vmin=lo, vmax=hi)
        ax.set_xlim(-7.5, 7.5)
        ax.set_ylim(-7.5, 7.5)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.add_patch(plt.Rectangle((-6.5, -6.5), 13, 13, fill=False, ec="white", lw=3, ls="--", zorder=3))
        ax.text(0, 8.2, lab, ha="center", va="bottom", fontsize=S.TEXT, color=S.INK)
        ax.text(0, -8.2, f"center {ct['center_C']:.0f} °C", ha="center", va="top", fontsize=S.TEXT, color=S.DARK)
        ax.text(0, -11.6, f"spread {ct['range_K']:.1f} K", ha="center", va="top", fontsize=S.TEXT, color=S.INK)
        nums[lab] = dict(center_C=ct["center_C"], range_K=ct["range_K"], min_C=ct["min_C"], max_C=ct["max_C"])
    cax = fig.add_axes((x0 + 3 * w + 2 * 0.045 + 0.03, 0.30, 0.018, 0.30))
    cb = fig.colorbar(im, cax=cax)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=S.TEXT, colors=S.GRAY, labelcolor=S.DARK, width=2, length=8)
    cb.set_ticks(list(np.arange(0, lo - 1e-9, -10.0))[::-1] if lo <= -10 else [round(lo), 0])
    cax.text(0.5, 1.06, "K from\ncenter", transform=cax.transAxes, ha="center", va="bottom", fontsize=S.TEXT,
             color=S.DARK)
    fig.text(0.07, 0.775, "15 mm coupons, gas flowing left to right; dashed: the 13 mm catalyst square", ha="left",
             va="bottom", fontsize=S.TEXT, color=S.DARK)
    S.save(fig, name, out=OUT, numbers=nums,
           sources=[SRC("out/cht/byua_950_sub15.json", "option A, 15 mm coupon"),
                    SRC(f"options/out/b/{b_case}.json", "option B"), SRC(f"options/out/{c_case}.json", "option C")])


def history(name="options_gas_history"):
    """Option C's gas temperature against the time before it reaches the coupon, four preheat settings; option A's
    preheater (chem/loop.py: 750 C for 0.881 s in the 20.5 mm tube) for comparison."""
    res = json.loads((HERE / "out" / "c_gas1d.json").read_text())["results"]
    chem = json.loads((HERE / "out" / "c_chem1d.json").read_text())["results"]
    t_pre = res["750"]["preheat_zone_residence_s"]
    title = f"The 2 in. tube holds the gas {t_pre:.1f} s in the 750 °C preheater, against 0.88 s today"
    fig, ax = S.frame(title, tag="SIMULATED, 1D tube model with radiation, " + "Cantera CRECK",
                      rect=(0.14, 0.20, 0.50, 0.52))
    nums = {}
    for lab in ("off", "750", "850", "950"):
        d = np.loadtxt(HERE / "out" / f"c_gas1d_{lab}.csv", delimiter=",", skiprows=1)
        x, Tg, t = d[:, 0], d[:, 4], d[:, 5]
        m = x <= 0
        tt = t[m] - np.interp(0.0, x, t)
        col, lw = (S.EMPH, S.LW) if lab == "750" else (S.GRAY, S.LW * 0.6)
        ax.plot(tt, Tg[m], color=col, lw=lw, zorder=3 if lab == "750" else 2)
        c2h2 = chem[lab]["at_coupon_center_ppm"]["C2H2"]
        nums[lab] = dict(preheat_residence_s=res[lab]["preheat_zone_residence_s"],
                         time_above_700C_s=res[lab]["time_above_700C_before_coupon_s"], C2H2_ppm=c2h2)
    # end labels at the coupon (right edge), spread vertically
    ys = {"off": 360.0, "750": 560.0, "850": 900.0, "950": 1000.0}
    for lab in ("off", "750", "850", "950"):
        txt = ("preheat off" if lab == "off" else f"{lab} °C") + f": {nums[lab]['C2H2_ppm']:,.0f} ppm C₂H₂"
        ax.text(1.0, ys[lab], txt, fontsize=S.TEXT, color=S.EMPH if lab == "750" else S.DARK, va="center",
                ha="left", clip_on=False)
    # option A's preheater: 750 C for 0.881 s, ending where the gas enters the cell
    ax.plot([-0.881, 0.0], [750, 750], color=S.INK, lw=S.LW * 1.4, solid_capstyle="butt", zorder=4)
    ax.annotate("A (today):\n0.88 s at 750 °C,\n576 ppm C₂H₂", xy=(-0.6, 765), xytext=(-29.5, 815),
                fontsize=S.TEXT, color=S.INK, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=S.INK, lw=2.5, connectionstyle="arc3,rad=-0.2",
                                shrinkA=12))
    ax.axvspan(-0.0, 0.3, color=S.FAINT, zorder=0)
    ax.set_xlim(-30, 0.3)
    ax.set_ylim(0, 1050)
    ax.set_xticks([-30, -20, -10, 0])
    ax.set_yticks([0, 250, 500, 750, 1000])
    ax.set_xlabel("seconds before the gas reaches the coupon", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("gas °C", fontsize=S.TEXT, color=S.DARK)
    ax.text(-23.0, 1010, "preheater", fontsize=S.TEXT, color=S.DARK, ha="center", va="bottom")
    ax.text(-3.2, 1010, "growth\nfurnace", fontsize=S.TEXT, color=S.DARK, ha="center", va="bottom")
    S.save(fig, name, out=OUT, numbers=nums,
           sources=[SRC("options/out/c_gas1d.json", "1D model summary"), SRC("options/out/c_chem1d.json", "chemistry"),
                    SRC("out/chem/byua_950_pre_it1.json", "option A preheater (chem/loop.py)")])


def window(c_case="c_pre750", b_case="optB2_top950_pre0", name="options_window"):
    """Option C's window: the square section's outside face temperature around the slot, and the peak tension in
    each layout's window against its allowable."""
    st = json.loads((HERE / "out" / f"{c_case}_window_stress.json").read_text())
    z = np.load(HERE / "out" / f"{c_case}_window.npz")
    po = z["outer"]
    b = json.loads((HERE / "out" / "b" / f"{b_case}_summary.json").read_text()) if \
        (HERE / "out" / "b" / f"{b_case}_summary.json").exists() else None
    s_c = st["window_flat"]["max_principal_MPa"]
    tw = st["temperatures_C"]
    word = "under" if s_c < 7.0 else "over"
    title = (f"The tube's window peaks at {s_c:.1f} MPa at the slot, {word} fused quartz's 7 MPa design tension")
    fig, ax = S.frame(title, tag="SIMULATED, OpenFOAM v2412 CHT temperatures, CalculiX stress",
                      rect=(0.07, 0.22, 0.36, 0.50))
    from matplotlib.tri import Triangulation
    tri = Triangulation(po[:, 0] * 1e3, po[:, 1] * 1e3)
    im = ax.tricontourf(tri, po[:, 2] - 273.15, levels=24, cmap=F.CMAP)
    ax.add_patch(plt.Rectangle((-12, -12), 24, 16, fill=False, ec=S.INK, lw=3, zorder=3))
    ax.set_aspect("equal")
    ax.set_xlim(-35, 35)
    ax.set_ylim(-25, 25)
    ax.set_xticks([-30, 0, 30])
    ax.set_yticks([-20, 0, 20])
    ax.set_xlabel("mm along the tube", fontsize=S.TEXT, color=S.DARK)
    ax.text(0, 5.5, "slot", fontsize=S.TEXT, color=S.INK, ha="center", va="bottom", zorder=4)
    ax.text(0, -4.0, f"{tw['window_min']:.0f} °C", fontsize=S.TEXT, color=S.INK, ha="center", va="center",
            zorder=4)
    ax.text(-33, 21, f"{tw['window_max']:.0f} °C", fontsize=S.TEXT, color="white", ha="left", va="top", zorder=4)
    ax.text(-35, 27, f"outside face {tw['window_min']:.0f} to {tw['window_max']:.0f} °C", fontsize=S.TEXT,
            color=S.DARK, ha="left", va="bottom")
    # bars: peak tension against the allowable
    ax2 = fig.add_axes((0.58, 0.22, 0.30, 0.50))
    S.style_axes(ax2)
    rows = [("A viewport", 7.9, 5.0, S.GRAY)]
    if b:
        rows.append(("B viewport", b["viewport_glass"]["peak_tension_MPa_scaled"], 5.0, S.GRAY))
    rows.append(("C window", s_c, 7.0, S.EMPH))
    for i, (lab, v, allow, col) in enumerate(rows):
        ax2.barh(i, v, color=col, height=0.55)
        ax2.plot([allow, allow], [i - 0.38, i + 0.38], color=S.INK, lw=S.LW_REF)
        ax2.text(v + 0.3, i, f"{v:.1f}", fontsize=S.TEXT, color=S.INK, va="center", ha="left")
    ax2.set_yticks(range(len(rows)))
    ax2.set_yticklabels([r[0] for r in rows])
    ax2.invert_yaxis()
    xmax = 5.0 * np.ceil(max(r[1] for r in rows) * 1.3 / 5.0)
    ax2.set_xlim(0, xmax)
    ax2.set_xticks(np.arange(0, xmax + 0.1, 5.0))
    ax2.set_xlabel("peak tension, MPa", fontsize=S.TEXT, color=S.DARK)
    ax2.text(4.6, -0.5, "glass allowable 5", fontsize=S.TEXT, color=S.DARK, ha="left", va="bottom")
    ax2.text(7.4, len(rows) - 1, "quartz 7", fontsize=S.TEXT, color=S.DARK, ha="left", va="center")
    nums = dict(c_window_MPa=s_c, c_window_T=tw, a_viewport_MPa=7.9,
                b_viewport_MPa=b["viewport_glass"]["peak_tension_MPa_scaled"] if b else None)
    S.save(fig, name, out=OUT, numbers=nums,
           sources=[SRC(f"options/out/{c_case}_window_stress.json", "CalculiX window stress"),
                    SRC(f"options/out/{c_case}_window.npz", "window outside-face temperatures"),
                    SRC("README.md", "A's two-way viewport stress, 7.9 MPa")])


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("history", "all"):
        history()
    if what in ("coupons", "all"):
        coupons()
    if what in ("window", "all"):
        window()

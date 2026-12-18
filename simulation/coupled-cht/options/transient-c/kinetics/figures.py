#!/usr/bin/env python3
"""Doumont figures for the catalyst model (issue 84, option C transients, part 3), through media/figures-v3/style.py.

  kinetics_link_test   Hart 2006's held-out tube-furnace series against the three links (links.py)
  kinetics_center_run  option C's center over a run, height against time at four water levels (examples.py)

    python figures.py      # -> out/figures/<name>.png and .json (the JSON records every number and says checks pass)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "media" / "figures-v3"))
import style as S  # noqa: E402

S.HERE = REPO        # style.save prints the PNG path relative to S.HERE

OUT = HERE / "out"
FIG = OUT / "figures"
P = "simulation/coupled-cht/options/transient-c/kinetics"
SRC = lambda path, what: dict(commit="file", path=f"{P}/{path}", what=what)  # noqa: E731
NB = " "


def link_test(name="kinetics_link_test"):
    pred = pd.read_csv(OUT / "links_hart.csv")
    meas = pd.read_csv(OUT / "hart_measured.csv")
    runs = ["bx115", "bx112", "bx111", "bx110", "bx102"]
    Tpre = np.array([720.0, 740.0, 760.0, 780.0, 800.0])
    X_FRESH = 670.0
    m_s = np.array([float(meas[meas.run == r].s14.iloc[0]) for r in runs])
    m_h = np.array([float(meas[meas.run == r].H10.iloc[0]) for r in runs])
    f_s = float(meas[meas.run == "bx101"].s14.iloc[0])
    f_h = float(meas[meas.run == "bx101"].H10.iloc[0])
    gain = m_s / f_s

    def series(link, col):
        q = pred[pred.link == link]
        mid = np.array([float(q[(q.run == r) & (q.res_s == 3.0)][f"{col}_nominal"].iloc[0]) for r in runs])
        lo = np.array([min(float(q[(q.run == r) & (q.res_s == s)][f"{col}_nominal"].iloc[0]) for s in (1.5, 3.0, 4.5))
                       for r in runs])
        hi = np.array([max(float(q[(q.run == r) & (q.res_s == s)][f"{col}_nominal"].iloc[0]) for s in (1.5, 3.0, 4.5))
                       for r in runs])
        return lo, mid, hi

    title = ("Neither link matches Hart's pretreated gas: species links miss the rate gain; the twin's law stops "
             "growth too early")
    fig, ax = S.frame(title, tag="SIMULATED  |  links on Hart 2006's measured runs (thesis Ch. 7)",
                      rect=(0.115, 0.22, 0.24, 0.50))
    styles = {"M1": (S.DARK, S.FAINT, "twin's law"), "M2": (S.GRAY, S.FAINT, "PR 89"),
              "M3": (S.INK, S.LIGHT, "this model")}
    nums = dict(measured_s14=dict(zip(runs, m_s.tolist())), fresh_s14=f_s, measured_H10=dict(zip(runs, m_h.tolist())),
                fresh_H10=f_h, gain=gain.tolist())
    for axx, col, mvals, fval, ylab in ((ax, "s14", m_s, f_s, "rate, 1 to 4 min, µm/min"),
                                        (None, "H10", m_h, f_h, "height at 10 min, µm")):
        if axx is None:
            axx = fig.add_axes((0.625, 0.22, 0.205, 0.50))
            S.style_axes(axx)
        ends = {}
        for link in ("M1", "M2", "M3"):
            lo, mid, hi = series(link, col)
            c, fill, lab = styles[link]
            axx.fill_between(Tpre, lo, hi, color=fill, lw=0, zorder=1)
            axx.plot(Tpre, mid, color=c, lw=S.LW * (0.8 if link != "M3" else 1.0), zorder=3,
                     ls=(0, (5, 3)) if link == "M2" else "-")
            ends[link] = mid[-1]
            nums[f"{col}_{link}_3s"] = mid.tolist()
            nums[f"{col}_{link}_1.5_to_4.5s"] = [lo.tolist(), hi.tolist()]
        axx.plot(Tpre, mvals, "o", ms=20, color=S.EMPH, zorder=5)
        axx.plot([X_FRESH], [fval], "o", ms=20, color=S.EMPH, zorder=5, mfc="white", mew=4)
        axx.set_xlim(652, 812)
        axx.set_xticks([X_FRESH, 720, 760, 800])
        axx.set_xticklabels(["fresh", "720", "760", "800"])
        axx.set_xlabel("pretreatment, °C", fontsize=S.TEXT, color=S.DARK)
        axx.set_ylabel(ylab, fontsize=S.TEXT, color=S.DARK)
        ymax = 1.12 * max(float(np.max(mvals)), float(pred[pred.link == "M1"][f"{col}_nominal"].max()))
        axx.set_ylim(0, ymax)
        nums[f"{col}_ymax"] = ymax
        # direct labels at the right end, spread so they do not overlap
        order = sorted(ends.items(), key=lambda kv: kv[1])
        ypos, last = {}, -1e9
        for link, y in order:
            yy = max(y, last + 0.12 * ymax)
            ypos[link] = yy
            last = yy
        for link, _ in order:
            c, _, lab = styles[link]
            S.end_label(axx, 800, ypos[link], lab, color=c, dx_px=20)
    ax.text(724, 0.97 * ax.get_ylim()[1], "measured", fontsize=S.TEXT, color=S.EMPH, ha="left", va="top")
    S.save(fig, name, out=FIG, numbers=nums,
           notes="Hart 2006 (MIT thesis, Ch. 7; the twin's growth__hart2006_insitu_kinetics): platform at 810 C, "
                 "C2H4/H2 100/500 sccm, pretreated in a tube furnace (about 3 s) or fresh. Neither the twin nor "
                 "fit.py saw these runs. Each link's rate and lifetime offsets come from the fresh run alone. Lines: "
                 "3 s residence; bands: 1.5 to 4.5 s. Gas at the catalyst: CRECK (chem_inputs.py).",
           sources=[SRC("out/links_hart.csv", "predictions"), SRC("out/hart_measured.csv", "measured metrics"),
                    SRC("links.py", "the test")])


def center_run(name="kinetics_center_run"):
    cur = json.loads((OUT / "examples_curves.json").read_text())["curves"]
    ex = pd.read_csv(OUT / "examples.csv")
    c = ex[ex.point == "center"].set_index("ppm")
    h0, h100 = float(c.loc[0.0, "H_end_of_growth_um"]), float(c.loc[100.0, "H_end_of_growth_um"])
    title = (f"At the center, 100{NB}ppm of water grows {h100:.0f}{NB}µm in the 10-minute step, "
             f"against {h0:.0f}{NB}µm dry")
    fig, ax = S.frame(title, tag="SIMULATED  |  catalyst model fitted on 7 in-situ datasets", rect=(0.13, 0.22, 0.62,
                                                                                                      0.50))
    nums = {}
    lines = [(0.0, S.GRAY, S.LW * 0.8), (50.0, S.DARK, S.LW * 0.6), (100.0, S.EMPH, S.LW),
             (200.0, S.DARK, S.LW * 0.6)]
    ends = []
    for ppm, col, lw in lines:
        d = cur[f"center_{ppm:g}"]
        t = np.array(d["t_from_gas_on_s"]) / 60.0
        H = np.array(d["H_nominal"])
        if ppm in (0.0, 100.0):
            ax.fill_between(t, d["H_p16"], d["H_p84"], color=S.FAINT if ppm == 0 else "#DCEAF5", lw=0, zorder=1)
        ax.plot(t, H, color=col, lw=lw, zorder=3)
        ends.append((ppm, float(H[-1]), col))
        nums[f"H_end_{ppm:g}ppm"] = float(c.loc[ppm, "H_end_of_growth_um"])
        nums[f"H_end_{ppm:g}ppm_p16_p84"] = [float(c.loc[ppm, "H_end_of_growth_um_p16"]),
                                             float(c.loc[ppm, "H_end_of_growth_um_p84"])]
        nums[f"vmax_{ppm:g}ppm"] = float(c.loc[ppm, "v_max_um_min"])
    ax.axvline(10.0, color=S.DARK, lw=S.LW_REF, ls=(0, (6, 4)), zorder=2)
    ymax = 1.1 * max(float(np.max(cur["center_100"]["H_p84"])), 1.0)
    ax.set_ylim(0, ymax)
    ax.set_xlim(-1, 11.5)
    ax.text(9.8, 0.98 * ymax, "gas off", fontsize=S.TEXT, color=S.DARK, ha="right", va="top")
    ends.sort(key=lambda e: e[1])
    last = -1e9
    for ppm, y, col in ends:
        yy = max(y, last + 0.085 * ymax)
        last = yy
        S.end_label(ax, 11.5, yy, f"{ppm:g} ppm" if ppm else "dry", color=col, dx_px=16)
    ax.set_xticks([0, 5, 10])
    ax.set_xlabel("minutes from growth gas on", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("forest height, µm", fontsize=S.TEXT, color=S.DARK)
    nums["ymax"] = ymax
    S.save(fig, name, out=FIG, numbers=nums,
           notes="Option C center (1,500 sccm, recipe A's ratio, 750 C furnace, coupon 737.1 C, preheat off): "
                 "catalyst.py's stepper on examples.py's series (reduced in Ar/H2 for 8.5 min, coupon heat-up "
                 "assumed 60 s, CRECK gas at the catalyst from gas-on). BYU's reactor offsets. Bands: 16 to 84 % "
                 "over 60 draws of the fit's Laplace covariance, for dry and 100 ppm.",
           sources=[SRC("out/examples_curves.json", "curves"), SRC("out/examples.csv", "summary"),
                    SRC("examples.py", "the series")])


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    link_test()
    center_run()

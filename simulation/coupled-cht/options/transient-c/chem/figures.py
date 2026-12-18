#!/usr/bin/env python3
"""Figures and summary tables for the time-dependent gas chemistry of option C (transient_chem.py), in the Doumont
frame (.claude/skills/doumont-figures/SKILL.md, through media/figures-v3/style.py): one message per figure as a
full-sentence title, direct labels and no legends, gray plus one emphasis color, 1920 x 1080, a SIMULATED tag naming
the tools.

    python figures.py            # out/summary.csv, out/summary.md and both figures
    python figures.py summary    # the tables only

Reads out/cat_*.json and .csv, out/water_center*.{json,csv}, out/o2_water_center.json and out/check_split_center.json.
Writes out/figures/<name>.png and .json (sources, every number shown, the style checks).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
OUT = HERE / "out"
FIG = OUT / "figures"
sys.path.insert(0, str(REPO / "media" / "figures-v3"))
import style as S  # noqa: E402

S.HERE = HERE          # save() prints paths relative to HERE
plt = S.plt
REL = "simulation/coupled-cht/options/transient-c/chem/"
SRC = lambda path, what: dict(commit="file", path=REL + path, what=what)  # noqa: E731
TAG = "SIMULATED  |  Cantera 3.2 CRECK, tanks in series, PR 89's 1D tube"
POINTS = ("center", "low", "high725", "high775")
NAMES = dict(center="center: 1,500 sccm, 750 °C", low="low flow: 1,000 sccm, preheat 650 °C",
             high725="high flow: 1,700 sccm, 725 °C", high775="high flow: 1,700 sccm, 775 °C")
SHORT = dict(center="center", low="low flow", high725="high, 725 °C", high775="high, 775 °C")


def load(tag: str) -> dict:
    return json.loads((OUT / f"cat_{tag}.json").read_text())


def series(tag: str) -> dict:
    a = np.loadtxt(OUT / f"cat_{tag}.csv", delimiter=",", skiprows=1)
    cols = open(OUT / f"cat_{tag}.csv").readline().strip().split(",")
    return {c: a[:, i] for i, c in enumerate(cols)}


# ------------------------------------------------------------------ tables
def summary() -> list[dict]:
    rows = []
    tags = [f"{p}_{s}_w0" for p in POINTS for s in ("argon", "byu")] + ["center_argon_w0_mix88mm"]
    for tag in tags:
        d = load(tag)
        st, tr, dl = d["settle_s"], d["transport"], d["delivered"]
        rows.append(dict(
            case=tag, point=d["point"], switch=("argon purge, then growth gas" if d["style"] == "argon"
                                                else "H2 alone, then C2H4 added"),
            inlet_mixing_mm=round(d["mix_L_m"] * 1e3), Q_sccm=d["settings"]["Q_sccm"], Tf_C=d["settings"]["Tf_C"],
            Tp_C=d["settings"]["Tp_C"], T_coupon_C=round(d["T_coupon_C"], 1),
            line_delay_s=round(tr["line"]["tau"], 2), tube_mean_s=round(tr["tube_tau_s"], 1),
            tube_sigma_s=round(tr["tube_sigma_s"], 2), n_tanks=tr["n_tanks"],
            first_1pct_s=round(tr["first_arrival_1pct_s"], 1), mean_arrival_s=round(tr["mean_arrival_s"], 1),
            **{f"{k}_{tol}_s": round(st[k][f"{tol}pct_s"], 1) for k in ("C2H4", "C2H2", "C6H6") for tol in (5, 1)},
            **{f"steady_{k}_ppm": round(d["steady_ppm"][k], 1) for k in ("C2H2", "CH4", "ACT_other", "TAR", "C6H6")},
            steady_C2H4_pct=round(d["steady_ppm"]["C2H4"] / 1e4, 2),
            **{f"first{T}s_steady_equiv_s_{k}": round(dl[f"first_{T}s"][k]["steady_equivalent_s"], 1)
               for T in (60, 120) for k in ("C2H4", "C2H2", "TAR")},
            lost_s_C2H4=round(d["lost_seconds"]["C2H4"], 1), lost_s_TAR=round(d["lost_seconds"]["TAR"], 1),
            chain_vs_invgauss=round(tr["chain_vs_invgauss_max_abs"], 3)))
    import csv
    with open(OUT / "summary.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    L = ["| Case | First ethylene (1 %), s | C2H4 within 5 % / 1 %, s | C2H2 within 5 % / 1 %, s | "
         "Benzene within 5 % / 1 %, s | First 60 s, as s of steady C2H4 / tar | First 120 s, as s of steady "
         "C2H4 / tar | Steady C2H2 / benzene / tar, ppm |", "|" + "---|" * 8]
    for r in rows:
        L.append(f"| {r['case']} | {r['first_1pct_s']:.1f} | {r['C2H4_5_s']:.1f} / {r['C2H4_1_s']:.1f} | "
                 f"{r['C2H2_5_s']:.1f} / {r['C2H2_1_s']:.1f} | {r['C6H6_5_s']:.1f} / {r['C6H6_1_s']:.1f} | "
                 f"{r['first60s_steady_equiv_s_C2H4']:.1f} / {r['first60s_steady_equiv_s_TAR']:.1f} | "
                 f"{r['first120s_steady_equiv_s_C2H4']:.1f} / {r['first120s_steady_equiv_s_TAR']:.1f} | "
                 f"{r['steady_C2H2_ppm']:.0f} / {r['steady_C6H6_ppm']:.1f} / {r['steady_TAR_ppm']:.0f} |")
    (OUT / "summary.md").write_text("\n".join(L) + "\n")
    print("ok out/summary.csv, out/summary.md")
    return rows


# ------------------------------------------------------------------ figure 1: the switch at the four points
def fig_switch():
    name = "chem_switch"
    tag = "center_argon_w0"
    s, d = series(tag), load(tag)
    t = s["t_s"]
    ss = {k: d["steady_ppm"][k] * 1e-6 for k in ("C2H4", "C6H6")}
    y_e = s["X_C2H4"] / ss["C2H4"]
    y_b = s["X_C6H6"] / ss["C6H6"]
    t1 = d["transport"]["first_arrival_1pct_s"]
    t5 = d["settle_s"]["C2H4"]["5pct_s"]
    b5 = d["settle_s"]["C6H6"]["5pct_s"]
    fig, ax = S.frame("Growth gas reaches the catalyst at full strength 43 to 50 s after the valves switch",
                      TAG, rect=(0.16, 0.28, 0.42, 0.48))
    ax.axhspan(0.95, 1.05, color=S.FAINT, lw=0, zorder=0)
    ax.plot(t, y_b, color=S.GRAY, lw=S.LW * 0.75, zorder=2)
    ax.plot(t, y_e, color=S.EMPH, lw=S.LW, zorder=3)
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 1.12)
    ax.set_xticks([0, 30, 60, 90, 120])
    ax.set_yticks([0, 0.5, 1.0])
    ax.set_yticklabels(["0", "50 %", "100 %"])
    ax.set_xlabel("time after the valves switch (s)", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("share of steady level", fontsize=S.TEXT, color=S.DARK)
    i_e = int(np.argmin(np.abs(y_e - 0.72)))
    ax.text(t[i_e] - 3, 0.72, "ethylene", color=S.EMPH, fontsize=S.TEXT, ha="right", va="center")
    i_b = int(np.argmin(np.abs(y_b - 0.45)))
    ax.text(t[i_b] + 3, 0.45, "benzene", color=S.GRAY, fontsize=S.TEXT, ha="left", va="center")
    ax.plot([t1], [0.01], "o", color=S.INK, ms=12, zorder=4)
    ax.text(t1 - 2, 0.06, f"first\ntrace\n{t1:.0f} s", color=S.INK, fontsize=S.TEXT, ha="right", va="bottom")
    ax.plot([t5], [0.95], "o", color=S.INK, ms=12, zorder=4)
    ax.text(t5 + 4, 0.80, f"within 5 %\n{t5:.0f} s", color=S.INK, fontsize=S.TEXT, ha="left", va="top")
    ax.text(118, 0.10, "center:\n1,500 sccm, 750 °C", color=S.DARK, fontsize=S.TEXT, ha="right", va="bottom")
    # right: the time to within 5 % at each point, both switch styles
    ax2 = fig.add_axes((0.78, 0.28, 0.17, 0.48))
    S.style_axes(ax2)
    rows = []
    for i, p in enumerate(POINTS):
        a, b = load(f"{p}_argon_w0"), load(f"{p}_byu_w0")
        va, vb = a["settle_s"]["C2H4"]["5pct_s"], b["settle_s"]["C2H4"]["5pct_s"]
        rows.append((p, va, vb))
        ax2.plot([min(va, vb), max(va, vb)], [i, i], color=S.LIGHT, lw=S.LW_REF, zorder=1)
        ax2.plot([vb], [i], "o", color=S.GRAY, ms=16, zorder=2)
        ax2.plot([va], [i], "o", color=S.EMPH, ms=16, zorder=3)
    ax2.set_yticks(range(len(POINTS)))
    ax2.set_yticklabels([SHORT[p] for p in POINTS])
    ax2.set_ylim(len(POINTS) - 0.4, -0.9)
    ax2.set_xlim(40, 54)
    ax2.set_xticks([40, 45, 50])
    ax2.set_xlabel("within 5 % (s)", fontsize=S.TEXT, color=S.DARK)
    ax2.text(40.2, -0.75, "argon first", color=S.EMPH, fontsize=S.TEXT, ha="left", va="center")
    ax2.text(40.2, -0.35, "H₂ alone first", color=S.GRAY, fontsize=S.TEXT, ha="left", va="center")
    fig.text(0.16, 0.085, "Assumes no layering: a purge of the growth gas's density", fontsize=S.TEXT,
             color=S.DARK, ha="left", va="bottom")
    nums = dict(first_trace_s=round(t1, 1), ethylene_within_5pct_s=round(t5, 1), benzene_within_5pct_s=round(b5, 1),
                within_5pct_by_point={p: dict(argon=round(va, 1), h2_first=round(vb, 1)) for p, va, vb in rows},
                range_s=[round(min(min(r[1], r[2]) for r in rows), 1), round(max(max(r[1], r[2]) for r in rows), 1)])
    S.save(fig, name, out=FIG, numbers=nums, sources=[
        SRC("out/cat_center_argon_w0.csv", "species at the catalyst against time, center, argon purge"),
        SRC("out/cat_<point>_<argon|byu>_w0.json", "settle times at the four points, both switch styles")],
        notes="Normalized by each species' steady value at the catalyst. The H2-first switch keeps the H2 flow and "
              "adds the C2H4; the argon switch replaces argon with C2H4 at the same total. Layering (stratification) "
              "in the cold inlet is not modeled: see NOTES.md.")
    return nums


# ------------------------------------------------------------------ figure 2: water at the catalyst
def within(t, y, y_ss, tol):
    bad = np.abs(y - y_ss) > tol * abs(y_ss)
    return float(t[np.where(bad)[0][-1] + 1]) if bad.any() else 0.0


def fig_water():
    name = "chem_water"
    w = json.loads((OUT / "water_center.json").read_text())
    o2 = json.loads((OUT / "o2_water_center.json").read_text())
    ra = json.loads((OUT / "o2_recipe_a.json").read_text())
    a = np.loadtxt(OUT / "water_center_argon_w100.csv", delimiter=",", skiprows=1)
    t, f, lo, ce, hi = a.T
    so = series("center_argon_w100_o2")
    xo = so["X_H2O"] * 1e6
    gas10 = within(t, f, 1.0, 0.10)
    lv = w["levels"]["100"]["water"]
    t10 = [c["within_10pct_s"] for c in lv]
    fig, ax = S.frame("Fed as water, 100 ppm reaches the catalyst in about a minute; made from O\u2082, only 21 ppm "
                      "does", TAG, rect=(0.16, 0.28, 0.42, 0.44))
    ax.fill_between(t, lo, hi, color=S.EMPH_LIGHT, lw=0, alpha=0.6, zorder=1)
    ax.plot(t, 100 * f, color=S.LIGHT, lw=S.LW, zorder=2)
    ax.plot(t, ce, color=S.EMPH, lw=S.LW, zorder=3)
    ax.plot(t, xo, color=S.INK, lw=S.LW * 0.6, ls=(0, (5, 3)), zorder=4)
    ax.set_xlim(0, 110)
    ax.set_ylim(0, 112)
    ax.set_xticks([0, 30, 60, 90])
    ax.set_yticks([0, 50, 100])
    ax.set_xlabel("time after the valves switch (s)", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("water (ppm)", fontsize=S.TEXT, color=S.DARK)
    i = int(np.argmin(np.abs(f - 0.75)))
    ax.text(t[i] - 2, 76, "growth gas", color=S.GRAY, fontsize=S.TEXT, ha="right", va="center")
    j = int(np.argmin(np.abs(ce - 60)))
    ax.text(t[j] + 3, 58, "fed as water", color=S.EMPH, fontsize=S.TEXT, ha="left", va="center")
    ax.text(108, xo[-1] + 4, "made from O\u2082", color=S.INK, fontsize=S.TEXT, ha="right", va="bottom")
    # right: water made from O2, against the target, where the gas has been hot for longer or shorter
    ax2 = fig.add_axes((0.78, 0.28, 0.17, 0.44))
    S.style_axes(ax2)
    rows = [("center", o2["conversion_100ppm"]["center"]["ppm_at_catalyst"]["H2O"]),
            ("low flow", o2["conversion_100ppm"]["low"]["ppm_at_catalyst"]["H2O"]),
            ("high, 725\u00a0°C", o2["conversion_100ppm"]["high725"]["ppm_at_catalyst"]["H2O"]),
            ("high, 775\u00a0°C", o2["conversion_100ppm"]["high775"]["ppm_at_catalyst"]["H2O"]),
            ("preheat 750\u00a0°C", ra["750"]["ppm_at_coupon"]["H2O"])]
    for k, (lab, v) in enumerate(rows):
        ax2.plot([0, v], [k, k], color=S.LIGHT, lw=S.LW_REF, zorder=1)
        ax2.plot([v], [k], "o", color=S.INK if k == 0 else S.GRAY, ms=16, zorder=2)
        ax2.text(v + 4, k, f"{v:.0f}", color=S.INK if k == 0 else S.DARK, fontsize=S.TEXT, ha="left",
                 va="center")
    ax2.set_yticks(range(len(rows)))
    ax2.set_yticklabels([r[0] for r in rows])
    ax2.set_ylim(len(rows) - 0.4, -1.0)
    ax2.set_xlim(0, 100)
    ax2.set_xticks([0, 50, 100])
    ax2.set_xlabel("ppm made of 100", fontsize=S.TEXT, color=S.DARK)
    ax2.text(0, -0.75, "from O\u2082, by point", color=S.DARK, fontsize=S.TEXT, ha="left", va="center")
    fig.text(0.16, 0.085, f"Band: walls holding {lv[0]['inventory_umol']:.1f} to {lv[2]['inventory_umol']:.1f} "
             f"\u00b5mol; within 10 % at {t10[0]:.0f} to {t10[2]:.0f} s", fontsize=S.TEXT, color=S.DARK,
             ha="left", va="bottom")
    nums = dict(set_ppm=100, water_from_o2_ppm_center=round(float(xo[-1]), 1),
                gas_within_10pct_s=round(gas10, 1), water_within_10pct_s=[round(v, 1) for v in t10],
                wall_inventory_umol=[round(c["inventory_umol"], 2) for c in lv],
                water_lag_s=[round(c["lag_s"], 1) for c in lv],
                from_o2_ppm_by_point={r[0]: round(r[1], 1) for r in rows},
                o2_left_ppm_center=round(o2["conversion_100ppm"]["center"]["ppm_at_catalyst"]["O2"], 1),
                co_ppm_center=round(o2["conversion_100ppm"]["center"]["ppm_at_catalyst"]["CO"], 1))
    S.save(fig, name, out=FIG, numbers=nums, sources=[
        SRC("out/water_center_argon_w100.csv", "water at the catalyst, fed as water: low, central, high wall capacity"),
        SRC("out/cat_center_argon_w100_o2.csv", "water at the catalyst, made from O2 (DEC-303)"),
        SRC("out/water_center.json", "wall inventory, lag and times to within 10 %"),
        SRC("out/o2_water_center.json", "O2 conversion at the four points"),
        SRC("out/o2_recipe_a.json", "O2 conversion at PR 89's recipe A with the preheat at 750 C")],
        notes="Wall capacity: Freundlich 1/n 0.3, 0.45, 0.6 with cold quartz at 0.5, 1, 2 times the steel per area; "
              "calibrated on US 5,479,727 Example 3 (7.5 min breakthrough, 12 m of 1/4 in. EP 316L, 950 ppb, "
              "500 sccm). Made from O2: 1 % O2 in Ar at half the water target in the growth gas, CRECK gas-phase "
              "chemistry only (no wall catalysis). 'preheat 750 C' is PR 89's recipe A (1,200 sccm) with the "
              "preheat at 750 C, today's DEC-303 setting.")
    return nums


if __name__ == "__main__":
    what = sys.argv[1:] or ["summary", "switch", "water"]
    if "summary" in what:
        summary()
    if "switch" in what:
        print(json.dumps(fig_switch(), indent=1))
    if "water" in what:
        print(json.dumps(fig_water(), indent=1))

"""The twin report's figures, Doumont-style (.claude/skills/doumont-figures/SKILL.md): one message each, stated as a
full-sentence title computed from the numbers; lines labeled at their ends, no legend boxes; the autonomous lab in
one emphasis color, the conventional lab in gray; no top or right spines; a gray SIMULATED tag bottom left, with
PRELIMINARY until the ORC grid has run.

    python twin/report/figures.py            # reads out/summary.json and the rows; writes out/fig/*.png
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compare as CMP  # noqa: E402
import stats as S  # noqa: E402

OUT = HERE / "out"
FIG = OUT / "fig"
BLUE = "#257de0"          # the autonomous lab (dataviz reference slot 1)
GRAY = "#6b6b6b"          # the conventional lab
LIGHT = "#b8b8b8"
INK = "#191919"
INK2 = "#555555"
W, H, DPI = 9.0, 5.0, 200          # 1800 x 1000 px, read at about 900 px wide in a README
TITLE_PT, TEXT_PT, SMALL_PT = 19, 15, 12.5
COLOR = {"auto": BLUE, "auto_ofat": BLUE, "conv": GRAY, "conv_bo": GRAY}
DASH = {"auto": "-", "conv": "-", "auto_ofat": (0, (5, 3)), "conv_bo": (0, (5, 3))}
SHORT = {"auto": "Autonomous lab", "conv": "Conventional lab", "auto_ofat": "Autonomous lab, sweeps",
         "conv_bo": "Conventional lab, optimizer"}
YEAR = 365.25

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": TEXT_PT, "axes.titlesize": TITLE_PT, "axes.labelsize": TEXT_PT,
    "xtick.labelsize": SMALL_PT + 1, "ytick.labelsize": SMALL_PT + 1, "axes.spines.top": False,
    "axes.spines.right": False, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "text.color": INK, "axes.titlelocation": "left", "axes.titlepad": 14,
    "mathtext.default": "regular",
})


def _tag(fig, prelim: str):
    fig.text(0.01, 0.012, "SIMULATED" + (" · PRELIMINARY: " + prelim if prelim else ""), color="#8a8a8a",
             fontsize=SMALL_PT - 1.5, ha="left", va="bottom")


def _title(ax_or_fig, text: str, fig=None):
    words = len(text.split())
    assert words <= 19, f"title over 19 words ({words}): {text}"
    if fig is not None:
        fig.suptitle(text, x=0.01, ha="left", fontsize=TITLE_PT, fontweight="bold", y=0.985)
    else:
        ax_or_fig.set_title(text, fontweight="bold")


def _save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    p = FIG / name
    fig.savefig(p, dpi=DPI, facecolor="white")
    plt.close(fig)
    return p


def _prelim(s) -> str:
    n = min(len(v) for v in s["seeds"].values())
    return f"stand-in campaigns on the campaign run's virtual lab, {n} seeds per arm; the ORC grid has not run"


def _fmt_int(x):
    return f"{x:,.0f}"


def _end_label(ax, x, y, text, color, dy=0.0, fs=TEXT_PT, ha="left"):
    ax.annotate(text, (x, y), xytext=(6, dy), textcoords="offset points", color=color, fontsize=fs,
                va="center", ha=ha, fontweight="bold" if color == BLUE else "normal")


# ------------------------------------------------------------------ 1. throughput
def fig_throughput(s, A):
    """Cumulative tested forests against the day, median and 10-90 % band over seeds, both labs."""
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    hz = min(min(r["horizon_days"] for r in A[a].values()) for a in ("auto", "conv") if a in A)
    hz = min(hz, 5 * YEAR)
    grid = np.arange(0, hz + 1, 7.0)
    ends = {}
    for arm in ("conv", "auto"):
        if arm not in A:
            continue
        curves = [(np.asarray(r["cum_week"]["day"], float), np.asarray(r["cum_week"]["tested"], float))
                  for r in A[arm].values()]
        b = S.band(curves, grid, qs=(0.1, 0.5, 0.9))
        ax.fill_between(grid / YEAR, b[0], b[2], color=COLOR[arm], alpha=0.18, lw=0)
        ax.plot(grid / YEAR, b[1], color=COLOR[arm], lw=2.4)
        ends[arm] = b[1][-1]
    t = s["throughput"]
    a2 = t["auto"]["y2_tested"]["median"]
    c2 = t["conv"]["y2_tested"]["median"]
    for arm, v in ends.items():
        yr = t[arm]["y2_tested"]["median"]
        _end_label(ax, grid[-1] / YEAR, v, f"{SHORT[arm]}\n{_fmt_int(yr)} tested in year 2", COLOR[arm])
    ax.set_xlim(0, hz / YEAR * 1.0)
    ax.set_xlabel("Years from the day the money arrives")
    ax.set_ylabel("Forests grown and tested, cumulative")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    rd = t["auto"]["ready_day"]
    if rd:
        ax.axvline(rd["median"] / YEAR, color=LIGHT, lw=1, zorder=0)
        ax.text(rd["median"] / YEAR + 0.03, ax.get_ylim()[1] * 0.92, f"cell ready, day {rd['median']:.0f}",
                color=INK2, fontsize=SMALL_PT)
    _title(None, f"The autonomous lab tests about {a2 / c2:.0f} times as many forests a year as the conventional lab",
           fig)
    fig.subplots_adjust(left=0.1, right=0.72, top=0.86, bottom=0.14)
    _tag(fig, _prelim(s))
    return _save(fig, "throughput.png")


# ------------------------------------------------------------------ 2. dataset quality
def _rel(x):
    return 100.0 * (np.exp(x) - 1.0)


def fig_quality(s, A, key="rmse_logH_furnace", name="quality.png"):
    """Model error on held-out furnace recipes (the like-with-like test set) against the day, and coverage."""
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(W, H), dpi=DPI, gridspec_kw=dict(width_ratios=[1.35, 1]))
    hz = min(min(r["horizon_days"] for r in A[a].values()) for a in ("auto", "conv") if a in A)
    hz = min(hz, 5 * YEAR)
    days = sorted({q["day"] for a in ("auto", "conv") for r in A[a].values() for q in r["quality"]
                   if q["day"] <= hz})
    grid = np.array(days, float)
    ends = {}
    for arm in ("conv", "auto"):
        curves = [CMP.quality_curve(r, key) for r in A[arm].values()]
        b = S.band(curves, grid, qs=(0.25, 0.5, 0.75))
        ok = np.isfinite(b[1])
        ax.fill_between(grid[ok] / YEAR, _rel(b[0][ok]), _rel(b[2][ok]), color=COLOR[arm], alpha=0.18, lw=0)
        ax.plot(grid[ok] / YEAR, _rel(b[1][ok]), color=COLOR[arm], lw=2.4, marker="o", ms=4)
        ends[arm] = (grid[ok][-1] / YEAR, _rel(b[1][ok][-1]))
        ckey = "cover90_furnace" if key.endswith("furnace") else "cover90"
        cc = [CMP.quality_curve(r, ckey) for r in A[arm].values()]
        bc = S.band(cc, grid, qs=(0.25, 0.5, 0.75))
        okc = np.isfinite(bc[1])
        ax2.fill_between(grid[okc] / YEAR, 100 * bc[0][okc], 100 * bc[2][okc], color=COLOR[arm], alpha=0.18, lw=0)
        ax2.plot(grid[okc] / YEAR, 100 * bc[1][okc], color=COLOR[arm], lw=2.4, marker="o", ms=4)
    for arm, (x, y) in ends.items():
        _end_label(ax, x, y, SHORT[arm].replace(" lab", "\nlab"), COLOR[arm])
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f} %"))
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xlabel("Years from the day the money arrives")
    ax.set_ylabel("Typical height error on held-out recipes")
    ax.set_xlim(0, hz / YEAR * 1.0)
    ax2.axhline(90, color=INK2, lw=1, ls=(0, (2, 2)))
    ax2.text(hz / YEAR, 90.8, "90 %: calibrated", color=INK2, fontsize=SMALL_PT, ha="right", va="bottom")
    ax2.set_ylim(50, 101)
    ax2.set_xlim(0, hz / YEAR)
    ax2.set_xlabel("Years")
    ax2.set_ylabel("Truths inside the 90 % interval")
    ax2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f} %"))
    q = s["quality"]
    k1 = "d365_" + key
    a1 = _rel(q["auto"][k1]["median"])
    c1 = _rel(q["conv"][k1]["median"])
    _title(None, f"After one year the autonomous lab's model misses heights by {a1:.0f} %, the conventional lab's by "
                 f"{c1:.0f} %", fig)
    fig.subplots_adjust(left=0.1, right=0.97, top=0.84, bottom=0.14, wspace=0.42)
    sub = "Held-out recipes a tube furnace can run" if key.endswith("furnace") else "Held-out recipes, all ten inputs"
    fig.text(0.1, 0.885, sub + "; median and interquartile range over seeds", color=INK2, fontsize=SMALL_PT)
    _tag(fig, _prelim(s))
    return _save(fig, name)


# ------------------------------------------------------------------ 3. time to the optimum
def fig_optimum(s, A):
    """The recommended recipe's true height against the day (median and IQR over seeds), with the furnace's
    ceiling and the 5 % band under the true maximum."""
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    Hmax, Hf = s["H_max_um"], s["furnace_max_um"]
    hz = min(min(r["horizon_days"] for r in A[a].values()) for a in ("auto", "conv") if a in A)
    grid = np.arange(0, hz + 1, 7.0)
    ends = {}
    for arm in ("conv", "auto"):
        curves = []
        for r in A[arm].values():
            bc = np.asarray(r["best_curve"], float)
            curves.append((bc[:, 0], bc[:, 1] * Hmax) if len(bc) else (np.array([]), np.array([])))
        b = S.band(curves, grid, qs=(0.25, 0.5, 0.75))
        ok = np.isfinite(b[1])
        ax.fill_between(grid[ok] / YEAR, b[0][ok], b[2][ok], color=COLOR[arm], alpha=0.18, lw=0)
        ax.plot(grid[ok] / YEAR, b[1][ok], color=COLOR[arm], lw=2.4)
        ends[arm] = (grid[ok][-1] / YEAR, b[1][ok][-1])
    ax.axhspan(0.95 * Hmax, Hmax, color=BLUE, alpha=0.07, lw=0)
    ax.axhline(Hmax, color=INK2, lw=1)
    ax.text(0.02, Hmax * 1.005, f"true maximum, {Hmax:,.0f} µm (within 5 %: shaded)", color=INK2,
            fontsize=SMALL_PT, va="bottom")
    ax.axhline(Hf, color=INK2, lw=1, ls=(0, (2, 2)))
    ax.text(0.02, Hf * 1.02, f"tallest a hot-wall furnace can grow here, {Hf:,.0f} µm", color=INK2,
            fontsize=SMALL_PT, va="bottom")
    for arm, (x, y) in ends.items():
        _end_label(ax, x, y, SHORT[arm].replace(" lab", "\nlab"), COLOR[arm])
    ax.set_xlim(0, hz / YEAR)
    ax.set_ylim(0, Hmax * 1.08)
    ax.set_xlabel("Years from the day the money arrives")
    ax.set_ylabel("True height of the recommended recipe (µm)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    tg = s["targets"]
    m5 = tg["auto"]["global_5"]
    if math.isfinite(m5["km_median"]):
        msg = (f"The autonomous lab gets within 5 % of the tallest forest by day {m5['km_median']:,.0f}; "
               f"the furnace never can")
    else:
        b5 = tg["auto"][f"best_y5"]["median"] if tg["auto"].get("best_y5") else float("nan")
        msg = (f"After five years the autonomous lab's best is {100 * b5 / Hmax:.0f} % of the tallest forest; "
               f"the furnace's ceiling is {100 * Hf / Hmax:.0f} %")
    _title(None, msg, fig)
    fig.subplots_adjust(left=0.1, right=0.8, top=0.86, bottom=0.14)
    _tag(fig, _prelim(s))
    return _save(fig, "time_to_optimum.png")


# ------------------------------------------------------------------ 4. cost by category
CATS = [("consumables", "Consumables", "#4f4f4f"), ("running", "Running", "#8c8c8c"),
        ("labor", "Labor", "#c4c4c4")]


def fig_costs(s, year=2):
    """Cost a year by category (midpoint of each range, ranges in the README), and per tested forest."""
    c = s["costs"]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(W, H), dpi=DPI, gridspec_kw=dict(width_ratios=[1.2, 1]))
    arms = [a for a in ("auto", "conv") if f"y{year}" in c.get(a, {})]
    ypos = {a: i for i, a in enumerate(reversed(arms))}
    for arm in arms:
        cy = c[arm][f"y{year}"]
        left = 0.0
        for key, lab, col in CATS:
            v = cy["totals"][key][1] / 1000
            ax.barh(ypos[arm], v, left=left, color=col, height=0.55, edgecolor="white", lw=2)
            if v > 6:
                ax.text(left + v / 2, ypos[arm], f"{lab}\n${v:,.0f}k", ha="center", va="center", fontsize=SMALL_PT,
                        color="white" if col != "#c4c4c4" else INK)
            left += v
        cap = cy["totals"]["capital"][1] / 1000
        if cap > 0:
            ax.barh(ypos[arm], cap, left=left + 3, color="white", edgecolor=BLUE, hatch="///", height=0.55, lw=1.5)
            ax.text(left + 3 + cap / 2, ypos[arm] + 0.42, f"capital, amortized: ${cap:,.0f}k", ha="center",
                    fontsize=SMALL_PT, color=BLUE)
    ax.set_yticks([ypos[a] for a in arms])
    ax.set_yticklabels([SHORT[a].replace(" lab", "\nlab") for a in arms])
    for t, a in zip(ax.get_yticklabels(), arms):
        t.set_color(COLOR[a])
    ax.set_xlabel(f"Cost in year {year}, thousands of US dollars (midpoints)")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    # per tested forest
    for arm in arms:
        cy = c[arm][f"y{year}"]
        lo, hi = cy["per_tested"][0], cy["per_tested"][2]
        lo2, hi2 = cy["per_tested_with_capital"][0], cy["per_tested_with_capital"][2]
        ax2.plot([lo, hi], [ypos[arm] + 0.12] * 2, color=COLOR[arm], lw=6, solid_capstyle="butt")
        ax2.plot([lo2, hi2], [ypos[arm] - 0.12] * 2, color=COLOR[arm], lw=6, alpha=0.4, solid_capstyle="butt")
        ax2.text(hi * 1.15, ypos[arm] + 0.12, f"${lo:,.0f} to ${hi:,.0f}", va="center", fontsize=SMALL_PT,
                 color=COLOR[arm])
        ax2.text(hi2 * 1.15, ypos[arm] - 0.12, f"${lo2:,.0f} to ${hi2:,.0f} with capital", va="center",
                 fontsize=SMALL_PT, color=INK2)
    ax2.set_xscale("log")
    ax2.set_yticks([])
    ax2.spines["left"].set_visible(False)
    ax2.set_xlabel("Per tested forest, US dollars")
    ax2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
    ax2.set_ylim(ax.get_ylim())
    ax2.set_xlim(left=5, right=ax2.get_xlim()[1] * 6)
    a = c["auto"][f"y{year}"]
    cc = c["conv"][f"y{year}"]
    am = a["per_tested_with_capital"][1]
    cm = cc["per_tested_with_capital"][1]
    _title(None, f"A tested forest costs about ${am:,.0f} in the autonomous lab and ${cm:,.0f} by hand, "
                 f"capital included", fig)
    fig.subplots_adjust(left=0.16, right=0.97, top=0.84, bottom=0.15, wspace=0.12)
    src = c.get("_econ", {})
    by = (f"child 3's econ ({src.get('commit')})" if src.get("commit") else "the stand-in prices")
    fig.text(0.16, 0.885, f"Year {year}, midpoints, priced by {by}; capital amortized and shown apart",
             color=INK2, fontsize=SMALL_PT)
    _tag(fig, _prelim(s))
    return _save(fig, "cost_by_category.png")


# ------------------------------------------------------------------ 5. labor by task
TASK_ORDER = ["hands_on", "substrate_prep", "stocking", "loading", "maintenance", "data_review", "decisions",
              "training"]
TASK_LABEL = {"hands_on": "hands-on", "substrate_prep": "substrate\nprep", "stocking": "stocking",
              "loading": "loading", "maintenance": "mainte-\nnance", "data_review": "data\nreview",
              "decisions": "decisions", "training": "training"}


def fig_labor(s, year=2):
    c = s["costs"]
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    arms = [a for a in ("auto", "conv") if f"y{year}" in c.get(a, {})]
    x = np.arange(len(TASK_ORDER))
    wbar = 0.38
    for k, arm in enumerate(arms):
        h = c[arm][f"y{year}"]["hours_by_task"]
        vals = [h.get(t, 0.0) for t in TASK_ORDER]
        ax.bar(x + (k - 0.5) * wbar, vals, width=wbar - 0.04, color=COLOR[arm])
        for xi, v in zip(x, vals):
            if v >= 5:
                ax.text(xi + (k - 0.5) * wbar, v + 8, f"{v:,.0f}", ha="center", fontsize=SMALL_PT - 1,
                        color=COLOR[arm])
    ax.set_xticks(x)
    ax.set_xticklabels([TASK_LABEL[t] for t in TASK_ORDER])
    ax.set_ylabel(f"Person-hours in year {year}")
    ax.tick_params(axis="x", length=0)
    ymax = ax.get_ylim()[1]
    for k, arm in enumerate(arms):
        cy = c[arm][f"y{year}"]
        hr = cy["hours_by_role"]
        ax.text(len(TASK_ORDER) - 0.6, ymax * (0.92 - 0.2 * k),
                f"{SHORT[arm]}: {cy['gra_equiv']:.2f} GRA-equivalents,\n{hr.get('undergrad', 0):,.0f} undergraduate h, "
                f"{hr.get('staff', 0):,.0f} staff h, {hr.get('pi', 0):,.0f} PI h", color=COLOR[arm], fontsize=SMALL_PT,
                ha="right", va="top", fontweight="bold" if arm == "auto" else "normal")
    a, cc = c["auto"][f"y{year}"], c["conv"][f"y{year}"]
    at = sum(a["hours_by_role"].values())
    ct = sum(cc["hours_by_role"].values())
    top_a = max(a["hours_by_task"], key=a["hours_by_task"].get).replace("_", " ")
    top_c = max(cc["hours_by_task"], key=cc["hours_by_task"].get).replace("_", " ")
    _title(None, f"The autonomous lab takes {at:,.0f} person-hours a year, most in {top_a}; the conventional lab "
                 f"{ct:,.0f}, most {top_c}", fig)
    fig.subplots_adjust(left=0.1, right=0.97, top=0.86, bottom=0.17)
    _tag(fig, _prelim(s) + "; one GRA-equivalent is 20 h a week for 52 weeks")
    return _save(fig, "labor.png")


# ------------------------------------------------------------------ 6. like with like
def fig_like(s, A):
    """Four arms: each lab with each policy, error on furnace recipes at one year and the best height at one year."""
    arms = [a for a in ("auto", "auto_ofat", "conv_bo", "conv") if a in A]
    if len(arms) < 4:
        return None
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(W, H), dpi=DPI)
    Hmax = s["H_max_um"]
    y = np.arange(len(arms))[::-1]
    for yi, arm in zip(y, arms):
        q = s["quality"][arm]["d365_rmse_logH_furnace"]
        b = s["targets"][arm]["best_y1"]
        for axx, d, f in ((ax, q, _rel), (ax2, b, lambda v: v)):
            if d is None:
                continue
            axx.plot([f(d["lo"]), f(d["hi"])], [yi, yi], color=COLOR[arm], lw=5, alpha=0.35,
                     solid_capstyle="butt")
            mk = "o" if DASH[arm] == "-" else "D"
            axx.plot([f(d["median"])], [yi], marker=mk, color=COLOR[arm], ms=10,
                     mfc=COLOR[arm] if DASH[arm] == "-" else "white", mew=2)
    ax.set_yticks(y)
    ax.set_yticklabels(["Autonomous lab,\noptimizer", "Autonomous lab,\nsweeps", "Conventional lab,\noptimizer",
                        "Conventional lab,\nsweeps"][:len(arms)])
    for t, arm in zip(ax.get_yticklabels(), arms):
        t.set_color(COLOR[arm])
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f} %"))
    ax.set_xlabel("Height error on furnace recipes, day 365")
    ax2.set_yticks([])
    ax2.spines["left"].set_visible(False)
    ax2.axvline(s["furnace_max_um"], color=INK2, lw=1, ls=(0, (2, 2)))
    ax2.text(s["furnace_max_um"] * 1.05, y[-1] - 0.45, "furnace's\nceiling", color=INK2, fontsize=SMALL_PT - 1)
    ax2.set_xlabel("True height of the best recipe, day 365 (µm)")
    ax2.set_xlim(0, Hmax * 1.02)
    for axx in (ax, ax2):
        axx.set_ylim(-0.6, len(arms) - 0.4)
    qa = _rel(s["quality"]["conv_bo"]["d365_rmse_logH_furnace"]["median"])
    qc = _rel(s["quality"]["conv"]["d365_rmse_logH_furnace"]["median"])
    _title(None, f"In the furnace, an optimizer instead of sweeps cuts the model's error from {qc:.0f} % to {qa:.0f} %",
           fig)
    fig.subplots_adjust(left=0.2, right=0.97, top=0.86, bottom=0.15, wspace=0.1)
    _tag(fig, _prelim(s) + "; medians and interquartile ranges over seeds")
    return _save(fig, "like_with_like.png")


def main():
    s = json.loads((OUT / "summary.json").read_text())
    A = CMP.load_rows(Path(s.get("rows_dir", CMP.ROWS)))
    made = [fig_throughput(s, A), fig_quality(s, A), fig_quality(s, A, "rmse_logH", "quality_all_inputs.png"),
            fig_optimum(s, A), fig_costs(s), fig_labor(s), fig_like(s, A)]
    for p in made:
        if p:
            print(p)


if __name__ == "__main__":
    main()

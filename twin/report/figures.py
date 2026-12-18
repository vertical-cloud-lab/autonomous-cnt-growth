"""The twin report's figures, Doumont-style (.claude/skills/doumont-figures/SKILL.md): one message each, stated as a
full-sentence title computed from the numbers; lines labeled at their ends, no legend boxes; the autonomous lab in
one emphasis color, the conventional lab in gray; no top or right spines; a gray SIMULATED tag bottom left, with
PRELIMINARY until the ORC grid has run.

    python twin/report/figures.py            # reads out/summary.json and the rows; writes out/fig/*.png
"""
from __future__ import annotations

import json
import math
import re
import sys
import textwrap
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
W, H, DPI = 9.0, 5.6, 200          # 1800 x 1120 px, read at about 900 px wide in a README
TITLE_PT, TEXT_PT, SMALL_PT = 19, 15, 12.5
COLOR = {"auto": BLUE, "auto_ofat": BLUE, "conv": GRAY, "conv_bo": GRAY, "conv_w": GRAY}
DASH = {"auto": "-", "conv": "-", "auto_ofat": (0, (5, 3)), "conv_bo": (0, (5, 3)), "conv_w": (0, (5, 3))}
SHORT = {"auto": "Autonomous lab", "conv": "Conventional lab", "auto_ofat": "Autonomous lab, sweeps",
         "conv_bo": "Conventional lab, optimizer", "conv_w": "Conventional lab, water set"}
END = {"auto": "Autonomous\nlab", "conv": "Conventional lab,\nno water control", "conv_w": "Conventional lab,\nwater set"}
YEAR = 365.25

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": TEXT_PT, "axes.titlesize": TITLE_PT, "axes.labelsize": TEXT_PT,
    "xtick.labelsize": SMALL_PT + 1, "ytick.labelsize": SMALL_PT + 1, "axes.spines.top": False,
    "axes.spines.right": False, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "text.color": INK, "axes.titlelocation": "left", "axes.titlepad": 14,
    "mathtext.default": "regular",
})


def _wrap(fig, text, fontsize, weight="normal", frac=0.97):
    """Greedy word wrap measured with the renderer, so a line never runs past `frac` of the figure width."""
    r = fig.canvas.get_renderer()
    text = re.sub(r"(\d) (%|µm)", "\\1\u00a0\\2", text)     # a number and its unit stay on one line
    lines, cur = [], ""
    for w in text.split(" "):
        trial = (cur + " " + w).strip()
        t = fig.text(0, 0, trial, fontsize=fontsize, fontweight=weight)
        wide = t.get_window_extent(renderer=r).width > frac * fig.bbox.width
        t.remove()
        if wide and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    return "\n".join(lines)


def _header(fig, title: str, sub: str | None = None, gap=0.035):
    """Full-sentence title (19 words at most, wrapped to the width) and an optional gray subtitle; returns the
    figure fraction under them where the axes may start."""
    words = len(title.split())
    assert words <= 19, f"title over 19 words ({words}): {title}"
    r = fig.canvas.get_renderer()
    t = fig.text(0.012, 0.985, _wrap(fig, title, TITLE_PT, "bold"), fontsize=TITLE_PT, fontweight="bold",
                 ha="left", va="top", linespacing=1.15)
    y = fig.transFigure.inverted().transform(t.get_window_extent(renderer=r))[0][1]
    if sub:
        t2 = fig.text(0.012, y - 0.012, _wrap(fig, sub, SMALL_PT), fontsize=SMALL_PT, color=INK2, ha="left",
                      va="top")
        y = fig.transFigure.inverted().transform(t2.get_window_extent(renderer=r))[0][1]
    return y - gap


DIAG_SWEEPS = False                      # set by main(diag_sweeps=True)


def _footer(fig, prelim: str, extra: str = "") -> float:
    """The gray SIMULATED tag, bottom left, PRELIMINARY while the ORC grid hasn't run; returns its top."""
    r = fig.canvas.get_renderer()
    body = prelim + ("; " + extra if extra else "")
    head = "SIMULATED" + (" · PRELIMINARY" if prelim else "")
    t = fig.text(0.012, 0.01, head + ("\n" + _wrap(fig, body, SMALL_PT - 2) if body else ""), color="#8a8a8a",
                 fontsize=SMALL_PT - 2, ha="left", va="bottom", linespacing=1.2)
    return fig.transFigure.inverted().transform(t.get_window_extent(renderer=r))[1][1]


def _texts(fig):
    """Every drawn text with a tag: figure texts, axes texts and annotations, titles, axis labels and the visible
    tick labels of axes that are on (an image inset with its axis off draws none)."""
    out = [(t, None) for t in fig.texts]
    for ax in fig.axes:
        out += [(t, None) for t in list(ax.texts) + [ax.title, ax.xaxis.label, ax.yaxis.label]]
        if not ax.axison:
            continue
        for name, axis in (("x", ax.xaxis), ("y", ax.yaxis)):
            for tk in axis._update_ticks():
                out += [(tk.label1, (id(ax), name)), (tk.label2, (id(ax), name))]
    return [(t, g) for t, g in out if t.get_visible() and t.get_text().strip()]


def check_layout(fig) -> list[str]:
    """Texts that leave the figure or overlap another text (the eye still checks texts against lines). An x and a
    y tick label of the same axes may touch at the corner."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    fb = fig.bbox
    items = [(t, g, t.get_window_extent(renderer=r)) for t, g in _texts(fig)]
    bad = []
    for t, _, b in items:
        if b.x0 < fb.x0 - 1 or b.x1 > fb.x1 + 1 or b.y0 < fb.y0 - 1 or b.y1 > fb.y1 + 1:
            bad.append(f"outside the figure: {t.get_text()[:50]!r}")
        if "$" in t.get_text().replace("\\$", "") and t.get_text().count("$") - t.get_text().count("\\$") >= 2:
            bad.append(f"unescaped dollar signs (mathtext): {t.get_text()[:50]!r}")
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (ti, gi, a), (tj, gj, b) = items[i], items[j]
            if gi and gj and gi[0] == gj[0] and gi[1] != gj[1]:
                continue
            ox = min(a.x1, b.x1) - max(a.x0, b.x0)
            oy = min(a.y1, b.y1) - max(a.y0, b.y0)
            if ox > 3 and oy > 3:
                bad.append(f"overlap: {ti.get_text()[:40]!r} / {tj.get_text()[:40]!r}")
    return bad


LAYOUT: dict[str, list[str]] = {}


def _save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    LAYOUT[name] = check_layout(fig)
    p = FIG / name
    fig.savefig(p, dpi=DPI, facecolor="white")
    plt.close(fig)
    return p


def _prelim(s) -> str:
    if not s.get("preliminary", True):
        return ""
    ns = sorted({len(v) for v in s["seeds"].values()})
    n = (f"{ns[0]} seed" + ("s" if ns[0] != 1 else "")) if len(ns) == 1 else f"{ns[0]} to {ns[-1]} seeds"
    if s.get("bench"):
        yrs = max(h for v in s["horizons"].values() for h in v) / 365.25
        hz = "one year" if yrs < 1.5 else f"{yrs:.0f} years"
        return f"child 5's twin engine (children 1, 2 and 4's modules), {hz}, {n} per arm; the ORC grid has not run"
    return f"stand-in labs on the campaign run's virtual lab, {n} per arm; the ORC grid has not run"


def _usd(v, k=False):
    """Dollar amounts with the sign escaped, so matplotlib never reads a pair of them as math."""
    return f"\\${v / 1000:,.0f}k" if k else f"\\${v:,.0f}"


def _fmt_int(x):
    return f"{x:,.0f}"


def _end_label(ax, x, y, text, color, dy=0.0, fs=TEXT_PT, ha="left", dx=6):
    ax.annotate(text, (x, y), xytext=(dx if ha == "left" else -dx, dy), textcoords="offset points", color=color,
                fontsize=fs, va="center", ha=ha, fontweight="bold" if color == BLUE else "normal")


def _spread(ax, items, gap_frac=0.09):
    """Label positions (arm, x, y) nudged apart vertically so end labels never sit on each other."""
    lo, hi = ax.get_ylim()
    log = ax.get_yscale() == "log"
    f = (lambda v: math.log10(v)) if log else (lambda v: v)
    g = (lambda v: 10 ** v) if log else (lambda v: v)
    span = f(hi) - f(lo)
    its = sorted(items, key=lambda t: t[2])
    ys = [f(max(y, lo * 1.0001 if log else lo)) for _, _, y in its]
    for k in range(1, len(ys)):
        ys[k] = max(ys[k], ys[k - 1] + gap_frac * span)
    return [(a, x, g(y)) for (a, x, _), y in zip(its, ys)]


def _horizon(A, cap=None):
    hz = min(min(r["horizon_days"] for r in A[a].values()) for a in ("auto", "conv") if a in A)
    return min(hz, cap) if cap else hz


# ------------------------------------------------------------------ 1. throughput
def fig_throughput(s, A):
    """Cumulative tested forests against the day, median and 10-90 % band over seeds, both labs."""
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    hz = _horizon(A, 5 * YEAR)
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
    yc = 2 if t["auto"].get("y2_tested") and t["conv"].get("y2_tested") else 1      # one-year rows: year 1
    a2 = t["auto"][f"y{yc}_tested"]["median"]
    c2 = t["conv"][f"y{yc}_tested"]["median"]
    ax.set_xlim(0, hz / YEAR)
    ax.set_ylim(bottom=0)
    ytop = max(ends.values()) * 1.05
    for arm, v in ends.items():
        yr = t[arm][f"y{yc}_tested"]["median"]
        _end_label(ax, grid[-1] / YEAR, max(v, 0.12 * ytop), f"{SHORT[arm]}:\n{_fmt_int(yr)} tested\nin year {yc}",
                   COLOR[arm])
    ax.set_xlabel("Years from the day the money arrives")
    ax.set_ylabel("Forests grown and tested")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    rd = t["auto"]["ready_day"]
    if rd:
        ax.axvline(rd["median"] / YEAR, color=LIGHT, lw=1, zorder=0)
        ax.text(rd["median"] / YEAR + 0.04, ax.get_ylim()[1] * 0.93, f"cell ready,\nday {rd['median']:.0f}",
                color=INK2, fontsize=SMALL_PT, va="top")
    n = min(len(A[a]) for a in ("auto", "conv"))
    top = _header(fig, f"The autonomous lab tests about {a2 / c2:.0f} times as many forests a year as the "
                       f"conventional lab", f"Cumulative count; median and 10 to 90 % range over {n} seeds a lab")
    bot = _footer(fig, _prelim(s))
    fig.subplots_adjust(left=0.12, right=0.74, top=top, bottom=bot + 0.12)
    return _save(fig, "throughput.png")


# ------------------------------------------------------------------ 2. dataset quality
def _rel(x):
    return 100.0 * (np.exp(x) - 1.0)


def fig_quality(s, A, key="rmse_logH_furnace", name="quality.png"):
    """Model error on held-out recipes against the day, and the coverage of its 90 % intervals."""
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(W, H), dpi=DPI, gridspec_kw=dict(width_ratios=[1.3, 1]))
    hz = _horizon(A, 5 * YEAR)
    days = sorted({q["day"] for a in ("auto", "conv") for r in A[a].values() for q in r["quality"]
                   if q["day"] <= hz})
    grid = np.array(days, float)
    ends = {}
    ckey = "cover90_furnace" if key.endswith("furnace") else "cover90"
    for arm in [a for a in ("conv", "conv_w", "auto") if a in A]:
        curves = [CMP.quality_curve(r, key) for r in A[arm].values()]
        b = S.band(curves, grid, qs=(0.25, 0.5, 0.75))
        ok = np.isfinite(b[1])
        if arm != "conv_w":
            ax.fill_between(grid[ok] / YEAR, _rel(b[0][ok]), _rel(b[2][ok]), color=COLOR[arm], alpha=0.18, lw=0)
        ax.plot(grid[ok] / YEAR, _rel(b[1][ok]), color=COLOR[arm], lw=2.4, marker="o", ms=4, ls=DASH[arm])
        ends[arm] = (grid[ok][-1] / YEAR, _rel(b[1][ok][-1]))
        cc = [CMP.quality_curve(r, ckey) for r in A[arm].values()]
        bc = S.band(cc, grid, qs=(0.25, 0.5, 0.75))
        okc = np.isfinite(bc[1])
        if arm != "conv_w":
            ax2.fill_between(grid[okc] / YEAR, 100 * bc[0][okc], 100 * bc[2][okc], color=COLOR[arm], alpha=0.18,
                             lw=0)
        ax2.plot(grid[okc] / YEAR, 100 * bc[1][okc], color=COLOR[arm], lw=2.4, marker="o", ms=4, ls=DASH[arm])
    ax.set_yscale("log")
    ax.yaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, subs=(1, 2, 5)))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f} %"))
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo / 1.3, hi * 1.3)
    ax.set_xlabel("Years from the money")
    ax.set_ylabel("Typical height error")
    ax.set_xlim(0, hz / YEAR)
    if "conv_w" in ends:        # two gray lines end close together: one gray label, the line styles in the subtitle
        yg = max(ends["conv"][1], ends["conv_w"][1])
        ax.annotate("Conventional lab", (hz / YEAR, yg), xytext=(-4, 12), textcoords="offset points", ha="right",
                    va="bottom", color=GRAY, fontsize=SMALL_PT + 1)
        _end_label(ax, ends["auto"][0], ends["auto"][1], "Autonomous lab", BLUE, dy=-26, ha="right", fs=SMALL_PT + 1)
    else:
        hi_arm = max(ends, key=lambda a: ends[a][1])
        for arm, (x, y) in ends.items():
            _end_label(ax, x, y, SHORT[arm], COLOR[arm], dy=16 if arm == hi_arm else -26, ha="right",
                       fs=SMALL_PT + 1)
    ax2.axhline(90, color=INK2, lw=1, ls=(0, (2, 2)))
    ax2.text(hz / YEAR, 91, "90 %: calibrated", color=INK2, fontsize=SMALL_PT, ha="right", va="bottom")
    ax2.set_ylim(min(40, ax2.get_ylim()[0]), 101)
    ax2.set_xlim(0, hz / YEAR)
    ax2.set_xlabel("Years from the money")
    ax2.set_ylabel("Truths inside its 90 % interval")
    ax2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f} %"))
    q = s["quality"]
    k1 = "d365_" + key
    a1 = _rel(q["auto"][k1]["median"])
    cs = sorted(_rel(q[c][k1]["median"]) for c in ("conv", "conv_w") if c in q)
    where = "recipes a tube furnace can run" if key.endswith("furnace") else "recipes over all ten inputs"
    if len(cs) > 1:
        title = (f"After one year the autonomous lab's model misses by {a1:.0f} %; the conventional lab's, by "
                 f"{cs[0]:.0f} to {cs[-1]:.0f} %")
        sub = (f"Held-out {where}; error as a typical factor; medians, interquartile ranges. Gray: solid, no water "
               f"control; dashed, water set")
    else:
        title = (f"After one year the autonomous lab's model misses heights by {a1:.0f} %, the conventional lab's by "
                 f"{cs[0]:.0f} %")
        sub = f"Held-out {where}; error as a typical factor; median and interquartile range over seeds"
    top = _header(fig, title, sub)
    bot = _footer(fig, _prelim(s))
    fig.subplots_adjust(left=0.135, right=0.98, top=top, bottom=bot + 0.12, wspace=0.4)
    return _save(fig, name)


# ------------------------------------------------------------------ 3. time to the optimum
def fig_optimum(s, A):
    """The recommended recipe's true height against the day (median and IQR over seeds), with the furnace's
    ceiling and the 5 % band under the true maximum."""
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    twin = bool(s.get("bench"))
    Hmax, Hf = (100.0, None) if twin else (s["H_max_um"], s["furnace_max_um"])   # twin: % of each seed's maximum
    hz = _horizon(A)
    grid = np.arange(0, hz + 1, 7.0)
    ends = {}
    for arm in [a for a in ("conv", "conv_w", "auto") if a in A]:
        curves = []
        for r in A[arm].values():
            bc = np.asarray(r["best_curve"], float)
            curves.append((bc[:, 0], bc[:, 1] * Hmax) if len(bc) else (np.array([]), np.array([])))
        b = S.band(curves, grid, qs=(0.25, 0.5, 0.75))
        ok = np.isfinite(b[1])
        ax.fill_between(grid[ok] / YEAR, b[0][ok], b[2][ok], color=COLOR[arm], alpha=0.12 if arm == "conv_w" else 0.18,
                        lw=0)
        ax.plot(grid[ok] / YEAR, b[1][ok], color=COLOR[arm], lw=2.4, ls=DASH[arm])
        ends[arm] = (grid[ok][-1] / YEAR, b[1][ok][-1])
    ax.axhspan(0.95 * Hmax, Hmax, color=BLUE, alpha=0.07, lw=0)
    ax.axhline(Hmax, color=INK2, lw=1)
    xa = matplotlib.transforms.blended_transform_factory(ax.transAxes, ax.transData)
    ax.text(0.015, Hmax * 1.008, "each seed's true maximum" if twin else f"true maximum, {Hmax:,.0f} µm", color=INK2,
            fontsize=SMALL_PT, va="bottom", transform=xa)
    if Hf:
        ax.axhline(Hf, color=INK2, lw=1, ls=(0, (2, 2)))
        ax.text(0.985, Hf + 0.012 * Hmax, f"tallest forest a furnace without water control can grow, {Hf:,.0f} µm",
                color=INK2, fontsize=SMALL_PT, va="bottom", ha="right", transform=xa)
    ax.set_xlim(0, hz / YEAR)
    ax.set_ylim(0, Hmax * 1.1)
    if "conv_w" in ends:        # inside the plot: water set above the maximum line, the others under their lines
        xe = hz / YEAR
        ax.annotate("Conventional lab, water set (dashed)", (xe, Hmax), xytext=(-4, 4), textcoords="offset points",
                    ha="right", va="bottom", color=GRAY, fontsize=SMALL_PT + 1)
        ax.annotate("Autonomous lab", (xe, ends["auto"][1]), xytext=(-4, -14), textcoords="offset points",
                    ha="right", va="top", color=BLUE, fontsize=SMALL_PT + 1, fontweight="bold")
        ax.annotate("Conventional lab, no water control", (xe, ends["conv"][1]), xytext=(-4, -10),
                    textcoords="offset points", ha="right", va="top", color=GRAY, fontsize=SMALL_PT + 1)
    else:
        for arm, x, y in _spread(ax, [(a, x, y) for a, (x, y) in ends.items()], 0.13):
            _end_label(ax, x, y, END.get(arm, SHORT[arm]), COLOR[arm], fs=SMALL_PT + 1)
    ax.set_xlabel("Years from the day the money arrives")
    ax.set_ylabel("Share of the true maximum (%)" if twin else "True height (µm)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    tg = s["targets"]
    Hsum = s["H_max_um"]                                  # the targets' heights are in µm
    m5 = tg["auto"]["global_5"]
    conv_arms = [a for a in ("conv_w", "conv") if a in A]
    years_ok = [y for y in (1, 2, 5) if all(tg[a].get(f"best_y{y}") for a in ["auto"] + conv_arms)]
    yb = max(years_ok)
    yw = "one year" if yb == 1 else f"{yb} years"
    ba = tg["auto"][f"best_y{yb}"]["median"] / Hsum
    if "conv_w" in A:
        bw = tg["conv_w"][f"best_y{yb}"]["median"] / Hsum
        msg = (f"After {yw} the autonomous lab's best is {100 * ba:.0f} % of the maximum; a furnace with "
               f"water, {100 * bw:.0f} %")
    elif math.isfinite(m5["km_median"]) and Hf:
        msg = (f"The autonomous lab gets within 5 % of the tallest forest by day {m5['km_median']:,.0f}; "
               f"the furnace never can")
    else:
        bc = tg["conv"][f"best_y{yb}"]["median"] / Hsum
        msg = (f"After {yw} the autonomous lab's best forest is {100 * ba:.0f} % of the tallest possible; "
               f"by hand, {100 * bc:.0f} %")
    top = _header(fig, msg, ("The best recipe each lab has tested, judged by the truth" if twin else
                             "The recipe each lab would recommend, grown on the true response")
                  + "; medians, interquartile ranges; shaded: within 5 % of the maximum")
    bot = _footer(fig, _prelim(s))
    fig.subplots_adjust(left=0.12, right=0.97 if "conv_w" in ends else 0.77, top=top, bottom=bot + 0.12)
    return _save(fig, "time_to_optimum.png")


# ------------------------------------------------------------------ 4. cost by category
CATS = [("consumables", "Consumables"), ("running", "Running"), ("labor", "Labor"), ("capital", "Capital,\namortized")]


def fig_costs(s, year=2):
    """Cost in one year by category (bar at the midpoint, line over the range), and per tested forest."""
    c = s["costs"]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(W, H), dpi=DPI, gridspec_kw=dict(width_ratios=[1.25, 1]))
    arms = [a for a in ("auto", "conv") if f"y{year}" in c.get(a, {})]
    bh = 0.36
    yc = {k: -i - (0.5 if k == "capital" else 0.0) for i, (k, _) in enumerate(CATS)}
    xmax = max(c[a][f"y{year}"]["totals"][k][2] for a in arms for k, _ in CATS) / 1000
    for j, arm in enumerate(arms):
        tot = c[arm][f"y{year}"]["totals"]
        for k, lab in CATS:
            lo, mid, hi = (v / 1000 for v in tot[k])
            y = yc[k] + (0.2 if j == 0 else -0.2)
            capital = k == "capital"
            ax.barh(y, mid, height=bh, color="white" if capital else COLOR[arm], edgecolor=COLOR[arm],
                    hatch="///" if capital else None, lw=1.2 if capital else 0)
            ax.plot([lo, hi], [y, y], color=INK, lw=1.2)
            name = ("autonomous " if j == 0 else "conventional ") if k == "consumables" else ""
            ax.text(hi + 0.012 * xmax, y, f"{name}{_usd(mid * 1000, k=True)}", va="center", fontsize=SMALL_PT,
                    color=COLOR[arm], fontweight="bold" if arm == "auto" else "normal")
    ax.set_yticks([yc[k] for k, _ in CATS])
    ax.set_yticklabels([lab for _, lab in CATS])
    ax.set_xlim(0, xmax * 1.45)
    ax.set_ylim(min(yc.values()) - 0.55, 0.55)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"\\${v:,.0f}k" if v else "0"))
    ax.set_xlabel(f"Year {year}, US dollars")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    # per tested forest: a header for each lab, then its two ranges, each labeled just above its bar
    ax2.set_xscale("log")
    lo_all = min(c[a][f"y{year}"]["per_tested"][0] for a in arms)
    hi_all = max(c[a][f"y{year}"]["per_tested_with_capital"][2] for a in arms)
    ax2.set_xlim(lo_all / 2.0, hi_all * 2.0)
    xa = matplotlib.transforms.blended_transform_factory(ax2.transAxes, ax2.transData)
    for j, arm in enumerate(arms):
        cy = c[arm][f"y{year}"]
        y0 = -1.15 * j
        ax2.text(0.0, y0 + 0.47, SHORT[arm], transform=xa, color=COLOR[arm], fontsize=SMALL_PT + 0.5,
                 fontweight="bold" if arm == "auto" else "normal", va="bottom")
        for dy, key, light, lab in ((0.12, "per_tested", False, "without capital"),
                                    (-0.26, "per_tested_with_capital", True, "with capital")):
            lo, hi = cy[key][0], cy[key][2]
            ax2.plot([lo, hi], [y0 + dy] * 2, color=COLOR[arm], lw=7, alpha=0.4 if light else 1.0,
                     solid_capstyle="butt")
            ax2.text(0.0, y0 + dy + 0.07, f"{_usd(lo)} to {_usd(hi)} {lab}", transform=xa, fontsize=SMALL_PT - 0.5,
                     color=INK2, va="bottom")
    ax2.set_yticks([])
    ax2.spines["left"].set_visible(False)
    ax2.set_xlabel("Per tested forest, US dollars")
    ax2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"\\${v:,.0f}"))
    ax2.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax2.set_ylim(-1.15 * (len(arms) - 1) - 0.5, 0.75)
    a = c["auto"][f"y{year}"]
    cc = c["conv"][f"y{year}"]
    am = a["per_tested_with_capital"][1]
    cm = cc["per_tested_with_capital"][1]
    src = c.get("_econ", {})
    by = f"child 3's econ.annual ({src.get('commit')})" if src.get("commit") else "the stand-in prices"
    life = s.get("capital_life_years", 7)
    top = _header(fig, f"A tested forest costs about {_usd(am)} in the autonomous lab and {_usd(cm)} by hand, "
                       f"capital included",
                  f"Year {year}, priced by {by}; bars at the midpoint, black lines over the range; capital "
                  f"amortized and never added into the other categories")
    bot = _footer(fig, _prelim(s))
    fig.subplots_adjust(left=0.165, right=0.98, top=top, bottom=bot + 0.12, wspace=0.42)
    return _save(fig, "cost_by_category.png")


# ------------------------------------------------------------------ 5. labor by task
TASK_ORDER = ["hands_on", "substrate_prep", "stocking", "loading", "maintenance", "data_review", "decisions",
              "training"]
TASK_LABEL = {"hands_on": "hands-on", "substrate_prep": "substrate\nprep", "stocking": "stocking",
              "loading": "loading", "maintenance": "mainte-\nnance", "data_review": "data\nreview",
              "decisions": "decisions", "training": "training"}
TASK_PHRASE = {"hands_on": "hands-on work", "substrate_prep": "substrate preparation",
               "stocking": "stocking", "loading": "loading", "maintenance": "maintenance",
               "data_review": "data review", "decisions": "decisions", "training": "training"}


def fig_labor(s, year=2):
    c = s["costs"]
    fig, ax = plt.subplots(figsize=(W, H), dpi=DPI)
    arms = [a for a in ("auto", "conv") if f"y{year}" in c.get(a, {})]
    x = np.arange(len(TASK_ORDER))
    wbar = 0.38
    vmax = max(c[a][f"y{year}"]["hours_by_task"].get(t, 0.0) for a in arms for t in TASK_ORDER)
    for k, arm in enumerate(arms):
        h = c[arm][f"y{year}"]["hours_by_task"]
        vals = [h.get(t, 0.0) for t in TASK_ORDER]
        ax.bar(x + (k - 0.5) * wbar, vals, width=wbar - 0.04, color=COLOR[arm])
        for xi, v in zip(x, vals):
            if v >= 5:
                ax.text(xi + (k - 0.5) * wbar, v + 0.012 * vmax, f"{v:,.0f}", ha="center", va="bottom",
                        fontsize=SMALL_PT - 1.5, color=COLOR[arm])
    ax.set_xticks(x)
    ax.set_xticklabels([TASK_LABEL[t] for t in TASK_ORDER], fontsize=SMALL_PT)
    ax.set_ylabel(f"Person-hours in year {year}")
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, vmax * 1.12)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    for k, arm in enumerate(arms):
        cy = c[arm][f"y{year}"]
        hr = cy["hours_by_role"]
        ax.text(len(TASK_ORDER) - 0.5, vmax * (1.08 - 0.26 * k),
                f"{SHORT[arm]}: {cy['gra_equiv']:.2f} GRA-equivalents,\n{hr.get('undergrad', 0):,.0f} undergraduate h, "
                f"{hr.get('staff', 0):,.0f} staff h, {hr.get('pi', 0):,.0f} PI h", color=COLOR[arm],
                fontsize=SMALL_PT, ha="right", va="top", fontweight="bold" if arm == "auto" else "normal")
    a, cc = c["auto"][f"y{year}"], c["conv"][f"y{year}"]
    at = sum(a["hours_by_role"].values())
    ct = sum(cc["hours_by_role"].values())
    def most(h):           # "mostly X" only when X is over half of the hours; otherwise "X the largest part"
        k = max(h, key=h.get)
        return (f"mostly {TASK_PHRASE.get(k, k)}" if h[k] > 0.5 * sum(h.values())
                else f"{TASK_PHRASE.get(k, k)} the largest part")
    top = _header(fig, f"The autonomous lab takes {at:,.0f} person-hours a year, {most(a['hours_by_task'])}; the "
                       f"conventional lab {ct:,.0f}, {most(cc['hours_by_task'])}",
                  "Hours by task from child 3's labor ledger; one GRA-equivalent is 20 h a week for 52 weeks")
    bot = _footer(fig, _prelim(s))
    fig.subplots_adjust(left=0.11, right=0.98, top=top, bottom=bot + 0.16)
    return _save(fig, "labor.png")


# ------------------------------------------------------------------ 6. like with like
def fig_like(s, A):
    """Four arms: each lab with each policy, error on furnace recipes at one year and the best height at one year."""
    arms = [a for a in ("auto", "auto_ofat", "conv_bo", "conv", "conv_w") if a in A]
    if len([a for a in arms if a != "conv_w"]) < 4:
        return None
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(W, H), dpi=DPI)
    Hmax = s["H_max_um"]
    y = np.arange(len(arms))[::-1]
    twin = bool(s.get("bench"))
    qk = "d365_rmse_logH" if twin else "d365_rmse_logH_furnace"
    for yi, arm in zip(y, arms):
        q = s["quality"][arm][qk]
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
    LIKE_LABEL = {"auto": "Autonomous lab,\noptimizer", "auto_ofat": "Autonomous lab,\nsweeps",
                  "conv_bo": "Conventional lab,\noptimizer", "conv": "Conventional lab,\nsweeps",
                  "conv_w": "Conventional lab,\nsweeps, water set"}
    ax.set_yticklabels([LIKE_LABEL[a] for a in arms])
    for t, arm in zip(ax.get_yticklabels(), arms):
        t.set_color(COLOR[arm])
        t.set_fontweight("bold" if arm == "auto" else "normal")
    ax.tick_params(axis="y", length=0)
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, subs=(1, 2, 5)))
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f} %"))
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.tick_params(axis="y", labelsize=SMALL_PT + 0.5)
    ax.set_xlabel("Height error, all inputs" if twin else "Height error, furnace recipes")
    ax2.set_yticks([])
    ax2.spines["left"].set_visible(False)
    if s.get("furnace_max_um"):
        ax2.axvline(s["furnace_max_um"], color=INK2, lw=1, ls=(0, (2, 2)))
    ax2.text(s["furnace_max_um"] * 1.05 + 0.01 * Hmax if s.get("furnace_max_um") else 0, y[0] + 0.25,
             "ceiling without water control" if s.get("furnace_max_um") else "", color=INK2,
             fontsize=SMALL_PT - 1)
    ax2.set_xlabel("Best recipe's true height (µm)")
    ax2.set_xlim(0, Hmax * 1.02)
    ax2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    for axx in (ax, ax2):
        axx.set_ylim(-0.6, len(arms) - 0.25)
    err = {a: s["quality"][a][qk]["median"] for a in arms}
    best = {a: s["targets"][a]["best_y1"]["median"] for a in arms}
    both = err["auto"] < err["auto_ofat"] and err["conv_bo"] < err["conv"]
    water = "conv_w" in arms and best["conv_w"] > 1.5 * max(best["conv"], best["conv_bo"])
    if both and water:
        title = ("An optimizer cuts the model's error in both labs; in the furnace, only water control lifts the best "
                 "height")
    else:
        title = (f"In the furnace, an optimizer instead of sweeps cuts the model's error from "
                 f"{_rel(err['conv']):.0f} % to {_rel(err['conv_bo']):.0f} %")
    top = _header(fig, title, "Day 365. Filled: each lab with its own policy; open: policy swapped, or water set. "
                              "Medians, interquartile ranges")
    bot = _footer(fig, _prelim(s))
    fig.subplots_adjust(left=0.24, right=0.97, top=top, bottom=bot + 0.12, wspace=0.2)
    return _save(fig, "like_with_like.png")


# ------------------------------------------------------------------ 7. every arm at day 365 (child 5's one-year twin rows)
def _twin_label(arm, r):
    """A readable name for a twin arm ("<case>+<policy>", or one of this report's four)."""
    case, pol = (r.get("twin_arm") or arm).split("+", 1)
    if arm in SHORT and arm in ("auto", "conv"):
        lab = SHORT[arm]
    else:
        lab = "Autonomous lab" if case == "proposed" else "Conventional lab"
    pol = {"conventional": "the hand-run sweeps" if arm != "conv" else "its sweeps",
           "nipv_then_lognei": "qNIPV then log NEI",
           "sparse_hybrid": "qNIPV then EI,\nsparse GP", "sobol": "Sobol recipes"}.get(pol, pol.replace("_", " "))
    return f"{lab},\n{pol}"


def fig_year1_arms(s, A):
    """Every arm at day 365: tested forests in year 1, the model's error and coverage over all inputs, and the best
    recipe tested so far as a share of each seed's true maximum (median and interquartile range over seeds)."""
    arms = [a for a in A if s["throughput"].get(a, {}).get("y1_tested") and s["quality"].get(a, {}).get("d365_rmse_logH")]
    if len(arms) < 2 or "conv" not in arms:
        return None
    lab = {a: next(iter(A[a].values())).get("lab") or CMP.LAB_OF.get(a) for a in arms}
    arms.sort(key=lambda a: (lab[a] != "conventional", a not in ("auto", "conv"), a))
    best = {}
    for a in arms:
        v = np.array([CMP.best_at(r, YEAR) for r in A[a].values()], float) * 100
        best[a] = (np.percentile(v, 25), np.median(v), np.percentile(v, 75))
    fig, axes = plt.subplots(1, 4, figsize=(W, max(H, 1.2 + 0.34 * len(arms))), dpi=DPI, sharey=True)
    y = np.arange(len(arms))[::-1]
    panels = [("Tested forests,\nyear 1", lambda a: s["throughput"][a]["y1_tested"], lambda v: v, "log"),
              ("Model error (%),\nall inputs", lambda a: s["quality"][a]["d365_rmse_logH"], _rel, "log"),
              ("In its 90 %\ninterval (%)", lambda a: s["quality"][a]["d365_cover90"], lambda v: 100 * v, "linear"),
              ("Best tested\n(% of max)", None, None, "linear")]
    for ax, (name, get, f, scale) in zip(axes, panels):
        for yi, a in zip(y, arms):
            col = (BLUE if a == "auto" else (GRAY if a == "conv" else LIGHT)) if "auto" in arms else \
                (BLUE if lab[a] == "autonomous" else GRAY)
            if get is None:
                lo, mid, hi = best[a]
            else:
                d = get(a)
                lo, mid, hi = f(d["lo"]), f(d["median"]), f(d["hi"])
            ax.plot([lo, hi], [yi, yi], color=col, lw=4, alpha=0.45, solid_capstyle="butt")
            ax.plot([mid], [yi], "o", color=col, ms=6.5)
        ax.set_xscale(scale)
        ax.set_xlabel(name, fontsize=SMALL_PT + 1)
        ax.tick_params(axis="y", length=0)
        if scale == "log":
            lo_, hi_ = ax.get_xlim()
            ax.set_xlim(lo_ / 1.6, hi_ * 1.6)
            ax.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, numticks=4))
            ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
            ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    axes[2].axvline(90, color=INK2, lw=1, ls=(0, (2, 2)))
    axes[2].set_xlim(0, 100)
    axes[2].set_xticks([0, 50, 90])
    axes[3].set_xticks([0, 50, 100])
    axes[3].set_xlim(0, 105)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels([_twin_label(a, next(iter(A[a].values()))) for a in arms], fontsize=SMALL_PT)
    for t, a in zip(axes[0].get_yticklabels(), arms):
        t.set_color(BLUE if a == "auto" else INK2)
        t.set_fontweight("bold" if a in ("auto", "conv") else "normal")
    t1 = s["throughput"]
    nc = max(t1["conv"]["y1_tested"]["median"], 1)
    ec = _rel(s["quality"]["conv"]["d365_rmse_logH"]["median"])
    sub = ("Every arm at day 365; dots are medians, bars interquartile ranges over seeds; bold: each lab with "
           "its own policy")
    extra = ""
    if DIAG_SWEEPS and "auto_ofat" in arms:    # diag_sweeps.py: child 4's sweeps with each sweep's runs found by a tag
        k = t1["auto_ofat"]["y1_tested"]["median"] / nc
        eo = _rel(s["quality"]["auto_ofat"]["d365_rmse_logH"]["median"])
        title = (f"Run by child 4's sweeps, {k:.0f} times the tested forests give the cell a "
                 f"{'worse' if eo > ec else 'better'} map than the furnace's")
        sub = ("Every arm at day 365, with child 4's sweeps fixed in both labs (each sweep's runs found by a tag); dots "
               "are medians, bars interquartile ranges over seeds; bold: each lab with its own policy")
        extra = "a diagnostic (diag_sweeps.py), not the comparison's table, which keeps child 4's code as it stands"
    elif "auto" in arms:
        k = t1["auto"]["y1_tested"]["median"] / nc
        ea = _rel(s["quality"]["auto"]["d365_rmse_logH"]["median"])
        title = f"In year one the autonomous lab tests {k:.0f} times as many forests; model error {ea:,.0f} % against {ec:,.0f} %"
    else:                                   # the runner's grid without the cell's exact-GP arms (those go to ORC)
        cell = [a for a in arms if lab[a] == "autonomous"]
        ks = sorted(t1[a]["y1_tested"]["median"] / nc for a in cell)
        title = (f"In year one each autonomous-lab policy tests {ks[0]:.0f} to {ks[-1]:.0f} times as many forests "
                 f"as the hand-run lab" if cell else "Every arm at day 365")
    top = _header(fig, title, sub)
    bot = _footer(fig, _prelim(s), extra)
    fig.subplots_adjust(left=0.25, right=0.97, top=top, bottom=bot + 0.14, wspace=0.30)
    return _save(fig, "year1_arms.png")


def fig_hours(s):
    """Where each lab's instrument hours go in the twin (child 1's facility states, grouped as in
    compare.STATE_GROUP): a dot per lab and group, the median over seeds, with its 10th to 90th percentile."""
    Hs = s.get("hours") or {}
    if not all(a in Hs for a in ("auto", "conv")):
        return None
    labs = (("auto", BLUE, 0.2), ("conv", GRAY, -0.2))
    groups = [g for g in CMP.GROUP_ORDER if any(g in Hs[a]["groups"] for a, _, _ in labs)]
    groups += sorted({g for a, _, _ in labs for g in Hs[a]["groups"]} - set(groups))
    yrs = Hs["auto"]["horizon_h"] / (24 * YEAR)
    fig, ax = plt.subplots(figsize=(W, H + 1.2), dpi=DPI)
    y = np.arange(len(groups))[::-1].astype(float)
    xmax = max(Hs[a]["groups"][g]["hi"] for a, _, _ in labs for g in Hs[a]["groups"])
    for a, col, dy in labs:
        for yi, g in zip(y, groups):
            d = Hs[a]["groups"].get(g)
            if d is None:                  # the arm logs no such state
                ax.text(0.004 * xmax, yi + dy, "none logged", color=col, fontsize=SMALL_PT - 1, va="center",
                        ha="left", style="italic")
                continue
            ax.plot([d["lo"], d["hi"]], [yi + dy] * 2, color=col, lw=4, alpha=0.45, solid_capstyle="butt")
            ax.plot([d["median"]], [yi + dy], "o", color=col, ms=6.5)
    g0 = "growing forests"
    name = {"auto": "Autonomous cell", "conv": "Hand-run furnace"}
    for a, col, dy in labs:                 # direct labels: the lab on the first row, then the values that matter
        d = Hs[a]["groups"][g0]
        left = d["hi"] > 0.5 * xmax         # a long bar takes its label on the left, inside the axes
        _end_label(ax, d["lo"] if left else d["hi"], y[0] + dy, f"{name[a]}, {_fmt_int(d['median'])} h", col,
                   fs=SMALL_PT, dx=8, ha="right" if left else "left")
    for a, g in (("conv", "lab closed (outside people's hours)"), ("auto", "waiting for a person after a fault"),
                 ("conv", "waiting for the next decision")):
        d = Hs[a]["groups"].get(g)
        if d and g in groups:
            col, dy = {k: (c, o) for k, c, o in labs}[a]
            _end_label(ax, d["hi"], y[groups.index(g)] + dy, f"{_fmt_int(d['median'])} h", col, fs=SMALL_PT, dx=8)
    ax.set_yticks(y)
    ax.set_yticklabels([textwrap.fill(g[0].upper() + g[1:], 21) for g in groups], fontsize=SMALL_PT,
                       linespacing=1.05)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, xmax * 1.32)
    ax.set_ylim(y[-1] - 0.6, y[0] + 0.6)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    yr = "year one" if yrs < 1.5 else f"{yrs:.0f} years"
    ax.set_xlabel(f"Hours in {yr} ({Hs['auto']['horizon_h']:,.0f} in all)", fontsize=SMALL_PT + 1)
    ax.grid(axis="x", color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    share = {a: Hs[a]["groups"][g0]["median"] / Hs[a]["horizon_h"] for a, _, _ in labs}
    closed = Hs["conv"]["groups"].get("lab closed (outside people's hours)")
    span = "the year" if yrs < 1.5 else f"the {yrs:.0f} years"
    title = (f"The cell grows forests {100 * share['auto']:.0f} % of {span}; the hand-run furnace "
             f"{100 * share['conv']:.0f} %" + (f", and stands closed {100 * closed['median'] / Hs['conv']['horizon_h']:.0f} %"
                                               if closed else ""))
    rd = [Hs[a]["ready_day"]["median"] for a, _, _ in labs if Hs[a].get("ready_day")]
    sub = (f"Hours in each state child 1's facility logs, median of {Hs['auto']['n']} seeds (bars: 10th to 90th "
           f"percentile). Both labs start when the facility is ready (day {min(rd):.0f} to {max(rd):.0f}). "
           "Child 1's furnace logs no faults, repairs or maintenance." if rd else None)
    top = _header(fig, title, sub)
    bot = _footer(fig, _prelim(s))
    fig.subplots_adjust(left=0.25, right=0.97, top=top, bottom=bot + 0.10)
    return _save(fig, "hours.png")

def main(summary=OUT / "summary.json", fig_dir=None, diag_sweeps=False):
    global FIG, DIAG_SWEEPS
    if fig_dir is not None:
        FIG = Path(fig_dir)
    DIAG_SWEEPS = diag_sweeps
    s = json.loads(Path(summary).read_text())
    if diag_sweeps:                          # only the year-one figure, from diag_sweeps' comparison
        made = [fig_year1_arms(s, CMP.from_bench(s["bench"]))]
    elif s.get("bench"):                       # child 5's twin rows: no furnace-recipe set, so one quality figure
        A = CMP.from_bench(s["bench"])
        yc = 2 if all("y2" in s["costs"].get(a, {}) for a in ("auto", "conv")) else 1   # one-year rows: year 1
        both = all(a in A and a in s["costs"] for a in ("auto", "conv"))   # the cell's exact-GP arm may be ORC-only
        made = [fig_year1_arms(s, A)] + ([fig_costs(s, yc), fig_labor(s, yc), fig_hours(s)] if both else [])
        if both and _horizon(A) > 1.5 * YEAR:        # a time course needs more than the one-year report
            made += [fig_throughput(s, A), fig_quality(s, A, "rmse_logH", "quality.png"), fig_optimum(s, A),
                     fig_like(s, A)]
    else:
        A = CMP.load_rows(Path(s.get("rows_dir") or CMP.ROWS))
        made = [fig_throughput(s, A), fig_quality(s, A), fig_quality(s, A, "rmse_logH", "quality_all_inputs.png"),
                fig_optimum(s, A), fig_costs(s), fig_labor(s), fig_like(s, A)]
    for p in made:
        if p:
            print(p)
    bad = {k: v for k, v in LAYOUT.items() if v}
    for k, v in bad.items():
        print(f"LAYOUT {k}:", *v, sep="\n  ")
    return bad


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default=str(OUT / "summary.json"))
    ap.add_argument("--fig", default=str(FIG))
    ap.add_argument("--diag-sweeps", action="store_true",
                    help="the year-one figure of diag_sweeps' comparison (child 4's sweeps fixed), labeled a diagnostic")
    a = ap.parse_args()
    main(Path(a.summary), Path(a.fig), a.diag_sweeps)

"""Figures for the twin's economics, Doumont style (.claude/skills/doumont-figures/SKILL.md): one message per figure
as a full-sentence title, direct labels instead of a legend, one emphasis color (labor), the rest gray, and a
SIMULATED tag in the bottom-left corner.

    python -m twin.econ figure          # from twin/econ_out/summary.json
    from twin import econ_figures as F; F.stacked_by_year(ax, {"autonomous": ledgers, ...})   # child 6

Functions take ledgers (twin.econ.Ledger) or the summary dict, so child 6 can draw its own comparisons with them.
"""
from __future__ import annotations

import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "twin"

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from twin import econ as E  # noqa: E402

OUT = E.OUT
# one emphasis color for labor (the line that separates the two labs); the rest gray, capital hatched (kept apart)
COLOR = {"consumables": "#9a9a9a", "running": "#5f5f5f", "labor": "#1f6fd1", "capital": "#d9d9d9"}
HATCH = {"capital": "///"}
LABEL = {"consumables": "consumables", "running": "running costs", "labor": "labor", "capital": "capital, amortized"}
ARM_LABEL = {"autonomous": "autonomous", "conventional": "conventional (by hand)",
             "conventional_equal": "conventional at equal output"}


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    ax.grid(axis="y", color="#eeeeee", linewidth=0.8)
    ax.set_axisbelow(True)


def _k(x: float) -> str:
    return f"\\${x / 1e6:.2f}M" if x >= 1e6 else f"\\${x / 1e3:,.0f}k" if x >= 1e3 else f"\\${x:,.0f}"


def _d(text: str) -> str:
    """Escape dollar signs so matplotlib does not read them as math."""
    return text.replace("$", "\\$")


ARM_SHORT = {"autonomous": "autonomous", "conventional": "by hand", "conventional_equal": "by hand, equal output"}


def stacked_by_year(ax, years_by_arm: dict, which: int = 1, label_right: bool = True):
    """Stacked bars of cost by category for each year, one group per year, one bar per arm (named once, above the
    first group); the categories are labeled once, beside the last bar, which is the last arm's.
    ``years_by_arm``: {arm: [Ledger for year 1, 2, ...]}. ``which``: 0 low, 1 middle, 2 high."""
    arms = list(years_by_arm)
    n_y = max(len(v) for v in years_by_arm.values())
    w = 0.8 / len(arms)
    tops = {}
    for j, arm in enumerate(arms):
        for y, L in enumerate(years_by_arm[arm]):
            x = y + (j - (len(arms) - 1) / 2) * w
            t = L.totals()
            b = 0.0
            for c in E.CATEGORIES:
                v = t[c][which]
                ax.bar(x, v, w * 0.86, bottom=b, color=COLOR[c], hatch=HATCH.get(c), edgecolor="white",
                       linewidth=0.6)
                b += v
            tops[(arm, y)] = (x, b)
            if y == 0:
                ax.annotate(ARM_SHORT.get(arm, arm), xy=(x, b), xytext=(0, 4), textcoords="offset points",
                            ha="center", va="bottom", fontsize=8.5, color="#333333")
    ax.set_xticks(range(n_y))
    ax.set_xticklabels([f"year {y + 1}" for y in range(n_y)])
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: _k(v)))
    _style(ax)
    if label_right:      # direct labels beside the last bar, at its segments
        arm = arms[-1]
        L = years_by_arm[arm][-1]
        x, top = tops[(arm, len(years_by_arm[arm]) - 1)]
        mids, b = [], 0.0
        for c in E.CATEGORIES:
            v = L.totals()[c][which]
            mids.append(b + v / 2)
            b += v
        for c, yv in zip(E.CATEGORIES, _spread(mids, 0.06 * top)):
            if L.totals()[c][which] > 0:
                ax.text(x + w * 0.5 + 0.06, yv, LABEL[c], va="center", ha="left", fontsize=9,
                        color=COLOR[c] if c != "capital" else "#777777")
        ax.set_xlim(-0.6, n_y - 1 + 0.5 + 1.0)
    return tops


def per_tested_bars(ax, ledgers: dict, which: int = 1):
    """Horizontal stacked bars, one per arm, of cost per tested forest by category; the total and its low-high range
    at the bar's end, and the tested forests a year in the arm's label."""
    names = list(ledgers)
    ys = list(range(len(names)))[::-1]
    xmax = 0.0
    for y, arm in zip(ys, names):
        L = ledgers[arm]
        t = L.per_tested()
        b = 0.0
        tot = sum(t[c][which] for c in E.CATEGORIES)
        for c in E.CATEGORIES:
            v = t[c][which]
            ax.barh(y, v, 0.55, left=b, color=COLOR[c], hatch=HATCH.get(c), edgecolor="white", linewidth=0.6)
            if v >= 0.18 * tot and v >= 12:
                ax.text(b + v / 2, y, _d(f"${v:,.0f}"), ha="center", va="center", fontsize=8.5,
                        color="white" if c in ("labor", "running") else "#222222")
            b += v
        lo, hi = L.total()[0] / max(L.tested, 1e-9), L.total()[2] / max(L.tested, 1e-9)
        # the total at the bar's end, with its low-to-high range under it (no whisker across the segment labels)
        ax.text(b + 5, y + 0.03, _d(f"${b:,.0f}"), va="bottom", ha="left", fontsize=10, fontweight="bold")
        ax.text(b + 5, y - 0.03, _d(f"${lo:,.0f} to ${hi:,.0f}"), va="top", ha="left", fontsize=8, color="#555555")
        xmax = max(xmax, b)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{ARM_LABEL.get(a, a)}\n{ledgers[a].tested:,.0f} tested a year" for a in names], fontsize=9)
    ax.set_xlim(0, xmax * 1.3)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: _d(f"${v:,.0f}")))
    _style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#eeeeee", linewidth=0.8)
    # direct labels for the categories, once, above the widest bar, staggered where segments are narrow
    widest = max(names, key=lambda a: sum(ledgers[a].per_tested()[c][which] for c in E.CATEGORIES))
    y0 = ys[names.index(widest)] + 0.33
    t = ledgers[widest].per_tested()
    b, k = 0.0, 0
    for c in E.CATEGORIES:
        v = t[c][which]
        if v > 0:
            ax.text(b + v / 2, y0 + 0.17 * (k % 2), LABEL[c], ha="center", va="bottom", fontsize=8,
                    color=COLOR[c] if c != "capital" else "#777777")
            k += 1
        b += v


def figure_cost_by_category(path: Path = OUT / "cost_by_category.png", years: int = 5):
    Ya = E.horizon("autonomous", years)
    Yc = E.horizon("conventional", years)
    La = E.annual("autonomous")
    Lc = E.annual("conventional")
    Leq = E.build(E.conventional_for(La.tested))
    per_a = La.total()[1] / La.tested
    per_c = Lc.total()[1] / Lc.tested
    yr_ratio = La.total()[1] / Lc.total()[1]
    title = _d(f"The autonomous lab costs {yr_ratio:.1f} times as much a year but tests "
               f"{La.tested / Lc.tested:.0f} times as many forests, at ${per_a:,.0f} against ${per_c:,.0f} each")
    fig = plt.figure(figsize=(14.5, 6.4), dpi=180)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.45, 1.0], wspace=0.42)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])
    stacked_by_year(ax1, {"conventional": Yc, "autonomous": Ya})
    ax1.set_title("Cost a year (USD), years 1 to 5; the autonomous lab is ready on day 80", fontsize=10.5,
                  loc="left", color="#333333")
    per_tested_bars(ax2, {"autonomous": La, "conventional": Lc, "conventional_equal": Leq})
    ax2.set_title("Cost per tested forest (USD), a steady year", fontsize=10.5, loc="left", color="#333333")
    ax2.set_ylim(-0.5, 2.6)
    fig.suptitle(title, x=0.01, ha="left", fontsize=13.5, y=0.995)
    lab_a, lab_c, lab_e = La.labor_table(), Lc.labor_table(), Leq.labor_table()
    foot = (f"Labor a year: autonomous {La.gra_fte():.2f} GRA FTE and {La.undergrad_hours():,.0f} undergraduate h; "
            f"by hand {Lc.gra_fte():.2f} GRA FTE and {Lc.undergrad_hours():,.0f} h; by hand at equal output "
            f"{Leq.gra_fte():.1f} GRA FTE and {Leq.undergrad_hours():,.0f} h.\nBars and totals: middle prices; under each total, the same at low and at high "
            "prices. Every price: twin/prices.csv.")
    fig.text(0.01, 0.015, "SIMULATED", fontsize=9, color="#999999", ha="left")
    fig.text(0.09, 0.015, foot, fontsize=8.5, color="#555555", ha="left")
    fig.subplots_adjust(left=0.06, right=0.98, top=0.88, bottom=0.15)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return dict(path=str(path), title=title)


FAC_LABEL = {"proposed": "autonomous, cleanroom coupons", "evaporator": "autonomous, in-cell evaporator",
             "conventional": "conventional (by hand)"}
FAC_SHORT = {"proposed": "autonomous", "evaporator": "evaporator", "conventional": "by hand"}
FAC_COLOR = {"proposed": "#1f6fd1", "evaporator": "#7aa7e0", "conventional": "#555555"}


def _get(by: dict, y):
    """A year's entry from cost_by_year's output, whether its keys are ints or (after JSON) strings."""
    return by.get(y) if y in by else by.get(str(y))


def _spread(values: list, gap: float) -> list:
    """Label positions at least ``gap`` apart, each as close to its value as it can be (keeps the order)."""
    order = sorted(range(len(values)), key=lambda k: values[k])
    pos = [values[k] for k in order]
    for k in range(1, len(pos)):
        pos[k] = max(pos[k], pos[k - 1] + gap)
    out = [0.0] * len(values)
    for k, i in enumerate(order):
        out[i] = pos[k]
    return out


def stacked_by_year_stats(ax, stats: dict, years=(1, 2, 5, 10), label_right: bool = True):
    """Stacked bars of the seeds' mean cost by category for chosen years, one group per year and one bar per case
    (named once, above the first group), with the 10th to 90th percentile of the total as a whisker; the categories are labeled
    once, beside the last bar. ``stats``: {case: econ.cost_by_year(...)}."""
    cases = list(stats)
    w = 0.8 / len(cases)
    last = None
    for i, y in enumerate(years):
        for j, case in enumerate(cases):
            d = _get(stats[case], y)
            if not d:
                continue
            x = i + (j - (len(cases) - 1) / 2) * w
            b = 0.0
            for c in E.CATEGORIES:
                v = d[c][0]
                ax.bar(x, v, w * 0.86, bottom=b, color=COLOR[c], hatch=HATCH.get(c), edgecolor="white",
                       linewidth=0.6)
                b += v
            m, lo, hi = d["total"]
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], color="#333333", capsize=2, linewidth=0.8)
            if i == 0:      # the cases are named once, above the first group's bars
                ax.annotate(FAC_SHORT.get(case, case), xy=(x, hi), xytext=(0, 4), textcoords="offset points",
                            ha="center", va="bottom", fontsize=8.5, color="#333333")
            last = (x, d)
    ax.set_xticks(range(len(years)))
    ax.set_xticklabels([f"year {y}" for y in years])
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: _k(v)))
    _style(ax)
    if label_right and last:
        x, d = last
        mids, b = [], 0.0
        for c in E.CATEGORIES:
            v = d[c][0]
            mids.append(b + v / 2)
            b += v
        ys = _spread(mids, 0.06 * b)
        for c, yv in zip(E.CATEGORIES, ys):
            if d[c][0] > 0:
                ax.text(x + w * 0.5 + 0.06, yv, LABEL[c], va="center", ha="left", fontsize=9,
                        color=COLOR[c] if c != "capital" else "#777777")
        ax.set_xlim(-0.6, len(years) - 1 + 0.5 + 1.0)


def per_tested_lines(ax, stats: dict):
    """The seeds' mean cost per tested forest by year (all four categories), with the 10th-90th percentile band and
    each case labeled at its line's end (labels pushed apart where lines end close together)."""
    ends, top = [], 0.0
    for case, by in stats.items():
        ys = sorted(int(y) for y in by)
        m = [_get(by, y)["per_tested"][0] for y in ys]
        lo = [_get(by, y)["per_tested"][1] for y in ys]
        hi = [_get(by, y)["per_tested"][2] for y in ys]
        col = FAC_COLOR.get(case, "#333333")
        ax.fill_between(ys, lo, hi, color=col, alpha=0.15, linewidth=0)
        ax.plot(ys, m, color=col, linewidth=1.8, marker="o", markersize=3)
        ends.append((case, ys[-1], m[-1], col))
        top = max(top, max(hi))
    pos = _spread([e[2] for e in ends], 0.06 * top)
    for (case, x, v, col), yv in zip(ends, pos):
        ax.text(x + 0.25, yv, _d(f"{FAC_SHORT.get(case, case)}: ${v:,.0f}"), va="center", ha="left", fontsize=9.5,
                color=col)
    ax.set_xticks(range(1, 11))
    ax.set_xlabel("year")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: _d(f"${v:,.0f}")))
    ax.set_ylim(bottom=0)
    _style(ax)


def figure_facility_by_year(path: Path = OUT / "facility_cost_by_year.png"):
    """Child 1's engine, 16 seeds over ten years, costed by year (twin/econ_campaign.py): autonomous (cleanroom
    coupons) against conventional; the in-cell evaporator variant is in the footnote and the table."""
    import gzip
    import json
    runs_path = OUT / "facility_runs.json.gz"
    if not runs_path.exists():
        return None
    runs = json.loads(gzip.open(runs_path, "rt").read())
    stats = {c: E.cost_by_year(v) for c, v in runs["runs"].items()}
    tot = {k: (sum(stats[k][y]["total"][0] for y in stats[k]), sum(stats[k][y]["tested"][0] for y in stats[k]))
           for k in stats}
    per = {k: tot[k][0] / tot[k][1] for k in tot}
    pa, pc = per["proposed"], per["conventional"]
    title = _d(f"Over ten simulated years, the autonomous lab tests {tot['proposed'][1] / tot['conventional'][1]:.0f} "
               f"times as many forests for {tot['proposed'][0] / tot['conventional'][0]:.1f} times the cost: "
               f"${pa:,.0f} a tested forest against ${pc:,.0f} by hand")
    show = {c: stats[c] for c in ("conventional", "proposed") if c in stats}
    fig = plt.figure(figsize=(14.5, 6.4), dpi=180)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.45, 1.0], wspace=0.5)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])
    stacked_by_year_stats(ax1, show)
    ax1.set_title("Cost a year (USD), the seeds' mean by category; whisker: 10th to 90th percentile", fontsize=10.5,
                  loc="left", color="#333333")
    per_tested_lines(ax2, show)
    ax2.set_title("Cost per tested forest (USD); band: 10th to 90th percentile", fontsize=10.5, loc="left",
                  color="#333333")
    fig.suptitle(title, x=0.01, ha="left", fontsize=13.5, y=0.995)
    evap = (f"The in-cell evaporator variant: \\${per['evaporator']:,.2f} a tested forest over ten years "
            f"(cleanroom coupons \\${pa:,.2f}). " if "evaporator" in per else "")
    foot = (f"Child 1's facility engine at {runs['engine_commit']} (stub truth, random policy), {runs['seeds']} seeds; "
            "ready day drawn from 60 to 100. Middle prices from twin/prices.csv; capital amortized and charged every "
            "year.\nYears 3 to 5 and 6 to 10 are even shares of the engine's 2-to-5- and 5-to-10-year windows.\n"
            f"{evap}Table: twin/econ_out/facility_cost_by_year.md.")
    fig.text(0.01, 0.015, "SIMULATED", fontsize=9, color="#999999", ha="left")
    fig.text(0.09, 0.015, foot, fontsize=8.5, color="#555555", ha="left")
    fig.subplots_adjust(left=0.06, right=0.89, top=0.88, bottom=0.17)
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return dict(path=str(path), title=title)


def main(summary: dict | None = None):
    r = figure_cost_by_category()
    print("figure:", r["path"])
    print("title:", r["title"])
    f = figure_facility_by_year()
    if f:
        print("figure:", f["path"])
        print("title:", f["title"])
    return r


if __name__ == "__main__":
    main()

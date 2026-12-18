"""Figures and cards for v4, per .claude/skills/doumont-figures/SKILL.md, from operations/out/*.json.

    python operations/figures/make_figures.py

Uses ping C's checks (media/figures-v3/style.py: one-message title of at most 19 words at 64 px, every other
text at least 48 px, no legends, gray plus one blue, nothing within 20 px of the edge, a REAL/RENDER/SIMULATED
tag) and refuses to write a figure that fails them. Writes operations/figures/out/<name>.png and .json.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "media" / "figures-v3"))
import style as S  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OPS = HERE.parent
OUT = HERE / "out"
RES = json.loads((OPS / "out" / "results.json").read_text())
COST = json.loads((OPS / "out" / "costs.json").read_text())
HOTEL = json.loads((OPS / "out" / "hotel.json").read_text())

DP = RES["design_pockets"]
DESIGN = f"hotel {DP}, unattended"     # the case v4 should quote (run_all.SCENARIOS)
AS_DRAWN = "base: hotel 24, unattended"
ATTENDED = "attended hours only"
WEEKNIGHTS = f"hotel {DP}, weeknights only"


def save(fig, name, sources, numbers, notes=""):
    """style.save's checks and JSON, written here (style.save prints paths relative to its own folder)."""
    OUT.mkdir(parents=True, exist_ok=True)
    problems = S.check(fig)
    meta = dict(getattr(fig, "_v3", {}))
    meta.update(name=name, sources=sources, numbers=numbers, notes=notes,
                size_px=[int(fig.bbox.width), int(fig.bbox.height)], built_at_commit=S.git_rev(HERE),
                checks="pass" if not problems else problems)
    fig.savefig(OUT / f"{name}.png", dpi=S.DPI)
    plt.close(fig)
    (OUT / f"{name}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    if problems:
        raise SystemExit(f"FAILED {name}: " + "; ".join(problems))
    print("ok", name)


def r100(x):
    return int(round(x / 100.0) * 100)


def losses(case: dict, cycle_min: float):
    """Cell hours by cause and the runs they stand for, at the mean cycle."""
    st = case["state_h"]
    groups = {
        "a fault waits for a person": ["waiting for a person (fault)"],
        "a part is on order": ["waiting for a part"],
        "the hotel is empty": ["hotel empty, coupons in stock", "hotel empty, no coupons made"],
        "planned maintenance, self-tests, cylinder changes": [
            "planned maintenance", "automated self-test and leak test", "gas cylinder change",
            "waiting for a person (gas cylinder empty)"],
        "repairs and the pump-down after them": ["repair by a person", "pump-down, bake and leak test after work",
                                                 "automatic recovery"],
        "runs stopped by a fault": ["growth run (aborted by a fault)"],
        "runs not allowed (policy)": ["not allowed to run (policy)"],
    }
    out = {}
    for g, keys in groups.items():
        h = sum(st.get(k, 0.0) for k in keys)
        out[g] = dict(hours=h, runs=h * 60 / cycle_min)
    return out


# ---------------------------------------------------------------------------------------------------------
def fig_hotel_sweep():
    sw = RES["hotel_sweep"]
    swn = RES["hotel_sweep_weeknights"]
    xs = sorted(int(k) for k in sw)
    m = np.array([sw[str(x)]["forests_tested"]["mean"] for x in xs])
    lo = np.array([sw[str(x)]["forests_tested"]["p5"] for x in xs])
    hi = np.array([sw[str(x)]["forests_tested"]["p95"] for x in xs])
    mw = np.array([swn[str(x)]["forests_tested"]["mean"] for x in xs])
    a24 = sw["24"]["forests_tested"]["mean"]
    rec = HOTEL["recommend"]
    n_we = rec["weekend"]["pockets"]
    pick = DP
    a_pick = sw[str(pick)]["forests_tested"]["mean"]
    title = (f"A {pick}-pocket hotel lasts a weekend and lifts the year from {r100(a24):,} to "
             f"{r100(a_pick):,} tested forests")
    fig, ax = S.frame(title, "SIMULATED: one-year operations model, 200 years per point")
    xmax = 144
    keep = [i for i, x in enumerate(xs) if x <= xmax]
    X = np.array(xs)[keep]
    ax.fill_between(X, lo[keep], hi[keep], color=S.FAINT, lw=0)
    ax.plot(X, m[keep], color=S.EMPH, lw=S.LW)
    ax.plot(X, mw[keep], color=S.GRAY, lw=S.LW)
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, 8000)
    ax.set_xticks([0, 24, 48, 72, 96, 120, 144])
    ax.set_yticks([0, 2000, 4000, 6000, 8000])
    ax.set_yticklabels(["0", "2,000", "4,000", "6,000", "8,000"])
    ax.set_xlabel("Pockets in the sample hotel", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("Tested forests a year", fontsize=S.TEXT, color=S.DARK)
    S.end_label(ax, X[-1], m[keep][-1] + 450, "nights and weekends", color=S.EMPH, ha="right", dx_px=0)
    S.end_label(ax, X[-1], mw[keep][-1] - 500, "weeknights only", color=S.GRAY, ha="right", dx_px=0)
    ax.axvline(24, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF)
    ax.text(27, 1000, "as drawn: 24", fontsize=S.TEXT, color=S.DARK, ha="left")
    ax.axvline(pick, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF)
    ax.text(pick + 3, 2600, f"proposed: {pick}", fontsize=S.TEXT, color=S.DARK, ha="left")
    ax.text(X[-1], lo[keep][-1] - 150, "9 years in 10", fontsize=S.TEXT, color=S.GRAY, ha="right", va="top")
    save(fig, "hotel_sweep",
         sources=[dict(path="operations/out/results.json", what="hotel_sweep, hotel_sweep_weeknights"),
                  dict(path="operations/out/hotel.json", what="recommend.weekend.pockets")],
         numbers=dict(pockets=xs, forests_mean=m.round(0).tolist(), p5=lo.round(0).tolist(), p95=hi.round(0).tolist(),
                      weeknights_mean=mw.round(0).tolist(), weekend_pockets=n_we))


def fig_losses():
    case = RES["scenarios"][DESIGN]
    cyc = RES["inputs"]["cycle"]["base_min"] * (1 + RES["inputs"]["cycle"]["spread_frac"] / 2)
    L = losses(case, cyc)
    items = [(k, v) for k, v in L.items() if v["hours"] > 1]
    items.sort(key=lambda kv: kv[1]["hours"])
    top = items[-1][0]
    fig, ax = S.frame(f"Faults left waiting for a person cost the most: {L[top]['hours']:,.0f} h a year, "
                      f"about {r100(L[top]['runs']):,} runs",
                      "SIMULATED: operations model, mean of 200 years",
                      rect=(0.47, 0.16, 0.38, 0.62))
    ys = np.arange(len(items))
    for i, (k, v) in enumerate(items):
        ax.barh(i, v["hours"], color=S.EMPH if k == top else S.LIGHT, height=0.62)
        ax.text(v["hours"] + 25, i, f"{v['hours']:,.0f} h", va="center", fontsize=S.TEXT, color=S.DARK)
    short = {"a fault waits for a person": "a fault waits for a person", "a part is on order": "a part is on order",
             "planned maintenance, self-tests, cylinder changes": "maintenance, self-tests, gas",
             "repairs and the pump-down after them": "repairs", "runs stopped by a fault": "runs cut short",
             "the hotel is empty": "the hotel is empty", "runs not allowed (policy)": "not allowed to run"}
    ax.set_yticks(ys)
    ax.set_yticklabels([short[k] for k, _ in items], fontsize=S.TEXT, color=S.DARK)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, max(v["hours"] for _, v in items) * 1.35)
    save(fig, "losses_by_cause",
         sources=[dict(path="operations/out/results.json", what=f"scenarios['{DESIGN}'].state_h")],
         numbers={k: dict(hours=round(v["hours"]), runs=round(v["runs"])) for k, v in L.items()})


def fig_costs():
    c = COST[DESIGN]
    F = c["drivers"]["forests"]
    cats = ["labor", "consumables bought", "consumables made in-house", "maintenance parts and service", "utilities"]
    names = {"labor": "labor", "consumables bought": "bought: wafers, gases, supplies",
             "consumables made in-house": "made: catalyst films", "maintenance parts and service": "maintenance parts",
             "utilities": "power and make-up air"}
    tot = c["totals"]
    big = max(cats, key=lambda k: tot[k][1])
    share = (tot[big][0] + tot[big][1]) / (c["total"][0] + c["total"][1])
    what = {"consumables bought": "bought wafers, gases and supplies", "labor": "labor",
            "consumables made in-house": "making catalyst films", "maintenance parts and service": "maintenance parts",
            "utilities": "power and make-up air"}[big]
    fig, ax = S.frame(f"A tested forest costs \\${c['per_forest'][0]:,.0f} to \\${c['per_forest'][1]:,.0f} to run; "
                      f"{what} are {share * 100:.0f} % of it",
                      "SIMULATED year with stated prices (operations/out/costs.md)",
                      rect=(0.40, 0.16, 0.36, 0.62))
    order = sorted(cats, key=lambda k: tot[k][1])
    for i, k in enumerate(order):
        lo, hi = tot[k]
        ax.barh(i, hi, color=S.EMPH if k == big else S.LIGHT, height=0.62)
        if lo < hi:
            ax.plot([lo, lo], [i - 0.31, i + 0.31], color="white", lw=4)
        ax.text(hi + max(t[1] for t in tot.values()) * 0.02, i,
                f"\\${lo / 1000:,.0f}k to \\${hi / 1000:,.0f}k a year", va="center", fontsize=S.TEXT, color=S.DARK)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([names[k] for k in order], fontsize=S.TEXT, color=S.DARK)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, max(t[1] for t in tot.values()) * 1.55)
    save(fig, "cost_breakdown",
         sources=[dict(path="operations/out/costs.json", what=f"['{DESIGN}'].totals, per_forest")],
         numbers=dict(totals={k: [round(v[0]), round(v[1])] for k, v in tot.items()},
                      total=[round(x) for x in c["total"]], per_forest=[round(x, 2) for x in c["per_forest"]],
                      forests=round(F)))


# ---------------------------------------------------------------------------------------------------------
def load_year(slug):
    st = [(float(a), float(b), s) for a, b, s in csv.reader(open(OPS / "out" / f"year_states_{slug}.csv"))
          if a != "t0_min"]
    pp = [(float(a), float(b), s, k) for a, b, s, k in csv.reader(open(OPS / "out" / f"year_people_{slug}.csv"))
          if a != "t0_min"]
    hh = [(float(a), int(n)) for a, n in csv.reader(open(OPS / "out" / f"year_hotel_{slug}.csv")) if a != "t_min"]
    return st, pp, hh


def pick_week(st, year_start_weekday):
    """The Monday-to-Sunday week (no holidays) whose growth hours are closest to the year's median week."""
    import datetime as dt
    hol = {dt.date.fromisoformat(d) for d in RES["calendar"]["holidays"]}
    y = RES["inputs"]["year"]
    d0 = dt.date(y, 1, 1)
    first_mon = (7 - d0.weekday()) % 7
    weeks = []
    for w in range(52):
        a = (first_mon + 7 * w) * 1440.0
        b = a + 7 * 1440.0
        days = [d0 + dt.timedelta(days=first_mon + 7 * w + i) for i in range(7)]
        if any(d in hol for d in days) or b > 365 * 1440:
            continue
        run = sum(max(0, min(t1, b) - max(t0, a)) for t0, t1, s in st if s == "growth run")
        weeks.append((run, a, days[0]))
    runs = sorted(x[0] for x in weeks)
    med = runs[len(runs) // 2]
    return min(weeks, key=lambda x: abs(x[0] - med))


SHOW = {  # cell states shown, and how (blue: a person is needed or at work)
    "growth run": ("growing", S.LIGHT),
    "waiting for a person (fault)": ("waiting for a person", S.EMPH),
    "repair by a person": ("repair", S.EMPH),
    "waiting for a part": ("waiting for a part", S.EMPH),
    "planned maintenance": ("maintenance", S.DARK),
    "gas cylinder change": ("gas cylinder change", S.DARK),
    "pump-down, bake and leak test after work": ("pump-down", S.DARK),
    "hotel empty, coupons in stock": ("hotel empty", S.DARK),
    "hotel empty, no coupons made": ("hotel empty", S.DARK),
}


SHOW_COLOR = {lab: col for lab, col in SHOW.values()}
PX_PER_DAY = 0.80 * 1920 / 7      # the week axes are 80 % of a 1920 px frame wide

SHORT = {"restock the hotel (swap carriers)": "restock the hotel",
         "carrier prep (unbox forest to archive, clean carrier, load coupon)": "prepare carriers",
         "coupon making (catalyst film, dicing, cleaning)": "make coupons",
         "morning check (alarms, log, gauges)": "morning check",
         "data review and next campaign": "review the runs"}


def week_data(slug="design"):
    st, pp, hh = load_year(slug)
    run_h, a, monday = pick_week(st, 0)
    b = a + 7 * 1440
    ppl = [(max(t0, a), min(t1, b), task) for t0, t1, task, k in pp if t1 > a and t0 < b]
    people_min = sum(t1 - t0 for (t0, t1, task, k) in pp if a <= t0 < b)
    in_staffed = all(480 <= (t0 - a) % 1440 <= 1020 and int((t0 - a) // 1440) < 5 for t0, t1, _ in ppl)
    runs_week = sum(1 for t0, t1, s in st if s == "growth run" and a <= t0 < b)
    title = (f"A typical week: the cell grows {runs_week} forests; people work {people_min / 60:.0f} h"
             + (", all between 8 am and 5 pm" if in_staffed else ""))
    states = [(max(t0, a), min(t1, b), s) for t0, t1, s in st if t1 > a and t0 < b and s in SHOW]
    # where each state's direct label goes: the middle of its longest stretch (gaps under 30 min merged)
    stretches = {}
    for t0, t1, s in sorted(states):
        lab = SHOW[s][0]
        L = stretches.setdefault(lab, [])
        if L and t0 - L[-1][1] < 30:
            L[-1][1] = t1
        else:
            L.append([t0, t1])
    labels = {}
    for lab, L in stretches.items():
        t0, t1 = max(L, key=lambda z: z[1] - z[0])
        if t1 - t0 >= (60 if SHOW_COLOR[lab] == S.DARK else 120):   # short dark stops (tube swaps) get a label too
            labels[lab] = (t0, t1)
    hx = [(t, n) for t, n in hh if a - 1440 <= t <= b]
    return dict(a=a, b=b, monday=monday, run_h=run_h, states=states, ppl=ppl, hx=hx, people_min=people_min,
                in_staffed=in_staffed, runs_week=runs_week, title=title, labels=labels, slug=slug)


def draw_week(W, tc=None, clock=False):
    """The week on one frame: people's tasks, the cell's state and the hotel's stock, drawn up to time tc."""
    a, b = W["a"], W["b"]
    tc = b if tc is None else tc
    fig, ax = S.frame(W["title"], f"SIMULATED week, operations model, {DP}-pocket hotel",
                      rect=(0.17, 0.15, 0.80, 0.58))
    X = lambda t: (t - a) / 1440.0  # noqa: E731
    Y_PEO, Y_CELL, Y_HOT, H = 0.3, 1.6, 3.0, 0.7
    for d in range(5):   # staffed hours, Monday to Friday
        ax.add_patch(Rectangle((d + 8 / 24, -0.2), 9 / 24, 3.95, color=S.FAINT, lw=0, zorder=0))
    ax.text(8 / 24, 3.8, "8 am to 5 pm", fontsize=S.TEXT, color=S.GRAY, ha="left", va="bottom")
    for t0, t1, s in W["states"]:
        if t0 >= tc:
            continue
        ax.add_patch(Rectangle((X(t0), Y_CELL), X(min(t1, tc)) - X(t0), H, color=SHOW[s][1], lw=0))
    taken = {"above": [], "below": []}
    for lab, (t0, t1) in sorted(W["labels"].items(), key=lambda kv: kv[1][0]):
        if t1 > tc:
            continue
        half = len(lab) * 0.55 * S.TEXT_PX / 2 / PX_PER_DAY      # half the label's width, in days
        xm = min(max(X((t0 + t1) / 2), half + 0.02), 7 - half - 0.02)
        if lab == "growing":
            ax.text(xm, Y_CELL + H / 2, lab, fontsize=S.TEXT, color=S.DARK, ha="center", va="center")
            continue
        col = S.EMPH if SHOW_COLOR[lab] == S.EMPH else S.DARK
        for where, y, va in (("above", Y_CELL + H + 0.08, "bottom"), ("below", Y_CELL - 0.08, "top")):
            if all(xm + half < a_ or xm - half > b_ for a_, b_ in taken[where]):
                ax.text(xm, y, lab, fontsize=S.TEXT, color=col, ha="center", va=va)
                taken[where].append((xm - half, xm + half))
                break
    now_task = None
    for t0, t1, task in W["ppl"]:
        if t0 >= tc:
            continue
        ax.add_patch(Rectangle((X(t0), Y_PEO), max(X(min(t1, tc)) - X(t0), 0.012), H, color=S.EMPH, lw=0))
        if t0 <= tc <= max(t1, t0 + 40):
            now_task = task
    cap = RES["scenarios"][DESIGN]["overrides"].get("hotel.pockets", 24)
    before = [n for t, n in W["hx"] if t <= a]
    prev = before[-1] if before else None
    xs, ys = ([0.0], [prev]) if prev is not None else ([], [])
    for t, n in W["hx"]:
        if t <= a:
            continue
        if t > tc:
            break
        if prev is not None:
            xs.append(X(t))
            ys.append(prev)
        xs.append(X(t))
        ys.append(n)
        prev = n
    if prev is not None:
        xs.append(X(tc))
        ys.append(prev)
        ax.plot(xs, Y_HOT + H * np.array(ys) / cap, color=S.DARK, lw=3)
        if tc >= b:
            ax.text(7, Y_HOT + H * prev / cap - 0.1, f"{prev} of {cap} left", fontsize=S.TEXT, color=S.DARK,
                    ha="right", va="top")
    ax.set_xlim(0, 7)
    ax.set_ylim(-0.2, 4.3)
    ax.set_yticks([Y_PEO + H / 2, Y_CELL + H / 2, Y_HOT + H / 2])
    ax.set_yticklabels(["people", "cell", "hotel stock"], fontsize=S.TEXT, color=S.DARK)
    ax.set_xticks(np.arange(7) + 0.5)
    ax.set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], fontsize=S.TEXT, color=S.DARK)
    ax.tick_params(axis="both", length=0)
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_visible(False)
    if clock:
        import datetime as dt
        ax.axvline(X(tc), color=S.DARK, lw=2)
        c = dt.datetime.combine(W["monday"], dt.time()) + dt.timedelta(minutes=tc - a)
        fig.text(0.17, 0.765, c.strftime("%a %-I:%M %p"), fontsize=S.TEXT, color=S.INK, ha="left")
        if now_task:
            name = SHORT.get(now_task, now_task.replace("maintenance: ", "").replace("repair: ", "repair: "))
            fig.text(0.97, 0.765, "now: " + name[:38], fontsize=S.TEXT, color=S.EMPH, ha="right")
    return fig, ax


def fig_week(slug="design"):
    W = week_data(slug)
    fig, ax = draw_week(W)
    save(fig, "typical_week",
         sources=[dict(path=f"operations/out/year_states_{slug}.csv", what="cell states, one simulated year"),
                  dict(path=f"operations/out/year_people_{slug}.csv", what="people's tasks"),
                  dict(path=f"operations/out/year_hotel_{slug}.csv", what="fresh coupons in the hotel")],
         numbers=dict(week_starting=str(W["monday"]), runs=W["runs_week"], person_hours=round(W["people_min"] / 60, 1),
                      growth_hours=round(W["run_h"] / 60, 1), all_in_staffed_hours=W["in_staffed"]))


# ---------------------------------------------------------------------------------------------------------
# Plan view of the west bench (design/robotics/cad/model.py: Box "bench_west" (0, 1500)-(750, 4000) mm; the
# microscope's base (130, 2000)-(530, 2400); the hotel plate centered at hotel_x = 450, hotel_y = 3200) with the
# plate's own dimensions from design/robotics/cad/parts/hotel_rack/build.py.
BENCH = dict(x0=0.0, x1=750.0, y0=1500.0, y1=4000.0)
MICROSCOPE = dict(x0=130.0, x1=530.0, y0=2000.0, y1=2400.0)
HOTEL_XY = (450.0, 3200.0)


def _hotel_rack():
    import importlib.util
    spec = importlib.util.spec_from_file_location("hotel_rack", REPO / "design/robotics/cad/parts/hotel_rack/build.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def fig_hotel_footprint():
    hr = _hotel_rack()
    Hh = hr.H
    depth, along = Hh["lx"], Hh["ly"]               # 334 toward the robot (x), 430 along the bench (y)
    gap = 20.0                                       # operations/model/hotel.py GAP_BETWEEN_PLATES
    n = DP // 24
    total = n * along + (n - 1) * gap
    title = (f"Three copies of today's plate fit the west bench: {DP} pockets in {total:,.0f} x {depth:.0f} mm")
    fig, ax = S.frame(title, "RENDER: plan view from the robotics model (west bench)", rect=(0.04, 0.12, 0.92, 0.68))
    ax.set_aspect("equal")
    # horizontal: along the bench (y); vertical: toward the robot (x), bench back at the top
    def rect(x0, x1, y0, y1, **kw):
        ax.add_patch(Rectangle((y0, x0), y1 - y0, x1 - x0, **kw))
    rect(BENCH["x0"], BENCH["x1"], BENCH["y0"], BENCH["y1"], color=S.FAINT, lw=0)
    rect(MICROSCOPE["x0"], MICROSCOPE["x1"], MICROSCOPE["y0"], MICROSCOPE["y1"], color=S.LIGHT, lw=0)
    ax.text((MICROSCOPE["y0"] + MICROSCOPE["y1"]) / 2, MICROSCOPE["x0"] - 30, "microscope", fontsize=S.TEXT,
            color=S.DARK, ha="center", va="bottom")
    hx, hy = HOTEL_XY
    y_start = hy - total / 2
    for k in range(n):
        y0 = y_start + k * (along + gap)
        rect(hx - depth / 2, hx + depth / 2, y0, y0 + along, facecolor="white", edgecolor=S.EMPH, lw=3)
        for (px, py) in hr.pockets():
            pl, pw = Hh["carrier_l"] + 2 * Hh["clear"], Hh["carrier_w"] + 2 * Hh["clear"]
            rect(hx + px - pl / 2, hx + px + pl / 2, y0 + along / 2 + py - pw / 2, y0 + along / 2 + py + pw / 2,
                 color=S.EMPH, lw=0)
    # today's plate, dashed, in the middle position
    ax.add_patch(Rectangle((hy - along / 2, hx - depth / 2), along, depth, fill=False, edgecolor=S.DARK, lw=3,
                           ls=(0, (6, 4))))
    ax.text(hy, hx + depth / 2 + 25, f"today: 24 pockets, {along:.0f} mm", fontsize=S.TEXT, color=S.DARK,
            ha="center", va="top")
    # dimension along the bench, above the plates (toward the bench's back)
    yd = hx - depth / 2 - 55
    ax.annotate("", xy=(y_start, yd), xytext=(y_start + total, yd),
                arrowprops=dict(arrowstyle="<->", color=S.EMPH, lw=3))
    ax.text(hy, yd - 25, f"proposed: {DP} pockets, {total:,.0f} mm", fontsize=S.TEXT, color=S.EMPH, ha="center",
            va="bottom")
    ax.text(BENCH["y0"] + 20, BENCH["x1"] + 25, "bench front, robot side", fontsize=S.TEXT, color=S.GRAY,
            ha="left", va="top")
    ax.set_xlim(BENCH["y0"] - 60, BENCH["y1"] + 60)
    ax.set_ylim(BENCH["x1"] + 330, BENCH["x0"] - 230)
    ax.axis("off")
    save(fig, "hotel_footprint",
         sources=[dict(path="design/robotics/cad/parts/hotel_rack/build.py", what="plate H, pockets()"),
                  dict(path="design/robotics/cad/model.py", what="bench_west, microscope_base, hotel_x, hotel_y"),
                  dict(path="operations/model/hotel.py", what="GAP_BETWEEN_PLATES, footprint_options")],
         numbers=dict(plates=n, pockets=DP, along_bench_mm=round(total), toward_robot_mm=round(depth),
                      span_y_mm=[round(y_start), round(y_start + total)],
                      clearance_to_microscope_mm=round(y_start - MICROSCOPE["y1"]),
                      clearance_to_bench_end_mm=round(BENCH["y1"] - (y_start + total))),
         notes="Proposed (DEC-960, DEC-964); the layout run places it. Plates centered where today's plate sits.")



def main():
    fig_hotel_footprint()
    fig_hotel_sweep()
    fig_losses()
    fig_costs()
    fig_week()


if __name__ == "__main__":
    main()

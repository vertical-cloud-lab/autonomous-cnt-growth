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
    fig, ax = S.frame(title, "SIMULATED, one-year operations model, 200 years per point; assumptions in operations/data")
    xmax = 300
    keep = [i for i, x in enumerate(xs) if x <= xmax]
    X = np.array(xs)[keep]
    ax.fill_between(X, lo[keep], hi[keep], color=S.FAINT, lw=0)
    ax.plot(X, m[keep], color=S.EMPH, lw=S.LW)
    ax.plot(X, mw[keep], color=S.GRAY, lw=S.LW)
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, 8000)
    ax.set_xticks([0, 24, 72, 144, 216, 288])
    ax.set_yticks([0, 2000, 4000, 6000, 8000])
    ax.set_yticklabels(["0", "2,000", "4,000", "6,000", "8,000"])
    ax.set_xlabel("Pockets in the sample hotel", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("Tested forests a year", fontsize=S.TEXT, color=S.DARK)
    S.end_label(ax, X[-1], m[keep][-1] + 450, "nights and weekends", color=S.EMPH, ha="right", dx_px=0)
    S.end_label(ax, X[-1], mw[keep][-1] - 500, "weeknights only", color=S.GRAY, ha="right", dx_px=0)
    ax.axvline(24, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF)
    ax.text(30, 1000, "as drawn: 24", fontsize=S.TEXT, color=S.DARK, ha="left")
    ax.axvline(n_we, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF)
    ax.text(n_we + 6, 2600, f"a weekend: {n_we}", fontsize=S.TEXT, color=S.DARK, ha="left")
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
                      "SIMULATED, one-year operations model, mean of 200 years; fault rates are mostly assumptions",
                      rect=(0.47, 0.16, 0.38, 0.62))
    ys = np.arange(len(items))
    for i, (k, v) in enumerate(items):
        ax.barh(i, v["hours"], color=S.EMPH if k == top else S.LIGHT, height=0.62)
        ax.text(v["hours"] + 25, i, f"{v['hours']:,.0f} h", va="center", fontsize=S.TEXT, color=S.DARK)
    ax.set_yticks(ys)
    ax.set_yticklabels([k for k, _ in items], fontsize=S.TEXT, color=S.DARK)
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
    fig, ax = S.frame(f"A tested forest costs ${c['per_forest'][0]:,.0f} to ${c['per_forest'][1]:,.0f} to run; "
                      f"{big} is {share * 100:.0f} % of it",
                      "SIMULATED year with stated prices and rates; see operations/out/costs.md",
                      rect=(0.40, 0.16, 0.36, 0.62))
    order = sorted(cats, key=lambda k: tot[k][1])
    for i, k in enumerate(order):
        lo, hi = tot[k]
        ax.barh(i, hi, color=S.EMPH if k == big else S.LIGHT, height=0.62)
        if lo < hi:
            ax.plot([lo, lo], [i - 0.31, i + 0.31], color="white", lw=4)
        ax.text(hi + max(t[1] for t in tot.values()) * 0.02, i,
                f"${lo / 1000:,.0f}k to ${hi / 1000:,.0f}k", va="center", fontsize=S.TEXT, color=S.DARK)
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


SHOW = {  # cell states shown, and how
    "growth run": ("growing", S.LIGHT),
    "waiting for a person (fault)": ("waiting for a person", S.EMPH),
    "waiting for a part": ("waiting for a part", S.EMPH),
    "hotel empty, coupons in stock": ("hotel empty", S.DARK),
    "hotel empty, no coupons made": ("hotel empty", S.DARK),
}


def fig_week(slug="design"):
    st, pp, hh = load_year(slug)
    run_h, a, monday = pick_week(st, 0)
    b = a + 7 * 1440
    days = 7
    ppl = [(max(t0, a), min(t1, b), task) for t0, t1, task, k in pp if t1 > a and t0 < b]
    person_h = sum(t1 - t0 for t0, t1, _ in ppl) / 60
    people_min = sum(m for (t0, t1, task, k) in pp for m in [t1 - t0] if a <= t0 < b)
    staffed = 45.0
    in_staffed = True
    for t0, t1, _ in ppl:
        mm = (t0 - a) % 1440
        if not (480 <= mm <= 1020) or int((t0 - a) // 1440) >= 5:
            in_staffed = False
    runs_week = sum(1 for t0, t1, s in st if s == "growth run" and a <= t0 < b)
    title = (f"In a typical week the cell runs {runs_week} times; people work {people_min / 60:.0f} h, "
             f"all between 8 am and 5 pm")
    fig, ax = S.frame(title, f"SIMULATED week of the operations model (hotel {DP}, nights and weekends allowed)",
                      rect=(0.17, 0.20, 0.80, 0.56))
    X = lambda t: (t - a) / 1440.0  # noqa: E731
    # staffed bands
    for d in range(5):
        ax.add_patch(Rectangle((d + 8 / 24, -0.2), 9 / 24, 3.4, color=S.FAINT, lw=0, zorder=0))
    # lane 2: cell states
    for t0, t1, s in st:
        if t1 <= a or t0 >= b or s not in SHOW:
            continue
        lab, col = SHOW[s]
        ax.add_patch(Rectangle((X(max(t0, a)), 1.7), X(min(t1, b)) - X(max(t0, a)), 0.8, color=col, lw=0))
    # lane 1: people's tasks
    for t0, t1, task in ppl:
        w = max(X(t1) - X(t0), 0.012)
        ax.add_patch(Rectangle((X(t0), 0.4), w, 0.8, color=S.EMPH, lw=0))
    # hotel stock line (lane 3, scaled)
    hx = [(t, n) for t, n in hh if a - 1440 <= t <= b]
    if hx:
        cap = RES["scenarios"][DESIGN]["overrides"].get("hotel.pockets", 24)
        xs, ys = [], []
        prev = None
        for t, n in hx:
            if prev is not None:
                xs.append(X(t))
                ys.append(prev)
            xs.append(X(t))
            ys.append(n)
            prev = n
        ys = 2.75 + 0.45 * np.array(ys) / cap
        ax.plot(np.clip(xs, 0, 7), ys, color=S.DARK, lw=3)
    ax.set_xlim(0, days)
    ax.set_ylim(-0.2, 3.3)
    ax.set_yticks([0.8, 2.1, 2.97])
    ax.set_yticklabels(["people", "cell", "hotel stock"], fontsize=S.TEXT, color=S.DARK)
    ax.set_xticks(np.arange(7) + 0.5)
    ax.set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], fontsize=S.TEXT, color=S.DARK)
    ax.tick_params(axis="both", length=0)
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_visible(False)
    fig.text(0.17, 0.80, "gray: growing   blue: a person is needed or working   shading: 8 am to 5 pm",
             fontsize=S.TEXT, color=S.GRAY, ha="left")
    save(fig, "typical_week",
         sources=[dict(path=f"operations/out/year_states_{slug}.csv", what="cell states, one simulated year"),
                  dict(path=f"operations/out/year_people_{slug}.csv", what="people's tasks"),
                  dict(path=f"operations/out/year_hotel_{slug}.csv", what="fresh coupons in the hotel")],
         numbers=dict(week_starting=str(monday), runs=runs_week, person_hours=round(people_min / 60, 1),
                      growth_hours=round(run_h / 60, 1), all_in_staffed_hours=in_staffed))


def main():
    fig_hotel_sweep()
    fig_losses()
    fig_costs()
    fig_week()


if __name__ == "__main__":
    main()

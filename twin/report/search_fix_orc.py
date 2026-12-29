"""The campaign engine's search fix on ORC (issue 72, ORC session of 2026-12-29): every stand-in arm, the old
candidate list and the new search alike, made on ORC's m12 nodes (AMD EPYC 7763, one core a row) to the runner's
horizons and beyond (the cell ten years, the furnace's optimizer five), so every comparison here is an ORC row against
an ORC row, random search included; and the campaign engine's own grid (log EI from day 0, a year, child 5's ``c70``
grid) with the old list and the new search on all 12 seeds, both on ORC.

    python twin/report/search_fix_orc.py [--declogs DIR]    # out_engine_fix/orc/summary.json, tables.md, fig/*.png

Rows: ``out_engine_fix/rows_orc/`` (plan ``engine-search-standin.json``: the cell's and the furnace's optimizer, new
search and old list; plan ``engine-search-standin-extra.json``: random search in the cell and the sweeps, which make
no acquisition search) and ``twin/out/bench/runs/*.slice-c70-ei-1y-orc-*.jsonl`` (plan ``c70-ei-1y-orc.json``).
``--declogs`` is plan B's decision-log folder (``standin_*``, from its archive bundle), for the per-pick table. The
runner's rows are read only to check that ORC reproduces them (same code, same versions), never in a comparison.

Everything else is ``search_fix.py``'s: the per-arm tables, the paired effects, the rankings, the costs, the year-one
figures. This adds the decade (the narrated videos' "14 of 16 tries, the cell 6" and "88 %"), the reproduction check
and two ten-year figures.
"""
from __future__ import annotations

import argparse
import functools
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compare as C  # noqa: E402
import search_fix as SF  # noqa: E402

ROWS = SF.OUT / "rows_orc"
RUNNER_NEW, RUNNER_OLD = SF.NEW, SF.OLD       # the runner's rows: the reproduction check only
OUT = SF.OUT / "orc"
BENCH = HERE.parent / "out" / "bench" / "runs"
C70_GLOB = "*.slice-c70-ei-1y-orc-*.jsonl"
YEAR = SF.YEAR
ARMS = [
    ("cell_new", ROWS, "auto", "Cell, optimizer (each pick optimized)"),
    ("cell_old", ROWS, "auto~list", "Cell, optimizer (old candidate list)"),
    ("cell_random", ROWS, "auto_random", "Cell, random search"),
    ("cell_sweeps", ROWS, "auto_ofat", "Cell, one factor at a time"),
    ("furn", ROWS, "conv", "Furnace, water not set, one factor at a time"),
    ("furn_w", ROWS, "conv_w", "Furnace, water set (bubbler), one factor at a time"),
    ("furn_bo_new", ROWS, "conv_bo", "Furnace, optimizer (each pick optimized)"),
    ("furn_bo_old", ROWS, "conv_bo~list", "Furnace, optimizer (old candidate list)"),
]
# what each ORC arm is checked against on the runner: (rows folder, arm, what those rows are)
RUNNER_TWIN = {
    "auto": (RUNNER_NEW, "auto", "this branch's runner rows (one year)"),
    "auto~list": (RUNNER_OLD, "auto", "child 6's committed ten-year rows"),
    "auto_random": (RUNNER_NEW, "auto_random", "the runner's rows of 2026-12-25"),
    "auto_ofat": (RUNNER_OLD, "auto_ofat", "child 6's committed rows"),
    "conv": (RUNNER_OLD, "conv", "child 6's committed rows"),
    "conv_w": (RUNNER_OLD, "conv_w", "child 6's committed rows"),
    "conv_bo": (RUNNER_NEW, "conv_bo", "this branch's runner rows (two years)"),
    "conv_bo~list": (RUNNER_OLD, "conv_bo", "child 6's committed rows"),
}



def configure(rows: Path, out: Path):
    """Point search_fix.py at the ORC rows (every arm) and this page's folder."""
    global ROWS, OUT, ARMS
    ROWS, OUT = rows, out
    ARMS = [(k, rows, arm, lab) for k, _, arm, lab in ARMS]
    SF.ARMS, SF.NEW, SF.OLD, SF.OUT = ARMS, rows, RUNNER_OLD, out
    SF.LABEL = {k: lab for k, _, _, lab in ARMS}
    SF.LONG_ONLY = set()


configure(ROWS, OUT)
SF.TEXT = dict(
    title="# The campaign engine's search fix on ORC, every arm an ORC row (issue 72, 2026-12-29)",
    intro=("Made by `twin/report/search_fix_orc.py` from `out_engine_fix/rows_orc/` (every stand-in arm made on ORC's "
           "m12 nodes, AMD EPYC 7763, one core a row: plans `engine-search-standin.json` and "
           "`engine-search-standin-extra.json`) and the engine grid's ORC rows "
           "(`twin/out/bench/runs/*.slice-c70-ei-1y-orc-*.jsonl`, plan `c70-ei-1y-orc.json`). ORC rows are compared "
           "with ORC rows only; the runner's rows are used only to check that ORC reproduces them. Stand-in labs on "
           "the campaign run's virtual lab; simulated and preliminary. Medians over seeds with the interquartile "
           "range; effects are means of paired differences (new minus old) with paired-bootstrap 95 % intervals."),
    repro_head="## ORC reproduces the runner's rows exactly (a check, not a comparison)",
    long_note="",
    c70_old="old candidate list (`ei`, ORC)",
    c70_new="each pick optimized (`ei~opt`, ORC)",
    fig_foot="every arm made on ORC",
)
SF.same_model = lambda *a, **k: {}            # a runner check of fitted models, not rows
SF.animation_year1 = lambda *a, **k: {}       # needs child 6's animation files (runner rows)
SF.c70_log_ei = functools.partial(SF.c70_log_ei, bench_runs=BENCH, old_glob=C70_GLOB, new_glob=C70_GLOB)
_search_log_stats = SF.search_log_stats


def _same(r, o):
    """Two rows agree on every recommendation, quality checkpoint, yearly count and hit up to the shorter horizon."""
    hz = min(r["horizon_days"], o["horizon_days"])
    bc = lambda x: [p for p in x["best_curve"] if p[0] <= hz]
    q = lambda x: [v for v in x["quality"] if v["day"] <= hz]
    yrs = [y for y in ("1", "2", "5", "10") if float(y) * YEAR <= hz + 1]
    h = lambda x: {k: v for k, v in x["hits"].items() if v <= hz}
    return (bc(r) == bc(o) and q(r) == q(o) and all(r["by_year"].get(y) == o["by_year"].get(y) for y in yrs)
            and h(r) == h(o)), hz


def reproduction(_old=None, new=None) -> dict:
    """Each ORC arm against the runner's rows of the same arm, search and seed (same code tree, same versions)."""
    orc = new if new is not None else C.load_rows(ROWS)
    out = {}
    for arm, (d, base, what) in RUNNER_TWIN.items():
        ref = C.load_rows(d).get(base, {})
        if arm not in orc or not ref:
            continue
        res = []
        for s, r in sorted(orc[arm].items()):
            if s in ref:
                ok, hz = _same(r, ref[s])
                res.append(dict(seed=s, horizon_days=round(hz, 2), identical=bool(ok)))
        out[arm] = dict(seeds=len(res), identical=sum(x["identical"] for x in res), against=what, rows=res)
    # the engine's grid: the old list's ORC rows against child 5's (initial.jsonl), the new search's against the
    # runner's three (engine_opt_1y.slice-runner-ei-s*.jsonl), compared on the year-1 report
    def grid(glob, arm):
        rows = {}
        for f in sorted(BENCH.glob(glob)):
            for x in f.read_text().splitlines():
                if x.strip():
                    r = json.loads(x)
                    if r["cfg"]["arm"] == arm:
                        rows[r["cfg"]["seed"]] = r
        return rows
    for arm, glob, what in (("ei", "initial.jsonl", "child 5's rows (initial.jsonl)"),
                            ("ei~opt", "engine_opt_1y.slice-runner-ei-s*.jsonl", "the runner's three rows")):
        o, ref = grid(C70_GLOB, arm), grid(glob, arm)
        both = sorted(set(o) & set(ref))
        if both:
            same = [o[s]["reports"] == ref[s]["reports"] for s in both]
            out[f"c70 {arm}"] = dict(seeds=len(both), identical=sum(same), against=what,
                                     rows=[dict(seed=s, horizon_days=365.0, identical=bool(x))
                                           for s, x in zip(both, same)])
    return out


def repro_lines(rp) -> list:
    if not rp:
        return []
    L = [SF.TEXT["repro_head"], "",
         "Same code tree, same Python, numpy, torch and botorch versions, and the runner's CPU model is also an AMD EPYC "
         "7763. A stand-in row counts as identical when every recommendation, quality checkpoint, yearly count and hit "
         "agrees up to the shorter horizon; an engine-grid row when its whole year-1 report agrees.", ""]
    for arm, o in rp.items():
        lab = SF.LABEL.get(next((k for k, _, a, _ in ARMS if a == arm), ""), f"Engine grid, {arm.split()[-1]}")
        L.append(f"- {lab}, `{arm}`: {o['identical']} of {o['seeds']} seeds identical to {o['against']}, up to "
                 f"{max(x['horizon_days'] for x in o['rows']) / YEAR:.0f} year"
                 f"{'s' if max(x['horizon_days'] for x in o['rows']) > YEAR + 1 else ''}.")
    return L + [""]


SF.reproduction, SF.repro_lines = reproduction, repro_lines


# ------------------------------------------------------------------ the decade and the videos' numbers
def decade(s) -> dict:
    """The narrated videos' card twin_2 on ORC rows: seeds within 5 % in ten years (furnace with a bubbler against
    the cell, each search, and random search), the best recipe at year 5, with paired effects on the same seeds. Year
    y is day y x 365.25, as compare.py (the card's and the README table's source) counts it; search_fix.py's per-arm
    tables use whole days (1,826 for year 5), where a seed's recommendation can differ."""
    A, _, _ = SF.load()
    out = {}
    for k in ("cell_new", "cell_old", "cell_random", "cell_sweeps", "furn_w", "furn"):
        if k not in A:
            continue
        rows = A[k]
        hz = min(r["horizon_days"] for r in rows.values())
        o = dict(seeds=len(rows), horizon_years=round(hz / YEAR, 2))
        for y, d in ((5, 5 * YEAR), (10, 10 * YEAR)):
            if hz >= d - 1:
                o[f"within5_y{y}"] = sum(bool(SF.within(r, 0.95, d)) for r in rows.values())
                o[f"best_y{y}"] = SF.med_iqr([SF.best(r, d) for r in rows.values()])
        tt = [C.time_to(r, 0.95) for r in rows.values()]
        o["km_median_5pct_days"] = SF.S.km_median([a for a, _ in tt], [b for _, b in tt])
        o["days_to_5pct"] = sorted(round(a) for a, b in tt if b)
        out[k] = o
    pair = {}
    for y, d in ((5, 5 * YEAR), (10, 10 * YEAR)):
        for a, b in (("cell_new", "cell_old"), ("cell_new", "furn_w"), ("cell_old", "furn_w"),
                     ("cell_new", "cell_random")):
            if a in A and b in A and min(r["horizon_days"] for r in A[a].values()) >= d - 1 and \
                    min(r["horizon_days"] for r in A[b].values()) >= d - 1:
                pair[f"{a}_vs_{b}_y{y}"] = dict(
                    best_points=SF.paired(A, a, b, lambda r, d=d: 100 * SF.best(r, d)),
                    within5=SF.paired(A, a, b, lambda r, d=d: SF.within(r, 0.95, d)))
    out["paired"] = pair
    return out


def _n(o, key):
    return "–" if o is None or key not in o else f"{o[key]} of {o['seeds']}"


def _b(o, key):
    m = (o or {}).get(key)
    return "–" if not m else f"{100 * m['median']:.0f} % ({100 * m['q25']:.0f} to {100 * m['q75']:.0f})"


def decade_lines(s) -> list:
    dc, ce = s.get("decade") or {}, s.get("c70_log_ei")
    if not dc:
        return []
    g = lambda k: dc.get(k)
    L = ["## The narrated videos' numbers (card `twin_2`), on ORC rows", "",
         "| Arm | Seeds | Within 5 % of the maximum in 5 years | in 10 years | Median day to within 5 % | Best recipe, "
         "year 5 | Best recipe, year 10 |", "|---|---|---|---|---|---|---|"]
    for k in ("furn_w", "furn", "cell_new", "cell_old", "cell_random", "cell_sweeps"):
        o = g(k)
        if not o:
            continue
        km = o["km_median_5pct_days"]
        kmt = "not reached" if km is None or not math.isfinite(km) else f"day {km:,.0f}"
        L.append(f"| {SF.LABEL[k]} | {o['seeds']} | {_n(o, 'within5_y5')} | {_n(o, 'within5_y10')} | {kmt} | "
                 f"{_b(o, 'best_y5')} | {_b(o, 'best_y10')} |")
    L.append("")
    pr = dc.get("paired") or {}
    names = {"cell_new": "cell (new)", "cell_old": "cell (old list)", "furn_w": "furnace with a bubbler",
             "cell_random": "cell, random search"}
    if pr:
        L += ["Paired on the same seeds (first minus second):", ""]
        for key, e in pr.items():
            a, rest = key.split("_vs_")
            b, y = rest.rsplit("_y", 1)
            L.append(f"- {names[a]} minus {names[b]}, year {y}: best recipe {SF._eff(e['best_points'], 1, ' points')}; "
                     f"seeds within 5 % {SF._eff(e['within5'], 2)}")
        L.append("")
    if ce:
        o, n = ce["old"], ce["new"]
        L += [f"The engine's grid, log EI from day 0 (the card's \"96 % in a year\" and \"off by 157 %\"): on ORC the old "
              f"list's {o['seeds']} seeds reach {100 * o['best_frac'][1]:.0f} % ({100 * o['best_frac'][0]:.0f} to "
              f"{100 * o['best_frac'][2]:.0f}) with a model error of {o['err_pct'][1]:,.0f} % ({o['err_pct'][0]:,.0f} "
              f"to {o['err_pct'][2]:,.0f}); with each pick optimized, {n['seeds']} seeds reach "
              f"{100 * n['best_frac'][1]:.0f} % ({100 * n['best_frac'][0]:.0f} to {100 * n['best_frac'][2]:.0f}) "
              f"with {n['err_pct'][1]:,.0f} % ({n['err_pct'][0]:,.0f} to {n['err_pct'][2]:,.0f}). The section above "
              "has the paired differences.", ""]
    return L


def tables(s) -> str:
    """search_fix.py's page with the decade section after the reproduction check."""
    page = SF.tables(s)
    head, sep, rest = page.partition("\n## Year 1,")
    dl = decade_lines(s)
    return head.rstrip("\n") + "\n\n" + ("\n".join(dl).rstrip("\n") + "\n" if dl else "") + sep + rest


# ------------------------------------------------------------------ the decade's figures
def figures_decade(s) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figures as F
    A, _, _ = SF.load()
    fig_dir = OUT / "fig"
    fig_dir.mkdir(parents=True, exist_ok=True)
    style = {"cell_new": (F.BLUE, "-", 2.6), "cell_old": (F.BLUE, (0, (5, 3)), 1.8),
             "cell_random": ("#8fb8ea", (0, (1, 2)), 2.2), "furn_w": (F.GRAY, (0, (5, 3)), 1.8),
             "furn": (F.GRAY, "-", 1.8)}
    end = {"cell_new": "Cell, each pick optimized", "cell_old": "Cell, old candidate list",
           "cell_random": "Cell, random search", "furn_w": "Furnace, water set", "furn": "Furnace, no water control"}
    keys = [k for k in ("furn", "furn_w", "cell_random", "cell_old", "cell_new") if k in A]
    hz = min(min(r["horizon_days"] for r in A[k].values()) for k in keys)
    grid = np.arange(0, math.floor(hz) + 1, 1.0)
    dc = s["decade"]
    layout = {}
    n = {k: len(A[k]) for k in keys}

    def finish(fig, ax, title, sub, name, ends, ylab, ylim):
        # wrapped short of the edge first: figures.py's wrap runs a line or two up to the right edge at this size
        top = F._header(fig, title, F._wrap(fig, sub, F.SMALL_PT, frac=0.92))
        bot = F._footer(fig, f"stand-in labs on the campaign run's virtual lab, {min(n.values())} seeds per arm; "
                             "every arm made on ORC")
        ax.set_xlabel("Years from the start (the cell is ready on day 60 to 100)")
        ax.set_ylabel(ylab)
        ax.set_xlim(0, round(grid[-1] / YEAR))
        ax.set_xticks(range(0, round(grid[-1] / YEAR) + 1, 2))
        ax.set_ylim(*ylim)
        fig.subplots_adjust(left=0.10, right=0.71, top=top - 0.02, bottom=bot + 0.13)
        y0, y1 = ax.get_ylim()
        ks = list(ends)
        pos = SF._spread([(ends[k][0] - y0) / (y1 - y0) for k in ks], 0.02, 0.98, 0.06)
        for k, yf in zip(ks, pos):
            ax.annotate(end[k], (1.0, (ends[k][0] - y0) / (y1 - y0)), xycoords="axes fraction",
                        xytext=(1.02, yf), textcoords="axes fraction", color=ends[k][1], fontsize=F.SMALL_PT,
                        va="center", ha="left", annotation_clip=False)
        layout[name] = F.check_layout(fig)
        fig.savefig(fig_dir / name, dpi=F.DPI, facecolor="white")
        plt.close(fig)

    # 3. seeds within 5 % of the tallest forest, over the decade
    fig, ax = plt.subplots(figsize=(F.W, F.H))
    ends = {}
    for k in keys:
        col, ls, lw = style[k]
        t = sorted(C.time_to(r, 0.95)[0] for r in A[k].values() if C.time_to(r, 0.95)[1])
        cnt = np.searchsorted(np.array(t), grid, side="right") if t else np.zeros_like(grid)
        ax.step(grid / YEAR, cnt, where="post", color=col, ls=ls, lw=lw)
        ends[k] = (float(cnt[-1]), col)
    yrs = round(grid[-1] / YEAR)
    w = dc["furn_w"].get(f"within5_y{yrs}")
    cn, co = dc["cell_new"].get(f"within5_y{yrs}"), dc["cell_old"].get(f"within5_y{yrs}")
    cr = dc.get("cell_random", {}).get(f"within5_y{yrs}")
    title = f"In {yrs} years the cell gets within 5 % in {cn} of {n['cell_new']} tries with optimized picks, {co} before"
    sub = (f"Seeds whose recommended recipe has come within 5 % of the tallest forest possible ({s['H_max_um']:,.0f} µm), "
           f"by day; the furnace with a bubbler: {w} of {n['furn_w']}; random search in the cell: {cr} of "
           f"{n.get('cell_random', 0)}")
    ax.set_yticks(range(0, max(n.values()) + 1, 4))
    finish(fig, ax, title, sub, "within5_decade.png", ends, f"Seeds within 5 % (of {min(n.values())})",
           (0, max(n.values()) + 0.5))

    # 4. best recipe over the decade
    fig, ax = plt.subplots(figsize=(F.W, F.H))
    ends = {}
    for k in keys:
        col, ls, lw = style[k]
        M = np.array([[100 * C.best_at(r, d) for d in grid] for r in A[k].values()])
        med = np.median(M, 0)
        if k == "cell_new":
            ax.fill_between(grid / YEAR, np.quantile(M, 0.25, 0), np.quantile(M, 0.75, 0), color=col, alpha=0.15, lw=0)
        ax.plot(grid / YEAR, med, color=col, ls=ls, lw=lw)
        ends[k] = (float(med[-1]), col)
    ax.axhline(95, color=F.LIGHT, lw=1, zorder=0)
    ax.text(0.1, 96, "within 5 % of the tallest forest", color=F.INK2, fontsize=F.SMALL_PT, va="bottom")
    b5n, b5o = dc["cell_new"]["best_y5"]["median"], dc["cell_old"]["best_y5"]["median"]
    title = (f"After five years the cell's best recipe is {100 * b5n:.0f} % of the maximum with optimized picks, "
             f"{100 * b5o:.0f} % before")
    sub = (f"Median true height of each lab's recommended recipe, share of the tallest forest possible; the furnace "
           f"with a bubbler: {100 * dc['furn_w']['best_y5']['median']:.0f} % at year 5. Band: middle half of the new "
           "search's seeds")
    finish(fig, ax, title, sub, "best_recipe_decade.png", ends, "Best recipe, % of maximum", (0, 105))
    return layout


def comparison() -> str:
    """The report's comparison table (compare.py's headline_md, the same measures and formats) on the ORC rows, with
    the cell's optimizer on the old list and with each pick optimized, random search in the cell and the two
    furnaces. compare.py makes one column for its autonomous arm, so each cell arm gets its own call. The capital
    rows use this tree's BOM (compare.costs), not the $56.6k the README's table was made with, so they are left
    out here."""
    A, _, _ = SF.load()
    any_row = next(iter(A["furn"].values()))
    Hmax, Hfurn = any_row["H_max_um"], any_row["furnace_max_um"]
    cols = {}
    for key, head in (("cell_old", "Autonomous lab, old candidate list"), ("cell_new", "Autonomous lab, each pick optimized"),
                      ("cell_random", "Autonomous lab, random search")):
        if key not in A:
            continue
        B = {"auto": A[key], "conv": A["furn"], "conv_w": A["furn_w"]}
        s = dict(basis="stand-in campaigns on ORC", H_max_um=Hmax, furnace_max_um=Hfurn,
                 horizons={a: sorted({r["horizon_days"] for r in v.values()}) for a, v in B.items()},
                 throughput=C.throughput(B), quality=C.quality(B), targets=C.targets(B, Hmax, Hfurn), costs=C.costs(B))
        lines = C.headline_md(s).splitlines()
        for ln in lines[2:]:
            cells = [c.strip() for c in ln.strip("|").split("|")]
            cols.setdefault(cells[0], {})[head] = cells[1]
            cols[cells[0]]["Furnace, water not set"] = cells[2]
            cols[cells[0]]["Furnace, water set (bubbler)"] = cells[3]
    heads = ["Autonomous lab, old candidate list", "Autonomous lab, each pick optimized", "Autonomous lab, random search",
             "Furnace, water not set", "Furnace, water set (bubbler)"]
    skip = ("capital, amortized", "Per tested forest, with capital")
    L = ["| Measure | " + " | ".join(heads) + " |", "|---" * (len(heads) + 1) + "|"]
    for name, row in cols.items():
        if name.startswith(skip):
            continue
        L.append(f"| {name} | " + " | ".join(row.get(h, "–") for h in heads) + " |")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--declogs", type=Path, default=Path("/tmp/orc-declogs/engine-search-standin/declogs"),
                    help="plan B's decision logs (standin_* folders), for the per-pick table")
    ap.add_argument("--rows", type=Path, default=ROWS, help="the ORC rows (a test folder, say)")
    ap.add_argument("--out", type=Path, default=OUT, help="where the page goes")
    a = ap.parse_args(argv)
    configure(a.rows, a.out)
    SF.search_log_stats = functools.partial(_search_log_stats, root=a.declogs)
    OUT.mkdir(parents=True, exist_ok=True)
    s = SF.summarize()
    s["decade"] = decade(s)
    s["rows"] = {k: f"{d.relative_to(HERE) if d.is_relative_to(HERE) else d}/{arm}" for k, d, arm, _ in ARMS}
    (OUT / "summary.json").write_text(json.dumps(s, indent=1, default=float) + "\n")
    (OUT / "tables.md").write_text(tables(s))
    (OUT / "comparison.md").write_text(comparison())
    lay = SF.figures(s)
    lay.update(figures_decade(s))
    bad = {k: v for k, v in lay.items() if v}
    print(json.dumps(dict(layout_problems=bad), indent=1))
    return s


if __name__ == "__main__":
    main()

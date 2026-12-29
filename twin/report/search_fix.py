"""The campaign engine's acquisition-search fix in child 6's stand-ins (issue 72, 2026-12-25): the old candidate list
against the optimized search on the same 16 seeds and the same runner, random search for the cell, and the claims the
report and the narrated videos quote, each with its uncertainty over seeds.

    python twin/report/search_fix.py         # out_engine_fix/summary.json, tables.md and fig/*.png

Rows: ``out_engine_fix/rows/`` (made in this run: the BO arms with each pick optimized, untagged; the same arms
with the old fixed list, tagged ``~list``; random search in the cell, ``auto_random``) and ``out/standin/rows/``
(child 6's committed rows: the sweeps arms, which choose recipes without the acquisition search and so are
unchanged, and the BO arms' old rows, which the ``~list`` reruns are checked against).

Every interval is a paired bootstrap over seeds (10,000 resamples, generator seed 0): the same seed of two arms
shares the lab's noise stream, the calendar draws and the candidate lists. A seed "gets within 5 %" when its
recommended recipe's true height reaches 95 % of the true maximum (2,532 um) by the day named.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compare as C  # noqa: E402
import stats as S  # noqa: E402

OUT = HERE / "out_engine_fix"
NEW = OUT / "rows"
OLD = HERE / "out" / "standin" / "rows"
YEAR = 365.25
N_BOOT = 10_000
# (key, rows dir, arm in that dir, label)
ARMS = [
    ("cell_new", NEW, "auto", "Cell, optimizer (each pick optimized)"),
    ("cell_old", NEW, "auto~list", "Cell, optimizer (old candidate list)"),
    ("cell_random", NEW, "auto_random", "Cell, random search"),
    ("cell_sweeps", OLD, "auto_ofat", "Cell, one factor at a time"),
    ("furn", OLD, "conv", "Furnace, water not set, one factor at a time"),
    ("furn_w", OLD, "conv_w", "Furnace, water set (bubbler), one factor at a time"),
    ("furn_bo_new", NEW, "conv_bo", "Furnace, optimizer (each pick optimized)"),
    ("furn_bo_old", NEW, "conv_bo~list", "Furnace, optimizer (old candidate list)"),
    ("cell_old_c6", OLD, "auto", "Cell, optimizer (old list, child 6's ten-year rows)"),
]
LONG_ONLY = {"cell_old_c6"}            # the same runs as cell_old for its two years: reported at years 5 and 10 only
LABEL = {k: lab for k, _, _, lab in ARMS}
# the page's fixed wording (twin/report/search_fix_orc.py swaps it for the ORC page, where every arm is an ORC row)
TEXT = dict(
    title="# The campaign engine's search fix in the stand-ins (issue 72, 2026-12-25)",
    intro=("Made by `twin/report/search_fix.py` from `out_engine_fix/rows/` (this run) and `out/standin/rows/` "
           "(child 6's committed rows). Stand-in labs on the campaign run's virtual lab; simulated and preliminary. "
           "Medians over seeds with the interquartile range; effects are means of paired differences (new minus old) "
           "with paired-bootstrap 95 % intervals."),
    repro_head="## The old search reproduces child 6's rows on this runner",
    long_note=" (none uses the new search: it was run for one year in the cell, two in the furnace)",
    c70_old="old candidate list (`ei`, child 5's rows)",
    c70_new="each pick optimized (`ei~opt`, this run)",
    fig_foot="the ORC grid has not run",
)


def load() -> tuple[dict, dict, dict]:
    """({key: {seed: row}}, child 6's committed rows by arm, this run's rows by arm)."""
    new, old = C.load_rows(NEW), C.load_rows(OLD)
    A = {}
    for key, d, arm, _ in ARMS:
        src = new if d == NEW else old
        if arm in src:
            A[key] = src[arm]
    return A, old, new


# ------------------------------------------------------------------ per-row quantities
def best(r, day):
    """The recommended recipe's true height on ``day``, as a share of the true maximum (None past the horizon)."""
    return None if day > r["horizon_days"] + 1e-6 else C.best_at(r, day)


def within(r, frac, day):
    if day > r["horizon_days"] + 1e-6:
        return None
    t, ok = C.time_to(r, frac)
    return bool(ok and t <= day + 1e-9)


def err_pct(r, day, key="rmse_logH_furnace"):
    v = C.quality_at(r, day, key) if day <= r["horizon_days"] + 1e-6 else None
    return None if v is None else 100.0 * (math.exp(v) - 1.0)


def cover(r, day, key="cover90_furnace"):
    return C.quality_at(r, day, key) if day <= r["horizon_days"] + 1e-6 else None


def tested(r, y):
    return C.count_in_year(r, "tested", y)


_COST = {}


def cost(arm_rows, key, seed, y, capital=True):
    """Cost per tested forest in year ``y`` for one seed (child 3's econ.annual through compare.costs), mid price."""
    k = (key, seed, y)
    if k not in _COST:
        c = C.costs({key: {seed: arm_rows[seed]}})[key].get(f"y{y}")
        _COST[k] = None if c is None else (c["per_tested_with_capital"][1], c["per_tested"][1],
                                           c["total_with_capital"][1], c["activity"]["tested"])
    v = _COST[k]
    if v is None:
        return None
    return v[0] if capital else v[1]


# ------------------------------------------------------------------ statistics
def med_iqr(vals):
    v = np.array([x for x in vals if x is not None], float)
    if not len(v):
        return None
    return dict(median=float(np.median(v)), q25=float(np.quantile(v, 0.25)), q75=float(np.quantile(v, 0.75)),
                n=int(len(v)))


def paired(A, a, b, f, higher_better=True):
    """Mean of f(a) - f(b) over the seeds both have, its paired-bootstrap 95 % interval, and seeds where a is better."""
    seeds = sorted(set(A.get(a, {})) & set(A.get(b, {})))
    d = []
    for s in seeds:
        x, y = f(A[a][s]), f(A[b][s])
        if x is None or y is None:
            continue
        d.append(float(x) - float(y))
    if not d:
        return None
    d = np.array(d)
    rng = np.random.default_rng(0)
    bs = d[rng.integers(0, len(d), (N_BOOT, len(d)))].mean(1)
    better = int(np.sum(d > 0) if higher_better else np.sum(d < 0))
    return dict(mean=float(d.mean()), lo=float(np.quantile(bs, 0.025)), hi=float(np.quantile(bs, 0.975)),
                better=better, ties=int(np.sum(d == 0)), n=int(len(d)))


def leader_share(A, keys, f, higher_better=True):
    """Share of seed resamples in which each arm has the best mean of f (seeds every arm has)."""
    seeds = sorted(set.intersection(*[set(A[k]) for k in keys]))
    M = np.array([[f(A[k][s]) for s in seeds] for k in keys], float)
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(seeds), (N_BOOT, len(seeds)))
    means = M[:, idx].mean(2)                                  # (arms, resamples)
    lead = means.argmax(0) if higher_better else means.argmin(0)
    full = M.mean(1)
    order = list(np.argsort(-full if higher_better else full))
    return dict(seeds=len(seeds), order=[keys[i] for i in order], means={k: float(m) for k, m in zip(keys, full)},
                lead_share={k: float(np.mean(lead == i)) for i, k in enumerate(keys)})


def kendall_tau(order_a, order_b):
    """Kendall's tau between two orders, over the arms both contain (None with fewer than two)."""
    pos = {k: i for i, k in enumerate(order_b)}
    x = [pos[k] for k in order_a if k in pos]
    n, s = len(x), 0
    if n < 2:
        return None
    for i in range(n):
        for j in range(i + 1, n):
            s += 1 if x[j] > x[i] else -1
    return s / (n * (n - 1) / 2)


# ------------------------------------------------------------------ checks
def reproduction(old: dict, new: dict) -> dict:
    """The ``~list`` reruns made here against child 6's committed rows (Python 3.12 then, 3.14 here): every
    recommendation, quality checkpoint and yearly count up to the rerun's horizon, compared exactly."""
    out = {}
    for tag, base in (("auto~list", "auto"), ("conv_bo~list", "conv_bo")):
        if tag not in new or base not in old:
            continue
        res = []
        for s, r in sorted(new[tag].items()):
            o = old[base].get(s)
            if o is None:
                continue
            hz = min(r["horizon_days"], o["horizon_days"])
            bc_r = [p for p in r["best_curve"] if p[0] <= hz]
            bc_o = [p for p in o["best_curve"] if p[0] <= hz]
            q_r = [q for q in r["quality"] if q["day"] <= hz]
            q_o = [q for q in o["quality"] if q["day"] <= hz]
            yrs = [y for y in ("1", "2", "5", "10") if float(y) * YEAR <= hz + 1]
            same = (bc_r == bc_o and q_r == q_o and all(r["by_year"].get(y) == o["by_year"].get(y) for y in yrs)
                    and {k: v for k, v in r["hits"].items() if v <= hz} == {k: v for k, v in o["hits"].items()
                                                                           if v <= hz})
            res.append(dict(seed=s, horizon_days=round(hz, 2), identical=bool(same), n_recs=len(bc_r),
                            n_quality=len(q_r)))
        out[tag] = dict(seeds=len(res), identical=sum(x["identical"] for x in res), rows=res)
    return out


def search_log_stats(root=Path("/tmp/declogs")) -> dict | None:
    """Per pick, from the decision logs (CAMPAIGN_DECISION_LOG): the optimized value against the list's best on the
    same model with the same earlier picks, the source of the pick, the optimizer's iterations and CPU seconds."""
    if not root.exists():
        return None
    out = {}
    for d in sorted(root.glob("standin_*")):
        f = d / "decisions.jsonl"
        if not f.exists():
            continue
        arm = d.name.split("_y")[0].replace("standin_", "")
        o = out.setdefault(arm, dict(decisions=0, picks=0, above=0, equal=0, below=0, raw=0, status_nonzero=0,
                                     cpu=[], ratio_qnipv=[], diff_ei=[], cpu_decision=[],
                                     bound=dict(qnipv=[0, 0, 0], ei=[0, 0, 0]),
                                     near=dict(qnipv=[np.zeros(10), np.zeros(10), 0, np.zeros(10)],
                                               ei=[np.zeros(10), np.zeros(10), 0, np.zeros(10)])))
        for line in f.read_text().splitlines():
            r = json.loads(line)
            # where the picks sit: inputs on a bound of the recipe box (0 or 1 in unit terms), optimized picks
            # against the list's best run at the same pick (Sobol points are never on a bound; local ones can be)
            npz = d / f"d{r['k']:06d}.npz"
            if npz.exists():
                z = np.load(npz, allow_pickle=True)
                Up, Ur = z["U_picks"], z["U_raw"][[p["raw_best_row"] for p in r["picks"]]]
                on = lambda U: (U < 1e-6) | (U > 1 - 1e-6)
                b = o["bound"]["qnipv" if r["kind"].startswith("qnipv") else "ei"]
                b[0] += int(on(Up).sum())
                b[1] += int(on(Ur).sum())
                b[2] += int(Up.size)
                # within 0.02 of a bound, per input: a like-for-like measure (a uniform list has about 4 % there)
                nr = lambda U: (U < 0.02) | (U > 0.98)
                c = o["near"]["qnipv" if r["kind"].startswith("qnipv") else "ei"]
                c[0] += nr(Up).sum(0)
                c[1] += nr(Ur).sum(0)
                c[2] += len(Up)
                c[3] += (Up < 0.02).sum(0)          # of those, on the low face
            o["decisions"] += 1
            o["cpu_decision"].append(sum(p["cpu_s"] for p in r["picks"]))
            for p in r["picks"]:
                o["picks"] += 1
                v, rb = p["value"], p["raw_best"]
                o["above"] += v > rb
                o["equal"] += v == rb
                o["below"] += v < rb
                o["raw"] += p["src"] == "raw"
                o["status_nonzero"] += p["status"] != 0
                o["cpu"].append(p["cpu_s"])
                if r["kind"].startswith("qnipv") and rb > 0:
                    o["ratio_qnipv"].append(v / rb)
                elif r["kind"] == "ei":
                    o["diff_ei"].append(v - rb)
    for arm, o in out.items():
        q = lambda x: [float(np.quantile(x, p)) for p in (0.25, 0.5, 0.75)] if len(x) else None
        o["cpu_pick_q"], o["cpu_decision_q"] = q(o.pop("cpu")), q(o.pop("cpu_decision"))
        o["qnipv_ratio_q"], o["ei_logdiff_q"] = q(o.pop("ratio_qnipv")), q(o.pop("diff_ei"))
        o["inputs_on_bound"] = {k: dict(optimized=v[0] / v[2], list_best=v[1] / v[2], inputs=v[2])
                                for k, v in o.pop("bound").items() if v[2]}
        sys.path.insert(0, str(HERE.parents[1] / "simulation" / "campaign"))
        from virtual_lab import NAMES
        nb = {}
        for k, (a, b, n, lo) in o.pop("near").items():
            if not n:
                continue
            top = sorted(range(len(NAMES)), key=lambda j: -a[j])[:3]
            nb[k] = dict(optimized=float(a.sum() / (n * len(NAMES))), list_best=float(b.sum() / (n * len(NAMES))),
                         picks=int(n), by_input={NAMES[j]: [float(a[j] / n), float(b[j] / n)] for j in range(len(NAMES))},
                         low_face={NAMES[j]: float(lo[j] / n) for j in range(len(NAMES))},
                         top=[NAMES[j] for j in top])
        o["inputs_near_bound"] = nb
    return out


def same_model(path=Path(__file__).resolve().parents[1] / "out" / "checks" / "engine_search" / "data") -> dict:
    """The whole-batch comparison of twin/out/checks/engine_search/same_model.py, by arm and criterion. The probe
    made before the objective scaling (``*_unscaled.jsonl``) is reported apart, under "before scaling"."""
    out = {}
    for f in sorted(path.glob("same_model_*.jsonl")) if path.exists() else []:
        tag = " (before scaling)" if "unscaled" in f.name else ""
        for line in f.read_text().splitlines():
            r = json.loads(line)
            o = out.setdefault(f"{r['arm']}:{r['kind']}{tag}", dict(decisions=0, batch_above=0, first_above=0,
                                                              ratio=[], diff=[], cpu_old=[], cpu_new=[], B=[]))
            o["decisions"] += 1
            o["batch_above"] += r["sum_new"] > r["sum_old"]
            o["first_above"] += r["first_new"] > r["first_old"]
            if r["kind"].startswith("qnipv"):
                o["ratio"].append(r["sum_new"] / r["sum_old"])
            else:
                o["diff"].append((r["sum_new"] - r["sum_old"]) / r["B"])
            o["cpu_old"].append(r["cpu_old_s"])
            o["cpu_new"].append(r["cpu_new_s"])
            o["B"].append(r["B"])
    for o in out.values():
        for k in ("ratio", "diff", "cpu_old", "cpu_new", "B"):
            v = o.pop(k)
            o[k + "_median"] = float(np.median(v)) if v else None
    return out


def c70_log_ei(bench_runs=Path(__file__).resolve().parents[1] / "out" / "bench" / "runs", old_glob="initial.jsonl",
               new_glob="engine_opt_1y.slice-runner-ei-s*.jsonl") -> dict | None:
    """Child 5's campaign-engine grid, log EI from day 0, a year (the narrated videos' "96 % in a year, then off by
    157 %"): the old list's 12 rows (``initial.jsonl``, arm ``ei``) against the new search's (``ei~opt``, made here as
    ``engine_opt_1y.slice-runner-ei-s*.jsonl``), with child5_initial.py's quantities (its ``summarize``: medians and
    quartiles of the year-1 report) and paired differences over the seeds both have."""
    import child5_initial as C5
    old = [json.loads(x) for f in sorted(bench_runs.glob(old_glob)) for x in f.read_text().splitlines() if x.strip()]
    old = {r["cfg"]["seed"]: r for r in old if r["cfg"]["arm"] == "ei"}
    new = {}
    for f in sorted(bench_runs.glob(new_glob)):
        for x in f.read_text().splitlines():
            if x.strip():
                r = json.loads(x)
                if r["cfg"]["arm"] == "ei~opt":
                    new[r["cfg"]["seed"]] = r
    if not new:
        return None

    def one(rows):
        rep = [r["reports"]["1y"] for r in rows.values() if "1y" in r.get("reports", {})]
        q = lambda k: [float(v) for v in np.percentile([x[k] for x in rep if x.get(k) is not None], [25, 50, 75])]
        hit5 = sum(1 for r in rows.values() if (r.get("within_years") or {}).get("5pct") is not None)
        return dict(seeds=len(rows), err_pct=[C5._rel(v) for v in q("rmse_logH")], best_frac=q("rec_frac"),
                    cover90=q("cover90"), within5=hit5)
    both = sorted(set(old) & set(new))
    A = {"new": {sd: new[sd] for sd in both}, "old": {sd: old[sd] for sd in both}}
    best = lambda r: 100 * r["reports"]["1y"]["rec_frac"]
    err = lambda r: C5._rel(r["reports"]["1y"]["rmse_logH"])
    return dict(old=one(old), old_same_seeds=one(A["old"]), new=one(new), paired_seeds=len(both),
                old_max_err=round(max(err(r) for r in old.values()), 1),
                best_points=paired(A, "new", "old", best) if len(both) >= 2 else None,
                err_points=paired(A, "new", "old", err, higher_better=False) if len(both) >= 2 else None,
                per_seed=[dict(seed=sd, best_new=round(best(new[sd]), 1), best_old=round(best(old[sd]), 1),
                               err_new=round(err(new[sd]), 1), err_old=round(err(old[sd]), 1),
                               cover_new=round(100 * new[sd]["reports"]["1y"]["cover90"]),
                               cover_old=round(100 * old[sd]["reports"]["1y"]["cover90"])) for sd in both],
                new_timing_s=[float((r.get("timing") or {}).get("total_s", r.get("wall_s", 0.0)) or 0.0)
                              for r in new.values()])


# ------------------------------------------------------------------ the summary
def animation_year1(seed=1) -> dict:
    """The campaign animation's title number (twin/report/animate.py: each lab's median slice error over year one,
    seed 1) for the cell's old rows and its new ones, with the hand-run furnace's for reference. Recomputed here as
    animate.py does it, without rendering; the old value must come out as the published 85 %."""
    sys.path.insert(0, str(HERE.parents[1] / "simulation" / "campaign"))
    from virtual_lab import Truth, from_unit

    def err_curve(z, days_keep):
        Us = z["slice_U"].astype(float)
        lnH_true = np.log(Truth().targets(from_unit(Us))["H"] + 1.0)
        days = np.array(z["snap_days"], float)
        out = {}
        for k, d in enumerate(days.tolist()):
            if d not in days_keep:
                continue
            mu = z["snaps"][k, 0].astype(float)
            if np.isfinite(mu).any():
                out[d] = 100.0 * (math.exp(float(np.sqrt(np.mean((mu - lnH_true) ** 2)))) - 1.0)
        return out

    def row_of(d, arm):
        return C.load_rows(d).get(arm, {}).get(seed)

    def npz(d, arm):
        r = row_of(d, arm)
        if not r or not r.get("anim_file") or not (d / r["anim_file"]).exists():
            return None
        z = np.load(d / r["anim_file"])
        return {k: z[k] for k in z.files}

    def cum(r, key, day):                       # animate.py's count on screen
        cw = r["cum_week"]
        j = int(np.searchsorted(np.asarray(cw["day"], float), day, side="right")) - 1
        return int(cw[key][j]) if j >= 0 else 0

    zc = npz(OLD, "conv")
    out = {}
    if zc is None:
        return out
    dc = set(np.array(zc["snap_days"], float).tolist())
    for key, d, arm in (("cell_old", OLD, "auto"), ("cell_new", NEW, "auto")):
        za = npz(d, arm)
        if za is None:
            continue
        common = sorted(dc & set(np.array(za["snap_days"], float).tolist()))
        keep = {x for x in common if 0 < x <= YEAR}
        ea, ec = err_curve(za, keep), err_curve(zc, keep)
        va = [ea[x] for x in sorted(keep) if x in ea]
        vc = [ec[x] for x in sorted(keep) if x in ec]
        r = row_of(d, arm)
        first = next((x for x in sorted(keep) if x in ea and ea[x] < 50.0), None)
        frames = {str(int(x)): dict(err=round(ea[x], 1) if x in ea else None, growths=cum(r, "runs", x),
                                    tested=cum(r, "tested", x)) for x in (91.0, 182.0, 273.0, 364.0) if x in keep}
        out[key] = dict(cell_median_err_year1=float(np.median(va)) if va else None,
                        furnace_median_err_year1=float(np.median(vc)) if vc else None, snaps=len(va),
                        first_under_50pct_day=first, frames=frames)
    return out


def summarize() -> dict:
    A, old, new = load()
    days = {1: 365, 2: 730, 5: 1826, 10: 3652}
    s = dict(arms={k: dict(label=LABEL[k], seeds=len(v), horizon_days=round(min(r["horizon_days"] for r in v.values()), 2))
                   for k, v in A.items()},
             reproduction=reproduction(old, new), search_log=search_log_stats(), same_model=same_model())
    # per arm, at each horizon it reaches
    per = {}
    for k, rows in A.items():
        o = {}
        for y, d in days.items():
            if min(r["horizon_days"] for r in rows.values()) < d - 1:
                continue
            o[f"y{y}"] = dict(
                best=med_iqr([best(r, d) for r in rows.values()]),
                within5=sum(bool(within(r, 0.95, d)) for r in rows.values()),
                within2=sum(bool(within(r, 0.98, d)) for r in rows.values()),
                within1=sum(bool(within(r, 0.99, d)) for r in rows.values()),
                err_furnace=med_iqr([err_pct(r, d) for r in rows.values()]),
                err_all=med_iqr([err_pct(r, d, "rmse_logH") for r in rows.values()]),
                cover_furnace=med_iqr([cover(r, d) for r in rows.values()]),
                tested=med_iqr([tested(r, y) for r in rows.values()]),
                runs=med_iqr([C.count_in_year(r, "runs", y) for r in rows.values()]),
            )
            if y in (1, 2):
                o[f"y{y}"]["cost_per_tested"] = med_iqr([cost(rows, k, sd, y) for sd in rows])
                o[f"y{y}"]["cost_per_tested_wo_capital"] = med_iqr([cost(rows, k, sd, y, False) for sd in rows])
        # time to within 5 % (Kaplan-Meier median, censored at the horizon)
        tt = [C.time_to(r, 0.95) for r in rows.values()]
        o["km_median_5pct_days"] = S.km_median([a for a, _ in tt], [b for _, b in tt])
        per[k] = o
    s["per_arm"] = per
    # what a row cost on this runner (rows run 4 at once on 4 vCPUs; the twin's timing fields)
    s["row_timing"] = {k: dict(seeds=len(rows), years=round(min(r["horizon_days"] for r in rows.values()) / YEAR, 2),
                               total_s=float(np.median([r["timing"]["total_s"] for r in rows.values()])),
                               acquisition_s=float(np.median([r["timing"]["acquisition_s"] for r in rows.values()])))
                       for k, rows in A.items() if all("timing" in r for r in rows.values())}
    # the fix's paired effects (new - old) on the same seeds
    eff = {}
    for pre, (a, b) in (("cell", ("cell_new", "cell_old")), ("furn_bo", ("furn_bo_new", "furn_bo_old"))):
        if a not in A or b not in A:
            continue
        hz = min(min(r["horizon_days"] for r in A[a].values()), min(r["horizon_days"] for r in A[b].values()))
        for y, d in days.items():
            if hz < d - 1:
                continue
            eff[f"{pre}_y{y}"] = dict(
                best_points=paired(A, a, b, lambda r: None if best(r, d) is None else 100 * best(r, d)),
                within5=paired(A, a, b, lambda r: within(r, 0.95, d)),
                err_furnace_points=paired(A, a, b, lambda r: err_pct(r, d), higher_better=False),
                err_all_points=paired(A, a, b, lambda r: err_pct(r, d, "rmse_logH"), higher_better=False),
                cover_furnace=paired(A, a, b, lambda r: cover(r, d)),
                tested=paired(A, a, b, lambda r: tested(r, y)),
            )
            if y in (1, 2):
                ca = {sd: cost(A[a], a, sd, y) for sd in A[a]}
                cb = {sd: cost(A[b], b, sd, y) for sd in A[b]}
                AA = {a: {sd: ca[sd] for sd in ca}, b: {sd: cb[sd] for sd in cb}}
                eff[f"{pre}_y{y}"]["cost_per_tested"] = paired(AA, a, b, lambda v: v, higher_better=False)
    s["effects"] = eff
    # the cell's best recipe along year one (the new search falls behind after the switch to EI, then catches up)
    if "cell_new" in A and "cell_old" in A:
        pct = lambda r, d: None if best(r, d) is None else 100 * best(r, d)
        med = lambda v: float(np.median([x for x in v if x is not None]))
        s["cell_best_along_year1"] = {
            str(d): dict(new=med([pct(r, d) for r in A["cell_new"].values()]),
                         old=med([pct(A["cell_old"][sd], d) for sd in A["cell_new"] if sd in A["cell_old"]]),
                         paired=paired(A, "cell_new", "cell_old", lambda r, d=d: pct(r, d)))
            for d in (150, 200, 250, 300, 365)}
    # rankings at year 1: which arm recommends the tallest forest, and which has the best model, old and new
    rank = {}
    for name, (ck, fk) in (("old", ("cell_old", "furn_bo_old")), ("new", ("cell_new", "furn_bo_new"))):
        keys = [k for k in (ck, "cell_random", "cell_sweeps", "furn", "furn_w", fk) if k in A]
        if len(keys) < 3:
            continue
        rank[name] = dict(
            best_y1=leader_share(A, keys, lambda r: 100 * best(r, 365)),
            err_furnace_y1=leader_share(A, keys, lambda r: err_pct(r, 365), higher_better=False))
    if "old" in rank and "new" in rank:
        norm = lambda o: [x.replace("_new", "").replace("_old", "") for x in o]
        for m in ("best_y1", "err_furnace_y1"):
            rank[f"tau_{m}"] = kendall_tau(norm(rank["old"][m]["order"]), norm(rank["new"][m]["order"]))
    s["rankings"] = rank
    # the claims, head to head on the same seeds
    cl = {}
    if "cell_new" in A and "furn_w" in A:
        cl["cell_vs_bubbler_best_y1_points"] = paired(A, "cell_new", "furn_w", lambda r: 100 * best(r, 365))
        cl["cell_old_vs_bubbler_best_y1_points"] = paired(A, "cell_old", "furn_w", lambda r: 100 * best(r, 365))
    if "cell_new" in A and "furn" in A:
        cl["cell_vs_furnace_err_y1_points"] = paired(A, "cell_new", "furn", lambda r: err_pct(r, 365),
                                                     higher_better=False)
    if "cell_new" in A and "cell_random" in A:
        cl["cell_vs_random_best_y1_points"] = paired(A, "cell_new", "cell_random", lambda r: 100 * best(r, 365))
        cl["cell_vs_random_err_y1_points"] = paired(A, "cell_new", "cell_random", lambda r: err_pct(r, 365),
                                                    higher_better=False)
    s["claims"] = cl
    s["H_max_um"] = next(iter(next(iter(A.values())).values()))["H_max_um"]
    s["econ"] = C.costs({})["_econ"]
    ref = "cell_old" if "cell_old" in A else next(iter(A))
    s["capital_per_year"] = C.costs({ref: A[ref]})[ref]["y1"]["totals"]["capital"]
    s["animation"] = animation_year1()
    s["c70_log_ei"] = c70_log_ei()
    return s


# ------------------------------------------------------------------ tables
def _p(x, nd=0, pct=False):
    if x is None:
        return "–"
    return f"{x:,.{nd}f}" + (" %" if pct else "")


def _mi(m, nd=0, pct=False, money=False, scale=1.0):
    if not m:
        return "–"
    f = (lambda v: f"${v * scale:,.{nd}f}") if money else (lambda v: f"{v * scale:,.{nd}f}" + (" %" if pct else ""))
    return f"{f(m['median'])} ({f(m['q25'])} to {f(m['q75'])})"


def _eff(e, nd=1, unit=""):
    if not e:
        return "–"
    return (f"{e['mean']:+.{nd}f}{unit} [{e['lo']:+.{nd}f}, {e['hi']:+.{nd}f}]; {e['better']} of {e['n']} better"
            + (f", {e['ties']} tied" if e.get("ties") else ""))


def repro_lines(rp) -> list:
    """The page's reproduction section: the ``~list`` reruns against child 6's committed rows."""
    if not rp:
        return []
    L = [TEXT["repro_head"], ""]
    for tag, o in rp.items():
        L.append(f"- `{tag}`: {o['identical']} of {o['seeds']} seeds identical to the committed rows up to "
                 f"{max(x['horizon_days'] for x in o['rows']) / YEAR:.0f} years (every recommendation, quality "
                 "checkpoint and yearly count).")
    return L + [""]


def tables(s) -> str:
    L = [TEXT["title"], "", TEXT["intro"], ""]
    L += repro_lines(s["reproduction"])
    per = s["per_arm"]
    for y in (1, 2, 5, 10):
        keys = [k for k in LABEL if k in per and f"y{y}" in per[k] and (y > 2 or k not in LONG_ONLY)]
        if not keys:
            continue
        L += [f"## Year {y}, every arm that reaches it" + ("" if y <= 2 else TEXT["long_note"]), "",
              "| Arm | Seeds | Best recipe's true height | Within 5 % | Model error, held-out furnace recipes | "
              "the same, all ten inputs | Truths inside the 90 % interval (furnace recipes) | Tested forests | "
              "Cost per tested forest, with capital | the same, without capital |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for k in keys:
            o = per[k][f"y{y}"]
            n = s["arms"][k]["seeds"]
            c, c0 = o.get("cost_per_tested"), o.get("cost_per_tested_wo_capital")
            L.append(f"| {LABEL[k]} | {n} | {_mi(o['best'], 0, True, scale=100)} | {o['within5']} of {n} | "
                     f"{_mi(o['err_furnace'], 0, True)} | {_mi(o['err_all'], 0, True)} | "
                     f"{_mi(o['cover_furnace'], 0, True, scale=100)} | {_mi(o['tested'])} | "
                     f"{_mi(c, 0, money=True)} | {'–' if not c0 else '$' + format(c0['median'], ',.0f')} |")
        L.append("")
    cap = s.get("capital_per_year")
    if cap:
        L += [f"Costs are child 3's `econ` (`twin/econ.py`, {s['econ'].get('root', '')} at {s['econ'].get('commit', '')}) "
              "on each seed's own counts at mid prices, then the median over seeds. Capital is this tree's BOM "
              f"(`bom/bom.csv`), ${cap[1] / 1000:.1f}k a year amortized (${cap[0] / 1000:.1f}k to "
              f"${cap[2] / 1000:.1f}k); the report's comparison table used $56.6k, from the BOM when it was made, so "
              "compare the costs with capital within this page only.", ""]
    ba = s.get("cell_best_along_year1")
    if ba:
        L += ["## The cell's best recipe along year one (same seeds)", "",
              "| Day | Each pick optimized | Old candidate list | Paired difference (points) |", "|---|---|---|---|"]
        for d, o in ba.items():
            L.append(f"| {d} | {o['new']:.0f} % | {o['old']:.0f} % | {_eff(o['paired'])} |")
        L.append("")
    L += ["## Effect of the fix (new search minus old list, same seeds)", "",
          "| Arm, horizon | Best recipe (points of the maximum) | Seeds within 5 % (share) | Model error, furnace "
          "recipes (points) | Model error, all inputs (points) | Coverage (share) | Tested forests | Cost per tested "
          "forest, with capital |", "|---|---|---|---|---|---|---|---|"]
    for k, e in s["effects"].items():
        arm, y = k.rsplit("_y", 1)
        name = {"cell": "Cell", "furn_bo": "Furnace, optimizer"}[arm]
        ea = "– (see below)" if arm == "furn_bo" else _eff(e['err_all_points'])
        L.append(f"| {name}, year {y} | {_eff(e['best_points'])} | {_eff(e['within5'], 2)} | "
                 f"{_eff(e['err_furnace_points'])} | {ea} | {_eff(e['cover_furnace'], 3)} | "
                 f"{_eff(e['tested'], 0)} | {_eff(e.get('cost_per_tested'), 2, '') if e.get('cost_per_tested') else '–'} |")
    if any(k.startswith("furn_bo") for k in s["effects"]):
        md = [per[k][f"y{y}"]["err_all"]["median"] for k in ("furn_bo_new", "furn_bo_old") for y in (1, 2)
              if k in per and f"y{y}" in per[k] and per[k][f"y{y}"]["err_all"]]
        L += ["", "Paired effects are means, so a few seeds with large errors can dominate them; compare them with the "
                  "medians in the tables above. The furnace's error over all ten inputs is left out: it never varies "
                  "helium or a separate preheat, so its model extrapolates over those inputs by orders of magnitude on "
                  f"either search (medians of {min(md):,.0f} % to {max(md):,.0f} % at years 1 and 2, and a few seeds "
                  "far beyond)."]
    L.append("")
    rk = s["rankings"]
    if "new" in rk:
        L += ["## Rankings at year 1", "",
              "Means over seeds, so a few seeds with large errors move them away from the medians above; \"leads in\" "
              "is the share of bootstrap resamples of the seeds in which the arm comes first.", ""]
        for m, what, hb in (("best_y1", "best recipe's true height", True),
                            ("err_furnace_y1", "model error on held-out furnace recipes (lowest first)", False)):
            for name in ("old", "new"):
                if name not in rk:
                    continue
                o = rk[name][m]
                fmt = (lambda v: f"{v:.0f} %")
                L.append(f"- {what}, {'before' if name == 'old' else 'after'} the fix ({o['seeds']} seeds): " +
                         "; ".join(f"{LABEL[k]} {fmt(o['means'][k])} (leads in {100 * o['lead_share'][k]:.0f} % "
                                   "of resamples)" for k in o["order"]))
            if f"tau_{m}" in rk:
                L.append(f"- Kendall's tau between the orders before and after: {rk[f'tau_{m}']:.2f}")
            L.append("")
    sl = s.get("search_log")
    if sl:
        L += ["## Every optimized pick against the list's best on the same model", "",
              "| Arm | Decisions | Picks | Above the list's best | Equal | Below | Picks from the list | qNIPV gain "
              "(ratio, quartiles) | log EI gain (quartiles) | CPU a pick (quartiles) |", "|---|---|---|---|---|---|---|---|---|---|"]
        for arm, o in sl.items():
            q = lambda v, nd=2: "–" if not v else " / ".join(f"{x:.{nd}f}" for x in v)
            L.append(f"| {arm} | {o['decisions']} | {o['picks']} | {o['above']} | {o['equal']} | {o['below']} | "
                     f"{o['raw']} | {q(o['qnipv_ratio_q'])} | {q(o['ei_logdiff_q'])} | {q(o['cpu_pick_q'])} s |")
        L += ["", "Where the picks sit: the share of a pick's ten inputs within 0.02 of a bound of the recipe box "
                  "(unit terms; a uniform list puts about 4 % there), the optimized pick against the list's best run "
                  "at the same pick, with the three inputs most often there (and the optimized picks' share within "
                  "0.02 of the low face); then the share exactly on a bound.", ""]
        for arm, o in sl.items():
            for kind, b in (o.get("inputs_near_bound") or {}).items():
                lf = b.get("low_face") or {}
                tops = ", ".join(f"{nm} {100 * b['by_input'][nm][0]:.0f} % ({100 * b['by_input'][nm][1]:.0f} %"
                                 + (f"; low face {100 * lf[nm]:.0f} %" if nm in lf else "") + ")"
                                 for nm in b["top"])
                ex = (o.get("inputs_on_bound") or {}).get(kind)
                L.append(f"- {arm}, {kind}: optimized {100 * b['optimized']:.0f} %, the list's best "
                         f"{100 * b['list_best']:.0f} % ({b['picks']:,} picks); most often {tops}"
                         + (f"; exactly on a bound {100 * ex['optimized']:.0f} % against {100 * ex['list_best']:.0f} %"
                            if ex else ""))
        L.append("")
    sm = s.get("same_model")
    if sm:
        L += ["## Whole batches on the same fitted models (twin/out/checks/engine_search)", "",
              "| Arm and criterion | Decisions | New batch above old | New first pick above old | Batch gain "
              "(qNIPV ratio, or log EI per pick) | CPU a decision, old → new (median) |", "|---|---|---|---|---|---|"]
        for k, o in sm.items():
            g = (f"x{o['ratio_median']:.2f}" if o.get("ratio_median") else f"{o['diff_median']:+.2f}")
            L.append(f"| {k} | {o['decisions']} | {o['batch_above']} | {o['first_above']} | {g} | "
                     f"{o['cpu_old_median']:.2f} → {o['cpu_new_median']:.2f} s ({o['B_median']:.0f} picks) |")
        L.append("")
    ce = s.get("c70_log_ei")
    if ce:
        o, n = ce["old"], ce["new"]
        L += ["## The campaign engine's own grid: log EI from day 0, a year (child 5's grid; the videos' 96 % and "
              "157 %)", "",
              "| Search | Seeds | Model error, all inputs | Truths inside 90 % interval | Best recipe, share of the "
              "maximum | Seeds within 5 % |", "|---|---|---|---|---|---|"]
        rows_ = [(TEXT["c70_old"], o)]
        if ce.get("old_same_seeds") and ce["old_same_seeds"]["seeds"] != o["seeds"]:
            rows_.append((f"the same, on the {ce['old_same_seeds']['seeds']} seeds the new search finished",
                          ce["old_same_seeds"]))
        rows_.append((TEXT["c70_new"], n))
        for lab, a in rows_:
            e, c, b = a["err_pct"], a["cover90"], a["best_frac"]
            L.append(f"| {lab} | {a['seeds']} | {e[1]:,.0f} % ({e[0]:,.0f} to {e[2]:,.0f}) | {100 * c[1]:.0f} % | "
                     f"{100 * b[1]:.0f} % ({100 * b[0]:.0f} to {100 * b[2]:.0f}) | {a['within5']} of {a['seeds']} |")
        if ce.get("best_points"):
            if ce["paired_seeds"] >= 6:
                L += ["", f"Paired over {ce['paired_seeds']} seeds (new minus old): best recipe "
                          f"{_eff(ce['best_points'])} points of the maximum; model error {_eff(ce['err_points'])} points.",
                      ""]
            else:   # too few seeds for an interval: each seed's own numbers
                L += ["", f"Only {ce['paired_seeds']} seed{'s' if ce['paired_seeds'] > 1 else ''} with both searches, "
                          "too few for an interval; seed by seed (new against old): "
                          + "; ".join(f"seed {d['seed']}: best recipe {d['best_new']:.0f} % against {d['best_old']:.0f} %, "
                                      f"model error {d['err_new']:,.0f} % against {d['err_old']:,.0f} % (truths "
                                      f"inside the 90 % interval {d['cover_new']} % against {d['cover_old']} %)"
                                      for d in ce.get("per_seed") or []) + ".", ""]
    cl = s["claims"]
    if cl:
        L += ["## Head to head (same seeds)", ""]
        for k, what, unit in (("cell_vs_bubbler_best_y1_points", "cell (new) minus furnace with bubbler, best recipe "
                               "at year 1", " points"),
                              ("cell_old_vs_bubbler_best_y1_points", "cell (old) minus furnace with bubbler, best "
                               "recipe at year 1", " points"),
                              ("cell_vs_furnace_err_y1_points", "cell (new) minus furnace (water not set), model "
                               "error on furnace recipes at year 1", " points"),
                              ("cell_vs_random_best_y1_points", "cell (new) minus cell random search, best recipe at "
                               "year 1", " points"),
                              ("cell_vs_random_err_y1_points", "cell (new) minus cell random search, model error at "
                               "year 1", " points")):
            if cl.get(k):
                L.append(f"- {what}: {_eff(cl[k], 1, unit)}")
        L.append("")
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ figures
def _spread(ys, lo, hi, gap):
    """Direct-label positions (axis fractions) for line ends at ``ys``: in order, at least ``gap`` apart, inside
    [lo, hi], each crowded group centered on its lines' ends (so no label drifts far from its line)."""
    order = sorted(range(len(ys)), key=lambda k: ys[k])
    clusters = [[k] for k in order]

    def place(cl):
        c = sum(ys[k] for k in cl) / len(cl)
        start = min(max(c - gap * (len(cl) - 1) / 2, lo), hi - gap * (len(cl) - 1))
        return {k: start + i * gap for i, k in enumerate(cl)}
    while True:
        pos = {}
        for cl in clusters:
            pos.update(place(cl))
        for i in range(len(clusters) - 1):
            if pos[clusters[i + 1][0]] - pos[clusters[i][-1]] < gap - 1e-12:
                clusters[i] = clusters[i] + clusters.pop(i + 1)
                break
        else:
            return [pos[k] for k in range(len(ys))]


def figures(s):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figures as F
    A, _, _ = load()
    fig_dir = OUT / "fig"
    fig_dir.mkdir(parents=True, exist_ok=True)
    layout = {}
    grid = np.arange(0, 366, 1.0)
    style = {"cell_new": (F.BLUE, "-", 2.6), "cell_old": (F.BLUE, (0, (5, 3)), 1.8),
             "cell_random": ("#8fb8ea", (0, (1, 2)), 2.2), "furn_w": (F.GRAY, (0, (5, 3)), 1.8),
             "furn": (F.GRAY, "-", 1.8)}
    end = {"cell_new": "Cell, each pick optimized", "cell_old": "Cell, old candidate list",
           "cell_random": "Cell, random search", "furn_w": "Furnace, water set", "furn": "Furnace, no water control"}
    per = s["per_arm"]
    n_new = per.get("cell_new", {}).get("y1", {}).get("n", len(A.get("cell_new", {})))

    def finish(fig, ax, title, sub, name, ends, ylab, ylim):
        assert len(title.split()) <= 19, title
        top = F._header(fig, title, sub)
        seeds = "16 seeds" if n_new == 16 else f"{n_new} to 16 seeds"
        bot = F._footer(fig, f"stand-in labs on the campaign run's virtual lab, {seeds} per arm, medians; "
                             + TEXT["fig_foot"])
        ax.set_xlabel("Days from the start (the cell is ready on day 60 to 100)")
        ax.set_ylabel(ylab)
        ax.set_xlim(0, 365)
        ax.set_ylim(*ylim)
        fig.subplots_adjust(left=0.10, right=0.74, top=top - 0.02, bottom=bot + 0.13)
        keys = list(ends)
        y0, y1 = ax.get_ylim()
        fr = [(ends[k][0] - y0) / (y1 - y0) for k in keys]
        pos = _spread(fr, 0.02, 0.98, 0.06)
        for k, yf in zip(keys, pos):
            ax.annotate(end[k], (1.0, (ends[k][0] - y0) / (y1 - y0)), xycoords="axes fraction",
                        xytext=(1.02, yf), textcoords="axes fraction", color=ends[k][1], fontsize=F.SMALL_PT,
                        va="center", ha="left", annotation_clip=False)
        layout[name] = F.check_layout(fig)
        fig.savefig(fig_dir / name, dpi=F.DPI, facecolor="white")
        plt.close(fig)

    # 1. best recipe over the first year
    fig, ax = plt.subplots(figsize=(F.W, F.H))
    ends = {}
    for k in ("furn", "furn_w", "cell_random", "cell_old", "cell_new"):
        if k not in A:
            continue
        col, ls, lw = style[k]
        M = np.array([[100 * C.best_at(r, d) for d in grid] for r in A[k].values()])
        med = np.median(M, 0)
        if k == "cell_new":
            ax.fill_between(grid, np.quantile(M, 0.25, 0), np.quantile(M, 0.75, 0), color=col, alpha=0.15, lw=0)
        ax.plot(grid, med, color=col, ls=ls, lw=lw)
        ends[k] = (float(med[-1]), col)
    ax.axhline(95, color=F.LIGHT, lw=1, zorder=0)
    ax.text(5, 96, "within 5 % of the tallest forest", color=F.INK2, fontsize=F.SMALL_PT, va="bottom")
    bn, bo = per["cell_new"]["y1"]["best"]["median"], per["cell_old"]["y1"]["best"]["median"]
    bw = per["furn_w"]["y1"]["best"]["median"]
    e = s["effects"].get("cell_y1", {}).get("best_points") or {}
    verb = ("don't move" if not e or e["lo"] <= 0 <= e["hi"] else "lower" if e["hi"] < 0 else "raise")
    if verb == "don't move":
        title = (f"Optimized picks don't move the cell's best recipe: {100 * bn:.0f} % of the maximum after a year, "
                 f"{100 * bo:.0f} % before")
    else:
        title = (f"Optimized picks {verb} the cell's best recipe to {100 * bn:.0f} % of the maximum after a year, "
                 f"from {100 * bo:.0f} %")
    sub = (f"True height of each lab's recommended recipe, share of the tallest forest possible ({s['H_max_um']:,.0f} "
           f"µm); the furnace with a bubbler: {100 * bw:.0f} %. Band: middle half of the new search's seeds")
    finish(fig, ax, title, sub, "best_recipe_year1.png", ends, "Best recipe, % of maximum", (0, 105))

    # 2. model error on held-out furnace recipes over the first year (median over the seeds that have a model)
    fig, ax = plt.subplots(figsize=(F.W, F.H))
    ends, ymax = {}, 0.0
    for k in ("furn", "furn_w", "cell_random", "cell_old", "cell_new"):
        if k not in A:
            continue
        col, ls, lw = style[k]
        rows = list(A[k].values())
        days = sorted({q["day"] for r in rows for q in r["quality"] if q["day"] <= 366})
        xs, med = [], []
        for d in days:
            v = [100 * (math.exp(q["rmse_logH_furnace"]) - 1) for r in rows for q in r["quality"]
                 if q["day"] == d and q.get("rmse_logH_furnace") is not None]
            if len(v) >= max(1, math.ceil(len(rows) / 2)):
                xs.append(d)
                med.append(float(np.median(v)))
        ax.plot(xs, med, color=col, ls=ls, lw=lw, marker="o" if k == "cell_new" else None, ms=4)
        ends[k] = (med[-1], col)
        ymax = max(ymax, max(med))
    en, eo = per["cell_new"]["y1"]["err_furnace"]["median"], per["cell_old"]["y1"]["err_furnace"]["median"]
    ef = per["furn"]["y1"]["err_furnace"]["median"]
    title = (f"After a year the cell's model misses held-out furnace recipes by {en:.0f} % with optimized picks, "
             f"{eo:.0f} % before")
    sub = (f"Model error on 2,048 held-out recipes a furnace can run (100 × (exp RMSE − 1) of ln height), median "
           f"over seeds with a model; the furnace without water control: {ef:.0f} %")
    finish(fig, ax, title, sub, "model_error_year1.png", ends, "Model error, %", (0, 50 * math.ceil(ymax * 1.04 / 50)))
    return layout


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = summarize()
    (OUT / "summary.json").write_text(json.dumps(s, indent=1, default=float) + "\n")
    (OUT / "tables.md").write_text(tables(s))
    lay = figures(s)
    bad = {k: v for k, v in lay.items() if v}
    print(json.dumps(dict(layout_problems=bad), indent=1))
    return s


if __name__ == "__main__":
    main()

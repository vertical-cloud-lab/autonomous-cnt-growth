#!/usr/bin/env python3
"""Q5: recompute headline numbers of twin/report/README.md and out_engine_fix/orc/tables.md from the committed
ORC rows (twin/report/out_engine_fix/rows_orc/*.json), without calling the repo's summary functions.
Read-only on the repo. Also Q2/Q3 diagnostics: first-crossing versus current value of "within 5 %"."""
import json
import math
from pathlib import Path

import numpy as np

REPO = __import__("pathlib").Path(str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir())))
ROWS = REPO / "twin/report/out_engine_fix/rows_orc"
YEAR = 365.25


def load(arm):
    out = {}
    for p in sorted(ROWS.glob("*.json")):
        r = json.loads(p.read_text())
        if r["arm"] == arm:
            assert r["seed"] not in out, (arm, r["seed"])
            out[r["seed"]] = r
    return out


def value_at(curve, day):
    """Last recommendation on or before `day` (a step function); 0 before the first."""
    v = 0.0
    for d, f in curve:
        if d <= day:
            v = f
        else:
            break
    return v


def first_cross(curve, level):
    for d, f in curve:
        if f >= level:
            return d
    return None


def boot_mean(d, n=10_000, seed=0):
    d = np.asarray(d, float)
    rng = np.random.default_rng(seed)
    bs = d[rng.integers(0, len(d), (n, len(d)))].mean(1)
    return float(d.mean()), float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))


ARMS = {"cell_new": "auto", "cell_old": "auto~list", "cell_random": "auto_random", "cell_sweeps": "auto_ofat",
        "furn": "conv", "furn_w": "conv_w", "furn_bo_new": "conv_bo", "furn_bo_old": "conv_bo~list"}
A = {k: load(a) for k, a in ARMS.items()}
print("seeds per arm:", {k: len(v) for k, v in A.items()})
print("horizons:", {k: sorted({r["horizon_days"] for r in v.values()}) for k, v in A.items()})
print("H_max values in the rows:", sorted({r["H_max_um"] for v in A.values() for r in v.values()}))
print("python/numpy/torch/botorch versions in the rows:",
      sorted({tuple(r["versions"].values()) for v in A.values() for r in v.values()}))
print("keys naming a commit or machine in a row:",
      [k for k in next(iter(A["cell_new"].values())) if k in ("code", "commit", "env", "machine", "cpu")])

print("\n== (1) best recipe (recommended), share of the maximum, median (q25 to q75) ==")
for y in (1, 5, 10):
    d = y * YEAR
    for k in ("cell_new", "cell_old", "cell_random", "cell_sweeps", "furn", "furn_w"):
        rows = A[k]
        if min(r["horizon_days"] for r in rows.values()) < d - 1:
            continue
        v = np.array([100 * value_at(r["best_curve"], d) for _, r in sorted(rows.items())])
        print(f"year {y:2d} (day {d:.2f}) {k:12s} median {np.median(v):5.1f}  IQR {np.quantile(v, .25):5.1f} to "
              f"{np.quantile(v, .75):5.1f}  mean {v.mean():5.1f}  min {v.min():5.1f} max {v.max():5.1f}")
for y in (5, 10):
    d = y * YEAR
    for a, b in (("cell_new", "cell_old"), ("cell_new", "furn_w"), ("cell_old", "furn_w"), ("cell_new", "cell_random")):
        seeds = sorted(set(A[a]) & set(A[b]))
        diff = [100 * value_at(A[a][s]["best_curve"], d) - 100 * value_at(A[b][s]["best_curve"], d) for s in seeds]
        m, lo, hi = boot_mean(diff)
        m2, lo2, hi2 = boot_mean(diff, seed=12345)
        print(f"paired year {y}: {a} - {b}: mean {m:+.1f} [{lo:+.1f}, {hi:+.1f}] (generator seed 0); "
              f"[{lo2:+.1f}, {hi2:+.1f}] (another seed); {sum(x > 0 for x in diff)} of {len(diff)} better")

print("\n== (2) seeds within 5 % of the maximum: first crossing (the published count) against the value held ==")
for k in ("cell_new", "cell_old", "cell_random", "cell_sweeps", "furn", "furn_w"):
    rows = A[k]
    hz = min(r["horizon_days"] for r in rows.values())
    days = []
    still = 0
    share_above = []
    n_last_year = 0
    for s, r in sorted(rows.items()):
        bc = r["best_curve"]
        t = first_cross(bc, 0.95)
        if t is not None and t <= hz:
            days.append(t)
        still += value_at(bc, hz) >= 0.95
        # share of the time after the first crossing that the recommendation is within 5 %
        if t is not None:
            ds = [d for d, _ in bc] + [r["horizon_days"]]
            above = sum((ds[i + 1] - ds[i]) for i, (d, f) in enumerate(bc) if d >= t and f >= 0.95)
            share_above.append(above / max(r["horizon_days"] - t, 1e-9))
        # within 5 % for the whole last year
        last = [f for d, f in bc if d >= hz - YEAR]
        n_last_year += bool(last) and min(last) >= 0.95 and value_at(bc, hz - YEAR) >= 0.95
    print(f"{k:12s} horizon {hz / YEAR:4.1f} y: ever within 5 % (first crossing) {len(days):2d} of {len(rows)}; "
          f"within 5 % at the horizon {still:2d}; within 5 % through the whole last year {n_last_year:2d}; "
          f"first/last crossing day {min(days) if days else None}/{max(days) if days else None}; "
          f"median share of the time after its first crossing that a seed stays within 5 %: "
          f"{np.median(share_above) if share_above else float('nan'):.2f}")
    if k in ("cell_old", "furn_w", "cell_sweeps"):
        for s, r in sorted(rows.items()):
            t = first_cross(r["best_curve"], 0.95)
            if t is not None:
                print(f"      seed {s:2d}: first crossing day {t:8.1f}, value at the horizon "
                      f"{100 * value_at(r['best_curve'], hz):5.1f} %, the row's own hits {r['hits']}")

print("\n== (3) model error on held-out furnace recipes, 100 (exp(RMSE ln(H+1)) - 1), median (q25 to q75) ==")


def q_at(r, day, key):
    for q in r["quality"]:
        if q["day"] == day:
            return q.get(key)
    return None


for y, d in ((1, 365), (5, 1826), (10, 3652)):
    for k in ("cell_new", "cell_old", "cell_random", "furn", "furn_w", "furn_bo_new", "furn_bo_old"):
        rows = A[k]
        if min(r["horizon_days"] for r in rows.values()) < d - 1:
            continue
        for key in ("rmse_logH_furnace", "rmse_logH"):
            raw = [q_at(r, d, key) for _, r in sorted(rows.items())]
            n_none = sum(x is None for x in raw)
            v = np.array([x for x in raw if x is not None])
            e = 100 * (np.exp(v) - 1)
            # two published conventions: median of the percentages (search_fix.py) and the percentage of the median
            # RMSE (compare.py headline_md)
            print(f"year {y:2d} {k:12s} {key:18s} n={len(v)} (missing {n_none}) median of % {np.median(e):7.1f} "
                  f"({np.quantile(e, .25):6.1f} to {np.quantile(e, .75):6.1f}); % of the median RMSE "
                  f"{100 * (math.exp(np.median(v)) - 1):7.1f}; mean of % {e.mean():8.1f}")
for y, d in ((1, 365), (5, 1826), (10, 3652)):
    for key in ("rmse_logH_furnace", "rmse_logH", "cover90_furnace"):
        seeds = sorted(set(A["cell_new"]) & set(A["cell_old"]))
        f = (lambda v: 100 * (math.exp(v) - 1)) if key.startswith("rmse") else (lambda v: v)
        diff = [f(q_at(A["cell_new"][s], d, key)) - f(q_at(A["cell_old"][s], d, key)) for s in seeds]
        m, lo, hi = boot_mean(diff)
        print(f"paired year {y} cell_new - cell_old {key}: {m:+.3f} [{lo:+.3f}, {hi:+.3f}] over {len(diff)} seeds")

print("\n== tested forests in year 2 and year 10 (52-week 'years' of the weekly counters), cell new against old ==")


def count_year(r, key, y):
    cw = r["cum_week"]
    d = np.asarray(cw["day"], float)
    v = np.asarray(cw[key], float)

    def at(day):
        if day <= 0:
            return 0.0
        j = int(np.searchsorted(d, day, side="right")) - 1
        return float(v[j]) if j >= 0 else 0.0
    return at(y * YEAR) - at((y - 1) * YEAR), (d[int(np.searchsorted(d, y * YEAR, side="right")) - 1],
                                                d[int(np.searchsorted(d, (y - 1) * YEAR, side="right")) - 1] if y > 1 else 0)


for y in (2, 10):
    for k in ("cell_new", "cell_old"):
        v = [count_year(r, "tested", y)[0] for _, r in sorted(A[k].items())]
        print(f"year {y} {k}: median tested {np.median(v):.0f}; the window is days "
              f"{count_year(A[k][0], 'tested', y)[1][1]:.0f} to {count_year(A[k][0], 'tested', y)[1][0]:.0f}")
    diff = [count_year(A["cell_new"][s], "tested", y)[0] - count_year(A["cell_old"][s], "tested", y)[0]
            for s in sorted(A["cell_new"])]
    m, lo, hi = boot_mean(diff)
    print(f"paired year {y}: {m:+.0f} [{lo:+.0f}, {hi:+.0f}]")

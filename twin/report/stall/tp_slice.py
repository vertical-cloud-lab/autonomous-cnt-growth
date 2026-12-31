#!/usr/bin/env python3
"""Where the stand-in's tallest forests are, and where the cell's year-one search stopped (issue 72, 2026-12-31).

    python -I twin/report/stall/tp_slice.py <declog folder> --out twin/report/out_stall/tp_slice.json

From the noise-free truth (simulation/campaign/virtual_lab.py) and the year-one decision logs of the cell's optimizer
(``standin_auto_y1_s<seed>``, each pick optimized; pre-release ``engine-search-decision-logs-2026-12-25``):

* the true height along each input through the true optimum u* (the others held at u*), as a share of the tallest,
  and the window of each input that stays within 5 % of it;
* the share of random recipes within 5 % (whole cube, and boxes of half-width 0.05 and 0.1 around u*);
* per seed, the best stripe the campaign tested in year one (nominal stripes of every logged pick), its preheat, and
  the best height reachable by changing only its preheat (a fine scan), with the same for each other input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
import virtual_lab as V  # noqa: E402

TR = V.Truth()
TRUTH_MAX = json.loads((ROOT / "simulation" / "campaign" / "out" / "truth_max.json").read_text())


def H_unit(U):
    """True height (um) at unit-cube stripe inputs U (n, 10)."""
    return np.asarray(TR.targets(V.from_unit(np.atleast_2d(U)))["H"], float)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("declog")
    ap.add_argument("--out", default=str(ROOT / "twin" / "report" / "out_stall" / "tp_slice.json"))
    ap.add_argument("--seeds", default="0-15")
    a = ap.parse_args()
    ustar = np.array(TRUTH_MAX["u_star"] if "u_star" in TRUTH_MAX else TRUTH_MAX["u"], float)
    Hmax = float(TRUTH_MAX.get("H_max_um") or TRUTH_MAX.get("H_max"))
    grid = np.linspace(0, 1, 401)
    slices, windows = {}, {}
    for i, name in enumerate(V.NAMES):
        U = np.repeat(ustar[None], len(grid), 0)
        U[:, i] = grid
        f = H_unit(U) / Hmax
        slices[name] = f.round(5).tolist()
        ok = grid[f >= 0.95]
        windows[name] = [float(ok.min()), float(ok.max())] if len(ok) else None
    lo, hi = V.lows_highs()
    tp_phys = (lo[V.NAMES.index("T_p")] + grid * (hi[V.NAMES.index("T_p")] - lo[V.NAMES.index("T_p")])).round(2)
    r = np.random.default_rng(0)
    share = {}
    for w in (None, 0.1, 0.05):
        U = r.random((100_000, 10)) if w is None else np.clip(ustar + w * (2 * r.random((100_000, 10)) - 1), 0, 1)
        f = H_unit(U) / Hmax
        share["cube" if w is None else f"box_{w}"] = dict(within5=float((f >= 0.95).mean()), max=float(f.max()))
    lo_s, _, hi_s = a.seeds.partition("-")
    seeds = []
    for s in range(int(lo_s), int(hi_s or lo_s) + 1):
        d = Path(a.declog) / f"standin_auto_y1_s{s}"
        picks = []
        for k in sorted(d.glob("d*.npz")):
            with np.load(k, allow_pickle=False) as z:
                picks.append(np.array(z["U_picks"], float))
        U = np.vstack(picks)
        X = V.stripes(V.from_unit(U))                                # (n, 3, 10) physical
        Us = np.stack([V.to_unit(X[:, j]) for j in range(V.N_STRIPES)], 1).reshape(-1, 10)
        f = H_unit(Us) / Hmax
        j = int(np.argmax(f))
        ub = Us[j]
        gain = {}
        for i, name in enumerate(V.NAMES):
            G = np.repeat(ub[None], len(grid), 0)
            G[:, i] = grid
            g = H_unit(G) / Hmax
            gain[name] = dict(best=float(g.max()), at=float(grid[int(np.argmax(g))]))
        seeds.append(dict(seed=s, n_runs=len(U), best_tested=float(f[j]), best_u=ub.round(4).tolist(),
                          T_p=float(ub[V.NAMES.index("T_p")]), only_T_p=gain["T_p"], only_one=gain,
                          share_runs_Tp_over_075=float((U[:, V.NAMES.index("T_p")] >= 0.75).mean())))
        print(s, f"best tested {f[j]:.3f} at T_p {ub[V.NAMES.index('T_p')]:.2f}; changing only T_p -> "
              f"{gain['T_p']['best']:.3f} (T_p {gain['T_p']['at']:.2f})", flush=True)
    out = dict(u_star=ustar.tolist(), H_max_um=Hmax, grid=grid.round(4).tolist(), T_p_C=tp_phys.tolist(),
               slices=slices, windows95=windows, random_share=share, seeds=seeds,
               source="simulation/campaign/virtual_lab.py Truth (noise-free); year-one decision logs of auto")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out) + "\n")
    bt = np.array([x["best_tested"] for x in seeds])
    tp = np.array([x["only_T_p"]["best"] for x in seeds])
    print("windows95", windows)
    print("random share", share)
    print(f"median gain from T_p alone {100 * np.median(tp - bt):+.1f} points; within 5 % then {(tp >= 0.95).sum()} "
          f"of {len(seeds)}")


if __name__ == "__main__":
    main()

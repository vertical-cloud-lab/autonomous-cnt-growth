#!/usr/bin/env python3
"""Post-process a two-way run of coupled.py: temperatures of the coupon, carrier, sled, window and tube against time
from CalculiX's .frd, the gas's heat flow into each wall from OpenFOAM's wallHeatFlux, and the times to settle.

    python options/transient-c/post_c.py tc_load_center [--ref tc_s_pre_center]
Writes out/coupled/<name>.csv (one row per window) and out/coupled/<name>.json (summary).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OPT = HERE.parent
ROOT = OPT.parent
for p in (str(HERE), str(ROOT), str(ROOT / "precice"), str(OPT)):
    if p not in sys.path:
        sys.path.insert(0, p)
import ccx  # noqa: E402
import c_mesh as CM  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
OUT = HERE / "out" / "coupled"


def node_groups(sd: Path) -> dict:
    z = np.load(sd / "nodes.npz")
    ids, xyz = z["ids"], z["xyz"] * 1e3                       # mm
    pos = {int(n): i for i, n in enumerate(ids)}
    g = {}

    def sel(part, cond):
        nn = np.array([n for n in z[f"part_{part}"]])
        P = xyz[[pos[int(n)] for n in nn]]
        return nn[cond(P)]

    ztop = CM.Z_SUB_TOP
    g["coupon_top"] = sel("COUPON", lambda P: P[:, 2] > ztop - 1e-3)
    g["coupon_center"] = sel("COUPON", lambda P: (P[:, 2] > ztop - 1e-3) & (np.hypot(P[:, 0], P[:, 1]) < 2.0))
    g["coupon_all"] = np.array(z["part_COUPON"])
    g["carrier"] = np.array(z["part_CARRIER"])
    g["sled"] = np.array(z["part_SLED"])
    sq, w = CM.SQ_H, CM.SQ_W
    zc, zs = CM.SLOT_ZC, CM.SLOT_Z
    win = lambda P: (np.abs(P[:, 0]) <= CM.SLOT_X / 2 + 1e-3) & (np.abs(P[:, 2] - zc) <= zs / 2 + 1e-3)  # noqa: E731
    g["window_out"] = sel("TUBE", lambda P: win(P) & (np.abs(np.abs(P[:, 1]) - sq) < 1e-3))
    g["window_in"] = sel("TUBE", lambda P: win(P) & (np.abs(np.abs(P[:, 1]) - (sq - w)) < 1e-3))
    g["tube_x0_bottom"] = sel("TUBE", lambda P: (np.abs(P[:, 0]) < 40) & (P[:, 2] < -20))
    g["tube_flat"] = sel("TUBE", lambda P: np.abs(P[:, 0]) < 100)
    return g


def read_heat_flows(fd: Path) -> dict:
    """wallHeatFlux function object: time, patch, total heat (W, positive into the wall from the gas?)."""
    out = {}
    for f in sorted((fd / "postProcessing").rglob("wallHeatFlux.dat")):
        for line in f.read_text().splitlines():
            if line.startswith("#") or not line.strip():
                continue
            parts = line.split()
            try:
                t = float(parts[0])
            except ValueError:
                continue
            patch, q = parts[1], float(parts[4]) if len(parts) > 4 else float(parts[-1])
            out.setdefault(patch, {})[t] = q
    return out


def settle_time(t, v, target, tol):
    """First time after which v stays within tol of target."""
    ok = np.abs(v - target) <= tol
    if not ok[-1]:
        return None
    bad = np.where(~ok)[0]
    if len(bad) == 0:
        return float(t[0])
    i = bad[-1] + 1
    return float(t[i]) if i < len(t) else None


def window_blocks(sd: Path, times: list, mode: str) -> tuple[list[int], dict | None]:
    """The .frd blocks that close a coupling window, and preCICE's iteration counts per window.

    With implicit coupling the CalculiX adapter writes a block at every coupling iteration, the repeated ones included
    (ORC's 3-window steady smoke: 10 blocks for windows of 5, 3 and 2 iterations), so a window's state is its last
    block. Steady mode stamps every block with the same step time, so preCICE's iteration log (the cumulative count at
    the end of each window) says which block closes each window; blocks past the log's last window (a run that stopped
    mid-window) are dropped. Transient modes repeat a window's time on each of its iterations: the last block of each
    run of equal times is the window's. Explicit coupling writes no log and one block a window, all kept."""
    n = len(times)
    log = sd / "precice-Solid-iterations.log"
    win = []
    if log.exists():
        for line in log.read_text().splitlines():
            f = line.split()
            if len(f) >= 4 and all(x.isdigit() for x in f[:4]):
                win.append(tuple(int(x) for x in f[:4]))
    coupling = None
    if win:
        bad = [w[0] for w in win if w[3] == 0]       # windows that reached max_it without converging
        coupling = dict(windows=len(win), iterations=win[-1][1], max_per_window=max(w[2] for w in win),
                        not_converged=len(bad), not_converged_first=bad[:20])
    if mode == "steady":
        if win and n >= win[-1][1]:
            return [w[1] - 1 for w in win], coupling
        return list(range(n)), coupling
    return [i for i in range(n) if i == n - 1 or times[i + 1] != times[i]], coupling


def main(name: str, ref: str | None = None, steady_json: str | None = None):
    run = RUNS / name
    sd = run / "solid"
    info = json.loads((run / "run.json").read_text())
    g = node_groups(sd)
    res = ccx.read_frd(sd / "solid.frd", fields=("NDTEMP",))["NDTEMP"]
    keep, coupling = window_blocks(sd, [t for t, _ in res], info["spec"]["mode"])
    rows = []
    t_prev = None
    k = 0
    for t, vals in (res[i] for i in keep):
        # steady mode repeats the step time each increment: number the windows instead
        k += 1
        tt = t if info["spec"]["mode"] != "steady" else float(k)
        if t_prev is not None and tt <= t_prev:
            tt = t_prev + info["spec"]["window"]
        t_prev = tt
        T = lambda nn: np.array([vals[int(n)][0] for n in nn]) - 273.15  # noqa: E731
        ct = T(g["coupon_top"])
        row = dict(t_s=round(tt, 3), coupon_center_C=float(T(g["coupon_center"]).mean()), coupon_top_mean_C=float(ct.mean()),
                   coupon_top_min_C=float(ct.min()), coupon_top_max_C=float(ct.max()), coupon_spread_K=float(ct.max() - ct.min()),
                   carrier_mean_C=float(T(g["carrier"]).mean()), carrier_min_C=float(T(g["carrier"]).min()),
                   sled_mean_C=float(T(g["sled"]).mean()), sled_min_C=float(T(g["sled"]).min()),
                   window_out_min_C=float(T(g["window_out"]).min()), window_out_max_C=float(T(g["window_out"]).max()),
                   window_in_min_C=float(T(g["window_in"]).min()), window_in_mean_C=float(T(g["window_in"]).mean()),
                   window_dT_through_K=float(T(g["window_in"]).mean() - T(g["window_out"]).mean()),
                   tube_bottom_x0_min_C=float(T(g["tube_x0_bottom"]).min()), tube_flat_mean_C=float(T(g["tube_flat"]).mean()))
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"{name}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({kk: round(v, 4) for kk, v in r.items()})
    t = np.array([r["t_s"] for r in rows])
    cc = np.array([r["coupon_center_C"] for r in rows])
    summ = dict(name=name, mode=info["spec"]["mode"], point=info["spec"]["point"], gas=info["gas_sccm"],
                windows=len(rows), frd_blocks=len(res), coupling=coupling, final=rows[-1], first=rows[0])
    if info["spec"]["mode"] != "steady":
        fin = cc[-1]
        summ["time_within_2K_of_run_end_s"] = settle_time(t, cc, fin, 2.0)
        summ["time_within_5K_of_run_end_s"] = settle_time(t, cc, fin, 5.0)
        summ["time_within_1K_of_run_end_s"] = settle_time(t, cc, fin, 1.0)
        summ["coupon_change_last_60s_K"] = float(cc[-1] - np.interp(t[-1] - 60.0, t, cc))
    if ref:
        rr = json.loads((OUT / f"{ref}.json").read_text())
        target = rr["final"]["coupon_center_C"]
        summ["ref"] = dict(name=ref, coupon_center_C=target)
        summ["time_within_2K_of_ref_s"] = settle_time(t, cc, target, 2.0)
        summ["time_within_5K_of_ref_s"] = settle_time(t, cc, target, 5.0)
    if steady_json:
        sj = json.loads(Path(steady_json).read_text())
        summ["steady_openfoam"] = dict(src=steady_json, coupon_center_C=sj["coupon_top"]["center_C"],
                                       coupon_range_K=sj["coupon_top"]["range_K"])
    q = read_heat_flows(run / "fluid")
    if q:
        summ["gas_heat_flow_W_last"] = {p: v[max(v)] for p, v in q.items()}
        with open(OUT / f"{name}_gasq.csv", "w", newline="") as fh:
            pats = sorted(q)
            ts = sorted(set().union(*[set(v) for v in q.values()]))
            fh.write("t_s," + ",".join(pats) + "\n")
            for tt in ts:
                fh.write(f"{tt}," + ",".join(f"{q[p].get(tt, float('nan')):.5g}" for p in pats) + "\n")
    lc = run / "solid" / "log.ccx"
    summ["launch"] = info.get("launch")
    (OUT / f"{name}.json").write_text(json.dumps(summ, indent=1) + "\n")
    print(json.dumps({kk: summ[kk] for kk in summ if kk not in ("first",)}, indent=None)[:4000])
    return summ


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--ref")
    ap.add_argument("--steady-json")
    a = ap.parse_args()
    main(a.name, a.ref, a.steady_json)

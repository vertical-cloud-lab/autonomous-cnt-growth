#!/usr/bin/env python3
"""Option C: how much the unmeasured furnace wall profile moves the coupon, the gas and the predicted growth.

For each of the four transient points (../cases.py) and each profile of the family (family.py), this runs PR 89's
1D tube model and CRECK march (../../sweep-c/run1d.run_case, imported, not changed) and keeps the 1D wall temperature
for the coupon's radiative offset (below). `analyze.py` then turns the rows into growth (both links), a prior on the
profile's parameters and the spread it gives, for the twin.

Which runs, and why: all 18 (flat half-length a x taper shape) profiles at dT = 0 for every point, because the
window's low-flow and preheat edges hinge on the gas's time at temperature, which a and the taper set; and dT = -10
and +10 K for two profiles only (the modeled one and a = 30 mm cos^2, near MTI's 60 mm uniform zone), because a
channel offset acts like a set point change and adds to the shape's effect (checked on those two).

    nice -n 10 python options/transient-c/profile/sensitivity.py --stop-at 10:20     # writes out/runs.csv (resumable)
"""
from __future__ import annotations

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")          # one BLAS thread: the runner is shared with the transients

import argparse
import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent                    # options/transient-c/profile
TC = HERE.parent
OPT = TC.parent
for p in (str(OPT / "sweep-c"), str(TC), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import common as C  # noqa: E402
import cases as K  # noqa: E402
import family as F  # noqa: E402

OUT = HERE / "out"
R_TUBE_MM = 22.0


def view_weights(x_mm: np.ndarray, edges_mm: np.ndarray, R: float = R_TUBE_MM) -> np.ndarray:
    """Share of a point's isotropic emission, from the tube's axis at x = 0, that lands on each wall ring.

    The wall beyond axial distance u on one side receives (1 - u / sqrt(u^2 + R^2)) / 2 (the solid angle outside the
    cone to that ring's edge), so each ring gets the difference at its two edges."""
    def beyond(u):
        u = np.abs(u)
        return 0.5 * (1.0 - u / np.sqrt(u * u + R * R))
    lo, hi = edges_mm[:-1], edges_mm[1:]
    return np.where(hi <= 0.0, beyond(hi) - beyond(lo),
                    np.where(lo >= 0.0, beyond(lo) - beyond(hi), (0.5 - beyond(lo)) + (0.5 - beyond(hi))))


def t_eff(Tw_K: np.ndarray, w: np.ndarray) -> float:
    """Radiative mean wall temperature the coupon sees (K)."""
    return float((np.sum(w * Tw_K ** 4) / np.sum(w)) ** 0.25)


def one(task: dict) -> dict:
    import c_gas1d as G1
    import run1d as R1
    prof = F.make(task["a_mm"], task["shape"], task["dT"])
    pt = K.POINTS[task["point"]]
    base = G1.furnace_profile
    G1.furnace_profile = prof
    t0 = time.time()
    try:
        X = C.mixture(K.R_A, 0.0, "Ar", 0.0)
        r = G1.solve(pt["Tp_C"], pt["Tf_C"], gas=X, sccm=pt["Q_sccm"])
        w = view_weights(r["x_mm"], r["edges_mm"])
        c = dict(name=f"{task['point']}_{F.label(task['a_mm'], task['shape'], task['dT'])}", Q_sccm=pt["Q_sccm"],
                 r=K.R_A, dil=0.0, inert="Ar", water_ppm=0.0, Tp_C=pt["Tp_C"], Tf_C=pt["Tf_C"])
        row, _ = R1.run_case(c)
    finally:
        G1.furnace_profile = base
    row.update(point=task["point"], a_mm=task["a_mm"], shape=task["shape"], dT=task["dT"],
               T_eff_wall_C=t_eff(r["Tw"], w) - 273.15, seconds=round(time.time() - t0, 1))
    return row


def tasks() -> list[dict]:
    """In order of how much they matter (the runner is shared, so a run may stop early; prior.py's weights favor
    short flat zones, because MTI's own 60 mm uniform zone is far shorter than the model's 200 mm):
    the modeled profile, then a = 30 and 50 mm in each taper shape, then a = 75 mm cos^2, then the channel offset at
    a = 30 mm cos^2, then the long flat zones (a = 125, 150 mm) and the rest."""
    order = [(100.0, "cos2", 0.0), (30.0, "cos2", 0.0), (50.0, "cos2", 0.0), (30.0, "linear", 0.0),
             (30.0, "exp", 0.0), (50.0, "linear", 0.0), (50.0, "exp", 0.0), (75.0, "cos2", 0.0),
             (30.0, "cos2", -10.0), (30.0, "cos2", 10.0), (150.0, "cos2", 0.0), (75.0, "linear", 0.0),
             (75.0, "exp", 0.0), (100.0, "cos2", -10.0), (100.0, "cos2", 10.0), (125.0, "cos2", 0.0),
             (100.0, "linear", 0.0), (100.0, "exp", 0.0), (125.0, "linear", 0.0), (125.0, "exp", 0.0),
             (150.0, "linear", 0.0), (150.0, "exp", 0.0)]
    pri = HERE / "out" / "prior_inputs.json"
    if pri.exists():                                # most probable profiles first, then the channel offsets
        w = {(z["a_mm"], z["shape"]): z["weight"] for z in json.loads(pri.read_text())["zones"]}
        flat = sorted([o for o in order if o[2] == 0.0 and o != (100.0, "cos2", 0.0)], key=lambda o: -w[(o[0], o[1])])
        top = flat[0]
        offs = [(top[0], top[1], -10.0), (top[0], top[1], 10.0), (100.0, "cos2", -10.0), (100.0, "cos2", 10.0)]
        order = [(100.0, "cos2", 0.0)] + flat[:8] + offs + flat[8:]
    # then the channel offset for every other profile, so analyze.py interpolates in dT per profile
    seen = set(order)
    order += [(a, sh, d) for a, sh, _ in list(order) for d in (-10.0, 10.0) if (a, sh, d) not in seen]
    return [dict(point=p, a_mm=a, shape=sh, dT=d) for a, sh, d in order for p in K.POINTS]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--stop-at", default="", help="UTC HH:MM after which no new run starts")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "runs.csv"
    done = set()
    fields = None
    if path.exists():
        rows = list(csv.DictReader(open(path)))
        done = {(r["point"], float(r["a_mm"]), r["shape"], float(r["dT"])) for r in rows}
        fields = next(csv.reader(open(path)))
    todo = [t for t in tasks() if (t["point"], t["a_mm"], t["shape"], t["dT"]) not in done]
    if a.limit:
        todo = todo[:a.limit]
    print(f"{len(done)} done, {len(todo)} to run", flush=True)
    import datetime as _dt
    stop = None
    if a.stop_at:
        hh, mm = map(int, a.stop_at.split(":"))
        now = _dt.datetime.now(_dt.timezone.utc)
        stop = now.replace(hour=hh, minute=mm, second=0, microsecond=0)

    def record(row):
        nonlocal fields
        row = {k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in row.items()}
        new = not path.exists()
        if fields is None:
            fields = list(row.keys())
        with open(path, "a", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
            if new:
                wr.writeheader()
            wr.writerow(row)
        print(f"{row['name']:40s} {float(row['seconds']):6.1f} s  T_eff {float(row['T_eff_wall_C']):7.2f} C  "
              f"above 700 C {float(row['time_above_700C_before_coupon_s']):5.2f} s  tar {100*float(row['cshare_tar']):5.2f} %",
              flush=True)

    if a.workers <= 1:                              # in this process: one process on the shared runner
        for t in todo:
            if stop is not None and _dt.datetime.now(_dt.timezone.utc) >= stop:
                print("stop time reached; rerun to resume", flush=True)
                break
            try:
                record(one(t))
            except Exception as e:  # noqa: BLE001
                print("FAILED", t, repr(e)[:200], flush=True)
        return 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(one, t): t for t in todo}
        for f in as_completed(futs):
            t = futs[f]
            try:
                record(f.result())
            except Exception as e:  # noqa: BLE001
                print("FAILED", t, repr(e)[:200], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

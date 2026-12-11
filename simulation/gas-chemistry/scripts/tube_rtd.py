"""The spread of treatments in the laminar tube, from run 2's parcel tracking (molecular diffusion included).

Run 2 tracked 20,000 C2H4 molecules through its converged tube fields by a Lagrangian random walk with
molecular diffusion (simulation/cfd/tube/exposure.py, checked against the segregated laminar residence-time
distribution and Taylor-Aris dispersion) and gives, per case, percentiles of each molecule's time with the
local gas within 10, 25 and 50 K of the set point (simulation/cfd/tube/out/exposure_<case>-medium.json, the
mesh of profiles.csv). This script turns that spread into composition:

  1. Fit a lognormal to the five percentiles (p05, p10, p50, p90, p95) of the time within 25 K (10 and 50 K
     as brackets) and scale it to mean 1: f = t / mean(t).
  2. A molecule with factor f sees run 2's mixing-cup temperature profile stretched in time by f: plug flow
     at area x f, energy equation off, otherwise reading A of cfd_rerun.py. Its peak temperature is the same
     (run 2: 5th to 50th percentile of the molecules' peak within 2 K at 750 C). The chemistry is run on a
     grid of f and log X is interpolated in log f.
  3. The gas entering the cell is the cup mix of all molecules: the mole fractions averaged over the
     lognormal (Gauss-Hermite, 24 points on the interpolant), against the plug flow at f = 1.
     Weights are equal per inlet molecule; the change in total moles (a few % at 750 C) is ignored.
  4. The substrate zone (0.2 s at the substrate temperature, as in the sweeps) acts on the mixed gas: the
     whole composition vector is averaged (9-point Gauss-Hermite, linear in log f, clamped at the grid
     ends) and then held at the substrate temperature, against the same zone on the f = 1 gas.

Treating each molecule as its own batch reactor is the segregated limit. Radial diffusion also mixes
radicals and products between molecules of different age, which pulls the cup mix toward the plug flow
(f = 1), so for a species that grows faster than linearly with time the cup factor is an upper bound and
the plug flow the lower one.

The 5th and 95th percentile molecules show the spread inside the tube. The centerline reading of
cfd_rerun.py (half the time, no diffusion) is the bound without diffusion.

    python simulation/gas-chemistry/scripts/tube_rtd.py [--workers 4]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import cfd_rerun as R

EXPO = R.REPO / "simulation" / "cfd" / "tube" / "out"
Z = {"p05": -1.6448536, "p10": -1.2815516, "p50": 0.0, "p90": 1.2815516, "p95": 1.6448536}
WINDOWS = ("w25", "w10", "w50")          # nominal first, then the brackets
F_GRID = [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.15, 1.3, 1.5, 1.75, 2.0, 2.5]
KEYS = ["CH4", "C2H2", "C2H6", "C3H6", "C4H4", "C4H6", "C6H6"]
CASES = {"creck": sorted(R.ARAMCO_CASES), "aramco3": ["byuA-1200sccm-750C"], "norinaga": ["byuA-1200sccm-750C"]}


def lognormal(d: dict) -> dict:
    """Least-squares fit of log t against the normal quantiles of the five percentiles."""
    z = np.array([Z[k] for k in Z])
    y = np.log([d[k] for k in Z])
    sigma, mu = np.polyfit(z, y, 1)
    resid = y - (mu + sigma * z)
    return {"mu": float(mu), "sigma": float(sigma), "mean_fit_s": float(math.exp(mu + sigma ** 2 / 2)),
            "mean_parcels_s": float(d["mean"]), "max_abs_resid_log": float(np.abs(resid).max())}


def job(args):
    import geometry as G
    import species as S
    name, c, mech, f = args
    m = R._model(mech)
    feed = dict(R.FEEDS[c["comp"]])
    if "AR" in feed and "AR" not in m.gas.species_names:
        feed["Ar"] = feed.pop("AR")
    s, s1 = c["s_mm"], float(c["s_mm"][-1])
    wf = lambda x: float(np.interp(x, s, c["T_bulk_K"])) - 273.15
    t0 = time.time()
    try:
        tr, (T, X) = m.tube(feed, c["q"], wf, energy=False, s1=s1, T_in_K=float(c["T_bulk_K"][0]),
                            area_m2=G.AREA_M2 * f)
    except Exception as e:
        return {"case": name, "mech": mech, "f": f, "error": str(e).strip().splitlines()[:2]}
    return {"case": name, "mech": mech, "f": f, "X_exit": S.table(m.gas, mech, X, KEYS), "X_full": np.asarray(X).tolist(),
            "cpu_s": time.time() - t0}


def expect(f_grid, x_grid, sigma: float, n: int = 24) -> float:
    """E[X(f)] for log f ~ N(-sigma^2/2, sigma^2), log-log interpolation (linear extrapolation at the ends)."""
    lf, lx = np.log(f_grid), np.log(np.maximum(x_grid, 1e-30))
    xh, wh = np.polynomial.hermite.hermgauss(n)
    q = -sigma ** 2 / 2 + math.sqrt(2) * sigma * xh
    vals = np.interp(q, lf, lx)
    lo, hi = q < lf[0], q > lf[-1]
    vals[lo] = lx[0] + (q[lo] - lf[0]) * (lx[1] - lx[0]) / (lf[1] - lf[0])
    vals[hi] = lx[-1] + (q[hi] - lf[-1]) * (lx[-1] - lx[-2]) / (lf[-1] - lf[-2])
    return float(np.sum(wh * np.exp(vals)) / math.sqrt(math.pi))


def mixed_vector(f_grid, X_rows, sigma: float, n: int = 9):
    """Mean composition vector over the lognormal: linear interpolation in log f, clamped at the grid ends."""
    lf = np.log(f_grid)
    xh, wh = np.polynomial.hermite.hermgauss(n)
    q = np.clip(-sigma ** 2 / 2 + math.sqrt(2) * sigma * xh, lf[0], lf[-1])
    out = np.zeros(X_rows.shape[1])
    for qi, wi in zip(q, wh / math.sqrt(math.pi)):
        i = min(int(np.searchsorted(lf, qi, side="right")) - 1, len(lf) - 2)
        t = (qi - lf[i]) / (lf[i + 1] - lf[i])
        out += wi * ((1 - t) * X_rows[i] + t * X_rows[i + 1])
    return out / out.sum()


def at(f_grid, x_grid, f: float) -> float:
    return float(np.exp(np.interp(math.log(f), np.log(f_grid), np.log(np.maximum(x_grid, 1e-30)))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    R.OUT.mkdir(parents=True, exist_ok=True)
    prof = R.load()
    expo, fits, files = {}, {}, {}
    for name in sorted({n for v in CASES.values() for n in v}):
        p = EXPO / f"exposure_{name}-medium.json"
        expo[name] = json.loads(p.read_text())
        files[name] = {"file": str(p.relative_to(R.REPO)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        fits[name] = {w: lognormal(expo[name][w]) for w in WINDOWS}
    jobs = [(n, prof[n], m, f) for m, names in CASES.items() for n in names for f in F_GRID]
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(job, jobs))
    errors = [r for r in res if "error" in r]
    out_rows, summary = [], {}
    for m, names in CASES.items():
        for n in names:
            rr = sorted([r for r in res if r["case"] == n and r["mech"] == m and "error" not in r], key=lambda r: r["f"])
            if len(rr) < len(F_GRID):
                continue
            fg = np.array([r["f"] for r in rr])
            s = {}
            for w in WINDOWS:
                sig = fits[n][w]["sigma"]
                f05 = math.exp(-sig ** 2 / 2 + sig * Z["p05"])
                f95 = math.exp(-sig ** 2 / 2 + sig * Z["p95"])
                d = {"sigma": sig, "f_p05": f05, "f_p95": f95}
                for k in KEYS:
                    xg = np.array([r["X_exit"][k] for r in rr])
                    x1 = at(fg, xg, 1.0)
                    d[k] = {"plug_ppm": 1e6 * x1, "cup_over_plug": expect(fg, xg, sig) / x1,
                            "p05_over_plug": at(fg, xg, f05) / x1, "p95_over_plug": at(fg, xg, f95) / x1}
                # the substrate zone on the mixed gas against the same zone on the f = 1 gas
                import species as S
                mm = R._model(m)
                Xr = np.array([r["X_full"] for r in rr])
                i1 = int(np.argmin(np.abs(fg - 1.0)))
                ts = R.T_SUB[prof[n]["comp"]] + 273.15
                _, Xc_mix = mm.isothermal(ts, mixed_vector(fg, Xr, sig), 0.2)
                _, Xc_plug = mm.isothermal(ts, Xr[i1] / Xr[i1].sum(), 0.2)
                cm, cp = S.table(mm.gas, m, Xc_mix[-1], KEYS), S.table(mm.gas, m, Xc_plug[-1], KEYS)
                for k in KEYS:
                    d[k]["cat_plug_ppm"] = 1e6 * cp[k]
                    d[k]["cat_cup_over_plug"] = cm[k] / cp[k] if cp[k] > 0 else float("nan")
                s[w] = d
                out_rows.append([n, m, w, f"{sig:.3f}", f"{f05:.3f}", f"{f95:.3f}"]
                                + [f"{d[k]['plug_ppm']:.4g}" for k in KEYS]
                                + [f"{d[k]['cup_over_plug']:.3f}" for k in KEYS]
                                + [f"{d[k]['p05_over_plug']:.3f}" for k in KEYS]
                                + [f"{d[k]['p95_over_plug']:.3f}" for k in KEYS]
                                + [f"{d[k]['cat_cup_over_plug']:.3f}" for k in KEYS])
            summary.setdefault(m, {})[n] = s
    for r in res:
        r.pop("X_full", None)
    out = {"source": files, "fits": fits, "f_grid": F_GRID, "windows": WINDOWS, "summary": summary,
           "grid_results": res, "errors": len(errors), "wall_s": time.time() - t0}
    (R.OUT / "tube_rtd.json").write_text(json.dumps(out, indent=1, default=float))
    with open(R.OUT / "tube_rtd.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case", "mech", "window", "sigma_log", "f_p05", "f_p95"] + [f"{k}_plug_ppm" for k in KEYS]
                   + [f"{k}_cup_over_plug" for k in KEYS] + [f"{k}_p05_over_plug" for k in KEYS]
                   + [f"{k}_p95_over_plug" for k in KEYS] + [f"{k}_substrate_cup_over_plug" for k in KEYS])
        w.writerows(out_rows)
    print(f"{len(res)} runs in {time.time() - t0:.0f} s; errors: {len(errors)}")
    for n, fw in fits.items():
        print(n, "  ".join(f"{w}: sigma {fw[w]['sigma']:.3f} (resid {fw[w]['max_abs_resid_log']:.3f}, "
                           f"mean {fw[w]['mean_fit_s']:.3f}/{fw[w]['mean_parcels_s']:.3f} s)" for w in WINDOWS))
    for m, cs in summary.items():
        for n, s in cs.items():
            for wn in WINDOWS:
                d = s[wn]
                print(f"{m:8s} {n:22s} {wn}: cup " + " ".join(f"{k} {d[k]['cup_over_plug']:.3f}" for k in ("CH4", "C3H6", "C4H6", "C6H6"))
                      + " | p05 " + " ".join(f"{k} {d[k]['p05_over_plug']:.2f}" for k in ("CH4", "C6H6"))
                      + " | p95 " + " ".join(f"{k} {d[k]['p95_over_plug']:.2f}" for k in ("CH4", "C6H6"))
                      + " | substrate " + " ".join(f"{k} {d[k]['cat_cup_over_plug']:.3f}" for k in ("CH4", "C6H6")))


if __name__ == "__main__":
    main()

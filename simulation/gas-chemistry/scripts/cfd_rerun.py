"""Chemistry on run 2's temperature field (simulation/cfd/out/profiles.csv), against this folder's own model.

Run 2 (reactor CFD) models the same gas path (tube inlet to the cell, 750 mm; same frame: tube inlet
at x = -782 mm, heated zone -573.6 to -373.6 mm, end of the path at x = -32 mm) with frozen
composition: version 0 was a 2-D axisymmetric marching model with an assumed wall, version 1.1 a
conjugate axisymmetric OpenFOAM model of gas, quartz and surroundings with MTI's published wall-profile
shape. Its file gives, per case, the wall, centerline and mixing-cup (bulk) gas temperatures along x.
Here each case is run four ways:

  A  bulk        gas temperature imposed = run 2's T_bulk(x) (energy equation off), plug flow at the
                 reacting gas's own velocity. The reading closest to the CFD.
  B  centerline  T_centerline(x) imposed and the centerline velocity (twice the mean, so area / 2):
                 the fastest, least-treated gas. A against B is the radial-nonuniformity spread.
  C  wall        run 2's T_wall(x) as the wall of this folder's plug-flow energy model (Nu 3.66).
  D  own         this folder's nominal wall bracket (MTI chart, profiles.py) at the same flow and
                 setpoint, energy model on: the model the sweeps use.

then the substrate zone (0.2 s at the substrate temperature) as in the sweeps. The file's SHA-256 and
header line go in the output so a later version is a rerun, not a silent change. Run 2's own time
within 50 K of the peak bulk temperature is computed from the same file (t_bulk_from_inlet_s, T_bulk_K)
as a cross-check of the time base.

    python simulation/gas-chemistry/scripts/cfd_rerun.py [--mechs creck aramco3] [--workers 4]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parent.parent
CFD = REPO / "simulation" / "cfd" / "out" / "profiles.csv"
OUT = ROOT / "out" / "cfd_rerun"
X_INLET = -782.0           # run 2's frame: tube inlet; s (this folder) = x - X_INLET
T_SUB = {"byuA": 750.0, "byuB": 750.0, "mit": 650.0, "infil": 900.0}
FEEDS = {"byuA": {"C2H4": 700.0, "H2": 500.0}, "byuB": {"C2H4": 129.0, "H2": 193.0},
         "mit": {"H2": 302.0, "C2H4": 121.0, "AR": 175.0}, "infil": {"AR": 199.5, "C2H4": 189.9}}
ARAMCO_CASES = {"byuA-600sccm-750C", "byuA-1200sccm-750C", "byuA-200sccm-750C", "byuA-1200sccm-900C",
                "byuB-322sccm-750C", "mit-598sccm-650C", "infil-389.4sccm-900C"}


def load(path: Path = CFD) -> dict:
    with open(path) as f:
        lines = [ln for ln in f if not ln.startswith("#") and ln.strip()]
    cases = {}
    for r in csv.DictReader(lines):
        c = cases.setdefault(r["case"], {"comp": r["composition"], "q": float(r["Q_sccm_0C_1atm"]),
                                         "t_set": float(r["T_preheat_set_C"]), "rows": []})
        c["rows"].append(r)
    for c in cases.values():
        rows = c.pop("rows")
        c["s_mm"] = np.array([float(r["x_mm"]) for r in rows]) - X_INLET
        for k in ("T_wall_K", "T_centerline_K", "T_bulk_K", "t_bulk_from_inlet_s", "u_mean_m_s"):
            c[k] = np.array([float(r[k]) for r in rows])
    return cases


def run2_times(c: dict) -> dict:
    """Run 2's bulk-gas time within 50 K of its peak bulk temperature, from its own profile."""
    t, T = c["t_bulk_from_inlet_s"], c["T_bulk_K"]
    tf = np.linspace(t[0], t[-1], 20001)
    Tf = np.interp(tf, t, T)
    hot = Tf >= T.max() - 50.0
    return {"t_bulk_within_50K_s": float(hot.sum() * (tf[1] - tf[0])), "T_bulk_max_K": float(T.max()),
            "t_bulk_total_s": float(t[-1])}


_M = {}


def _model(mech):
    import mechanisms as M
    import pfr
    if mech not in _M:
        _M[mech] = pfr.Model(M.yaml_path(mech))
    return _M[mech]


def run(job: tuple) -> dict:
    import geometry as G
    import pfr
    import profiles as P
    import species as S
    from sweeps import KEYS
    name, c, mech, reading = job
    m = _model(mech)
    feed = dict(FEEDS[c["comp"]])
    if "AR" in feed and "AR" not in m.gas.species_names:
        feed["Ar"] = feed.pop("AR")
    sccm = c["q"]
    s, s1 = c["s_mm"], float(c["s_mm"][-1])
    t0 = time.time()
    try:
        if reading == "A bulk":
            wf = lambda x: float(np.interp(x, s, c["T_bulk_K"])) - 273.15
            tr, (T, X) = m.tube(feed, sccm, wf, energy=False, s1=s1, T_in_K=float(c["T_bulk_K"][0]))
        elif reading == "B centerline":
            wf = lambda x: float(np.interp(x, s, c["T_centerline_K"])) - 273.15
            tr, (T, X) = m.tube(feed, sccm, wf, energy=False, s1=s1, T_in_K=float(c["T_centerline_K"][0]),
                                area_m2=G.AREA_M2 / 2.0)
        elif reading == "C wall":
            wf = lambda x: float(np.interp(x, s, c["T_wall_K"])) - 273.15
            tr, (T, X) = m.tube(feed, sccm, wf, energy=True, nu=3.66, s1=s1)
        else:
            wf = lambda x: P.wall_c(x, c["t_set"], "nominal")
            tr, (T, X) = m.tube(feed, sccm, wf, energy=True, nu=3.66, s1=s1)
        ts, Xs = m.isothermal(T_SUB[c["comp"]] + 273.15, X, 0.2)
    except Exception as e:
        return {"case": name, "mech": mech, "reading": reading, "error": str(e).strip().splitlines()[:3]}
    a = tr.arrays()
    hot = a["T_K"] > c["t_set"] + 273.15 - 50.0
    return {"case": name, "mech": mech, "reading": reading, "comp": c["comp"], "q_sccm": sccm, "t_set_C": c["t_set"],
            "t_sub_C": T_SUB[c["comp"]], "T_gas_max_C": float(a["T_K"].max() - 273.15),
            "t_within_50K_s": float(np.sum(np.diff(a["t_s"])[hot[1:]])), "t_path_s": float(a["t_s"][-1]),
            "X_exit": S.table(m.gas, mech, X, KEYS), "X_cat": S.table(m.gas, mech, Xs[-1], KEYS),
            "track": {"s_mm": a["s_mm"][::4].tolist(), "T_K": a["T_K"][::4].tolist(), "t_s": a["t_s"][::4].tolist()},
            "cpu_s": time.time() - t0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mechs", nargs="*", default=["creck", "aramco3"])
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    cases = load()
    jobs = []
    for mech in a.mechs:
        for name, c in cases.items():
            if mech != "creck" and name not in ARAMCO_CASES:
                continue
            for reading in ("A bulk", "B centerline", "C wall", "D own nominal"):
                if mech != "creck" and reading in ("B centerline", "C wall"):
                    continue
                jobs.append((name, c, mech, reading))
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(run, jobs))
    # run 2's own residence-time numbers for the same cases, from the same file (cross-check of the time base)
    run2 = {name: run2_times(c) for name, c in cases.items()}
    out = {"source": str(CFD.relative_to(REPO)), "sha256": hashlib.sha256(CFD.read_bytes()).hexdigest(),
           "header": open(CFD).readline().strip(), "run2_summary": run2, "results": res, "wall_s": time.time() - t0}
    (OUT / "cfd_rerun.json").write_text(json.dumps(out, indent=1, default=float))
    keys = ["CH4", "C2H2", "C2H6", "C4H4", "C4H6", "C6H6"]
    with open(OUT / "cfd_rerun.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case", "mech", "reading", "t_set_C", "q_sccm", "T_gas_max_C", "t_within_50K_s",
                    "run2_t_bulk_within_50K_s"] + [f"{k}_ppm_cat" for k in keys])
        for r in res:
            if "error" in r:
                w.writerow([r["case"], r["mech"], r["reading"], "error"] + r["error"][:1])
                continue
            w.writerow([r["case"], r["mech"], r["reading"], r["t_set_C"], r["q_sccm"], f"{r['T_gas_max_C']:.1f}",
                        f"{r['t_within_50K_s']:.3f}", f"{run2.get(r['case'], {}).get('t_bulk_within_50K_s', float('nan')):.3f}"]
                       + [f"{1e6 * r['X_cat'][k]:.4g}" for k in keys])
    print(f"{len(res)} runs in {time.time() - t0:.0f} s; errors: {sum('error' in r for r in res)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Time-step and QEq-tolerance convergence for the runner MD (run 8).

1. Prepare a reacting state: Fe65 in C2H4/H2 (the production system, gas placed 2.5 A from the
   particle so that it reacts at once), 1 ps particle equilibration and 10 ps NVT at 1173 K with
   in.reaxff (DT 0.25 fs).
2. From that state, NVE for 2 ps at DT = 0.1, 0.2, 0.25, 0.4, 0.5 fs (QEq tolerance 1e-6), and at
   0.25 fs with tolerances 1e-4, 1e-5 and 1e-8. The drift is the slope of a straight-line fit of
   the total energy against time, in meV per atom per ps; the cost is the wall time per ps.

    python run_convergence.py --lmp LMP --ffield PATH --work /tmp/conv --out out/convergence.json
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ORC = HERE.parent.parent / "orc" / "reaxff-fe-ethylene"
KCAL2MEV = 43.3641043


def thermo(log):
    rows, on = [], False
    for line in Path(log).read_text().splitlines():
        if line.startswith("   Step") or line.strip().startswith("Step "):
            cols = line.split()
            on = True
            continue
        if on:
            if line.startswith("Loop time"):
                on = False
                continue
            try:
                rows.append([float(v) for v in line.split()])
            except ValueError:
                pass
    return cols, np.array(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", required=True)
    ap.add_argument("--ffield", required=True)
    ap.add_argument("--work", default="/tmp/conv")
    ap.add_argument("--out", default=str(HERE / "out" / "convergence.json"))
    ap.add_argument("--prep-ps", type=float, default=10.0)
    ap.add_argument("--py", default="python3")
    a = ap.parse_args()
    w = Path(a.work)
    w.mkdir(parents=True, exist_ok=True)
    ff = str(Path(a.ffield).resolve())
    env = {"OMP_NUM_THREADS": "1", "PATH": "/usr/bin:/bin"}
    if not (w / "data.final").exists():
        subprocess.run([a.py, str(ORC / "build_system.py"), "--radius", "6.0", "--box", "34", "--n-c2h4", "28",
                        "--n-h2", "20", "--gap", "2.5", "--seed", "11", "--out", "data.fe_c2h4"], cwd=w, check=True)
        subprocess.run([a.lmp, "-in", str(ORC / "in.reaxff"), "-var", "FFIELD", ff, "-var", "T", "1173",
                        "-var", "NEQ", "4000", "-var", "NSTEPS", str(int(a.prep_ps * 4000)), "-var", "DUMPEVERY",
                        "4000", "-log", "log.prep", "-screen", "none"], cwd=w, check=True, env=env)
    cases = [(0.1, 1e-6), (0.2, 1e-6), (0.25, 1e-6), (0.4, 1e-6), (0.5, 1e-6),
             (0.25, 1e-4), (0.25, 1e-5), (0.25, 1e-8)]
    res = {"state": "Fe65 + 28 C2H4 + 20 H2 after 10 ps at 1173 K (in.reaxff, 0.25 fs)", "cases": []}
    for dt, tol in cases:
        tag = f"dt{dt}_q{tol:g}"
        t0 = time.time()
        subprocess.run([a.lmp, "-in", str(HERE / "in.nve"), "-var", "FFIELD", ff, "-var", "DATA", "data.final",
                        "-var", "DT", str(dt), "-var", "QTOL", str(tol), "-var", "TIME", "2000",
                        "-log", f"log.{tag}", "-screen", "none"], cwd=w, check=True, env=env)
        wall = time.time() - t0
        cols, d = thermo(w / f"log.{tag}")
        t_ps = d[:, cols.index("Time")] / 1000.0
        et = d[:, cols.index("TotEng")]
        n_atoms = int(Path(w / "data.final").read_text().split("\n")[2].split()[0])
        slope = np.polyfit(t_ps, et, 1)[0] * KCAL2MEV / n_atoms
        resid = et - np.polyval(np.polyfit(t_ps, et, 1), t_ps)
        rec = {"dt_fs": dt, "qeq_tol": tol, "drift_meV_per_atom_ps": float(slope),
               "rms_fluct_meV_per_atom": float(np.std(resid) * KCAL2MEV / n_atoms),
               "T_mean_K": float(np.mean(d[:, cols.index("Temp")])), "wall_s_per_ps": wall / 2.0, "n_atoms": n_atoms}
        res["cases"].append(rec)
        print(rec, flush=True)
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()

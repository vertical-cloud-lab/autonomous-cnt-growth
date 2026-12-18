#!/usr/bin/env python3
"""Run the two-way coupled heat-up: OpenFOAM gas (Fluid) and CalculiX solids (Solid) through preCICE.

    python precice/run_coupled.py heatup_h2ar60 --src h2ar60_950_coarse --spec '{"t_end": 1200, "window": 20}'

Builds <runs>/<name>/solid (precice/solid.py), <runs>/<name>/fluid (precice/fluid.py) and precice-config.xml, then
starts both participants in one container (the m2n socket runs over the loopback). Logs: solid/log.ccx,
fluid/log.fluid, run.json.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "cht"))
import fluid as F  # noqa: E402
import solid as S  # noqa: E402
from case import docker  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))   # cht/case.py's run folder
DEFAULT = dict(gas={"H2": 720, "AR": 480}, sccm=1200.0, T_inlet=315.0, T_set_C=950.0, P=101325.0, T_init=295.15,
               carrier="quartz", coil="bare", bare=False, window=20.0, t_end=1200.0, n_sub=30, nproc=2,
               ramp_C_per_min=100.0, max_it=6, tol_T=1e-3, tol_q=3e-2, explicit=False, rays=2000,
               map_T="nearest-neighbor", map_q="nearest-neighbor", ccx_threads=1)


def amplitude(spec):
    T0, T1 = spec["T_init"], spec["T_set_C"] + 273.15
    t_ramp = (T1 - T0) / (spec["ramp_C_per_min"] / 60.0)
    return [[0.0, T0], [round(t_ramp, 3), T1], [1e5, T1]]


def build(name: str, src: str, spec: dict):
    run = RUNS / name
    run.mkdir(parents=True, exist_ok=True)
    steady = bool(spec.get("steady"))      # steady two-way: pseudo-time windows, the heater at its set point
    amp = None if steady else amplitude(spec)
    sspec = dict(T_set_C=spec["T_set_C"], gas=spec["gas"], carrier=spec["carrier"], coil=spec["coil"],
                 dt=spec["window"], t_end=spec["t_end"], amplitude=amp, T_init=spec["T_init"], steady=steady,
                 out_every=1 if steady else max(1, int(round(60.0 / spec["window"]))))
    sinfo = S.make(name, spec.get("solid_level", "coarse"), spec["bare"], spec.get("variant") or {}, sspec,
                   rays=spec["rays"], vwf_from=spec.get("vwf_from"))
    finfo = F.make_fluid(run, RUNS / src, spec, spec["window"], spec["n_sub"], spec["nproc"],
                         write_every=spec.get("write_every", 60.0))
    F.write_precice(run, spec["window"], spec["t_end"], spec["max_it"], spec["tol_T"], spec["tol_q"],
                    spec["map_T"], spec["map_q"], spec["explicit"])
    finfo["prerun"] = F.prerun(run, spec.get("prerun_iters", 400), max(2, spec["nproc"]))
    info = dict(name=name, src=src, spec=spec, amplitude=amp, solid=sinfo, fluid=finfo)
    (run / "run.json").write_text(json.dumps(info, indent=1) + "\n")
    return run, info


def launch(run: Path, spec: dict, timeout=None):
    np_ = spec["nproc"]
    cmd = ("rm -rf precice-run .precice-run; (cd fluid && decomposePar -force > log.decompose 2>&1); "
           f"(cd solid && export OMP_NUM_THREADS={spec['ccx_threads']} CCX_NPROC_EQUATION_SOLVER={spec['ccx_threads']} "
           "&& exec ccx_preCICE -i solid -precice-participant Solid) > solid/log.ccx 2>&1 & CCX=$!; "
           f"(cd fluid && exec mpirun --oversubscribe -np {np_} buoyantSimpleFoam -parallel) > fluid/log.fluid 2>&1; "
           "RF=$?; wait $CCX; RS=$?; echo fluid=$RF solid=$RS; "
           "cd fluid && reconstructPar > log.reconstruct 2>&1; true")
    t0 = time.time()
    rc = docker(run, cmd, "log.coupled", check=False, timeout=timeout)
    out = dict(returncode=rc, seconds=round(time.time() - t0, 1),
               tail=(run / "log.coupled").read_text().splitlines()[-3:])
    info = json.loads((run / "run.json").read_text())
    info["launch"] = out
    (run / "run.json").write_text(json.dumps(info, indent=1) + "\n")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--src", default=None, help="split multi-region case whose gas mesh to use (or spec['src'])")
    ap.add_argument("--spec", default="{}")
    ap.add_argument("--build-only", action="store_true")
    a = ap.parse_args()
    spec = dict(DEFAULT, **json.loads(a.spec))
    run, info = build(a.name, a.src or spec["src"], spec)
    print(json.dumps({k: info[k] for k in ("amplitude",)}), json.dumps(info["fluid"]), flush=True)
    if not a.build_only:
        print(json.dumps(launch(run, spec)))

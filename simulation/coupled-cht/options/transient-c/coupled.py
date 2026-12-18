#!/usr/bin/env python3
"""Option C, two-way transients through preCICE: OpenFOAM gas (Fluid, buoyantSimpleFoam with the official preCICE
adapter) and CalculiX solids (Solid, ccx_preCICE), as ping J's cold-wall cell (precice/run_coupled.py), on option C's
growth zone (csolid.py for the solids, the gas region of options/c_case.py's split mesh for the gas).

Each coupling window CalculiX advances the solids one increment (transient, or one steady solve in 'steady' mode)
and sends the wall temperatures; OpenFOAM runs n_sub SIMPLE iterations of the gas from the previous window's flow
(the gas holds about 0.1 J/K against the sled's 30 J/K and crosses the 0.5 m domain in seconds, so a quasi-steady
gas per window is a good model of solids that change over tens of seconds) and sends back the conductive heat flux
into each wall. Serial-implicit coupling with IQN-ILS (ping J's settings), or serial-explicit.

Runs (spec 'mode'):
- steady: steady two-way (pseudo-time windows, the furnaces at their set points): the state a transient starts from,
  and the check against the steady OpenFOAM model (steady3d.py);
- load: a cold sled, carrier and coupon (T_load) appear in the hot zone at t = 0 (the x arm's last 220 mm inside the
  furnace body take 15 to 22 s at 10 to 15 mm/s, short against the carrier's heat-up, so they arrive near room
  temperature; transfer.py bounds what that stroke adds), from a steady state (init_from);
- switch: the gas changes from the pre-growth gas to the growth gas at t = 0, from a steady or loaded state;
- heatup: everything at room temperature, the furnaces ramp at ramp_C_per_min to the set point and hold, gas on;
- cool: the furnaces switch off and their channels fall toward the room with time constant tau_cool_s, gas on.

    python options/transient-c/coupled.py tc_load_center --spec '{"point": "center", "mode": "load", ...}'
Logs and results: <CHT_RUNS>/<name>/ (solid/, fluid/, precice-config.xml, run.json).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OPT = HERE.parent
ROOT = OPT.parent
for p in (str(HERE), str(ROOT), str(ROOT / "precice"), str(ROOT / "cht"), str(OPT)):
    if p not in sys.path:
        sys.path.insert(0, p)
import cases as K  # noqa: E402
import csolid as S  # noqa: E402
import fluid as F  # noqa: E402
import props as P  # noqa: E402
from case import docker  # noqa: E402
import c_gas1d as G1  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
GAS_SRC = RUNS / os.environ.get("TC_GAS_SRC", "tc_center_ss")       # split case whose gas mesh (and flow) we use
DEFAULT = dict(point="center", mode="load", gas="pregrowth", window=4.0, t_end=480.0, n_sub=20, nproc=2,
               max_it=4, tol_T=1e-3, tol_q=5e-2, explicit=False, T_load=295.15, init_from=None, reset_parts=None,
               furnace="hold", ramp_C_per_min=20.0, tau_cool_s=2700.0, rays=1000, level="coarse", out_every=1,
               map_T="nearest-neighbor", map_q="nearest-neighbor", ccx_threads=1, write_every=None,
               fluid_init="steady")
PROBES = "((0 0 -0.004) (0 0 0.0) (0 0 0.012) (-0.1 0 0) (0.1 0 0) (0 0.012 -0.004))"


def gas_sccm(point: dict, which: str) -> dict:
    if which == "growth":
        return dict(point["growth_sccm"])
    if which == "pregrowth":
        return dict(point["pregrowth_sccm"])
    if which == "byu_pregrowth":
        return dict(point["byu_style_pregrowth_sccm"])
    if which == "purge":                         # the recipe's cool step: argon 1,000 sccm
        return {"AR": 1000.0}
    raise SystemExit(f"unknown gas {which}")


def end_temperatures(point: dict, gas: dict, sccm: float) -> dict:
    """1D model (c_gas1d) at the point: the gas entering the 3D domain at x = -250 mm and the back-flow at +250 mm."""
    X = {k: v / sccm for k, v in gas.items()}
    r = G1.solve(point["Tp_C"], point["Tf_C"], gas=X, sccm=sccm)
    xe, Tge = r["edges_mm"], r["Tg_edge"]
    return dict(T_inlet=float(np.interp(-250.0, xe, Tge)), T_backflow=float(np.interp(250.0, xe, Tge)),
                wall_m250=float(np.interp(-250.0, r["x_mm"], r["Tw"])), wall_p250=float(np.interp(250.0, r["x_mm"], r["Tw"])))


def last_temperatures(frd: Path) -> tuple[float, dict]:
    """The last NDTEMP block of a CalculiX .frd: (time, {node: T})."""
    import ccx
    res = ccx.read_frd(frd, fields=("NDTEMP",))["NDTEMP"]
    t, vals = res[-1]
    return t, {n: v[0] for n, v in vals.items()}


def write_init(d: Path, temps: dict, reset: dict | None = None) -> str:
    """*INITIAL CONDITIONS from a node->T map; reset: {part: T} overrides those parts' nodes."""
    z = np.load(d / "nodes.npz")
    T = dict(temps)
    for part, Tv in (reset or {}).items():
        for n in z[f"part_{part}"]:
            T[int(n)] = Tv
    with open(d / "init.inp", "w") as fh:
        fh.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\n")
        for n in sorted(T):
            fh.write(f"{n}, {T[n]:.4f}\n")
    return "init.inp"


def _internal(text: str) -> str:
    i = text.index("internalField")
    j = text.index("boundaryField")
    return text[i:j].rstrip() + "\n"


def map_fluid_init(fdir: Path, src: Path, T_scale: float | None = None):
    """Copy a converged gas field (same mesh) into fluid/0: from a steady multi-region case's gas region or from a
    previous coupled run's fluid folder (its latest time)."""
    if (src / "constant" / "gas").is_dir():                     # steady multi-region case
        times = sorted((float(t.name), t) for t in src.iterdir() if re.fullmatch(r"[0-9.]+", t.name) and t.name != "0")
        tdir = times[-1][1] / "gas"
    else:
        times = sorted((float(t.name), t) for t in src.iterdir() if re.fullmatch(r"[0-9.eE+-]+", t.name) and t.name != "0")
        tdir = times[-1][1]
    n = 0
    for fld in ("U", "p", "p_rgh", "T"):
        fs, fn = tdir / fld, fdir / "0" / fld
        if not (fs.exists() and fn.exists()):
            continue
        blk = _internal(fs.read_text())
        if fld == "T" and T_scale is not None and "nonuniform" in blk:
            a, b = blk.index("("), blk.rindex(")")
            v = np.array(blk[a + 1:b].split(), float)
            v = K.T_ROOM_K + T_scale * (v - K.T_ROOM_K)
            blk = blk[:a] + "(\n" + "\n".join(f"{x:.4f}" for x in v) + "\n)\n;\n"
        tn = fn.read_text()
        a = tn.index("internalField")
        b = tn.index("boundaryField")
        fn.write_text(tn[:a] + blk + "\n" + tn[b:])
        n += 1
    return dict(src=str(tdir), fields=n)


def build(name: str, spec: dict):
    run = RUNS / name
    if run.exists():
        shutil.rmtree(run)
    run.mkdir(parents=True)
    point = K.POINTS[spec["point"]]
    gas = gas_sccm(point, spec["gas"])
    sccm = sum(gas.values())
    ends = end_temperatures(point, gas, sccm)
    steady = spec["mode"] == "steady"
    furnace = {"heatup": "ramp", "cool": "cool"}.get(spec["mode"], "hold")
    sspec = dict(T_set_C=point["Tf_C"], dt=spec["window"], t_end=spec["t_end"], steady=steady, furnace=furnace,
                 ramp_C_per_min=spec["ramp_C_per_min"], tau_cool_s=spec["tau_cool_s"],
                 T_init=spec.get("T_init", 1000.0 if spec["mode"] != "heatup" else K.T_ROOM_K),
                 out_every=spec["out_every"], T_ends_K=K.T_ROOM_K)
    sd = run / "solid"
    sd.mkdir()
    init_info = None
    if spec.get("init_from"):
        src = RUNS / spec["init_from"] / "solid" / "solid.frd"
        t_src, temps = last_temperatures(src)
        # nodes.npz is written by make(); write the include afterwards with the node map
        init_info = dict(src=str(src), t_src=t_src)
    sinfo = S.make(name, spec["level"], sspec, rays=spec["rays"], d=sd)
    if init_info:
        sspec["init_file"] = write_init(sd, temps, spec.get("reset_parts"))
        sinfo = S.make(name, spec["level"], sspec, rays=spec["rays"], d=sd)      # rewrite the deck with the include
    fspec = dict(gas=gas, sccm=sccm, P=K.P_ATM, T_inlet=round(ends["T_inlet"], 2), T_backflow=round(ends["T_backflow"], 2),
                 T_init=sspec["T_init"] if spec["mode"] == "heatup" else 900.0, t_end=spec["t_end"])
    finfo = F.make_fluid(run, GAS_SRC, fspec, spec["window"], spec["n_sub"], spec["nproc"],
                         write_every=spec.get("write_every") or max(spec["window"], round(spec["t_end"] / 12, 3)))
    cd = run / "fluid" / "system" / "controlDict"
    txt = cd.read_text()
    txt = re.sub(r"probeLocations\s+\([^;]*\);", f"probeLocations {PROBES};", txt)
    cd.write_text(txt)
    # the gas's enthalpy under-relaxation sets how far n_sub SIMPLE iterations carry it per window. Ping J's 0.5 moves
    # each cell about one local convection-diffusion time (a few ms) per iteration, so 12 iterations advance the gas
    # about 0.05 s per 4 s window while it needs 1 to 2 s to settle after the walls change: the gas then lags the
    # solids by tens of windows (the first load run: 22 K low 4 mm above the coupon at 373 s, with the solids within
    # 7 K). 0.95 moves it about 19 times further per iteration, so 12 iterations cover the gas's own settling time.
    h_relax = spec.get("h_relax", 0.5 if steady else 0.95)
    fv = run / "fluid" / "system" / "fvSolution"
    fvt = fv.read_text()
    fvt, nrep = re.subn(r"(equations\s*\{[^}]*?\bh\s+)[0-9.]+;", rf"\g<1>{h_relax};", fvt)
    if nrep != 1:
        raise SystemExit("could not set the enthalpy relaxation in fvSolution")
    fv.write_text(fvt)
    F.write_precice(run, spec["window"], spec["t_end"], spec["max_it"], spec["tol_T"], spec["tol_q"],
                    spec["map_T"], spec["map_q"], spec["explicit"])
    if spec["mode"] == "heatup" or spec["fluid_init"] == "prerun":
        finfo["prerun"] = F.prerun(run, spec.get("prerun_iters", 300), max(2, spec["nproc"]))
    else:
        src = RUNS / (spec.get("fluid_from") or (spec["init_from"] + "/fluid" if spec.get("init_from") else GAS_SRC.name))
        scale = None
        if not spec.get("fluid_from") and not spec.get("init_from"):
            sp = json.loads((GAS_SRC / "spec.json").read_text())
            scale = (point["Tf_C"] + 273.15 - K.T_ROOM_K) / (sp["T_growth_C"] + 273.15 - K.T_ROOM_K)
        finfo["init"] = map_fluid_init(run / "fluid", src, scale)
    finfo["h_relax"] = h_relax
    info = dict(name=name, spec=spec, point={k: v for k, v in point.items()}, gas_sccm=gas, ends=ends, solid=sinfo,
                fluid=finfo, init=init_info)
    (run / "run.json").write_text(json.dumps(info, indent=1, default=str) + "\n")
    return run, info


def launch(run: Path, spec: dict, timeout=None):
    np_ = spec["nproc"]
    par = f"mpirun --oversubscribe -np {np_} buoyantSimpleFoam -parallel" if np_ > 1 else "buoyantSimpleFoam"
    dec = "(cd fluid && decomposePar -force > log.decompose 2>&1); " if np_ > 1 else ""
    rec = "cd fluid && reconstructPar > log.reconstruct 2>&1; true" if np_ > 1 else "true"
    cmd = ("rm -rf precice-run .precice-run; " + dec +
           f"(cd solid && export OMP_NUM_THREADS={spec['ccx_threads']} CCX_NPROC_EQUATION_SOLVER={spec['ccx_threads']} "
           "&& exec ccx_preCICE -i solid -precice-participant Solid) > solid/log.ccx 2>&1 & CCX=$!; "
           f"(cd fluid && exec {par}) > fluid/log.fluid 2>&1; "
           "RF=$?; wait $CCX; RS=$?; echo fluid=$RF solid=$RS; " + rec)
    t0 = time.time()
    rc = docker(run, cmd, "log.coupled", check=False, timeout=timeout)
    out = dict(returncode=rc, seconds=round(time.time() - t0, 1),
               tail=(run / "log.coupled").read_text().splitlines()[-3:])
    info = json.loads((run / "run.json").read_text())
    info["launch"] = out
    (run / "run.json").write_text(json.dumps(info, indent=1, default=str) + "\n")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--spec", default="{}")
    ap.add_argument("--build-only", action="store_true")
    a = ap.parse_args()
    spec = dict(DEFAULT, **json.loads(a.spec))
    run, info = build(a.name, spec)
    print(json.dumps(dict(ends=info["ends"], gas=info["gas_sccm"], iface=info["solid"]["interface_faces"],
                          fluid={k: v for k, v in info["fluid"].items() if k != "interface_patches"})), flush=True)
    if not a.build_only:
        print(json.dumps(launch(run, spec)), flush=True)

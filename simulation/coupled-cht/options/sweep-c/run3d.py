#!/usr/bin/env python3
"""Option C sweep, 3D part: the growth zone's OpenFOAM case (options/c_case.py, unchanged physics) at a subset of the
sweep's settings, for what the 1D tube model cannot give: the coupon's temperature and spread, its +-5 K zone, the
window's temperatures and stress, and the slots' heat loss.

Each case:
1. runs the 1D tube model (options/c_gas1d.py) at the case's flow, mixture and set points, for the 3D domain's inlet
   (x = -250 mm) and back-flow (x = +250 mm) temperatures;
2. writes the OpenFOAM case with c_case.write_case (the case's mixture properties from Cantera, its mass flow, the
   growth furnace's set point on every outside patch);
3. starts from a converged case's fields when one is named (`init_from`), with the solids' and gas's temperatures
   scaled about the room temperature by the ratio of the set points (the shape of the field carries over, its level
   follows the furnace); otherwise from a uniform field as c_case.py does;
4. runs chtMultiRegionSimpleFoam, then c_post.summarize (coupon map, zones, window, gas, heat flows, convergence) and
   c_window_stress (CalculiX) with their outputs redirected to out/3d/; if the coupon probes still moved more than
   0.05 K over the last 200 iterations, it runs 1,000 more and post-processes again.

    python options/sweep-c/run3d.py doe/c3d_runner.csv            # all rows, in order
    python options/sweep-c/run3d.py doe/c3d_runner.csv --only 0 3  # some rows
Environment as c_case.py: CHT_RUNS (scratch), CHT_NP (MPI ranks, 3 on the 4-core runner), CHT_IMAGE.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402  (puts coupled-cht, cht/ and options/ on the path)

os.environ.setdefault("CHT_RUNS", "/home/runner/work/cht-runs")
import c_case as CC  # noqa: E402
import c_gas1d as G1  # noqa: E402
import c_post as CP  # noqa: E402
from case import docker  # noqa: E402
from post import latest_time  # noqa: E402

OUT3 = C.OUT / "3d"
T_ROOM = 295.15
# What the ORC job scripts (orc/c3d.sbatch, transient-c/orc/tc.sbatch's prep) write into the case folder before this
# script starts: the spec, the environment lock, the provenance record and the open stdout and stderr. A fresh start
# clears everything else (found in the ORC smoke test, 2026-12-18: clearing the whole folder lost all of these).
KEEP_FRESH = {".prov", "PROVENANCE.json", "orc_spec.json", "env_lock.txt", "run3d.out", "run3d.err", "steady3d.out",
              "steady3d.err"}


def clear_case(case: Path) -> None:
    for p in case.iterdir():
        if p.name in KEEP_FRESH or p.name.startswith("env_lock-"):
            continue
        if p.is_dir() and not p.is_symlink():
            shutil.rmtree(p)
        else:
            p.unlink()


def row_case(row: dict) -> dict:
    return dict(name=row["name"], Q_sccm=float(row["Q_sccm"]), r=float(row["r"]), dil=float(row["dil"]),
                inert=row["inert"], water_ppm=float(row.get("water_ppm") or 0.0), Tp_C=C.tp_value(row["Tp_C"]),
                Tf_C=float(row["Tf_C"]), iters=int(row.get("iters") or 2000), init_from=row.get("init_from") or "",
                mesh=row.get("mesh") or "c_coarse")


def read_rows(path: Path) -> list[dict]:
    """A CSV design (doe/*.csv) or a JSON-lines case list (orc/specs/*.jsonl)."""
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    return list(csv.DictReader(open(path)))


def write_gas1d(c: dict, path: Path) -> dict:
    X = C.mixture(c["r"], c["dil"], c["inert"], c["water_ppm"])
    r = G1.solve(c["Tp_C"], c["Tf_C"], gas=X, sccm=c["Q_sccm"])
    rows = np.column_stack([r["x_mm"], r["Tch"] - 273.15, r["inside"].astype(int), r["Tw"] - 273.15,
                            r["Tg"] - 273.15, 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])])
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savetxt(path, rows, delimiter=",", fmt="%.4f",
               header="x_mm,channel_C,inside_furnace,wall_C,gas_C,time_from_inlet_s", comments="")
    return X


_INT = re.compile(r"internalField\s+uniform[^;]*;")


def _internal_block(text: str) -> str:
    i = text.index("internalField")
    j = text.index(";", i)
    return text[i:j + 1]


def _scale_block(block: str, k: float) -> str:
    """Scale a scalar internalField about the room temperature: T' = T_room + k (T - T_room)."""
    if "nonuniform" not in block:
        v = float(block.split("uniform")[1].strip(" ;\n"))
        return f"internalField uniform {T_ROOM + k * (v - T_ROOM):.4f};"
    a = block.index("(")
    b = block.rindex(")")
    vals = np.array(block[a + 1:b].split(), float)
    vals = T_ROOM + k * (vals - T_ROOM)
    head = block[:a]
    return head + "(\n" + "\n".join(f"{v:.4f}" for v in vals) + "\n)\n;"


def map_init(case: Path, src: Path, k: float, regions: list[str]):
    """Copy the converged source case's internal fields into this case's 0/ (same mesh), T scaled by k."""
    t = latest_time(src)
    for r in regions:
        names = ["T"] + (["U", "p", "p_rgh"] if r == CC.FLUID else [])
        for f in names:
            sf, df = src / t / r / f, case / "0" / r / f
            if not sf.exists() or not df.exists():
                continue
            block = _internal_block(sf.read_text())
            if f == "T" and abs(k - 1.0) > 1e-9:
                block = _scale_block(block, k)
            dtext = df.read_text()
            if _INT.search(dtext) is None:
                continue
            df.write_text(_INT.sub(lambda _m: block, dtext, count=1))


def solve(case: Path, spec: dict, start_iter: int, end_iter: int) -> int:
    ctrl = case / "system" / "controlDict"
    s = ctrl.read_text()
    s = re.sub(r"endTime\s+[0-9.]+;", f"endTime {end_iter};", s, count=1)
    ctrl.write_text(s)
    if CC.NP == 1:   # OpenFOAM refuses -parallel on one process: run serial in the case folder
        return docker(case, "chtMultiRegionSimpleFoam", f"log.solve_{start_iter}", check=False)
    rc = docker(case, f"mpirun --oversubscribe -np {CC.NP} chtMultiRegionSimpleFoam -parallel",
                f"log.solve_{start_iter}", check=False)
    wi = int(spec["writeInterval"])
    times = ",".join(str(x) for x in (end_iter - wi, end_iter) if x > 0)
    docker(case, f"reconstructPar -allRegions -time '{times}'", f"log.reconstruct_{end_iter}", check=False)
    return rc


def post(name: str) -> dict:
    CP.OUT = OUT3
    s = CP.summarize(name)
    try:
        import c_window_stress as WS
        WS.OUT = OUT3
        WS.main(name)
        s["window_stress"] = json.loads((OUT3 / f"{name}_window_stress.json").read_text())
    except Exception as e:  # noqa: BLE001  (the stress is reported missing, not fatal to the thermal result)
        s["window_stress"] = dict(error=str(e)[:300])
    return s


def run_case(c: dict, fresh: bool = True) -> dict:
    name = c["name"]
    case = CC.RUNS / name
    if fresh and case.exists():
        clear_case(case)
    case.mkdir(parents=True, exist_ok=True)
    g1 = OUT3 / "gas1d" / f"{name}.csv"
    X = write_gas1d(c, g1)
    spec = dict(CC.SPEC)
    spec.update(name=name, mesh=c.get("mesh", "c_coarse"), preheat="off" if c["Tp_C"] is None else f"{c['Tp_C']:.0f}",
                T_growth_C=c["Tf_C"], gas={k: v * c["Q_sccm"] for k, v in X.items()}, sccm=c["Q_sccm"],
                iters=c["iters"], gas1d_csv=str(g1), init_T=round(1000.0 * (c["Tf_C"] + 273.15) / 1023.15, 2),   # c_case.py's 1000 K at 750 C
                sweep_case={k: v for k, v in c.items() if k not in ("name",)})
    t0 = time.time()
    if not (case / "mesh_setup.json").exists():
        CC.setup_mesh(case, spec["mesh"])
    regions = json.loads((case / "mesh_setup.json").read_text())["regions"]
    spec = CC.write_case(case, spec, regions)
    if c.get("init_from"):
        src = CC.RUNS / c["init_from"]
        sspec = json.loads((src / "spec.json").read_text())
        k = (c["Tf_C"] + 273.15 - T_ROOM) / (sspec["T_growth_C"] + 273.15 - T_ROOM)
        map_init(case, src, k, regions)
        spec["init_from"] = dict(case=c["init_from"], T_scale=round(k, 5))
    (case / "spec.json").write_text(json.dumps(spec, indent=1))
    if CC.NP > 1:
        docker(case, "decomposePar -allRegions -force", "log.decompose")
    t1 = time.time()
    rc = solve(case, spec, 0, int(spec["iters"]))
    s = post(name)
    extra = 0
    conv = s.get("convergence", {}).get("coupon_change_last_200_it_K", [9.9])
    while max(abs(v) for v in conv) > 0.05 and extra < 2000:
        n0 = int(spec["iters"]) + extra
        rc = solve(case, spec, n0, n0 + 1000)
        extra += 1000
        s = post(name)
        conv = s.get("convergence", {}).get("coupon_change_last_200_it_K", [9.9])
    s["timing"] = dict(setup_s=round(t1 - t0, 1), solve_and_post_s=round(time.time() - t1, 1),
                       iterations=int(spec["iters"]) + extra, returncode=rc)
    s["sweep_case"] = {k: v for k, v in c.items()}
    (OUT3 / f"{name}.json").write_text(json.dumps(s, indent=1) + "\n")
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("design", help="CSV with name, Q_sccm, r, dil, inert, water_ppm, Tp_C, Tf_C, iters, init_from")
    ap.add_argument("--only", nargs="*", type=int)
    ap.add_argument("--row", type=int, help="one row (a Slurm array task's index)")
    ap.add_argument("--keep", action="store_true", help="keep an existing case folder (continue)")
    a = ap.parse_args()
    OUT3.mkdir(parents=True, exist_ok=True)
    rows = read_rows(C.HERE / a.design if not Path(a.design).is_absolute() else Path(a.design))
    if a.row is not None:
        a.only = [a.row]
    for i, row in enumerate(rows):
        if a.only and i not in a.only:
            continue
        c = row_case(row)
        if (OUT3 / f"{c['name']}.json").exists() and not a.only:
            print("done already", c["name"], flush=True)
            continue
        t = time.time()
        s = run_case(c, fresh=not a.keep)
        ct = s["coupon_top"]
        print(json.dumps(dict(name=c["name"], center_C=ct["center_C"], range_K=ct["range_K"],
                              below_setpoint_K=ct["offset_from_setpoint_K"], zone=s.get("uniform_zone_coupon"),
                              conv=s.get("convergence", {}).get("coupon_change_last_200_it_K"),
                              iters=s["timing"]["iterations"], minutes=round((time.time() - t) / 60, 1))),
              flush=True)


if __name__ == "__main__":
    main()

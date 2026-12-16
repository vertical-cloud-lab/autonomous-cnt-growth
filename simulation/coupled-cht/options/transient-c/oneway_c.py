#!/usr/bin/env python3
"""Option C, the same solid transient without two-way coupling: what the preCICE runs add.

Takes the CalculiX deck of a built two-way run (coupled.py, <CHT_RUNS>/<src>/solid/) and runs it in CalculiX alone,
with the gas either
- 'radiation': removed (the wetted faces exchange radiation only; the gas's heat flux is zero), or
- 'frozen': frozen at a steady state: each wetted face sees the gas temperature of the nearest gas cell of a steady
  two-way run (--gas-from, its last OpenFOAM field) through a fixed film coefficient h = Nu k / D_h (laminar duct,
  Nu = 4, D_h = 24 mm for the gap around the sled, k of the run's gas at the film temperature from Cantera). The
  gas does not respond to the cold carrier: this is the one-way model.

    python options/transient-c/oneway_c.py tc_load_center --mode radiation
    python options/transient-c/oneway_c.py tc_load_center --mode frozen --gas-from tc_s_pre_center
Results go to <CHT_RUNS>/<src>_ow_<mode>/solid/ (post_c.py reads them like a two-way run).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OPT = HERE.parent
ROOT = OPT.parent
for p in (str(HERE), str(ROOT), str(ROOT / "precice"), str(ROOT / "cht"), str(OPT)):
    if p not in sys.path:
        sys.path.insert(0, p)
import ccx  # noqa: E402
from case import docker  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
NU, DH = 4.0, 0.024


def read_internal(path: Path, vector=False):
    txt = path.read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<(scalar|vector)>\s*\n?(\d+)\s*\n?\(", txt)
    if not m:
        u = re.search(r"internalField\s+uniform\s+([^;]+);", txt)
        raise SystemExit(f"{path}: uniform field {u.group(1) if u else '?'}")
    n = int(m.group(2))
    body = txt[m.end():]
    if vector:
        vals = re.findall(r"\(([^()]+)\)", body[: body.find("\n)\n") + 3])[:n]
        return np.array([[float(x) for x in v.split()] for v in vals])
    return np.array([float(x) for x in body[: body.find("\n)")].split()[:n]])


def frozen_gas(src: Path):
    """Cell centres and T of the last written time of a two-way run's gas (reconstructed)."""
    fd = src / "fluid"
    times = sorted((p for p in fd.iterdir() if re.fullmatch(r"[0-9.e+-]+", p.name) and p.name != "0"),
                   key=lambda p: float(p.name))
    last = times[-1]
    if not (last / "C").exists():
        docker(src, f"cd fluid && postProcess -func writeCellCentres -time {last.name} > log.cellcentres 2>&1",
               "log.cellcentres_outer", check=True, timeout=1800)
    return read_internal(last / "C", vector=True), read_internal(last / "T"), last.name


def k_gas(gas_sccm: dict, T: float) -> float:
    import cantera as ct
    g = ct.Solution("gri30.yaml")
    tot = sum(gas_sccm.values())
    g.TPX = T, 101325.0, {k: v / tot for k, v in gas_sccm.items()}
    g.transport_model = "mixture-averaged"
    return float(g.thermal_conductivity)


def main(src: str, mode: str, gas_from: str | None):
    s = RUNS / src
    info = json.loads((s / "run.json").read_text())
    name = f"{src}_ow_{mode}"
    out = RUNS / name
    if out.exists():
        shutil.rmtree(out)
    sd = out / "solid"
    sd.mkdir(parents=True)
    for f in (s / "solid").iterdir():
        if f.name == "cavity.vwf":
            os.link(f, sd / f.name)
        elif f.suffix in (".inp", ".msh", ".npz", ".json") and f.name != "solid.inp":
            shutil.copy2(f, sd / f.name)
    deck = (s / "solid" / "solid.inp").read_text().splitlines()
    # drop the coupling's *DFLUX block
    keep, skip = [], False
    for line in deck:
        if line.startswith("*DFLUX"):
            skip = True
            continue
        if skip and line.startswith("*"):
            skip = False
        if not skip:
            keep.append(line)
    extra = dict(mode=mode)
    if mode == "frozen":
        C, Tg, t_g = frozen_gas(RUNS / gas_from)
        fz = np.load(s / "solid" / "faces.npz", allow_pickle=True)
        cen = fz["verts"][fz["faces"]].mean(axis=1)
        scale = 1e-3 if np.abs(cen).max() > 5.0 else 1.0          # faces in mm or m
        from scipy.spatial import cKDTree
        d, i = cKDTree(C).query(cen * scale)
        Tf = Tg[i]
        gas = info["gas_sccm"]
        k_film = k_gas(gas, float(np.median(Tf)))
        h = NU * k_film / DH
        block = ["*FILM"] + [f"{int(e)}, F{int(f)}, {T:.3f}, {h:.5g}" for e, f, T in zip(fz["eid"], fz["face"], Tf)]
        idx = max(j for j, l in enumerate(keep) if l.startswith("*NODE FILE"))
        keep[idx:idx] = block
        extra.update(gas_from=gas_from, gas_time=t_g, h_W_m2K=round(h, 2), k_W_mK=round(k_film, 4),
                     gas_T_at_faces_C=[round(float(np.min(Tf)) - 273.15, 1), round(float(np.median(Tf)) - 273.15, 1),
                                       round(float(np.max(Tf)) - 273.15, 1)],
                     nearest_cell_mm=[round(float(np.median(d)) * 1e3, 2), round(float(np.max(d)) * 1e3, 2)])
    (sd / "solid.inp").write_text("\n".join(keep) + "\n")
    # the cavity's view factors were written for the adapter's CalculiX 2.20 (the host and the image's plain ccx are
    # 2.21 and refuse them), so run ccx_preCICE without a participant: plain CalculiX 2.20
    import time
    t0 = time.time()
    rc = docker(out, "cd solid && export OMP_NUM_THREADS=1 CCX_NPROC_EQUATION_SOLVER=1 && ccx_preCICE -i solid "
                "> solid.log 2>&1", "log.oneway", check=False, timeout=7200)
    txt = (sd / "solid.log").read_text(errors="replace")
    if rc or "*ERROR" in txt:
        raise SystemExit(f"ccx_preCICE failed ({rc}):\n" + "\n".join(l for l in txt.splitlines() if "ERROR" in l)[:2000])
    r = dict(seconds=round(time.time() - t0, 1), log=str(sd / "solid.log"), returncode=rc)
    shutil.copy2(s / "run.json", out / "run.json")
    j = json.loads((out / "run.json").read_text())
    j["oneway"] = dict(extra, ccx=r, source=src)
    (out / "run.json").write_text(json.dumps(j, indent=1, default=str) + "\n")
    print(json.dumps(j["oneway"]))
    return name


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--mode", choices=["radiation", "frozen"], default="radiation")
    ap.add_argument("--gas-from")
    a = ap.parse_args()
    main(a.src, a.mode, a.gas_from)

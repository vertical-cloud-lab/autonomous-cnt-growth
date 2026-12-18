#!/usr/bin/env python3
"""One-way map: the OpenFOAM CHT case's solid temperatures onto the CalculiX solid mesh's viewport nodes, so the
viewport stress can be computed from a field that never saw the solid solver (the usual one-way workflow: CFD with
solids first, then FEA on its temperatures).

    python stress/oneway_map.py h2ar60_950_coarse --mesh <runs>/<coupled run>/solid/all.msh

Regions to parts: glass -> VP_GLASS, kovar -> VP_KOVAR, steel -> VP_FLANGE. Each CalculiX node takes a linear
interpolation of its region's cell centers and boundary face centers (scipy LinearNDInterpolator), else the nearest of
them. Writes out/stress/fields/<case>_oneway.npz (ids, T in K, source) for stress/viewport_stress.py --field.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "cht"))
sys.path.insert(0, str(ROOT / "precice"))
from case import RUNS, docker, read_boundary  # noqa: E402
from post import _parse_list, latest_time, patch_geom, read_field  # noqa: E402
from post_coupled import read_mesh  # noqa: E402

PAIRS = {"VP_GLASS": "glass", "VP_KOVAR": "kovar", "VP_FLANGE": "steel"}


def region_points(case: Path, t: str, region: str):
    cfile = case / t / region / "C"
    if not cfile.exists():
        docker(case, f"postProcess -func writeCellCentres -region {region} -time {t}", f"log.cc_{region}")
    txt = cfile.read_text()
    C = _parse_list(txt, txt.index("internalField"), vec=True) * 1e3          # m -> mm
    mesh = case / "constant" / region / "polyMesh"
    Ti, bf = read_field(case / t / region / "T", len(C))
    pts, vals = [C], [Ti]
    for patch, v in bf.items():
        if patch not in read_boundary(mesh):
            continue
        fc = patch_geom(mesh, patch)[0] * 1e3
        vv = np.full(len(fc), v) if np.isscalar(v) else np.asarray(v)
        if len(vv) == len(fc):
            pts.append(fc)
            vals.append(vv)
    return np.vstack(pts), np.concatenate(vals)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--mesh", required=True, help="the CalculiX solid mesh (all.msh)")
    ap.add_argument("--time", default=None)
    a = ap.parse_args()
    case = RUNS / a.case
    t = a.time or latest_time(case)
    xyz, parts = read_mesh(Path(a.mesh))
    ids, T, info = [], [], {}
    for part, region in PAIRS.items():
        P, V = region_points(case, t, region)
        lin, near = LinearNDInterpolator(P, V), NearestNDInterpolator(P, V)
        ns = parts[part]
        q = np.array([xyz[n] for n in ns])
        v = lin(q)
        miss = np.isnan(v)
        v[miss] = near(q[miss])
        ids += ns
        T += list(v)
        info[part] = dict(region=region, nodes=len(ns), linear=int((~miss).sum()), nearest=int(miss.sum()),
                          source_points=len(P), T_C=[round(float(v.min()) - 273.15, 2), round(float(v.max()) - 273.15, 2)])
    out = ROOT / "out" / "stress" / "fields"
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"{a.case}_oneway.npz"
    np.savez_compressed(f, ids=np.array(ids), T=np.array(T), source=f"OpenFOAM CHT case {a.case}, time {t}")
    (out / f"{a.case}_oneway.json").write_text(json.dumps(dict(case=a.case, time=t, mesh=Path(a.mesh).name,
                                                               parts=info), indent=1) + "\n")
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Run option C's coupled heat-flow model (simulation/coupled-cht/options/c_case.py, unchanged physics) on each
candidate growth section's mesh (ts_mesh.py), at settings inside PR 89's operating window, and summarize the coupon,
the window behind the slot, the gas and the heat flows (issue 84, tube-section study).

Each case: the 1D tube model (options/c_gas1d.py) at the case's flow, mixture and set points gives the 3D domain's
inlet (x = -250 mm) and back-flow (x = +250 mm) temperatures; c_case.write_case writes the OpenFOAM case (its mesh
and 1D file read from this folder); chtMultiRegionSimpleFoam runs 3,000 iterations from a uniform 1,000 K start on
3 processes; then this script's summary (c_post's coupon and gas methods, a window summary for any wall shape).

    python ts_case.py round_slots [--Tf 750 --Q 1500 --Tp off --iters 3000]
Environment as c_case.py: CHT_RUNS (scratch), CHT_NP (MPI ranks), CHT_IMAGE (solver image).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
OPT = REPO / "simulation" / "coupled-cht" / "options"
for p in (str(OPT.parent), str(OPT.parent / "cht"), str(OPT)):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("CHT_RUNS", "/home/runner/work/cht-runs")
import c_case as CC  # noqa: E402
import c_gas1d as G1  # noqa: E402
import c_post as CPo  # noqa: E402
from case import docker  # noqa: E402
from post import _parse_list, grid_map, latest_time, n_cells, patch_geom, read_field, uniform_zone, wallheat, probe_history  # noqa: E402

OUT = HERE / "out"
CC.HERE = HERE                       # c_case reads out/mesh/<mesh>/ and out/c_gas1d_<tag>.csv from this folder


def case_name(section, Tf, Q, Tp, r):
    tp = "off" if Tp is None else f"{Tp:.0f}"
    return f"ts_{section}_Tf{Tf:.0f}_Q{Q:.0f}_r{r:g}_p{tp}"


def gas_mix(Q, r):
    """C2H4 and H2 at ratio r (BYU recipe A: 700:500 = 1.4), sccm by species."""
    c2h4 = Q * r / (1 + r)
    return {"H2": round(Q - c2h4, 3), "C2H4": round(c2h4, 3)}


def gas1d(name, gas, Q, Tp, Tf):
    G1.GAS, G1.SCCM = dict(gas), float(Q)
    r = G1.solve(Tp, Tf)
    rows = np.column_stack([r["x_mm"], r["Tch"] - 273.15, r["inside"].astype(int), r["Tw"] - 273.15,
                            r["Tg"] - 273.15, 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])])
    OUT.mkdir(parents=True, exist_ok=True)
    np.savetxt(OUT / f"c_gas1d_{name}.csv", rows, delimiter=",", fmt="%.4f",
               header="x_mm,channel_C,inside_furnace,wall_C,gas_C,time_from_inlet_s", comments="")
    return name


def window(case: Path, t: str):
    """The +y side wall around the slot, for any wall shape: outer faces (slot, flat_out) and inner faces
    (tube_to_gas facing the bore) with |x| < 35 mm and |z| < 22 mm on the +y side; (x, z, T) in m and K."""
    mesh = case / "constant" / "tube" / "polyMesh"
    _, bf = read_field(case / t / "tube" / "T", n_cells(mesh))
    po, pi, out = [], [], {}
    for p in ("slot", "flat_out", "tube_to_gas"):
        try:
            c, n, a = patch_geom(mesh, p)
        except KeyError:   # the slot-free tube (the end-on view's gas field) has no slot and no flat
            continue
        v = bf[p]
        v = np.full(len(a), v) if np.isscalar(v) else v
        sel = (c[:, 1] > 0.010) & (np.abs(c[:, 0]) < 0.035) & (np.abs(c[:, 2]) < 0.022)
        if p == "tube_to_gas":
            sel &= n[:, 1] < -0.5
            if sel.any():
                pi.append(np.column_stack([c[sel, 0], c[sel, 2], v[sel]]))
        else:
            sel &= n[:, 1] > 0.5
            if sel.any():
                po.append(np.column_stack([c[sel, 0], c[sel, 2], v[sel]]))
        if p == "slot":
            out["slot_face"] = dict(min_C=round(float(v.min() - 273.15), 1), max_C=round(float(v.max() - 273.15), 1),
                                    mean_C=round(float(np.average(v, weights=a) - 273.15), 1),
                                    area_mm2=round(float(a.sum() * 1e6), 1))
    po = np.vstack(po) if po else np.empty((0, 3))
    pi = np.vstack(pi) if pi else np.empty((0, 3))
    if not len(po):   # no window: nothing in the side camera's field
        return out, po, pi
    io = np.argmin(np.hypot(po[:, 0], po[:, 1] + 4e-3))
    ii = np.argmin(np.hypot(pi[:, 0], pi[:, 1] + 4e-3))
    infield = lambda q: (np.abs(q[:, 0]) < 7.1e-3) & (q[:, 1] > -9.3e-3) & (q[:, 1] < 1.3e-3)   # noqa: E731
    out["slot_center"] = dict(outer_C=round(float(po[io, 2] - 273.15), 1), inner_C=round(float(pi[ii, 2] - 273.15), 1),
                              through_thickness_K=round(float(pi[ii, 2] - po[io, 2]), 1))
    out["camera_field_outer_C"] = [round(float(po[infield(po), 2].min() - 273.15), 1),
                                   round(float(po[infield(po), 2].max() - 273.15), 1)]
    out["camera_field_inner_C"] = [round(float(pi[infield(pi), 2].min() - 273.15), 1),
                                   round(float(pi[infield(pi), 2].max() - 273.15), 1)]
    out["near_window_outer_C"] = [round(float(po[:, 2].min() - 273.15), 1), round(float(po[:, 2].max() - 273.15), 1)]
    return out, po, pi


def summarize(name: str) -> dict:
    case = CC.RUNS / name
    spec = json.loads((case / "spec.json").read_text())
    t = latest_time(case)
    x, y, T, A = CPo.coupon_top(case, t, False)
    gx, gy, Z = grid_map(x, y, T, CPo.HALF, CPo.HALF)
    rows, zones = uniform_zone(gx, gy, Z)
    sq = {f"{int(r['size_mm'])}mm": dict(range_K=round(r["square_range_K"], 2), mean_C=round(r["square_mean_C"], 1))
          for r in rows}
    Tc = float(Z[len(gy) // 2, len(gx) // 2] - 273.15)
    np.savez_compressed(OUT / f"{name}_coupon.npz", gx=gx, gy=gy, T=Z)
    win, po, pi = window(case, t)
    np.savez_compressed(OUT / f"{name}_window.npz", outer=po, inner=pi)
    C, V, Tg = CPo.cell_data(case, t, "gas")
    edges = np.arange(-0.250, 0.2501, 0.005)
    idx = np.clip(np.digitize(C[:, 0], edges) - 1, 0, len(edges) - 2)
    Vs = np.bincount(idx, weights=V, minlength=len(edges) - 1)
    Tm = np.bincount(idx, weights=V * Tg, minlength=len(edges) - 1) / np.maximum(Vs, 1e-30)
    xc = 0.5 * (edges[1:] + edges[:-1])
    np.savetxt(OUT / f"{name}_gas_x.csv", np.column_stack([xc * 1e3, Tm - 273.15]), delimiter=",", fmt="%.3f",
               header="x_mm,gas_volume_mean_C", comments="")
    fits = json.loads((case / "gas_fits.json").read_text())
    rho = spec["P"] * fits["W"] / 1000.0 / (8.314462618 * Tg)
    hot = Tg > 973.15
    # gas speed near the coupon (mean axial velocity over the cross-section at x = 0) and the cross-section's area
    try:
        tu = (case / t / "gas" / "U").read_text()
        Ug = _parse_list(tu, tu.index("internalField"), vec=True)
    except Exception:  # noqa: BLE001
        Ug = None
    gas = dict(volume_L=round(float(V.sum()) * 1e3, 4), volume_above_700C_L=round(float(V[hot].sum()) * 1e3, 4),
               time_above_700C_s_upstream_of_coupon=round(float((rho * V)[hot & (C[:, 0] < 0)].sum() / fits["mdot_kg_s"]), 3),
               residence_s_growth_zone=round(float((rho * V).sum() / fits["mdot_kg_s"]), 3),
               mean_C_at_coupon_x=round(float(np.interp(0.0, xc, Tm) - 273.15), 1))
    sl = (np.abs(C[:, 0]) < 0.0025)
    if sl.any():
        area = float(V[sl].sum() / 0.005)
        gas["cross_section_mm2_at_coupon"] = round(area * 1e6, 1)
        if Ug is not None:
            gas["mean_axial_speed_mm_s_at_coupon"] = round(float(np.sum(Ug[sl, 0] * V[sl]) / V[sl].sum()) * 1e3, 2)
            gas["max_speed_mm_s_at_coupon"] = round(float(np.linalg.norm(Ug[sl], axis=1).max()) * 1e3, 2)
    above = (np.abs(C[:, 1]) < 2e-3) & (C[:, 2] > CPo.Z_TOP) & (C[:, 2] < CPo.Z_TOP + 1.5e-3) & (np.abs(C[:, 0]) < 0.0075)
    gas["just_above_coupon_C"] = round(float(Tg[above].mean() - 273.15), 1) if above.any() else None
    parts = {}
    for r in ("tube", "sled", "carrier", "coupon"):
        Tr, _ = read_field(case / t / r / "T", n_cells(case / "constant" / r / "polyMesh"))
        parts[r] = dict(min_C=round(float(Tr.min() - 273.15), 1), max_C=round(float(Tr.max() - 273.15), 1))
    Q = {r: wallheat(case, r) for r in ("tube",)}
    outside = {p: round(-v, 2) for p, v in Q["tube"].items() if "_to_" not in p}
    pc = probe_history(case, "coupon", "probesCoupon")
    conv = {}
    if len(pc) > 20:
        conv = dict(iteration=float(pc[-1, 0]),
                    coupon_change_last_200_it_K=[round(float(a - b), 3) for a, b in zip(pc[-1, 1:], pc[-21, 1:])])
    s = dict(name=name, time=t, spec={k: v for k, v in spec.items() if k != "patch_bc"},
             coupon_top=dict(center_C=round(Tc, 1), min_C=round(float(Z.min() - 273.15), 1),
                             max_C=round(float(Z.max() - 273.15), 1), range_K=round(float(Z.max() - Z.min()), 2),
                             offset_from_setpoint_K=round(spec["T_growth_C"] - Tc, 1)),
             squares=sq, uniform_zone_coupon=zones, window=win, gas=gas, parts=parts,
             outside_heat_W=outside, slot_loss_W=outside.get("slot"), convergence=conv)
    (OUT / f"{name}.json").write_text(json.dumps(s, indent=1) + "\n")
    return s


def run(section, Tf=750.0, Q=1500.0, Tp=None, r=1.4, iters=3000, fresh=True, level="coarse"):
    name = case_name(section, Tf, Q, Tp, r)
    gas = gas_mix(Q, r)
    tag = gas1d(name, gas, Q, Tp, Tf)
    spec = dict(CC.SPEC)
    spec.update(name=name, mesh=f"{section}_{level}", preheat=tag, T_growth_C=float(Tf), gas=gas, sccm=float(Q),
                iters=int(iters), section=section, Tp_C=Tp)
    t0 = time.time()
    case, info = CC.run(spec, fresh=fresh)
    s = summarize(name)
    s["timing_s"] = dict(info, total=round(time.time() - t0, 1))
    (OUT / f"{name}.json").write_text(json.dumps(s, indent=1) + "\n")
    return s


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("section")
    ap.add_argument("--Tf", type=float, default=750.0)
    ap.add_argument("--Q", type=float, default=1500.0)
    ap.add_argument("--Tp", default="off")
    ap.add_argument("--r", type=float, default=1.4)
    ap.add_argument("--iters", type=int, default=3000)
    ap.add_argument("--level", default="coarse")
    ap.add_argument("--post-only", action="store_true")
    a = ap.parse_args()
    Tp = None if a.Tp in ("off", "none", "") else float(a.Tp)
    if a.post_only:
        s = summarize(case_name(a.section, a.Tf, a.Q, Tp, a.r))
    else:
        s = run(a.section, a.Tf, a.Q, Tp, a.r, a.iters, level=a.level)
    print(json.dumps({k: s.get(k) for k in ("coupon_top", "window", "gas", "slot_loss_W", "convergence", "timing_s")}, indent=1))

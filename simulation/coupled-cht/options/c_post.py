#!/usr/bin/env python3
"""Post-process an option C case (options/c_case.py): the coupon's top-face map and its uniform zones (a half-model
case is mirrored to the full coupon), the coupon's offset from the furnace set point, the square section's window
temperatures around the slot, the gas's mean temperature along the tube, the gas's time above 700 C, the outside heat
flows and the convergence of the probes.

    python options/c_post.py c_pre750        # writes options/out/c_pre750.json, _coupon.npz, _window.npz, _gas_x.csv
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "cht"))
from case import RUNS, docker, read_boundary  # noqa: E402
from post import (_is_time, _parse_list, grid_map, latest_time, n_cells, patch_geom, probe_history,  # noqa: E402
                  read_field, uniform_zone, wallheat)

OUT = HERE / "out"
Z_TOP = -5.8e-3
HALF = 7.5e-3
SQ_H = 25.0e-3


def coupon_top(case: Path, t: str, half: bool):
    mesh = case / "constant" / "coupon" / "polyMesh"
    _, bf = read_field(case / t / "coupon" / "T", n_cells(mesh))
    c, n, a = patch_geom(mesh, "coupon_to_gas")
    v = bf["coupon_to_gas"]
    top = (n[:, 2] > 0.99) & (np.abs(c[:, 2] - Z_TOP) < 1e-5)
    x, y, T, A = c[top, 0], c[top, 1], v[top], a[top]
    if not half:
        return x, y, T, A
    # mirror the half model (y >= 0) onto y < 0
    return np.concatenate([x, x]), np.concatenate([y, -y]), np.concatenate([T, T]), np.concatenate([A, A])


def cell_data(case: Path, t: str, region: str):
    need = [f for f in ("C", "V") if not (case / t / region / f).exists()]
    if need:
        docker(case, f"postProcess -func writeCellCentres -region {region} -time {t} > log.cc_{region} 2>&1; "
               f"postProcess -func writeCellVolumes -region {region} -time {t} > log.cv_{region} 2>&1",
               f"log.cellData_{region}", check=False)
    tc = (case / t / region / "C").read_text()
    C = _parse_list(tc, tc.index("internalField"), vec=True)
    tv = (case / t / region / "V").read_text()
    V = _parse_list(tv, tv.index("internalField"))
    T, _ = read_field(case / t / region / "T", len(V))
    return C, V, T


def window(case: Path, t: str):
    """Outside and inside faces of the square section's +y wall (y = 25 and 22 mm), and the slot patch."""
    mesh = case / "constant" / "tube" / "polyMesh"
    _, bf = read_field(case / t / "tube" / "T", n_cells(mesh))
    out = {}
    pts_o, pts_i = [], []
    for p in ("slot", "flat_out", "tube_to_gas"):
        c, n, a = patch_geom(mesh, p)
        v = bf[p]
        v = np.full(len(a), v) if np.isscalar(v) else v
        on = (np.abs(c[:, 1] - SQ_H) < 1e-5) & (np.abs(c[:, 0]) < 0.035)
        inn = (np.abs(c[:, 1] - (SQ_H - 3e-3)) < 1e-5) & (np.abs(c[:, 0]) < 0.032) & (np.abs(c[:, 2]) < 0.022)
        if on.any():
            pts_o.append(np.column_stack([c[on, 0], c[on, 2], v[on]]))
        if inn.any():
            pts_i.append(np.column_stack([c[inn, 0], c[inn, 2], v[inn]]))
        if p == "slot":
            out["slot_face"] = dict(min_C=round(float(v.min() - 273.15), 1), max_C=round(float(v.max() - 273.15), 1),
                                    mean_C=round(float(np.average(v, weights=a) - 273.15), 1))
    po, pi = np.vstack(pts_o), np.vstack(pts_i)
    out["outer_face"] = dict(min_C=round(float(po[:, 2].min() - 273.15), 1), max_C=round(float(po[:, 2].max() - 273.15), 1))
    out["inner_face"] = dict(min_C=round(float(pi[:, 2].min() - 273.15), 1), max_C=round(float(pi[:, 2].max() - 273.15), 1))
    # through-thickness difference at the slot's center
    io = np.argmin(np.hypot(po[:, 0], po[:, 1] + 4e-3))
    ii = np.argmin(np.hypot(pi[:, 0], pi[:, 1] + 4e-3))
    out["slot_center"] = dict(outer_C=round(float(po[io, 2] - 273.15), 1), inner_C=round(float(pi[ii, 2] - 273.15), 1),
                              through_thickness_K=round(float(pi[ii, 2] - po[io, 2]), 1))
    return out, po, pi


def summarize(name: str):
    case = RUNS / name
    spec = json.loads((case / "spec.json").read_text())
    t = latest_time(case)
    half = bool(spec.get("half_model", True))
    mult = 2.0 if half else 1.0                 # half model: volumes and heat flows doubled to the whole tube
    x, y, T, A = coupon_top(case, t, half)
    gx, gy, Z = grid_map(x, y, T, HALF, HALF)
    rows, zones = uniform_zone(gx, gy, Z)
    sq = {f"{int(r['size_mm'])}mm": dict(range_K=round(r["square_range_K"], 2), dev_K=round(r["square_dev_K"], 2),
                                         mean_C=round(r["square_mean_C"], 1)) for r in rows}
    Tc = float(Z[len(gy) // 2, len(gx) // 2] - 273.15)
    np.savez_compressed(OUT / f"{name}_coupon.npz", gx=gx, gy=gy, T=Z)
    win, po, pi = window(case, t)
    np.savez_compressed(OUT / f"{name}_window.npz", outer=po, inner=pi)
    # gas: volume above 700 C (whole tube, both halves) and the mean temperature along x
    C, V, Tg = cell_data(case, t, "gas")
    edges = np.arange(-0.250, 0.2501, 0.005)
    idx = np.clip(np.digitize(C[:, 0], edges) - 1, 0, len(edges) - 2)
    Vs = np.bincount(idx, weights=V, minlength=len(edges) - 1)
    Tm = np.bincount(idx, weights=V * Tg, minlength=len(edges) - 1) / np.maximum(Vs, 1e-30)
    near_axis = (np.abs(C[:, 2]) < 3e-3) & (np.abs(C[:, 1]) < 3e-3)
    Tax = np.array([Tg[near_axis & (idx == k)].mean() if np.any(near_axis & (idx == k)) else np.nan
                    for k in range(len(edges) - 1)])
    xc = 0.5 * (edges[1:] + edges[:-1])
    np.savetxt(OUT / f"{name}_gas_x.csv", np.column_stack([xc * 1e3, Tm - 273.15, Tax - 273.15]), delimiter=",",
               fmt="%.3f", header="x_mm,gas_volume_mean_C,gas_near_axis_C", comments="")
    gas = dict(volume_L_full=round(mult * float(V.sum()) * 1e3, 4),
               volume_above_700C_L_full=round(mult * float(V[Tg > 973.15].sum()) * 1e3, 4),
               mean_C_at_coupon_x=round(float(np.interp(0.0, xc, Tm) - 273.15), 1),
               mean_C_at_x_m100=round(float(np.interp(-0.1, xc, Tm) - 273.15), 1),
               mean_C_at_x_p250=round(float(np.interp(0.2475, xc, Tm) - 273.15), 1))
    # time above 700 C in the growth zone: plug-flow-like here, so the gas mass above 700 C over the mass flow is the
    # mean time a parcel spends above 700 C between x = -250 and the outlet (half of it upstream of the coupon)
    fits = json.loads((case / "gas_fits.json").read_text())
    rho = spec["P"] * fits["W"] / 1000.0 / (8.314462618 * Tg)
    hot = Tg > 973.15
    gas["time_above_700C_s_whole_zone"] = round(float((rho * V)[hot].sum() / fits["mdot_kg_s"]), 2)
    gas["time_above_700C_s_upstream_of_coupon"] = round(float((rho * V)[hot & (C[:, 0] < 0)].sum() / fits["mdot_kg_s"]), 2)
    gas["residence_s_growth_zone"] = round(float((rho * V).sum() / fits["mdot_kg_s"]), 2)
    # gas just above the coupon (0.5 mm) along x, for the upstream-downstream tilt
    above = (np.abs(C[:, 1]) < 2e-3) & (C[:, 2] > Z_TOP) & (C[:, 2] < Z_TOP + 1.5e-3) & (np.abs(C[:, 0]) < 0.0075)
    gas["just_above_coupon_C"] = round(float(Tg[above].mean() - 273.15), 1) if above.any() else None
    # tube, sled, carrier, coupon temperatures
    parts = {}
    for r in ("tube", "sled", "carrier", "coupon"):
        Tr, bfr = read_field(case / t / r / "T", n_cells(case / "constant" / r / "polyMesh"))
        parts[r] = dict(min_C=round(float(Tr.min() - 273.15), 1), max_C=round(float(Tr.max() - 273.15), 1),
                        mean_C=round(float(Tr.mean() - 273.15), 1))
    Q = {r: wallheat(case, r) for r in ("tube", "sled", "carrier", "coupon", "gas")}
    outside = {p: round(-mult * v, 2) for p, v in Q["tube"].items() if "_to_" not in p}
    conv = {}
    pc = probe_history(case, "coupon", "probesCoupon")
    pt = probe_history(case, "tube", "probesTube")
    if len(pc) > 20:
        conv = dict(iteration=float(pc[-1, 0]), coupon_probe_C=[round(v - 273.15, 2) for v in pc[-1, 1:]],
                    coupon_change_last_200_it_K=[round(float(a - b), 3) for a, b in zip(pc[-1, 1:], pc[-21, 1:])],
                    tube_probe_C=[round(v - 273.15, 2) for v in pt[-1, 1:]],
                    tube_change_last_200_it_K=[round(float(a - b), 3) for a, b in zip(pt[-1, 1:], pt[-21, 1:])])
    T_set = spec["T_growth_C"]
    s = dict(name=name, time=t, spec={k: v for k, v in spec.items() if k != "patch_bc"}, patch_bc=spec.get("patch_bc"),
             coupon_top=dict(center_C=round(Tc, 1), min_C=round(float(Z.min() - 273.15), 1),
                             max_C=round(float(Z.max() - 273.15), 1), mean_C=round(float(Z.mean() - 273.15), 1),
                             range_K=round(float(Z.max() - Z.min()), 1),
                             offset_from_setpoint_K=round(T_set - Tc, 1)),
             squares=sq, uniform_zone_coupon=zones, window=win, gas=gas, parts=parts,
             outside_heat_W_full_tube=outside, outside_total_W=round(sum(outside.values()), 2), convergence=conv)
    (OUT / f"{name}.json").write_text(json.dumps(s, indent=1) + "\n")
    return s


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    a = ap.parse_args()
    s = summarize(a.name)
    print(json.dumps({k: s[k] for k in ("coupon_top", "uniform_zone_coupon", "window", "gas", "convergence")}, indent=1))

#!/usr/bin/env python3
"""Post-process a converged chtMultiRegion case: the coupon's top-face temperature map and its uniform zone, the
heater power and energy balance, and the temperatures of every part against its rating.

    python simulation/coupled-cht/cht/post.py <case name> [--time latest]

Writes out/cht/<name>.json (summary), out/cht/<name>_coupon.npz (the top-face map on a 0.25 mm grid) and, for the
first converged growth case, out/uniform_zone.csv.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from case import RUNS, read_boundary, read_faces, read_points  # noqa: E402

OUT = ROOT / "out" / "cht"
Z_FACE = -12.0e-3
CAR_T, SUB_T = 1.6e-3, 0.5e-3


# ------------------------------------------------------------------------------------------------ field reading
def _is_time(name: str) -> bool:
    try:
        float(name)
        return True
    except ValueError:
        return False


def latest_time(case: Path) -> str:
    ts = []
    for d in case.iterdir():
        try:
            ts.append((float(d.name), d.name))
        except ValueError:
            pass
    return max(ts)[1]


def _parse_list(txt: str, start: int, vec=False):
    m = re.compile(r"(\d+)\s*\(").search(txt, start)
    n = int(m.group(1))
    end = txt.index(")\n", m.end()) if not vec else None
    if vec:
        body = txt[m.end():]
        nums = np.array(re.findall(r"[-+0-9.eE]+", body[: body.index("\n)")]), dtype=float)
        return nums[: 3 * n].reshape(n, 3)
    return np.array(txt[m.end():end].split(), dtype=float)[:n]


def read_field(path: Path, ncells: int):
    """internalField and boundaryField values (scalar) of an OpenFOAM ASCII field."""
    txt = path.read_text()
    i = txt.index("internalField")
    line = txt[i: txt.index(";", i)]
    if "nonuniform" in line:
        internal = _parse_list(txt, i)
    else:
        internal = np.full(ncells, float(line.split()[-1]))
    bf = {}
    j = txt.index("boundaryField")
    for m in re.finditer(r"\n    ([A-Za-z0-9_]+)\n    \{", txt[j:]):
        name = m.group(1)
        k = j + m.end()
        blk_end = txt.index("\n    }", k)
        blk = txt[k:blk_end]
        mv = re.search(r"\n\s+value\s+", "\n" + blk)
        if mv:
            vi = mv.end() - 1
            if "nonuniform" in blk[vi: vi + 40]:
                bf[name] = _parse_list(txt, k + vi)
            else:
                bf[name] = float(blk[vi: blk.index(";", vi)].split()[-1].replace("uniform", ""))
    return internal, bf


def patch_geom(mesh: Path, patch: str):
    bd = read_boundary(mesh)
    pts = read_points(mesh)
    faces = read_faces(mesh)
    b = bd[patch]
    fs = [faces[i] for i in range(b["startFace"], b["startFace"] + b["nFaces"])]
    p = pts[np.array(fs)]
    c = p.mean(axis=1)
    nv = 0.5 * np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    a = np.linalg.norm(nv, axis=1)
    return c, nv / a[:, None], a


def n_cells(mesh: Path) -> int:
    txt = (mesh / "owner").read_text()
    m = re.search(r"nCells:\s*(\d+)", txt)
    return int(m.group(1))


# ------------------------------------------------------------------------------------------------ coupon map
def coupon_top(case: Path, t: str, sub=(20e-3, 20e-3), sub_dy=0.0, z_face=Z_FACE, car_t=CAR_T):
    """Face temperatures on the coupon's top (gas side, and under the forest if there is one)."""
    mesh = case / "constant" / "coupon" / "polyMesh"
    nc = n_cells(mesh)
    _, bf = read_field(case / t / "coupon" / "T", nc)
    ztop = z_face + car_t + SUB_T
    xs, ys, Ts, As = [], [], [], []
    for patch in read_boundary(mesh):
        if patch not in ("coupon_to_gas", "coupon_to_forest"):
            continue
        c, n, a = patch_geom(mesh, patch)
        v = bf[patch]
        v = np.full(len(a), v) if np.isscalar(v) else v
        top = (n[:, 2] > 0.99) & (abs(c[:, 2] - ztop) < 1e-5)
        xs.append(c[top, 0]); ys.append(c[top, 1]); Ts.append(v[top]); As.append(a[top])
    return np.concatenate(xs), np.concatenate(ys), np.concatenate(Ts), np.concatenate(As)


def carrier_top(case: Path, t: str, z_face=Z_FACE, car_t=CAR_T):
    mesh = case / "constant" / "carrier" / "polyMesh"
    nc = n_cells(mesh)
    _, bf = read_field(case / t / "carrier" / "T", nc)
    xs, ys, Ts = [], [], []
    for patch in read_boundary(mesh):
        if patch not in ("carrier_to_gas", "carrier_to_coupon"):
            continue
        c, n, a = patch_geom(mesh, patch)
        v = bf[patch]
        v = np.full(len(a), v) if np.isscalar(v) else v
        top = (n[:, 2] > 0.99) & (abs(c[:, 2] - (z_face + car_t)) < 1e-5)
        xs.append(c[top, 0]); ys.append(c[top, 1]); Ts.append(v[top])
    return np.concatenate(xs), np.concatenate(ys), np.concatenate(Ts)


def grid_map(x, y, T, half_x, half_y, cy=0.0, h=0.25e-3):
    from scipy.interpolate import griddata
    gx = np.arange(-half_x + h / 2, half_x, h)
    gy = np.arange(cy - half_y + h / 2, cy + half_y, h)
    X, Y = np.meshgrid(gx, gy)
    Z = griddata((x, y), T, (X, Y), method="linear")
    Zn = griddata((x, y), T, (X, Y), method="nearest")
    Z = np.where(np.isnan(Z), Zn, Z)
    return gx, gy, Z


def uniform_zone(gx, gy, Z, cx=0.0, cy=0.0, sizes_mm=None):
    """For centered squares and circles of each size: max-min and the largest deviation from the mean.
    Returns rows, and the largest centered square and circle within +-5, +-10 and +-20 K of their own mean."""
    X, Y = np.meshgrid(gx, gy)
    if sizes_mm is None:
        lim = 2 * min(gx.max() - cx, cx - gx.min(), gy.max() - cy, cy - gy.min()) * 1e3
        sizes_mm = [s for s in np.arange(1.0, lim + 1e-6, 1.0)]
    rows = []
    for s in sizes_mm:
        hs = s / 2e3
        sq = (abs(X - cx) <= hs) & (abs(Y - cy) <= hs)
        ci = (X - cx) ** 2 + (Y - cy) ** 2 <= hs ** 2
        r = dict(size_mm=float(s))
        for nm, m in (("square", sq), ("circle", ci)):
            v = Z[m]
            r[f"{nm}_min_C"] = float(v.min() - 273.15)
            r[f"{nm}_max_C"] = float(v.max() - 273.15)
            r[f"{nm}_mean_C"] = float(v.mean() - 273.15)
            r[f"{nm}_range_K"] = float(v.max() - v.min())
            r[f"{nm}_dev_K"] = float(max(v.max() - v.mean(), v.mean() - v.min()))
        rows.append(r)
    zones = {}
    for tol in (5, 10, 20):
        for nm in ("square", "circle"):
            ok = [r["size_mm"] for r in rows if r[f"{nm}_dev_K"] <= tol]
            zones[f"{nm}_pm{tol}K_mm"] = float(max(ok)) if ok else 0.0
    return rows, zones


# ------------------------------------------------------------------------------------------------ parts and energy
def region_stats(case: Path, t: str, region: str):
    mesh = case / "constant" / region / "polyMesh"
    nc = n_cells(mesh)
    T, bf = read_field(case / t / region / "T", nc)
    return T, bf


def part_stats(case: Path, t: str, spec: dict):
    from case import ROOT as R
    cells = np.load(R / "out" / "mesh" / spec["mesh"] / "cells.npz")
    names = list(cells["names"])
    pid = cells["part_id"]
    out = {}
    for region in json.loads((case / "mesh_setup.json").read_text())["regions"]:
        mesh = case / "constant" / region / "polyMesh"
        addr = _parse_list((mesh / "cellRegionAddressing").read_text(), 0).astype(int) \
            if (mesh / "cellRegionAddressing").exists() else None
        T, bf = region_stats(case, t, region)
        if addr is None:
            continue
        for i in np.unique(pid[addr]):
            m = pid[addr] == i
            v = T[m] - 273.15
            out[names[i]] = dict(region=region, min_C=round(float(v.min()), 1), max_C=round(float(v.max()), 1),
                                 mean_C=round(float(v.mean()), 1), cells=int(m.sum()))
        # boundary maxima per region (surface temperatures of thin parts can exceed the cell values)
        bmax = max(float(np.max(v)) for v in bf.values() if not np.isscalar(v)) - 273.15 if bf else None
        out[f"region:{region}"] = dict(surface_max_C=round(bmax, 1) if bmax is not None else None)
    return out


def wallheat(case: Path, region: str):
    """Last row of each patch in postProcessing/<region>/wallQ_<region>/*/wallHeatFlux.dat: integral Q (W)."""
    d = case / "postProcessing" / region / f"wallQ_{region}"
    if not d.exists():
        return {}
    last = {}
    for f in sorted(d.glob("*/wallHeatFlux*.dat"), key=lambda p: (float(p.parent.name), p.name)):
        for line in f.read_text().splitlines():
            if line.startswith("#") or not line.strip():
                continue
            w = line.split()
            last[w[1]] = (float(w[0]), float(w[-1]))
    return {k: v[1] for k, v in last.items()}


def probe_history(case: Path, region: str, name: str, field="T"):
    """Probe rows in time order. A restart supersedes what an earlier run wrote from its start time on: when a row's
    time does not advance, earlier rows at or after that time are dropped (a killed run's leftovers, or a file
    appended to by a rerun)."""
    rows = []
    for f in sorted((case / "postProcessing" / name / region).glob(f"*/{field}"), key=lambda p: float(p.parent.name)):
        for line in f.read_text().splitlines():
            if line.startswith("#") or not line.strip():
                continue
            w = [float(x) for x in line.split()]
            while rows and rows[-1][0] >= w[0]:
                rows.pop()
            rows.append(w)
    return np.array(rows)


def summarize(name: str, t: str | None = None, write_zone: bool = False):
    case = RUNS / name
    spec = json.loads((case / "spec.json").read_text())
    t = t or latest_time(case)
    var = spec.get("variant", {})
    sub = var.get("sub", (20.0, 20.0, 0.5))
    sub_dy = var.get("sub_dy", 0.0) * 1e-3
    car = var.get("carrier", (44.0, 32.0, 1.6))
    x, y, T, A = coupon_top(case, t, sub=(sub[0] * 1e-3, sub[1] * 1e-3), sub_dy=sub_dy, car_t=car[2] * 1e-3)
    gx, gy, Z = grid_map(x, y, T, sub[0] / 2e3, sub[1] / 2e3, cy=sub_dy)
    rows, zones = uniform_zone(gx, gy, Z, 0.0, sub_dy)
    cx_, cy_, cT = carrier_top(case, t, car_t=car[2] * 1e-3)
    gxc, gyc, Zc = grid_map(cx_, cy_, cT, car[0] / 2e3, car[1] / 2e3)
    rows_c, zones_c = uniform_zone(gxc, gyc, Zc, 0.0, 0.0)
    np.savez_compressed(OUT / f"{name}_coupon.npz", gx=gx, gy=gy, T=Z, gxc=gxc, gyc=gyc, Tc=Zc)
    # energy
    Q = {r: wallheat(case, r) for r in json.loads((case / "mesh_setup.json").read_text())["regions"]}
    heater = -sum(v for k, v in Q.get("element", {}).items())
    heater_top = -sum(v for k, v in Q.get("element_top", {}).items()) if "element_top" in Q else None   # options-B
    outside = {}
    for r, d in Q.items():
        for p, v in d.items():
            if p.endswith("_out") or p == "coil":
                outside[f"{r}:{p}"] = round(-v, 2)
    gasw = Q.get("gas", {})
    fits = json.loads((case / "gas_fits.json").read_text())
    pc = probe_history(case, "coupon", "probesCoupon")
    conv = {}
    if len(pc) > 20:
        last = pc[-1, 1:]
        prev = pc[max(0, len(pc) - 21), 1:]
        conv = dict(iteration=float(pc[-1, 0]), probe_C=[round(v - 273.15, 2) for v in last],
                    change_last_200_it_K=[round(float(a - b), 3) for a, b in zip(last, prev)])
    parts = part_stats(case, t, spec)
    # solids settle more slowly than the coupon probes (the inlet hardware with the preheater on took thousands of
    # iterations): compare every part's hottest cell with the previous saved iteration, if one is kept
    parts_change = {}
    earlier = sorted((d.name for d in case.iterdir() if d.is_dir() and _is_time(d.name)
                      and 0 < float(d.name) < float(t) and (d / "gas" / "T").exists()), key=float)
    if earlier:
        prev = part_stats(case, earlier[-1], spec)
        dmax = {k: round(v["max_C"] - prev[k]["max_C"], 1) for k, v in parts.items()
                if "max_C" in v and "max_C" in prev.get(k, {})}
        worst = max(dmax, key=lambda k: abs(dmax[k])) if dmax else None
        parts_change = dict(since=earlier[-1], iterations=round(float(t) - float(earlier[-1])),
                            max_C_change=dmax, largest_change=dict(part=worst, K=dmax.get(worst)))
    gas_speed = {}
    up = case / t / "gas" / "U"
    if up.exists():   # the velocity damping (spec "UMax") must be idle in a converged case
        txt = up.read_text()
        i = txt.index("internalField")
        if "nonuniform" in txt[i: i + 200]:
            sp = np.linalg.norm(_parse_list(txt, i, vec=True), axis=1)
            gas_speed = dict(max_m_s=round(float(sp.max()), 3), p99_9_m_s=round(float(np.percentile(sp, 99.9)), 3))
            if spec.get("UMax"):
                gas_speed["UMax_m_s"] = float(spec["UMax"])
                gas_speed["cells_within_1pct_of_UMax"] = int((sp >= 0.99 * float(spec["UMax"])).sum())
    Tc_center = float(Z[len(gy) // 2, len(gx) // 2] - 273.15)
    s = dict(name=name, time=t, spec={k: v for k, v in spec.items() if not k.startswith("_")},
             heater_W=round(heater, 2), **({"heater_top_W": round(heater_top, 2)} if heater_top is not None else {}),
             outside_W=outside, outside_total_W=round(sum(outside.values()), 2),
             gas_wall_W={k: round(v, 2) for k, v in gasw.items()}, mdot_kg_s=fits["mdot_kg_s"],
             coupon_top=dict(center_C=round(Tc_center, 1), min_C=round(float(Z.min() - 273.15), 1),
                             max_C=round(float(Z.max() - 273.15), 1), mean_C=round(float(Z.mean() - 273.15), 1),
                             range_K=round(float(Z.max() - Z.min()), 1),
                             faces=int(len(x)), area_mm2=round(float(A.sum() * 1e6), 1)),
             uniform_zone_coupon=zones, uniform_zone_carrier=zones_c,
             convergence=conv, parts_change=parts_change, gas_speed=gas_speed, parts=parts)
    (OUT / f"{name}.json").write_text(json.dumps(s, indent=1) + "\n")
    import csv
    with open(OUT / f"{name}_zone.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["surface"] + list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow(dict(surface="coupon", **{k: round(v, 2) for k, v in r.items()}))
        for r in rows_c:
            w.writerow(dict(surface="carrier", **{k: round(v, 2) for k, v in r.items()}))
    return s


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--time", default=None)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    s = summarize(a.name, a.time)
    print(json.dumps({k: s[k] for k in ("heater_W", "outside_total_W", "coupon_top", "uniform_zone_coupon",
                                        "uniform_zone_carrier", "convergence")}, indent=1))

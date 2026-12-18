#!/usr/bin/env python3
"""End-on view along the tube axis (section 6's baseline): how far the hot gas's index gradients move the image.

A camera looking along x at the coupon through an end window sees the forest's top edge through the gas column.
A vertical index gradient bends each ray; with the lens focused at the coupon, a bend at distance L from it shifts
the edge by L times the angle. So the static shift of an edge at height z is
    dz(z) = integral over the path from the coupon (x0) to the window of (x - x0) * d(ln n)/dz dx,
with n - 1 = (n_STP - 1) * (273.15 K / T) at 1 atm for recipe A's inlet mixture. T(x, z) comes from the coupled CHT
model's gas field (cell centers within 2 mm of the midplane y = 0, interpolated on a 1 x 0.25 mm grid). Height
errors are the shift at the forest top minus the shift at the coupon top. The time-varying part is not modeled; the
change between two operating points (another CHT case) bounds how much a fixed calibration drifts.

    python endon.py --case <cht run dir> [--case2 <another run dir>]    # out/endon.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import griddata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import optics as O  # noqa: E402

REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "simulation" / "coupled-cht" / "options"))
import c_post  # noqa: E402

OUT = HERE / "out"
Z_COUPON = -5.8
X0 = 0.0                                   # coupon center (mm)
X_END = 250.0                              # the model's gas domain ends (mm); the gas beyond is near room temperature
GAS = {"H2": 625.0, "C2H4": 875.0}         # recipe A at 1,500 sccm


def refractivity_stp() -> float:
    tot = sum(GAS.values())
    return sum(v / tot * O.REFRACTIVITY_STP[k.upper()] for k, v in GAS.items())


def gas_grid(case: Path):
    t = c_post.latest_time(case)
    C, V, T = c_post.cell_data(case, t, "gas")
    C = np.asarray(C) * 1e3
    m = np.abs(C[:, 1]) < 2.0
    xs = np.arange(-X_END + 0.5, X_END, 1.0)
    zs = np.arange(-16.0, 16.01, 0.25)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    Tg = griddata(C[m][:, [0, 2]], np.asarray(T)[m], (X, Z), method="linear")
    Tn = griddata(C[m][:, [0, 2]], np.asarray(T)[m], (X, Z), method="nearest")
    Tg = np.where(np.isnan(Tg), Tn, Tg)
    return xs, zs, Tg, t


def shifts(xs, zs, Tg, side: int):
    """Static edge shift dz(z) (mm) for a camera at the +x (side=+1) or -x (side=-1) end."""
    nm1 = refractivity_stp() * 273.15 / Tg              # n - 1
    dlnn_dz = np.gradient(nm1, zs, axis=1)               # 1/mm (n ~ 1)
    lever = (xs - X0) * side
    w = np.where(lever > 0, lever, 0.0)[:, None]         # only the path between the coupon and the window
    return (w * dlnn_dz).sum(axis=0) * (xs[1] - xs[0])


def summarize(case: Path) -> dict:
    xs, zs, Tg, t = gas_grid(case)
    res = dict(case=case.name, time=t, refractivity_stp=refractivity_stp())
    for side, lab in ((1, "camera_downstream_+x"), (-1, "camera_upstream_-x")):
        dz = shifts(xs, zs, Tg, side)
        f = lambda zq: float(np.interp(zq, zs, dz))
        r = {"shift_at_coupon_top_um": round(f(Z_COUPON) * 1e3, 2)}
        for h in (1.0, 3.0, 6.0):
            r[f"height_error_h{h:g}_um"] = round((f(Z_COUPON + h) - f(Z_COUPON)) * 1e3, 2)
        zz = (zs >= -9.3) & (zs <= 1.3)
        r["shift_range_over_field_um"] = round(float(dz[zz].max() - dz[zz].min()) * 1e3, 2)
        # where the bending happens: share of the coupon-top shift from each 50 mm stretch of the path
        nm1 = refractivity_stp() * 273.15 / Tg
        g = np.gradient(nm1, zs, axis=1)
        k = int(np.argmin(np.abs(zs - Z_COUPON)))
        lever = np.clip((xs - X0) * side, 0, None)
        contrib = lever * g[:, k] * (xs[1] - xs[0])
        bins = np.arange(0, X_END + 1, 50)
        r["shift_by_distance_from_coupon_um"] = {
            f"{a:g}-{b:g}mm": round(float(contrib[(lever > a) & (lever <= b)].sum()) * 1e3, 2)
            for a, b in zip(bins[:-1], bins[1:])}
        r["gas_T_on_axis_line_C"] = {f"x={x:+.0f}": round(float(np.interp(Z_COUPON + 3, zs, Tg[np.argmin(np.abs(xs - x))])) - 273.15, 1)
                                     for x in (-200, -100, 0, 100, 200)}
        res[lab] = r
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", type=Path, required=True)
    ap.add_argument("--case2", type=Path, default=None, help="another operating point, for the calibration drift")
    a = ap.parse_args()
    res = {"main": summarize(a.case)}
    if a.case2:
        res["other"] = summarize(a.case2)
        for lab in ("camera_downstream_+x", "camera_upstream_-x"):
            res.setdefault("drift_between_cases_um", {})[lab] = {
                k: round(res["other"][lab][k] - res["main"][lab][k], 2)
                for k in res["main"][lab] if k.startswith("height_error") or k.startswith("shift_at")}
    OUT.mkdir(exist_ok=True)
    (OUT / "endon.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Collect every post-processed case into out/uniform_zone.csv (long table) and out/uniform_zone_summary.csv.

uniform_zone.csv: one row per case, surface (coupon top, or the carrier's top as a stand-in for larger coupons), shape
(a centered square of side s, or a centered circle of diameter s) and size, with the temperature range over that area
and the largest deviation from its own mean. A coupon of that size is uniform to +-5 K if dev_K <= 5.

    python cht/zone_table.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"


def main():
    rows, summary = [], []
    for js in sorted((OUT / "cht").glob("*.json")):
        name = js.stem
        zc = OUT / "cht" / f"{name}_zone.csv"
        if not zc.exists():
            continue
        res = json.loads(js.read_text())
        spec = res.get("spec", {})
        mi = OUT / "mesh" / str(spec.get("mesh", "")) / "info.json"
        minfo = json.loads(mi.read_text()) if mi.exists() else {}
        var = dict(minfo.get("variant", {}), **spec.get("variant", {}))
        gas = spec.get("gas", {})
        meta = dict(case=name, recipe=" + ".join(f"{v} {k}" for k, v in gas.items()),
                    T_set_C=spec.get("T_set_C", ""), sccm=spec.get("sccm", ""), carrier=spec.get("carrier", ""),
                    button_mm=round(2 * var.get("btn_r", 12.7), 1),
                    coupon_mm="x".join(str(v) for v in var.get("sub", (20.0, 20.0, 0.5))[:2]),
                    coupon_offset_mm=var.get("sub_dy", 0.0), forest=not minfo.get("bare", "bare" in str(spec.get("mesh"))),
                    mesh=minfo.get("level", ""), iterations=res.get("time", res.get("convergence", {}).get("iteration", "")))
        for r in csv.DictReader(zc.open()):
            for shape in ("square", "circle"):
                rows.append(dict(meta, surface=r["surface"], shape=shape, size_mm=r["size_mm"],
                                 mean_C=r[f"{shape}_mean_C"], min_C=r[f"{shape}_min_C"], max_C=r[f"{shape}_max_C"],
                                 range_K=r[f"{shape}_range_K"], dev_K=r[f"{shape}_dev_K"]))
        s = dict(meta, heater_W=res.get("heater_W", ""), coupon_center_C=res["coupon_top"]["center_C"],
                 coupon_range_K=res["coupon_top"]["range_K"])
        for surf in ("coupon", "carrier"):
            z = res.get(f"uniform_zone_{surf}", {})
            for k, v in z.items():
                s[f"{surf}_{k}"] = v
        summary.append(s)
    if not rows:
        raise SystemExit("no post-processed cases in out/cht")
    with open(OUT / "uniform_zone.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    keys = []
    for s in summary:
        keys += [k for k in s if k not in keys]
    with open(OUT / "uniform_zone_summary.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(summary)
    print(f"{len(summary)} cases, {len(rows)} rows")


if __name__ == "__main__":
    main()

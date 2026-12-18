#!/usr/bin/env python3
"""One table for options A, B and C from the case summaries: options/out/options_summary.csv and .json.

    python options/summary.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "out"


def load(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


def zone_row(path_csv: Path, size=13.0):
    for r in csv.DictReader(open(path_csv)):
        if r["surface"] == "coupon" and abs(float(r["size_mm"]) - size) < 1e-6:
            return float(r["square_range_K"])
    return None


def main():
    rows = []
    # ---------------------------------------------------------------- A (the parent folder's cases)
    a = load(ROOT / "out" / "cht" / "byua_950_sub15.json")
    a_off = load(ROOT / "out" / "chem" / "byua_950_coarse_bare.json")
    a_on = load(ROOT / "out" / "chem" / "byua_950_pre_it1.json")
    rows.append(dict(case="A", layout="today's cell", preheat="off / 750", T_set="bottom 950",
                     coupon_center_C=a["coupon_top"]["center_C"], offset_K=round(950 - a["coupon_top"]["center_C"], 1),
                     spread_15mm_K=a["coupon_top"]["range_K"], spread_13mm_K=zone_row(ROOT / "out" / "cht" / "byua_950_sub15_zone.csv"),
                     pm5K_square_mm=a["uniform_zone_coupon"]["square_pm5K_mm"], heater_W=a["heater_W"], heater_top_W=None,
                     gas_above_700C_mL=round(a_off["volume_above_700C_L"] * 1e3, 1), time_above_700C_s="0.02 / 0.91",
                     window_hottest_C=a["parts"]["VP_GLASS"]["max_C"], window_MPa=7.9,
                     in_coupling_C=f"{a['parts']['IN_COUPLING']['max_C']:.0f} / 299",
                     in_kfring_C=f"{a['parts']['IN_KFRING']['max_C']:.0f} / 240",
                     ex_kfring_C=a["parts"]["EX_KFRING"]["max_C"],
                     C2H2_ppm=f"{a_off['carbon_species_ppm']['C2H2']:.0f} / {a_on['carbon_species_ppm']['C2H2']:.0f}",
                     iterations=1500, source="out/cht/byua_950_sub15.json; out/chem/"))
    # ---------------------------------------------------------------- B
    for name, lab, pre, top in (("optB1_top850_pre0", "B1", "off", 850), ("optB2_top950_pre0", "B2", "off", 950),
                                ("optB3_top950_pre750", "B3", "750", 950)):
        b = load(OUT / "b" / f"{name}_summary.json")
        if not b:
            rows.append(dict(case=f"{lab}, top {top} °C", layout="heated both sides", preheat=pre, T_set=f"bottom 950, top {top}",
                             source="not run"))
            continue
        ch = load(ROOT / "out" / "chem" / f"{name}.json") or load(OUT / "b" / f"{name}_chem.json")
        conv = b["convergence"]
        st = load(OUT / "b" / f"{name}_settling.json")
        settled = lambda part: (st or {}).get("parts", {}).get(part, {}).get("settled_C")  # noqa: E731
        pm = b["parts_max_C"]
        rows.append(dict(case=f"{lab}, top {top} °C", layout="heated both sides", preheat=pre, T_set=f"bottom 950, top {top}",
                         coupon_center_C=b["coupon_top"]["center_C"],
                         offset_K=round(950 - b["coupon_top"]["center_C"], 1), spread_15mm_K=b["coupon_top"]["range_K"],
                         spread_13mm_K=b["squares"].get("13mm", {}).get("range_K"),
                         pm5K_square_mm=b["uniform_zone_coupon"]["square_pm5K_mm"], heater_W=b["heater_bottom_W"],
                         heater_top_W=b["heater_top_W"], gas_above_700C_mL=b["gas"]["volume_above_700C_mL"],
                         gas_between_heaters_above_700C_mL=b["gas"]["between_heaters_above_700C_mL"],
                         time_above_700C_s=(b["gas"]["stirred_tank_time_above_700C_s"] if pre == "off" else
                                            round(b["gas"]["stirred_tank_time_above_700C_s"] +
                                                  (ch["tube_residence_s"] if ch else 0.881), 3)),
                         time_above_700C_cell_s=b["gas"]["stirred_tank_time_above_700C_s"],
                         window_hottest_C=b["viewport_glass"]["hottest_C"],
                         window_MPa=b["viewport_glass"]["peak_tension_MPa_scaled"],
                         top_flange_max_C=pm.get("TOP_FLANGE", {}).get("B"),
                         top_flange_settled_C=settled("TOP_FLANGE"),
                         top_connector_max_C=pm.get("CONNECTOR_T", {}).get("B"),
                         top_connector_settled_C=settled("CONNECTOR_T"),
                         in_coupling_C=pm.get("IN_COUPLING", {}).get("B"), in_kfring_C=pm.get("IN_KFRING", {}).get("B"),
                         ex_kfring_C=pm.get("EX_KFRING", {}).get("B"),
                         C2H2_ppm=round(ch["carbon_species_ppm"]["C2H2"], 1) if ch else None,
                         iterations=conv.get("iteration"),
                         center_change_last_200_K=(conv.get("change_last_200_it_K") or [None])[0],
                         source=f"options/out/b/{name}_summary.json"))
    # ---------------------------------------------------------------- C
    c = load(OUT / "c_pre750.json")
    g = load(OUT / "c_gas1d.json")["results"]
    chem = load(OUT / "c_chem1d.json")["results"]
    ws = load(OUT / "c_pre750_window_stress.json")
    for pre in ("off", "750", "850", "950"):
        r = dict(case=f"C ({pre})", layout="hot-wall tube", preheat=pre, T_set="furnace 750",
                 preheat_residence_s=g[pre]["preheat_zone_residence_s"] if pre != "off" else None,
                 time_above_700C_s=g[pre]["time_above_700C_before_coupon_s"],
                 gas_C_at_coupon_1D=round(g[pre]["gas_C_at_coupon"], 1),
                 outlet_coupling_x440_C=round(g[pre]["wall_C_at_outlet_coupling_x440"], 1),
                 C2H2_ppm=chem[pre]["at_coupon_center_ppm"]["C2H2"], CH4_ppm=chem[pre]["at_coupon_center_ppm"]["CH4"],
                 C2H6_ppm=chem[pre]["at_coupon_center_ppm"]["C2H6"], source="options/out/c_gas1d.json, c_chem1d.json")
        if pre == "750" and c:
            conv = c["convergence"]
            r.update(coupon_center_C=c["coupon_top"]["center_C"], offset_K=c["coupon_top"]["offset_from_setpoint_K"],
                     spread_15mm_K=c["coupon_top"]["range_K"], spread_13mm_K=c["squares"]["13mm"]["range_K"],
                     pm5K_square_mm=c["uniform_zone_coupon"]["square_pm5K_mm"],
                     gas_above_700C_mL=round(c["gas"]["volume_above_700C_L_full"] * 1e3, 1),
                     time_above_700C_s_3D_growth_zone=c["gas"].get("time_above_700C_s_upstream_of_coupon"),
                     window_hottest_C=c["window"]["outer_face"]["max_C"], window_coldest_C=c["window"]["outer_face"]["min_C"],
                     window_MPa=ws["window_flat"]["max_principal_MPa"] if ws else None,
                     iterations=conv.get("iteration"),
                     center_change_last_200_K=(conv.get("coupon_change_last_200_it_K") or [None])[0],
                     source=r["source"] + "; options/out/c_pre750.json")
        rows.append(r)
    cm, wm = load(OUT / "c_med750.json"), load(OUT / "c_med750_window_stress.json")
    if cm:                                    # the mesh check: C at preheat 750 on the medium mesh
        conv = cm["convergence"]
        rows.append(dict(case="C (750), medium mesh", layout="hot-wall tube", preheat="750", T_set="furnace 750",
                         coupon_center_C=cm["coupon_top"]["center_C"],
                         offset_K=cm["coupon_top"]["offset_from_setpoint_K"], spread_15mm_K=cm["coupon_top"]["range_K"],
                         spread_13mm_K=cm["squares"]["13mm"]["range_K"],
                         pm5K_square_mm=cm["uniform_zone_coupon"]["square_pm5K_mm"],
                         gas_above_700C_mL=round(cm["gas"]["volume_above_700C_L_full"] * 1e3, 1),
                         window_hottest_C=cm["window"]["outer_face"]["max_C"],
                         window_coldest_C=cm["window"]["outer_face"]["min_C"],
                         window_MPa=wm["window_flat"]["max_principal_MPa"] if wm else None,
                         iterations=conv.get("iteration"),
                         center_change_last_200_K=(conv.get("coupon_change_last_200_it_K") or [None])[0],
                         source="options/out/c_med750.json"))
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(OUT / "options_summary.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    (OUT / "options_summary.json").write_text(json.dumps(rows, indent=1) + "\n")
    (OUT / "options_summary.md").write_text(markdown(rows))
    return rows


def _f(v, nd=1):
    if v is None or v == "":
        return "n/a"
    if isinstance(v, str):
        return v
    return f"{v:,.{nd}f}"


def _num(v):
    return v if isinstance(v, (int, float)) else 1.0


def _window(r):
    if r.get("window_MPa") is None and r.get("window_hottest_C") is None:
        return "n/a"
    t = (f"{r['window_coldest_C']:.0f} to {r['window_hottest_C']:.0f}" if r.get("window_coldest_C") is not None
         else f"{_f(r.get('window_hottest_C'))} hottest")
    return f"{t} / {_f(r.get('window_MPa'))}"


def markdown(rows):
    """The README's results table (one line per case)."""
    cols = [("Case", lambda r: r["case"]), ("Preheat", lambda r: r["preheat"]),
            ("Coupon center, °C", lambda r: _f(r.get("coupon_center_C"))),
            ("Below set point, K", lambda r: _f(r.get("offset_K"))),
            ("Spread 15 mm, K", lambda r: _f(r.get("spread_15mm_K"))),
            ("Spread 13 mm, K", lambda r: _f(r.get("spread_13mm_K"))),
            ("±5 K square, mm", lambda r: _f(r.get("pm5K_square_mm"), 0)),
            ("Heater W (bottom / top)", lambda r: "n/a" if r.get("heater_W") is None else
             (_f(r["heater_W"]) + (f" / {_f(r['heater_top_W'])}" if r.get("heater_top_W") is not None else ""))),
            ("Gas above 700 °C, mL", lambda r: _f(r.get("gas_above_700C_mL"))),
            ("Time above 700 °C before the coupon, s", lambda r: _f(r.get("time_above_700C_s"),
                                                                     3 if _num(r.get("time_above_700C_s")) < 0.2 else 2)),
            ("Window °C / peak tension MPa", _window),
            ("C₂H₂ at the catalyst, ppm", lambda r: _f(r.get("C2H2_ppm"), 0))]
    out = ["| " + " | ".join(c for c, _ in cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(str(f(r)) for _, f in cols) + " |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    for r in main():
        print({k: v for k, v in r.items() if k != "source"})

#!/usr/bin/env python3
"""Option C sweep, 1D part: for every case of a design, the whole tube's thermal history (options/c_gas1d.py, at the
case's flow, mixture and set points) and the gas-phase chemistry along it (CRECK C1-C3 HT, the plug-flow march of
options/c_chem1d.py: each 5 mm ring an isothermal constant-pressure batch reactor for the ring's residence time).

Per case it writes one row of out/1d/<design>.csv:
- the gas and wall temperature at the coupon (x = 0; the 1D model has no slots, so out/3d corrects the coupon);
- time above 700 C before the coupon, the time from inlet to coupon, the preheat zone's residence, and the
  Arrhenius integral int exp(-E_p / k_B T) dt of the gas's history (E_p = 1.527 eV, the twin's calibrated ethylene
  pyrolysis energy), which out/growth turns into the twin's own first-order conversion;
- the species at the coupon's center (ppm) and the carbon shares of ethylene left, saturates (CH4, C2H6), the
  faster growth feedstocks (C2H2 and the C3 and C4 unsaturates) and tar (benzene, naphthalene, cyclopentadiene);
- the O-ring couplings' wall temperatures (inlet x = -800, outlet x = +440) and the heat each furnace puts into the
  tube.

    python options/sweep-c/run1d.py doe/runner_1d.csv --workers 1          # about 2.5 s per case per worker
    python options/sweep-c/run1d.py doe/runner_1d.csv --featured            # also the along-tube histories
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import c_gas1d as G1  # noqa: E402

KB = 8.617333262e-5
E_P = 1.5271            # eV, twin/data/truth_growth_params.json (PR 76): C2H4 pyrolysis apparent activation energy
HIST_SPECIES = ("C2H4", "C2H6", "CH4", "C2H2", "C4H4", "C4H6", "C6H6", "H")
_G = None


def gas():
    global _G
    if _G is None:
        import cantera as ct
        _G = ct.Solution(str(C.MECH))
    return _G


def march(X_in: dict, T_K, dt_s, record_idx=(), hist=False):
    """Plug flow through rings; returns {index: Y after that ring} and, if asked, per-ring mole fractions."""
    import cantera as ct
    g = gas()
    g.TPX = 300.0, C.P_ATM, X_in
    Y = g.Y.copy()
    rec, H = {}, []
    ih = [g.species_index(s) for s in HIST_SPECIES]
    for i, (T, dt) in enumerate(zip(T_K, dt_s)):
        g.TPY = float(T), C.P_ATM, Y
        if T > 500.0:
            r = ct.IdealGasConstPressureReactor(g, energy="off", clone=False)
            net = ct.ReactorNet([r])
            net.advance(float(dt))
            Y = r.phase.Y.copy()
            g.TPY = float(T), C.P_ATM, Y
        if i in record_idx:
            rec[i] = Y.copy()
        if hist:
            H.append(g.X[ih] * 1e6)
    return rec, (np.array(H) if hist else None)


def composition(Y) -> dict:
    g = gas()
    g.TPY = 300.0, C.P_ATM, Y
    X = g.X
    nC = np.array([g.n_atoms(s, "C") for s in g.species_names])
    cx = nC * X
    tot = cx.sum()
    share = lambda names: float(sum(cx[g.species_index(s)] for s in names if s in g.species_names) / tot)  # noqa
    out = {f"x_{s}_ppm": float(X[g.species_index(s)] * 1e6) for s in C.REPORT if s in g.species_names}
    out.update(cshare_C2H4=share(("C2H4",)), cshare_saturated=share(C.SATURATED), cshare_active=share(C.ACTIVE),
               cshare_tar=share(C.TAR), cshare_C2H2=share(("C2H2",)),
               cshare_other=float(1.0 - share(("C2H4",)) - share(C.SATURATED) - share(C.ACTIVE) - share(C.TAR)))
    out["p_C2H4_kPa"] = float(X[g.species_index("C2H4")] * C.P_ATM / 1e3)
    return out


def gas_heat(X: dict, sccm: float, mdot: float, T_K: float) -> float:
    """Heat (W) the gas takes from room temperature to T_K: mdot times the integral of cp."""
    p, _ = G1.gas_tables(X, sccm)
    T = np.linspace(295.15, T_K, 50)
    return float(mdot * np.trapezoid(np.interp(T, p["T"], p["cp"]), T))


def body_heat(r, xc, heated, body):
    """Heat (W) the furnace channel puts into the tube over one furnace body (q_out > 0 into the tube)."""
    m = np.abs(r["x_mm"] - xc) <= body / 2.0
    return float(r["q_out"][m].sum())


def run_case(c: dict, featured=False) -> tuple[dict, dict | None]:
    X = C.mixture(c["r"], c["dil"], c["inert"], c["water_ppm"])
    r = G1.solve(c["Tp_C"], c["Tf_C"], gas=X, sccm=c["Q_sccm"])
    x, Tg = r["x_mm"], r["Tg"]
    t = 0.5 * (r["t_edge"][:-1] + r["t_edge"][1:])
    dt = np.diff(np.concatenate([[0.0], 0.5 * (t[1:] + t[:-1]), [t[-1] + 0.5 * (t[-1] - t[-2])]]))  # c_chem1d.py
    up = x < 0.0
    i_c = int(np.where(up)[0][-1])                    # last ring before the coupon's center
    i_t = int(np.where(x < 7.5)[0][-1])               # ring ending 5 mm past the center (c_chem1d's trailing edge)
    m = x < 7.5
    rec, H = march(X, Tg[m], dt[m], record_idx=(i_c, i_t), hist=featured)
    comp_c = composition(rec[i_c])
    comp_t = composition(rec[i_t])
    s = G1.summarize(r, "case")
    hot = (Tg > 973.15) & up
    pf, gf = G1.OC["preheat_furnace"], G1.OC["growth_furnace"]
    row = dict(c)
    row.update(
        mdot_mg_s=r["mdot"] * 1e6, Re=float(r["Re"]),
        gas_C_at_coupon=s["gas_C_at_coupon"], wall_C_at_coupon=s["wall_C_at_coupon"],
        gas_C_at_x_m250=s["gas_C_at_x_m250"], gas_C_leaving_preheat=s["gas_C_leaving_preheat_zone"],
        time_inlet_to_coupon_s=float(dt[up].sum()), time_above_700C_before_coupon_s=float(dt[hot].sum()),
        time_above_700C_growth_zone_s=float(dt[hot & (x > -250.0)].sum()),
        time_within_25K_of_Tf_before_coupon_s=float(dt[up & (Tg > c["Tf_C"] + 273.15 - 25.0)].sum()),
        preheat_zone_residence_s=s["preheat_zone_residence_s"],
        arrhenius_int_s=float(np.sum(dt[up] * np.exp(-E_P / (KB * Tg[up])))),
        seal_inlet_C=s["wall_C_at_inlet_coupling_xm800"], seal_outlet_C=s["wall_C_at_outlet_coupling_x440"],
        wall_max_C_x220_440=s["wall_C_max_downstream_of_body_x220_440"],
        heat_to_tube_growth_W=body_heat(r, gf["x_center"], gf["heated_length"], gf["body_length"]),
        heat_to_tube_preheat_W=body_heat(r, pf["x_center"], pf["heated_length"], pf["body_length"]),
        heat_into_heated_zone_growth_W=body_heat(r, gf["x_center"], gf["heated_length"], gf["heated_length"]),
        heat_into_heated_zone_preheat_W=body_heat(r, pf["x_center"], pf["heated_length"], pf["heated_length"]),
        gas_heat_to_coupon_W=gas_heat(X, c["Q_sccm"], r["mdot"], float(Tg[i_c])),
    )
    row.update({k: v for k, v in comp_c.items()})
    row.update({f"trail_{k}": v for k, v in comp_t.items() if k in ("x_C2H2_ppm", "cshare_C2H4", "cshare_active",
                                                                    "cshare_tar")})
    hist = None
    if featured:
        hist = dict(x_mm=x[m].tolist(), gas_C=(Tg[m] - 273.15).tolist(), wall_C=(r["Tw"][m] - 273.15).tolist(),
                    t_s=np.cumsum(dt[m]).tolist(), species=list(HIST_SPECIES), X_ppm=H.tolist())
    return row, hist


def _work(args):
    c, featured = args
    t0 = time.time()
    try:
        row, hist = run_case(c, featured)
        row["seconds"] = round(time.time() - t0, 2)
        return row, hist, None
    except Exception as e:  # noqa: BLE001
        return dict(c), None, repr(e)[:300]


def read_design(path: Path) -> list[dict]:
    rows = []
    for r in csv.DictReader(open(path)):
        rows.append(dict(name=r["name"], Q_sccm=float(r["Q_sccm"]), r=float(r["r"]), dil=float(r["dil"]),
                         inert=r["inert"], water_ppm=float(r["water_ppm"] or 0.0), Tp_C=C.tp_value(r["Tp_C"]),
                         Tf_C=float(r["Tf_C"]), plane=r.get("plane", "")))
    return rows


FEATURED = ("Tf750_Q1200_r1.4_d0.00none_w0_poff", "Tf750_Q1200_r1.4_d0.00none_w0_p750",
            "Tf700_Q1200_r1.4_d0.00none_w0_poff", "Tf800_Q1200_r1.4_d0.00none_w0_poff",
            "Tf750_Q300_r1.4_d0.00none_w0_poff", "Tf750_Q2000_r1.4_d0.00none_w0_poff",
            "Tf750_Q300_r1.4_d0.00none_w0_p750", "Tf750_Q2000_r1.4_d0.00none_w0_p750",
            "Tf750_Q1200_r4_d0.00none_w0_p750", "Tf750_Q1200_r0.25_d0.00none_w0_p750",
            "Tf750_Q1200_r1.4_d0.60He_w0_p750", "Tf750_Q1200_r1.4_d0.60Ar_w0_p750")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("design")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--featured", action="store_true", help="save the along-tube histories of FEATURED cases")
    a = ap.parse_args()
    path = Path(a.design) if Path(a.design).is_absolute() else C.HERE / a.design
    cases = read_design(path)
    if a.limit:
        cases = cases[:a.limit]
    out = C.OUT / "1d" / (path.stem + ".csv")
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        done = {r["name"] for r in csv.DictReader(open(out))}
    todo = [c for c in cases if c["name"] not in done]
    print(f"{len(cases)} cases, {len(done)} done, {len(todo)} to run", flush=True)
    hists = {}
    hfile = C.OUT / "1d" / "histories.json"
    if hfile.exists():
        hists = json.loads(hfile.read_text())
    fields = None
    if out.exists() and done:
        fields = next(csv.reader(open(out)))
    t0 = time.time()
    args = [(c, a.featured and c["name"] in FEATURED) for c in todo]
    if a.workers > 1:
        import multiprocessing as mp
        pool = mp.Pool(a.workers)
        it = pool.imap_unordered(_work, args, chunksize=1)
    else:
        it = map(_work, args)
    n = 0
    for row, hist, err in it:
        n += 1
        if err:
            print("FAILED", row["name"], err, flush=True)
            continue
        row["Tp_C"] = "off" if row["Tp_C"] is None else row["Tp_C"]
        if fields is None:
            fields = list(row.keys())
            with open(out, "w", newline="") as fh:
                csv.DictWriter(fh, fieldnames=fields).writeheader()
        with open(out, "a", newline="") as fh:
            csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore").writerow(row)
        if hist is not None:
            hists[row["name"]] = hist
            hfile.write_text(json.dumps(hists))
        if n % 25 == 0 or n == len(args):
            el = time.time() - t0
            print(f"{n}/{len(args)} in {el / 60:.1f} min ({el / n:.2f} s per case)", flush=True)


if __name__ == "__main__":
    main()

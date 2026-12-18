"""Species at the catalyst against preheat temperature, flow (residence), H2 fraction, water and O2, with
the spread from mechanism, wall-temperature bracket, heat-transfer coefficient, substrate-zone time and
the MFCs' standard temperature. Every case: preheater tube (pfr.Model.tube on profiles.wall_c, or run 2's
CFD profile when it exists), then the substrate zone held at the substrate temperature (pfr.Model.isothermal).

    python simulation/gas-chemistry/scripts/sweeps.py [--workers 3] [--only S1 S2 ...]

Writes out/sweeps/<sweep>.json (inputs, catalyst and tube-exit composition, hot residence, timings) and
out/sweeps/<sweep>.csv (the reported species in ppm). Agent-proposed defaults are marked in BASE.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "sweeps"

# Baseline: BYU's published recipe at the BYU flow (sizing.py "BYU growth A": 500 sccm H2 + 700 sccm C2H4 at
# 750 C, Hutchison 2008 thesis), substrate 750 C, the substrate zone 0.2 s (agent-proposed: about the
# 20 mm coupon's length at the gas speed leaving the tube), nominal wall bracket, Nu 3.66 (fully developed
# laminar flow, constant wall temperature), CRECK C1-C3 HT, segments 1 mm, sccm at 0 C.
BASE = dict(mech="creck", feed={"C2H4": 700.0, "H2": 500.0}, t_pre=750.0, t_sub=750.0, tau_sub=0.2,
            bracket="nominal", nu=3.66, ds=1.0, t_std=273.15)
TPRE = [None, 500.0, 550.0, 600.0, 650.0, 700.0, 750.0, 800.0, 850.0, 900.0, 950.0, 1000.0]
KEYS = ["C2H4", "H2", "CH4", "C2H2", "C2H6", "C3H6", "propyne", "C4H4", "C4H6", "C4H2", "C5H6", "C6H6", "C10H8",
        "H2O", "O2", "CO", "CO2", "CH2O"]


def scaled(feed: dict, total: float) -> dict:
    s = sum(feed.values())
    return {k: v * total / s for k, v in feed.items()}


def cases() -> dict[str, list[dict]]:
    C = {}
    # S1: preheat temperature, mechanism spread
    C["S1_mech"] = [dict(BASE, mech=m, t_pre=t) for m in ("creck", "abf", "aramco3", "norinaga") for t in TPRE]
    # S1b: wall bracket and heat-transfer coefficient (CRECK)
    C["S1_bracket"] = [dict(BASE, bracket=b, t_pre=t) for b in ("cold", "hot") for t in TPRE] + \
                      [dict(BASE, nu=8.0, t_pre=t) for t in TPRE]
    # S2: flow (residence) at BYU's composition
    C["S2_flow"] = [dict(BASE, feed=scaled(BASE["feed"], q), t_pre=t, total_sccm=q)
                    for t in (750.0, 850.0, 950.0) for q in (200.0, 300.0, 400.0, 600.0, 800.0, 1000.0, 1200.0)]
    # S3: H2 fraction at 30 % C2H4, Ar balance, 1200 sccm
    C["S3_h2"] = [dict(BASE, feed={"C2H4": 360.0, "H2": 1200.0 * h, "AR": 1200.0 * (0.70 - h)} if h < 0.70 else
                       {"C2H4": 360.0, "H2": 840.0}, t_pre=t, h2_frac=h)
                  for t in (750.0, 900.0) for h in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7)]
    # S4a: water added directly (ppm of the total), S4b: O2 added for the preheater to burn into water
    C["S4_water"] = [dict(BASE, feed=dict(BASE["feed"], H2O=1200.0 * w * 1e-6), t_pre=t, h2o_ppm=w)
                     for t in (750.0, 900.0) for w in (0.0, 5.0, 50.0, 200.0, 1000.0, 2000.0)]
    C["S4_o2"] = [dict(BASE, mech=m, feed=dict(BASE["feed"], O2=1200.0 * o * 1e-6, AR=1200.0 * o * 1e-6 * 99.0),
                       t_pre=t, o2_ppm=o, precondition=(m != "aramco3"))
                  # AramcoMech with the preconditioner failed or broke the O balance on 14 of 21 of these
                  # cases (first run, 2026-12-11), so it runs on the direct solver here
                  for m in ("creck", "aramco3") for t in (None, 500.0, 600.0, 700.0, 750.0, 800.0, 900.0)
                  for o in (25.0, 250.0, 1000.0)]
    # S5: substrate zone time and temperature
    C["S5_sub"] = [dict(BASE, t_pre=tp, t_sub=ts, tau_sub=tau) for tp in (None, 750.0) for ts in (550.0, 650.0, 750.0, 850.0, 950.0)
                   for tau in (0.05, 0.2, 0.5, 2.0)]
    # S6: MFC standard temperature (Alicat default 25 C)
    C["S6_tstd"] = [dict(BASE, t_pre=t, t_std=ts) for t in (750.0, 900.0) for ts in (273.15, 298.15)]
    # S7: other published recipes through the same preheater (sizing.py)
    C["S7_recipes"] = [dict(BASE, feed=f, t_pre=t, t_sub=tsub, recipe=n) for n, f, tsub in (
        ("BYU growth B (Wood 2011)", {"H2": 193.0, "C2H4": 129.0}, 750.0),
        ("Robofurnace (Oliver 2013)", {"HE": 400.0, "H2": 100.0, "C2H4": 100.0}, 750.0),
        ("MIT cold-wall (Giannetto 2023, no alkyne)", {"H2": 302.0, "C2H4": 121.0, "AR": 175.0}, 650.0),
        ("BYU infiltration (Wood 2011)", {"AR": 199.5, "C2H4": 189.9}, 900.0)) for t in TPRE]
    return C


_MODELS = {}


def _model(mech, precondition=True):
    import mechanisms as M
    import pfr
    if (mech, precondition) not in _MODELS:
        _MODELS[(mech, precondition)] = pfr.Model(M.yaml_path(mech), precondition=precondition)
    return _MODELS[(mech, precondition)]


def run_one(c: dict) -> dict:
    import pfr
    import profiles as P
    import species as S
    t0 = time.time()
    m = _model(c["mech"], c.get("precondition", True))
    if "AR" in c["feed"] and "AR" not in m.gas.species_names:
        c = dict(c, feed={("Ar" if k == "AR" else k): v for k, v in c["feed"].items()})
    if "HE" in c["feed"] and "HE" not in m.gas.species_names:
        c = dict(c, feed={("He" if k == "HE" else k): v for k, v in c["feed"].items()})
    feed = {k: v for k, v in c["feed"].items() if v > 0}
    if any(k not in m.gas.species_names for k in feed):
        return {"case": c, "error": f"species missing in {c['mech']}: {[k for k in feed if k not in m.gas.species_names]}"}
    sccm = sum(feed.values())
    wf = (lambda s: P.wall_c(s, c["t_pre"], c["bracket"]))
    try:
        r = pfr.run_case(m, feed, sccm, c["t_pre"], c["t_sub"], c["bracket"], nu=c["nu"], ds_mm=c["ds"],
                         tau_sub_s=c["tau_sub"], t_std=c["t_std"], wall_fn=wf)
    except Exception as e:  # recorded, not hidden
        return {"case": c, "error": str(e).strip().splitlines()[:4]}
    tr = r["track"]
    T, t = tr["T_K"], tr["t_s"]
    tp = c["t_pre"] if c["t_pre"] is not None else 25.0
    hot = T > tp + 273.15 - 50.0
    out = {"case": c, "sccm": sccm,
           "t_tube_s": float(t[-1]), "t_hot_s": float(np.sum(np.diff(t)[hot[1:]])) if c["t_pre"] else 0.0,
           "T_gas_max_C": float(T.max() - 273.15), "T_exit_C": float(r["T_out_K"] - 273.15),
           "X_exit": S.table(m.gas, c["mech"], r["X_out"], KEYS),
           "X_cat": S.table(m.gas, c["mech"], r["X_cat"], KEYS),
           "cpu_s": time.time() - t0}
    # carbon balance check: C atoms per mole of gas, inlet vs catalyst (gas phase only, no deposition)
    m.gas.TPX = 300.0, pfr.P_ATM, feed
    c_in = m.gas.elemental_mole_fraction("C") if "C" in m.gas.element_names else float("nan")
    m.gas.TPX = 300.0, pfr.P_ATM, r["X_cat"]
    c_out = m.gas.elemental_mole_fraction("C")
    nC_in = sum(v * m.gas.n_atoms(k, "C") for k, v in feed.items()) / sccm
    out["carbon_check"] = {"elemental_C_fraction_in": c_in, "elemental_C_fraction_cat": c_out}
    if "O" in m.gas.element_names:
        m.gas.TPX = 300.0, pfr.P_ATM, feed
        o_in = m.gas.elemental_mole_fraction("O")
        m.gas.TPX = 300.0, pfr.P_ATM, r["X_cat"]
        o_cat = m.gas.elemental_mole_fraction("O")
        out["oxygen_check"] = {"elemental_O_fraction_in": o_in, "elemental_O_fraction_cat": o_cat,
                               "min_mole_fraction_cat": float(np.min(r["X_cat"]))}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--mechs", nargs="*", help="rerun only these mechanisms' cases and merge into the existing file")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    allc = cases()
    for name, cl in allc.items():
        if a.only and name not in a.only:
            continue
        t0 = time.time()
        keep = []
        if a.mechs and (OUT / f"{name}.json").exists():
            keep = [r for r in json.loads((OUT / f"{name}.json").read_text())["results"] if r["case"]["mech"] not in a.mechs]
            cl = [c for c in cl if c["mech"] in a.mechs]
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            res = list(ex.map(run_one, cl))
        res = keep + res
        (OUT / f"{name}.json").write_text(json.dumps({"sweep": name, "base": BASE, "results": res,
                                                       "wall_s": time.time() - t0}, indent=1, default=float))
        with open(OUT / f"{name}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["mech", "bracket", "nu", "t_pre_C", "t_sub_C", "tau_sub_s", "sccm", "t_std_K", "feed",
                        "t_hot_s", "t_tube_s", "T_gas_max_C"] + [f"{k}_ppm_at_catalyst" for k in KEYS] + ["error"])
            for r in res:
                c = r["case"]
                feed = ";".join(f"{k}={v:.4g}" for k, v in c["feed"].items())
                if "error" in r:
                    w.writerow([c["mech"], c["bracket"], c["nu"], c["t_pre"], c["t_sub"], c["tau_sub"], "", c["t_std"], feed,
                                "", "", ""] + [""] * len(KEYS) + [r["error"]])
                    continue
                w.writerow([c["mech"], c["bracket"], c["nu"], "off" if c["t_pre"] is None else c["t_pre"], c["t_sub"],
                            c["tau_sub"], round(r["sccm"], 2), c["t_std"], feed, round(r["t_hot_s"], 4), round(r["t_tube_s"], 3),
                            round(r["T_gas_max_C"], 1)] + [f"{r['X_cat'][k] * 1e6:.4g}" for k in KEYS] + [""])
        nerr = sum(1 for r in res if "error" in r)
        print(f"{name}: {len(res)} cases, {nerr} errors, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()

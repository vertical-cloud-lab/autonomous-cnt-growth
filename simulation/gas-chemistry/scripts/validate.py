"""Validation of the candidate mechanisms against published, measured ethylene pyrolysis products.

V1  Norinaga, Janardhanan, Deutschmann, Int. J. Chem. Kinet. 40, 199 (2008), doi:10.1002/kin.20302,
    Fig. 5: pure C2H4 at 8 kPa, flow reactor, 0.5 s space time in a 40 mm quasi-isothermal zone at 1073 to
    1373 K. This is the published validation case of the Norinaga-Deutschmann mechanism (the one built
    for carbon CVD) and is used here for all candidates. Modeled two ways: (a) the isothermal zone alone
    (0.5 s at the nominal temperature), (b) with the measured axial temperature profile when its
    digitization (Fig. 2) is available.
V2  Plata's MIT thesis (2009, hdl:1721.1/53118), Ch. 4 Fig. 3: C2H4/H2 = 70/330 sccm through a 4 mm ID
    quartz preheater with a 75 mm heated zone, 1 atm, 690 to 1040 C (thermocouple on the tube's outside at
    the coil center); species sampled after the preheater. The CNT thermal-treatment case (Meshot et al.
    2009 used this rig).
V3  Nessim's MIT thesis (2009, hdl:1721.1/53249), Fig. 9.4: C2H4/H2/Ar = 150/400/200 sccm, 22 mm ID tube,
    two preheat zones at 710 to 770 C and a growth zone at 475 C, 1 atm. Zone lengths are not stated, so
    two lengths bracket it (agent-proposed).

Metric: log10(model / measured) for every species and condition; per species the median and the
spread. Measured values carry the authors' uncertainty plus the reading uncertainty in each CSV.

    python simulation/gas-chemistry/scripts/validate.py [--mechs creck abf aramco3 gri30] [--cases V1 V2 V3]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import time
from pathlib import Path

import numpy as np

import mechanisms as M
import pfr
import species as S

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VD = ROOT / "literature" / "validation_data"
OUT = ROOT / "out" / "validation"


def read_csv(path: Path) -> list[dict]:
    with open(path) as f:
        lines = [ln for ln in f if not ln.lstrip().startswith("#") and ln.strip()]
    # an unquoted "1,3-C4H6" in a species column would split the row: protect it
    lines = [ln.replace(",1,3-C4H6,", ",1_3-C4H6,") for ln in lines]
    return list(csv.DictReader(lines))


def smooth_plateau(s, s0, s1, ramp, t_hi, t_lo=25.0):
    """Wall temperature: t_hi on [s0, s1], smoothstep ramps of length `ramp` outside, t_lo beyond (C)."""
    if s0 <= s <= s1:
        return t_hi
    d = (s0 - s) if s < s0 else (s - s1)
    if d >= ramp:
        return t_lo
    u = 1.0 - d / ramp
    return t_lo + (t_hi - t_lo) * u * u * (3 - 2 * u)


# ---------------------------------------------------------------------------------------------- V1
def v1(models: dict, profile_csv: Path | None = None) -> dict:
    data = read_csv(VD / "norinaga2008-fig5-ethylene-8kPa-pi.csv")
    temps = sorted({int(r["T_iso_K"]) for r in data})
    res = {"case": "V1 Norinaga 2008 Fig. 5", "points": []}
    for key, m in models.items():
        for T in temps:
            t0 = time.time()
            ts, Xs = m.isothermal(float(T), {"C2H4": 1.0}, 0.5, n_out=5, P=8000.0)
            X = Xs[-1]
            for r in [r for r in data if int(r["T_iso_K"]) == T]:
                canon = S.LIT.get(r["species"], r["species"])
                mv = S.value(m.gas, key, X, canon)
                meas = float(r["mole_fraction"])
                res["points"].append({"mech": key, "variant": "isothermal 0.5 s", "T_K": T, "species": canon,
                                      "measured": meas, "model": mv,
                                      "log10_ratio": math.log10(mv / meas) if mv > 0 and meas > 0 else None,
                                      "meas_rel_unc": float(r["reading_rel_uncertainty"])})
            res.setdefault("cpu_s", {}).setdefault(key, 0.0)
            res["cpu_s"][key] += time.time() - t0
    return res


# ---------------------------------------------------------------------------------------------- V2
PLATA_T = {"F3_1.50A": 690.0, "F3_1.75A": 860.0, "F3_1.86A": 920.0, "F3_2.00A": 1040.0}


def v2(models: dict, ramp_mm=(15.0,), dT=(0.0,), nu=3.66) -> dict:
    data = [r for r in read_csv(VD / "plata2009_thesis_effluent.csv") if r["condition_id"] in PLATA_T]
    res = {"case": "V2 Plata thesis Ch. 4 Fig. 3", "points": [], "tracks": {}}
    L, z0 = 300.0, 112.5            # 300 mm tube, 75 mm heated zone placed mid-tube (agent-proposed)
    area, d = math.pi / 4 * 0.004 ** 2, 0.004
    for key, m in models.items():
        for cid, Tset in PLATA_T.items():
            for rp in ramp_mm:
                for dt in dT:
                    T_hi = Tset + dt
                    wf = (lambda s, T_hi=T_hi, rp=rp: smooth_plateau(s, z0, z0 + 75.0, rp, T_hi))
                    tr, (Tout, X) = m.tube({"C2H4": 70.0, "H2": 330.0}, 400.0, wf, nu=nu, ds_mm=0.25, s0=0.0, s1=L,
                                           area_m2=area, d_m=d, record_mm=1.0)
                    a = tr.arrays()
                    hot = a["T_K"] > T_hi + 273.15 - 50
                    t_hot = float(np.sum(np.diff(a["t_s"])[hot[1:]]))
                    variant = f"ramp {rp:g} mm, wall {dt:+g} C"
                    res["tracks"][f"{key}|{cid}|{variant}"] = {"t_hot_s": t_hot, "T_max_C": float(a["T_K"].max() - 273.15),
                                                                "t_total_s": float(a["t_s"][-1])}
                    for r in [r for r in data if r["condition_id"] == cid]:
                        canon = S.LIT.get(r["species"])
                        if canon is None or canon in ("H2",):
                            continue
                        mv = S.value(m.gas, key, X, canon)
                        meas = float(r["value_atm"])
                        res["points"].append({"mech": key, "variant": variant, "T_C": Tset, "species": canon,
                                              "measured": meas, "model": mv,
                                              "log10_ratio": math.log10(mv / meas) if (mv == mv and mv > 0 and meas > 0) else None,
                                              "meas_unc_decades": float(r["plot_uncertainty_decades"] or 0.03)})
    return res


# ---------------------------------------------------------------------------------------------- V3
def v3(models: dict, zone_cm=(15.0, 30.0), nu=3.66) -> dict:
    data = read_csv(VD / "nessim2009_thesis_effluent.csv")
    def _num(v):
        try:
            return float(v)
        except ValueError:
            return None
    temps = sorted({_num(r["preheat_T_C"]) for r in data if (_num(r["preheat_T_C"]) or 0) > 100})
    res = {"case": "V3 Nessim thesis Fig. 9.4", "points": [], "tracks": {}}
    area, d = math.pi / 4 * 0.022 ** 2, 0.022
    for key, m in models.items():
        for Lz in zone_cm:
            Lmm = Lz * 10.0
            s_in, s_end = 100.0, 100.0 + 3 * Lmm      # 100 mm of tube before the furnace, three zones, 100 mm after
            for T in temps:
                def wf(s, T=T, Lmm=Lmm):
                    if s < s_in:
                        return smooth_plateau(s, s_in, s_in, 50.0, T)
                    if s <= s_in + 2 * Lmm:
                        return T
                    if s <= s_end:
                        # zone 2 to zone 3 transition over 30 mm (agent-proposed)
                        u = min(max((s - (s_in + 2 * Lmm)) / 30.0, 0.0), 1.0)
                        return T + (475.0 - T) * u * u * (3 - 2 * u)
                    return smooth_plateau(s, s_end, s_end, 50.0, 475.0)
                tr, (Tout, X) = m.tube({"C2H4": 150.0, "H2": 400.0, "AR": 200.0}, 750.0, wf, nu=nu, ds_mm=2.0,
                                       s0=0.0, s1=s_end + 100.0, area_m2=area, d_m=d, record_mm=10.0)
                a = tr.arrays()
                hot = a["T_K"] > T + 273.15 - 50
                t_hot = float(np.sum(np.diff(a["t_s"])[hot[1:]]))
                variant = f"zones {Lz:g} cm"
                res["tracks"][f"{key}|{T:g}|{variant}"] = {"t_hot_s": t_hot, "t_total_s": float(a["t_s"][-1])}
                for r in [r for r in data if r["preheat_T_C"] == f"{T:g}" or r["preheat_T_C"] == f"{int(T)}"]:
                    canon = S.LIT.get(r["species"])
                    if canon is None or canon in ("H2",) or r["species"] == "argon":
                        continue
                    mv = S.value(m.gas, key, X, canon)
                    meas = float(r["value_atm"])
                    res["points"].append({"mech": key, "variant": variant, "T_C": T, "species": canon,
                                          "measured": meas, "model": mv,
                                          "log10_ratio": math.log10(mv / meas) if (mv == mv and mv > 0 and meas > 0) else None,
                                          "identity": r.get("identity", ""),
                                          "meas_unc_decades": float(r["plot_uncertainty_decades"] or 0.03)})
    return res


def summarize(res: dict) -> dict:
    """Per mechanism, variant and species: median log10 ratio and the median absolute value."""
    out = {}
    for p in res["points"]:
        if p["log10_ratio"] is None:
            continue
        k = (p["mech"], p["variant"], p["species"])
        out.setdefault(k, []).append(p["log10_ratio"])
    summ = {}
    for (mech, var, sp), v in out.items():
        v = np.array(v)
        summ.setdefault(mech, {}).setdefault(var, {})[sp] = {"n": int(v.size), "median_log10": float(np.median(v)),
                                                           "median_abs_log10": float(np.median(np.abs(v)))}
    for mech in summ:
        for var in summ[mech]:
            allv = [x["median_abs_log10"] for x in summ[mech][var].values()]
            summ[mech][var]["_all"] = {"species": len(allv), "median_abs_log10": float(np.median(allv)),
                                       "mean_abs_log10": float(np.mean(allv))}
    return summ


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mechs", nargs="*", default=["creck", "abf", "aramco3", "gri30"])
    ap.add_argument("--cases", nargs="*", default=["V1", "V2", "V3"])
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    models = {k: pfr.Model(M.yaml_path(k)) for k in a.mechs}
    for c in a.cases:
        t0 = time.time()
        res = {"V1": v1, "V2": v2, "V3": v3}[c](models)
        res["summary"] = {f"{m}": {v: d for v, d in vv.items()} for m, vv in summarize(res).items()}
        res["wall_s"] = time.time() - t0
        (OUT / f"{c}.json").write_text(json.dumps(res, indent=1, default=float))
        print(c, f"{res['wall_s']:.0f}s")
        for mech, vv in res["summary"].items():
            for var, d in vv.items():
                print(f"  {mech:8s} {var:28s} all-species median |log10| = {d['_all']['median_abs_log10']:.2f}  ",
                      " ".join(f"{sp}:{x['median_log10']:+.2f}" for sp, x in d.items() if sp != "_all"))


if __name__ == "__main__":
    main()

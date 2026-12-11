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

V1b Norinaga 2008 again, with the measured Fig. 2 temperature profile imposed on the idealized 9.7 mm x
    440 mm tube (the authors' own plug-flow setup), two flow readings (0.5 s in the 92 mm zone at the
    nominal temperature, or 0.05 m/s inlet velocity at 298 K).
V4  Nakashio, Sakai, Haraguchi, Kagaku Kogaku 36, 1223 (1972), doi:10.1252/kakoronbunshu1953.36.1223,
    Figs. 2-5: 10-15% C2H4 in H2 at 1 atm in an annular reactor (8 mm i.d. / 6 mm o.d.), measured axial
    temperature profiles imposed, Tmax 900, 1000 and 1100 C, tau_e = S L P / (Ft R Tmax) from 0.008 to
    0.9 s. The H2-rich, 1 atm, about 1 s case closest to this instrument. L is not stated: 60 cm nominal,
    50 and 70 cm for CRECK; the 1,000 C profile (not shown) is bracketed by scaling either measured one.

Metric: log10(model / measured) for every species and condition; per species the median and the
spread. Measured values carry the authors' uncertainty plus the reading uncertainty in each CSV.

    python simulation/gas-chemistry/scripts/validate.py [--mechs creck abf aramco3 gri30] [--cases V1 V1b V2 V3 V4] [--workers 4]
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


# ---------------------------------------------------------------------------------------------- V1b
NORINAGA_D_M = 0.0097          # idealized model tube, 9.7 mm i.d., 440 mm long (Norinaga 2008, Fig. 1 right)
NORINAGA_L_MM = 440.0
NORINAGA_ZONE_MM = (174.0, 266.0)   # idealized 92 mm deposition space


def norinaga_profiles() -> dict:
    """Fig. 2 measured T(x) per nominal isothermal temperature, blanks filled (see the CSV notes).

    A blank (marker hidden under other series) is interpolated in nominal temperature between the
    series that are visible at the same x; where none is visible, the notes' mid-range value is used.
    """
    rows = read_csv(VD / "norinaga2008-fig2-temperature-profiles-pi.csv")
    noms = [1373, 1323, 1273, 1223, 1173, 1123, 1073]
    default = {0.0: 372.0, 0.008: 435.0, 0.432: 368.0, 0.438: 304.0}
    xs, table = [], {n: [] for n in noms}
    for r in rows:
        x = float(r["x_m"])
        xs.append(x)
        vis = {n: float(r[f"T_{n}_K"]) for n in noms if r[f"T_{n}_K"].strip()}
        for n in noms:
            if n in vis:
                table[n].append(vis[n])
                continue
            lo = [m for m in vis if m < n]
            hi = [m for m in vis if m > n]
            if lo and hi:
                a, b = max(lo), min(hi)
                table[n].append(vis[a] + (vis[b] - vis[a]) * (n - a) / (b - a))
            elif x in default:
                table[n].append(default[x])
            else:
                near = min(vis, key=lambda m: abs(m - n))
                table[n].append(vis[near])
    return {n: (np.array(xs) * 1e3, np.array(table[n])) for n in noms}


def _sccm_for_molar(n_kmol_s: float) -> float:
    return n_kmol_s / pfr.molar_flow_kmol_s(1.0)


def v1b(models: dict, flows=("tau 0.5 s in zone", "u_in 0.05 m/s")) -> dict:
    """Norinaga 2008 Fig. 5 with the measured Fig. 2 profile imposed, as the authors modeled it.

    Flow variants: (a) the flow that gives a 0.5 s space time in the idealized 92 mm zone at the nominal
    temperature, (b) a 0.05 m/s inlet velocity at 298 K for every temperature (Fig. 4 caption).
    """
    data = read_csv(VD / "norinaga2008-fig5-ethylene-8kPa-pi.csv")
    prof = norinaga_profiles()
    P = 8000.0
    area = math.pi / 4 * NORINAGA_D_M ** 2
    zone_m = (NORINAGA_ZONE_MM[1] - NORINAGA_ZONE_MM[0]) * 1e-3
    R = 8314.462618
    res = {"case": "V1b Norinaga 2008 Fig. 5, measured Fig. 2 profile imposed", "points": [], "tracks": {}}
    for key, m in models.items():
        for T, (xmm, Tk) in sorted(prof.items()):
            for fv in flows:
                if fv.startswith("tau"):
                    n = P * area * (zone_m / 0.5) / (R * T)
                else:
                    n = P * area * 0.05 / (R * 298.15)
                sccm = _sccm_for_molar(n)
                wf = (lambda s, xmm=xmm, Tk=Tk: float(np.interp(s, xmm, Tk)) - 273.15)
                t0 = time.time()
                tr, (Tout, X) = m.tube({"C2H4": 1.0}, sccm, wf, ds_mm=1.0, s0=0.0, s1=NORINAGA_L_MM,
                                       T_in_K=float(Tk[0]), area_m2=area, d_m=NORINAGA_D_M, energy=False,
                                       P=P, record_mm=5.0)
                a = tr.arrays()
                inzone = (a["s_mm"] >= NORINAGA_ZONE_MM[0]) & (a["s_mm"] <= NORINAGA_ZONE_MM[1])
                t_zone = float(np.interp(NORINAGA_ZONE_MM[1], a["s_mm"], a["t_s"]) -
                               np.interp(NORINAGA_ZONE_MM[0], a["s_mm"], a["t_s"]))
                res["tracks"][f"{key}|{T}|{fv}"] = {"sccm": sccm, "t_zone_s": t_zone, "t_total_s": float(a["t_s"][-1]),
                                                    "cpu_s": time.time() - t0}
                for r in [r for r in data if int(r["T_iso_K"]) == T]:
                    canon = S.LIT.get(r["species"], r["species"])
                    mv = S.value(m.gas, key, X, canon)
                    meas = float(r["mole_fraction"])
                    res["points"].append({"mech": key, "variant": f"profile, {fv}", "T_K": T, "species": canon,
                                          "measured": meas, "model": mv,
                                          "log10_ratio": math.log10(mv / meas) if mv > 0 and meas > 0 else None,
                                          "meas_rel_unc": float(r["reading_rel_uncertainty"])})
    return res


# ---------------------------------------------------------------------------------------------- V4
NAKASHIO_AREA = math.pi / 4 * (0.008 ** 2 - 0.006 ** 2)   # annulus: 8 mm i.d. outer, 6 mm o.d. inner
NAKASHIO_DH = 0.002


def nakashio_profiles() -> dict:
    """Fig. 2 profiles; the 1,000 C series (profile not shown) is bracketed by scaling either measured one."""
    rows = read_csv(VD / "nakashio1972_fig2_temperature_profiles.csv")
    out = {}
    for run in ("Run 31", "Run 63"):
        z = np.array([float(r["distance_cm"]) for r in rows if r["run"] == run]) * 10.0
        T = np.array([float(r["T_C"]) for r in rows if r["run"] == run])
        out[run] = (z - z[0], T)          # each run's traverse starts at its first point
    def scaled(run, tmax):
        z, T = out[run]
        return z, 25.0 + (T - 25.0) * (tmax - 25.0) / (T.max() - 25.0)
    return {900: {"Run 31": out["Run 31"]},
            1000: {"Run 31 scaled to 1000 C": scaled("Run 31", 1000.0), "Run 63 scaled to 1000 C": scaled("Run 63", 1000.0)},
            1100: {"Run 63": out["Run 63"]}}


def v4(models: dict, L_cm=(60.0,), L_cm_creck=(50.0, 60.0, 70.0), ds_mm=5.0) -> dict:
    """Nakashio 1972: C2H4 in H2, 1 atm, annular reactor, measured T(z) imposed, tau_e = S L P / (Ft R Tmax)."""
    data = [r for r in read_csv(VD / "nakashio1972_ethylene_H2_pyrolysis.csv") if r["tau_e_s"] != "all"]
    prof = nakashio_profiles()
    R, P = 8314.462618, pfr.P_ATM
    res = {"case": "V4 Nakashio 1972 Figs. 3-5 (C2H4/H2, 1 atm)", "points": [], "tracks": {}}
    for key, m in models.items():
        Ls = L_cm_creck if key == "creck" else L_cm
        for tmax in (900, 1000, 1100):
            rows = [r for r in data if int(r["Tmax_C"]) == tmax]
            x_c2h4 = float(rows[0]["inlet_C2H4_mol_pct"]) / 100.0
            feed = {"C2H4": x_c2h4, "H2": 1.0 - x_c2h4}
            taus = sorted({float(r["tau_e_s"]) for r in rows})
            for pname, (z, Tz) in prof[tmax].items():
                for L in Ls:
                    for tau in taus:
                        n = NAKASHIO_AREA * L * 1e-2 * P / (tau * R * (tmax + 273.15))
                        sccm = _sccm_for_molar(n)
                        wf = (lambda s, z=z, Tz=Tz: float(np.interp(s, z, Tz)))
                        t0 = time.time()
                        tr, (Tout, X) = m.tube(feed, sccm, wf, ds_mm=ds_mm, s0=0.0, s1=float(z[-1]),
                                               T_in_K=float(Tz[0]) + 273.15, area_m2=NAKASHIO_AREA, d_m=NAKASHIO_DH,
                                               energy=False, record_mm=10.0)
                        a = tr.arrays()
                        hot = a["T_K"] > (Tz.max() + 273.15) - 50.0
                        t_hot = float(np.sum(np.diff(a["t_s"])[hot[1:]]))
                        variant = f"{pname}, L {L:g} cm"
                        res["tracks"][f"{key}|{tmax}|{tau:g}|{variant}"] = {"sccm": sccm, "t_hot_s": t_hot,
                                                                         "t_total_s": float(a["t_s"][-1]),
                                                                         "cpu_s": time.time() - t0}
                        for r in [r for r in rows if float(r["tau_e_s"]) == tau]:
                            try:
                                meas = float(r["mol_pct_exit_gas"]) / 100.0
                            except ValueError:
                                continue
                            canon = S.LIT.get(r["species"], r["species"])
                            mv = S.value(m.gas, key, X, canon)
                            res["points"].append({"mech": key, "variant": variant, "Tmax_C": tmax, "tau_e_s": tau,
                                                  "species": canon, "measured": meas, "model": mv,
                                                  "log10_ratio": math.log10(mv / meas) if (mv == mv and mv > 0 and meas > 0) else None,
                                                  "reading_unc": float(r["reading_unc_mol_pct"] or 0.05) / 100.0,
                                                  "flag": r.get("flag", "")})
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


CASES = {"V1": v1, "V1b": v1b, "V2": v2, "V3": v3, "V4": v4}


def _job(case: str, mech: str) -> dict:
    t0 = time.time()
    r = CASES[case]({mech: pfr.Model(M.yaml_path(mech))})
    r.setdefault("job_wall_s", {})[mech] = time.time() - t0
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mechs", nargs="*", default=["creck", "abf", "aramco3", "gri30", "norinaga"])
    ap.add_argument("--cases", nargs="*", default=list(CASES))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    t_all = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        futs = {(c, k): ex.submit(_job, c, k) for c in a.cases for k in a.mechs}
        for c in a.cases:
            res = None
            for k in a.mechs:
                r = futs[(c, k)].result()
                if res is None:
                    res = r
                    continue
                res["points"] += r["points"]
                for kk in ("tracks", "cpu_s", "job_wall_s"):
                    if kk in r:
                        res.setdefault(kk, {}).update(r[kk])
            old = OUT / f"{c}.json"
            if old.exists():   # keep other mechanisms' results already in the file
                prev = json.loads(old.read_text())
                res["points"] = [p for p in prev.get("points", []) if p["mech"] not in a.mechs] + res["points"]
                for kk in ("tracks", "cpu_s", "job_wall_s"):
                    keep = {k: v for k, v in prev.get(kk, {}).items() if k.split("|")[0] not in a.mechs}
                    res[kk] = {**keep, **res.get(kk, {})}
            res["summary"] = {f"{m}": {v: d for v, d in vv.items()} for m, vv in summarize(res).items()}
            res["wall_s"] = time.time() - t_all
            (OUT / f"{c}.json").write_text(json.dumps(res, indent=1, default=float))
            print(c, f"{res['wall_s']:.0f}s")
            for mech, vv in res["summary"].items():
                if mech not in a.mechs:
                    continue
                for var, d in vv.items():
                    print(f"  {mech:8s} {var:34s} all-species median |log10| = {d['_all']['median_abs_log10']:.2f}  ",
                          " ".join(f"{sp}:{x['median_log10']:+.2f}" for sp, x in d.items() if sp != "_all"))


if __name__ == "__main__":
    main()

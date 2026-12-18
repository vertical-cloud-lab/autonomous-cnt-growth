#!/usr/bin/env python3
"""Gas at the catalyst for every literature condition the catalyst model is fitted or checked on, and for the four
option C points of ../cases.py, from the CRECK C1-C3 HT mechanism (the one PR 87 and PR 89 use; chem/mech-cache).

Each literature reactor treats the gas before the catalyst differently, so each gets the history its source states
(isothermal, constant-pressure batch reactor, energy off, as ../../sweep-c/growth.py does for Meshot 2009):

- SabreTube (Meshot 2008, Meshot 2009, Bedewy 2009): C2H4/H2/He 120/310/180 sccm, 0.08 s at the preheater
  temperature Tp (under 0.1 s, Meshot 2009 p. 2478), then the gas cools before the chamber (cold wall), so the
  composition leaving the preheater is what reaches the catalyst.
- Plata 2009: C2H4/H2 70/330 sccm through a 4 mm pre-heater, about 130 ms transit and about 30 ms to reach
  temperature (thesis p. 152), so 0.10 s at Tp (agent-derived).
- Hart 2006, tube-furnace pre-treatment (thesis Figs. 7-10, 7-12, 7-13): C2H4/H2 100/500 sccm through a 22 mm ID
  quartz tube furnace at 720 to 800 C, then into the box chamber with the heated platform. The heated length is not
  in the dataset: 30.5 cm (a 12 in. Lindberg Mini-Mite zone, as in Li 2016's furnace) is assumed, which gives about
  3 s at temperature; 1.5 and 4.5 s bracket it.
- Hart 2006, heated pipe (Fig. 7-11): about 1000 C in about 0.1 s at 27.4 V (p. 276), C2H4/H2 50/200 sccm; 23 and
  16 V are scaled by power (V squared) from room temperature (agent-derived: 710 and 360 C); 100/500 sccm at 27.4 V
  gets 0.1 s x 250/600.
- Li 2016: hot-wall Mini-Mite, 22 mm ID, 775 C, C2H4/H2/He 100/100/400 sccm, sample 7 cm downstream of the furnace
  center: about 22 cm of heated tube before the sample, 2.2 s at 775 C (agent-derived).
- BYU (the twin's anchor): hot-wall 1 in. tube at 750 C, isothermal for the twin's fitted t_hw = 0.956 s at
  1,000 sccm, scaled by 1000/Q (twin/data/truth_growth_params.json, nuisance t_hw).
- Nessim 2009 thesis (preheat zones 1 and 2 at 650 to 770 C, growth zone 475 C; zone lengths not stated): 2.4 s at
  the preheat temperature (about 0.8 s per 10 cm, the dataset's own estimate, over an assumed 30 cm), bracketed
  1.2 and 4.8 s. A qualitative check only (different catalyst and growth temperature).
- Option C (the four points): PR 89's 1D tube model and plug-flow march (../../sweep-c/run1d.py run_case), the
  composition at the coupon's center.

    python transient-c/kinetics/chem_inputs.py          # writes kinetics/out/chem_inputs.json (cached per key)
"""
from __future__ import annotations

import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent                 # transient-c/kinetics
TC = HERE.parent                                       # transient-c
OPT = TC.parent                                        # options
SWEEP = OPT / "sweep-c"
sys.path.insert(0, str(SWEEP))
sys.path.insert(0, str(TC))
import common as SC  # noqa: E402  (sweep-c/common.py: paths, mechanism, species groups)

OUT = HERE / "out"
CACHE = OUT / "chem_inputs.json"
P_ATM = 101325.0

# species groups for the catalyst model (stable species only: radicals recombine in the cold-wall reactors' lines)
ACT_OTHER = ("C3H4-P", "C3H4-A", "C4H2", "C4H4", "C4H6")
TAR = ("C6H6", "C10H8", "C5H6", "FULVENE", "MCPTD")
SAT = ("CH4", "C2H6", "C3H8")
# the sweep's groups (growth.py M2 mapping): carbon shares with radicals
ACT_M2 = ("C2H2", "C2H3", "C3H4-P", "C3H4-A", "C3H3", "C4H2", "C4H4", "C4H6")
KB = 8.617333262e-5
E_P_REC = 1.5271

_G = None


def gas():
    global _G
    if _G is None:
        import cantera as ct
        _G = ct.Solution(str(SC.MECH))
    return _G


def iso(X0: dict, T_C: float | None, t_s: float) -> np.ndarray:
    """Mole fractions after t_s at T_C (isothermal, constant pressure); X0 unchanged if T_C is None or t_s is 0."""
    import cantera as ct
    g = gas()
    g.TPX = 300.0, P_ATM, X0
    if T_C is None or t_s <= 0:
        return g.X.copy()
    g.TPX = T_C + 273.15, P_ATM, X0
    r = ct.IdealGasConstPressureReactor(g, energy="off", clone=False)
    net = ct.ReactorNet([r])
    net.advance(float(t_s))
    return r.phase.X.copy()


def summarize(X: np.ndarray, X0: dict, T_hist=None) -> dict:
    """Grouped mole fractions and carbon shares at the catalyst."""
    g = gas()
    names = g.species_names
    xi = lambda s: float(X[names.index(s)]) if s in names else 0.0   # noqa: E731
    nC = np.array([g.n_atoms(s, "C") for s in names])
    cx = nC * X
    tot = cx.sum()
    share = lambda grp: float(sum(cx[names.index(s)] for s in grp if s in names) / tot)  # noqa: E731
    inert = sum(xi(s) for s in ("HE", "AR", "N2"))
    out = dict(X_C2H4=xi("C2H4"), X_C2H2=xi("C2H2"), X_ACT_other=sum(xi(s) for s in ACT_OTHER),
               X_TAR=sum(xi(s) for s in TAR), X_H2=xi("H2"), X_C3H6=xi("C3H6"), X_SAT=sum(xi(s) for s in SAT),
               X_inert=inert, X_C2H4_in=float(X0.get("C2H4", 0.0)), X_H2_in=float(X0.get("H2", 0.0)),
               cshare_C2H4=share(("C2H4",)), cshare_act_m2=share(ACT_M2), cshare_tar=share(TAR + ("C6H5", "C5H5")),
               cshare_sat=share(SAT), x_C6H6_ppm=xi("C6H6") * 1e6, x_C2H2_ppm=xi("C2H2") * 1e6)
    return out


def literature_conditions() -> list[dict]:
    """(key, X0, T_C, t_s, note) for every literature condition used."""
    rows = []
    sab = {"C2H4": 120 / 610, "H2": 310 / 610, "HE": 180 / 610}
    for Tp in (900, 950, 980, 1000, 1010, 1020, 1040, 1070, 1120):
        rows.append(dict(key=f"sabre_Tp{Tp}", X0=sab, T_C=float(Tp), t_s=0.08, src="Meshot 2008/2009, Bedewy 2009"))
    pla = {"C2H4": 70 / 400, "H2": 330 / 400}
    for Tp in (860, 920, 970, 1040, 1200):
        rows.append(dict(key=f"plata_Tp{Tp}", X0=pla, T_C=float(Tp), t_s=0.10, src="Plata 2009"))
    hart = {"C2H4": 100 / 600, "H2": 500 / 600}
    rows.append(dict(key="hart_fresh_100_500", X0=hart, T_C=None, t_s=0.0, src="Hart 2006 fresh"))
    for Tpre in (720, 740, 760, 780, 800):
        for t in (1.5, 3.0, 4.5):
            rows.append(dict(key=f"hart_tf{Tpre}_t{t:g}", X0=hart, T_C=float(Tpre), t_s=t, src="Hart 2006 tube furnace"))
    hp = {"C2H4": 50 / 250, "H2": 200 / 250}
    rows.append(dict(key="hart_hp27.4_50_200", X0=hp, T_C=1000.0, t_s=0.10, src="Hart 2006 heated pipe 27.4 V"))
    rows.append(dict(key="hart_hp23_50_200", X0=hp, T_C=710.0, t_s=0.10, src="Hart 2006 heated pipe 23 V"))
    rows.append(dict(key="hart_hp16_50_200", X0=hp, T_C=360.0, t_s=0.10, src="Hart 2006 heated pipe 16 V"))
    rows.append(dict(key="hart_hp27.4_100_500", X0=hart, T_C=1000.0, t_s=0.10 * 250 / 600, src="Hart 2006 heated pipe"))
    li = {"C2H4": 100 / 600, "H2": 100 / 600, "HE": 400 / 600}
    rows.append(dict(key="li2016_775", X0=li, T_C=775.0, t_s=2.2, src="Li 2016"))
    t_hw = 0.9557180937292801
    for nm, h2, c2h4 in (("byu_311_338", 311.0, 338.0), ("byu_400_600", 400.0, 600.0), ("byu_400_700", 400.0, 700.0)):
        Q = h2 + c2h4
        rows.append(dict(key=nm, X0={"C2H4": c2h4 / Q, "H2": h2 / Q}, T_C=750.0, t_s=t_hw * 1000.0 / Q,
                         src="BYU hot wall (twin t_hw)"))
    ne = {"C2H4": 150 / 750, "H2": 400 / 750, "AR": 200 / 750}
    rows.append(dict(key="nessim_off", X0=ne, T_C=None, t_s=0.0, src="Nessim 2009 no preheat"))
    for Tp in (650, 710, 750, 770):
        for t in (1.2, 2.4, 4.8):
            rows.append(dict(key=f"nessim_Tp{Tp}_t{t:g}", X0=ne, T_C=float(Tp), t_s=t, src="Nessim 2009 preheat"))
    return rows


def arrhenius_iso(T_C, t_s):
    return 0.0 if T_C is None else t_s * math.exp(-E_P_REC / (KB * (T_C + 273.15)))


def option_c_points() -> dict:
    """The four points of ../cases.py through PR 89's 1D model and CRECK march (composition at the coupon)."""
    import cases as CS
    import run1d as R1
    out = {}
    for k, p in CS.POINTS.items():
        for w in (0.0,):
            c = dict(name=f"{k}_w{w:g}", Q_sccm=p["Q_sccm"], r=CS.R_A, dil=0.0, inert="Ar", water_ppm=w,
                     Tp_C=p["Tp_C"], Tf_C=p["Tf_C"], plane="transient-c")
            t0 = time.time()
            row, _ = R1.run_case(c)
            g = gas()
            X = np.zeros(g.n_species)
            for s in g.species_names:
                kk = f"x_{s}_ppm"
                if kk in row:
                    X[g.species_index(s)] = row[kk] * 1e-6
            X0 = SC.mixture(CS.R_A, 0.0, "Ar", 0.0)
            # the row keeps only the reported species: rebuild the groups from it
            grp = dict(X_C2H4=row["x_C2H4_ppm"] * 1e-6, X_C2H2=row["x_C2H2_ppm"] * 1e-6,
                       X_ACT_other=sum(row.get(f"x_{s}_ppm", 0.0) for s in ACT_OTHER) * 1e-6,
                       X_TAR=sum(row.get(f"x_{s}_ppm", 0.0) for s in TAR) * 1e-6, X_H2=row["x_H2_ppm"] * 1e-6,
                       X_C3H6=row.get("x_C3H6_ppm", 0.0) * 1e-6,
                       X_SAT=(row.get("x_CH4_ppm", 0.0) + row.get("x_C2H6_ppm", 0.0)) * 1e-6,
                       X_inert=0.0, X_C2H4_in=X0["C2H4"], X_H2_in=X0["H2"],
                       cshare_C2H4=row["cshare_C2H4"], cshare_act_m2=row["cshare_active"], cshare_tar=row["cshare_tar"],
                       cshare_sat=row["cshare_saturated"], x_C6H6_ppm=row.get("x_C6H6_ppm", 0.0),
                       x_C2H2_ppm=row["x_C2H2_ppm"])
            grp.update(key=f"optc_{k}", src=f"option C {k} (PR 89 1D model + CRECK)", T_C=p["Tf_C"],
                       coupon_gas_C=row["gas_C_at_coupon"], arrhenius_int_s=row["arrhenius_int_s"],
                       time_above_700C_before_coupon_s=row["time_above_700C_before_coupon_s"],
                       Q_sccm=p["Q_sccm"], Tp_C=p["Tp_C"], Tf_C=p["Tf_C"], seconds=round(time.time() - t0, 1))
            out[grp["key"]] = grp
    return out


def main():
    warnings.filterwarnings("ignore")
    OUT.mkdir(parents=True, exist_ok=True)
    res = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    t0 = time.time()
    for c in literature_conditions():
        if c["key"] in res:
            continue
        X = iso(c["X0"], c["T_C"], c["t_s"])
        row = summarize(X, c["X0"])
        row.update(key=c["key"], src=c["src"], T_pre_C=c["T_C"], t_pre_s=c["t_s"],
                   arrhenius_int_s=arrhenius_iso(c["T_C"], c["t_s"]))
        res[c["key"]] = row
        CACHE.write_text(json.dumps(res, indent=1) + "\n")
    print(f"literature: {len(res)} conditions in {time.time() - t0:.0f} s", flush=True)
    if "optc_center" not in res:
        res.update(option_c_points())
        CACHE.write_text(json.dumps(res, indent=1) + "\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()

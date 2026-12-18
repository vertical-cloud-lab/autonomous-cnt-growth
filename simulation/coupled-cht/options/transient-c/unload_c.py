#!/usr/bin/env python3
"""Option C, unload: the hot sled, carrier and coupon pulled back into the load lock (design/growth/options/
cycle-time.md: a 6 L load lock behind the inner gate, argon or helium fill at 1 atm), cooling until the robot may pick
the carrier (REQ-705: 60 C; the recipe's cool step waits for 50 C). CalculiX alone, on the same mesh as the coupled
run (csolid.py), the three parts only:

- start: the parts' temperatures at the end of a two-way run (the load run, after the growth step);
- each gas-wetted face radiates to the load lock's walls at room temperature (gray, quartz 0.75, silicon 0.65, the walls
  taken as black: an upper bound on the radiative loss, since the parts also see each other);
- the fill gas takes heat by natural convection: a horizontal plate 110 x 30 mm (Churchill and Chu style correlations,
  0.54 Ra^1/4 on the upper face and 0.27 Ra^1/4 on the lower, length = area / perimeter), at film properties, its
  coefficient following the temperature difference through a film amplitude (h ~ dT^1/4), argon or helium;
- the x arm's stroke out of the furnace (cycle-time.md: 1 to 2 min, 856 mm): by default the parts start cooling in
  the cold load lock at once, from the end of the run (an upper bound on the time to cool). With --stroke-C the
  field is scaled so its mean starts at the temperature transfer.py gives at the end of the stroke (the parts lose
  most of their heat in the tube downstream of the furnace; transfer.py: 300 to 385 C at 10 to 15 mm/s).

    python options/transient-c/unload_c.py tc_load_center --gas AR [--stroke-C 385]
Writes out/unload/<src>_<gas>[_stroke<T>].json and .csv.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OPT = HERE.parent
ROOT = OPT.parent
for p in (str(HERE), str(ROOT), str(ROOT / "precice"), str(OPT)):
    if p not in sys.path:
        sys.path.insert(0, p)
import ccx  # noqa: E402
import csolid as S  # noqa: E402
import props as P  # noqa: E402
import post_c as PC  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
OUT = HERE / "out" / "unload"
T_LL = 295.15
PARTS = ("SLED", "CARRIER", "COUPON")
PLATE = (0.110, 0.030)               # sled plate, m


def h_natural_plate(gas: str, Ts: float, Tinf: float = T_LL) -> float:
    """Mean of the upper (0.54 Ra^1/4) and lower (0.27 Ra^1/4) face coefficients of a hot horizontal plate."""
    import cantera as ct
    g = ct.Solution("gri30.yaml") if gas != "HE" else None
    Tf = 0.5 * (Ts + Tinf)
    if gas == "HE":
        k = 0.1513 * (Tf / 300.0) ** 0.7          # He conductivity (W/m K), handbook fit
        mu = 1.99e-5 * (Tf / 300.0) ** 0.68
        rho = 101325.0 * 0.0040026 / (8.314462618 * Tf)
        cp = 5193.0
    else:
        g.TPX = Tf, 101325.0, {"AR": 1.0}
        g.transport_model = "mixture-averaged"
        k, mu, rho, cp = g.thermal_conductivity, g.viscosity, g.density, g.cp_mass
    nu, alpha = mu / rho, k / (rho * cp)
    L = PLATE[0] * PLATE[1] / (2 * (PLATE[0] + PLATE[1]))
    Ra = 9.81 * (1.0 / Tf) * max(Ts - Tinf, 1e-6) * L ** 3 / (nu * alpha)
    return 0.5 * (0.54 + 0.27) * Ra ** 0.25 * k / L


def main(src: str, gas: str, t_end=1500.0, level="coarse", stroke_C=None):
    z = np.load(RUNS / f"_csolid_{level}" / "model.npz", allow_pickle=True)
    nodes, elems, surfs = z["nodes"].item(), z["elems"].item(), z["surfs"].item()
    m = S.Model(nodes, {p: elems[p] for p in PARTS}, surfs)
    faces = [(e, f) for e, f in m.iface if m.part_of.get(e) in PARTS]
    t_src, temps = None, None
    import coupled as C
    t_src, temps = C.last_temperatures(RUNS / src / "solid" / "solid.frd")
    used = sorted({n for p in PARTS for _, c in elems[p] for n in c})
    T0 = np.mean([temps[n] for n in used])
    tag = f"{src}_{gas}" + (f"_stroke{int(round(stroke_C))}" if stroke_C is not None else "")
    if stroke_C is not None:                     # scale the field so its mean is the stroke's end temperature
        f_ = (stroke_C + 273.15 - T_LL) / (T0 - T_LL)
        temps = {n: T_LL + (temps[n] - T_LL) * f_ for n in used}
        T0 = stroke_C + 273.15
    work = RUNS / f"unload_{tag}"
    work.mkdir(parents=True, exist_ok=True)
    ccx.write_mesh(work / "mesh.msh", {n: nodes[n] for n in used}, {p: elems[p] for p in PARTS})
    h0 = h_natural_plate(gas, T0)
    amp = None
    for pass_ in (1, 2):              # pass 1: h held at its start value; pass 2: h(t) from pass 1's mean temperature
        with open(work / "job.inp", "w") as fh:
            fh.write("*INCLUDE, INPUT=mesh.msh\n*PHYSICAL CONSTANTS, ABSOLUTE ZERO=0., STEFAN BOLTZMANN=5.670374419e-8\n")
            for mname in sorted(set(S.MAT[p] for p in PARTS)):
                M = P.MAT[mname]
                fh.write(f"*MATERIAL, NAME={mname.upper()}\n*CONDUCTIVITY\n")
                for k, T in zip(M["k"], (300.0, 800.0, 1200.0)):
                    fh.write(f"{k:.6g}, {T}\n")
                fh.write("*SPECIFIC HEAT\n")
                for cp, T in zip(M["cp"], (300.0, 800.0, 1200.0)):
                    fh.write(f"{cp:.6g}, {T}\n")
                fh.write(f"*DENSITY\n{M['rho']}\n")
            for p in PARTS:
                fh.write(f"*SOLID SECTION, ELSET=E_{p}, MATERIAL={S.MAT[p].upper()}\n")
            fh.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\n")
            for n in used:
                fh.write(f"{n}, {temps[n]:.4f}\n")
            if amp:
                fh.write("*AMPLITUDE, NAME=AHF\n")
                for t_, v_ in amp:
                    fh.write(f"{t_:.3f}, {v_:.5f}\n")
            fh.write(f"*STEP, INC=100000\n*HEAT TRANSFER, DIRECT\n4.0, {t_end}\n")   # fixed 4 s increments, as csolid.py
            fh.write("*FILM, FILM AMPLITUDE=AHF\n" if amp else "*FILM\n")
            for e, f in faces:
                fh.write(f"{e}, F{f}, {T_LL}, {h0:.5g}\n")
            fh.write("*RADIATE\n")
            for e, f in faces:
                fh.write(f"{e}, R{f}, {T_LL}, {S.EPS_IN[S.MAT[m.part_of[e]]]:.4f}\n")
            fh.write("*NODE FILE\nNT\n*END STEP\n")
        r = ccx.run_ccx(work / "job.inp", threads=1, timeout=3600)
        res = ccx.read_frd(work / "job.frd", fields=("NDTEMP",))["NDTEMP"]
        if pass_ == 1:
            amp = []
            for t_, vals in res[::max(1, len(res) // 60)]:
                Tm = float(np.mean([vals[n][0] for n in used]))
                amp.append((float(t_), h_natural_plate(gas, Tm) / h0))
            amp.insert(0, (0.0, 1.0))
            amp.append((t_end * 2, amp[-1][1]))
    g = PC.node_groups(RUNS / src / "solid")
    rows = []
    for t, vals in res:
        T = lambda nn: np.array([vals[int(n)][0] for n in nn if int(n) in vals]) - 273.15  # noqa: E731
        rows.append(dict(t_s=float(t), coupon_center_C=float(T(g["coupon_center"]).mean()),
                         coupon_max_C=float(T(g["coupon_all"]).max()), carrier_max_C=float(T(g["carrier"]).max()),
                         sled_max_C=float(T(g["sled"]).max()), sled_min_C=float(T(g["sled"]).min())))
    t = np.array([r_["t_s"] for r_ in rows])
    cmax = np.array([max(r_["coupon_max_C"], r_["carrier_max_C"]) for r_ in rows])
    smax = np.array([r_["sled_max_C"] for r_ in rows])

    def first_below(v, lim):
        i = np.where(v < lim)[0]
        return float(t[i[0]]) if len(i) else None

    summ = dict(src=src, gas=gas, stroke_C=stroke_C, h_start_W_m2K=round(h0, 2), T_start_mean_C=round(T0 - 273.15, 1),
                time_carrier_below_60C_min=(first_below(cmax, 60.0) or float("nan")) / 60,
                time_carrier_below_50C_min=(first_below(cmax, 50.0) or float("nan")) / 60,
                time_sled_below_60C_min=(first_below(smax, 60.0) or float("nan")) / 60,
                h_end_ratio=round(amp[-1][1], 3), ccx=r, note="film coefficient follows the mean temperature of a first pass (h ~ dT^1/4)")
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"{tag}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r_ in rows:
            w.writerow({k: round(v, 3) for k, v in r_.items()})
    (OUT / f"{tag}.json").write_text(json.dumps(summ, indent=1) + "\n")
    print(json.dumps(summ))
    return summ


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--gas", default="AR", choices=["AR", "HE"])
    ap.add_argument("--t-end", type=float, default=1500.0)
    ap.add_argument("--stroke-C", type=float, default=None)
    a = ap.parse_args()
    main(a.src, a.gas, a.t_end, stroke_C=a.stroke_C)

#!/usr/bin/env python3
"""Cantera in the loop: gas-phase chemistry on the coupled model's computed temperatures, fed back as heat.

Chemistry model (CRECK C1-C3 HT, run 3's validated mechanism):
1. Preheat tube (only when the gas enters hot): an isothermal plug-flow reactor at the inlet temperature for the
   tube's heated-zone residence time (MTI tube furnace, 200 mm of the 20.5 mm ID tube), as run 3 modeled it.
2. The cell: run 2's CFD showed the cell gas behaves as a stirred tank (77 s of flow through 1.92 L), and so does
   this model's flow. Its gas is one composition, but each gas cell reacts at its own temperature. The gas volume is
   binned by temperature from the CFD field, and the stirred-tank balance

       mdot (Y_in - Y) + sum_b V_b omega(T_b, Y) W = 0

   is integrated in time to steady state. This gives the composition reaching the catalyst and, in each temperature
   bin, the heat released per volume, q'''(T) = -sum_k h_k(T) omega_k(T, Y) (W/m^3; negative is uptake).
3. Feedback: q'''(T) goes back into OpenFOAM's gas energy equation as a coded fvOption (a table in T), the steady
   CHT case is continued, and the chemistry is re-evaluated on the new temperatures (outer iterations).

    python chem/loop.py <case>            # chemistry on a case's latest gas field: writes out/chem/<case>.json
    python chem/loop.py <case> --source   # also writes the coded heat source into <case>/constant/gas/fvOptions
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cht"))
RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))   # cht/case.py's run folder
OUT = ROOT / "out" / "chem"
MECH = HERE / "mech-cache" / "creck.yaml"
TUBE_V = np.pi * (20.5e-3 / 2) ** 2 * 0.200       # heated zone of the preheat tube, m^3 (run 3: 200 mm, 20.5 mm ID)
CARBON_SPECIES = ("C2H4", "C2H2", "CH4", "C2H6", "C3H6", "C4H4", "C4H2", "C6H6")


def latest_time(case: Path) -> str:
    ts = [d.name for d in case.iterdir() if d.is_dir() and re.fullmatch(r"[0-9.eE+-]+", d.name) and d.name != "0"]
    return max(ts, key=float)


def gas_cells(case: Path, t: str):
    """Cell temperatures and volumes of the gas region (volumes via OpenFOAM's writeCellVolumes)."""
    from post import _parse_list  # noqa
    from case import docker
    vfile = case / t / "gas" / "V"
    if not vfile.exists():
        docker(case, f"postProcess -func writeCellVolumes -region gas -time {t}", "log.cellVolumes")
    T = _parse_list((case / t / "gas" / "T").read_text(), (case / t / "gas" / "T").read_text().index("internalField"))
    vt = vfile.read_text()
    V = _parse_list(vt, vt.index("internalField"))
    return T, V


def solution():
    import cantera as ct
    g = ct.Solution(str(MECH))
    return g


def tube(g, X_in: dict, T_pre: float, mdot: float, P: float):
    """Isothermal plug flow through the preheater's heated zone (Lagrangian: a constant-pressure batch reactor)."""
    import cantera as ct
    g.TPX = T_pre, P, X_in
    tau = TUBE_V * g.density / mdot
    r = ct.IdealGasConstPressureReactor(g, energy="off")
    net = ct.ReactorNet([r])
    net.advance(tau)
    return r.thermo.Y.copy(), tau


def stirred_cell(g, Y_in: np.ndarray, Tb: np.ndarray, Vb: np.ndarray, mdot: float, P: float, t_end_tau=8.0):
    """Steady stirred-tank composition with reaction at each bin's temperature (scipy BDF on the mass fractions)."""
    from scipy.integrate import solve_ivp
    W = g.molecular_weights
    rho_b = np.array([P * g.mean_molecular_weight / (8314.462618 * T) for T in Tb])   # updated inside
    M = float(np.sum(rho_b * Vb))
    tau = M / mdot

    def rhs(t, Y):
        Y = np.clip(Y, 0.0, None)
        Y = Y / Y.sum()
        src = np.zeros_like(Y)
        for T, V in zip(Tb, Vb):
            g.TPY = T, P, Y
            src += V * g.net_production_rates * W
        return (mdot * (Y_in - Y) + src) / M

    sol = solve_ivp(rhs, (0.0, t_end_tau * tau), Y_in.copy(), method="BDF", rtol=1e-6, atol=1e-12)
    Y = np.clip(sol.y[:, -1], 0.0, None)
    Y /= Y.sum()
    q = []
    for T in Tb:
        g.TPY = T, P, Y
        q.append(-float(np.dot(g.partial_molar_enthalpies, g.net_production_rates)))   # W/m^3
    resid = np.linalg.norm(rhs(0, Y)) * tau
    return Y, np.array(q), tau, float(resid), sol.nfev


def continue_case(case: Path, iters: int, nproc: int = 2) -> int:
    """Continue a converged steady CHT case for `iters` more iterations with the source in place (the solver is
    called directly: cht/case.py would rewrite constant/gas/fvOptions and drop the coded source)."""
    from case import docker
    t = latest_time(case)
    cd = case / "system" / "controlDict"
    txt = cd.read_text()
    end = int(round(float(t))) + iters
    txt = re.sub(r"\nendTime\s+[^;]+;", f"\nendTime {end};", txt)
    # OpenFOAM writes when the time index is a multiple of writeInterval, counted from zero, so the last iteration
    # is written only if the interval divides both the start and the length
    txt = re.sub(r"\nwriteInterval\s+[^;]+;", f"\nwriteInterval {math.gcd(int(round(float(t))), iters) or iters};",
                 txt, count=1)
    cd.write_text(txt)
    for proc in case.glob("processor*"):   # a stale decomposition holds later, partial time folders
        shutil.rmtree(proc)
    docker(case, "decomposePar -allRegions -force -latestTime", "log.decompose_chem")
    rc = docker(case, f"mpirun --oversubscribe -np {nproc} chtMultiRegionSimpleFoam -parallel", "log.solve_chem",
                check=False)
    docker(case, "reconstructPar -allRegions -latestTime", "log.reconstruct_chem", check=False)
    return rc


def run(case_name: str, write_source=False, bins=24, tag=""):
    case = RUNS / case_name
    spec = json.loads((case / "spec.json").read_text())
    t = latest_time(case)
    T, V = gas_cells(case, t)
    P = spec["P"]
    import props as Pr
    mdot = Pr.mass_flow(spec["gas"], spec["sccm"])
    g = solution()
    X_in = {k.upper(): v for k, v in spec["gas"].items() if v > 0}
    T_in = spec.get("T_inlet", 315.0)
    tube_tau = 0.0
    if T_in > 600:
        Yd, tube_tau = tube(g, X_in, T_in, mdot, P)
        g.TPY = 300.0, P, Yd
    else:
        g.TPX = 300.0, P, X_in
    Y_in = g.Y.copy()
    X_after_tube = {s: float(x) for s, x in zip(g.species_names, g.X) if x > 1e-6}
    edges = np.linspace(min(T.min(), 300.0) - 1e-6, T.max() + 1e-6, bins + 1)
    idx = np.clip(np.digitize(T, edges) - 1, 0, bins - 1)
    Vb = np.bincount(idx, weights=V, minlength=bins)
    Tb = np.bincount(idx, weights=V * T, minlength=bins) / np.maximum(Vb, 1e-30)
    keep = Vb > 0
    Tb, Vb = Tb[keep], Vb[keep]
    Y, q, tau, resid, nfev = stirred_cell(g, Y_in, Tb, Vb, mdot, P)
    g.TPY = 300.0, P, Y
    X = {s: float(x) for s, x in zip(g.species_names, g.X) if x > 1e-7}
    Q_total = float(np.sum(q * Vb))
    nC = {s: g.n_atoms(s, "C") for s in g.species_names}
    carbon_in = sum(X_in.get(s, 0.0) * nC.get(s, 0) for s in X_in) / sum(X_in.values())
    res = dict(case=case_name, time=t, mdot_kg_s=mdot, T_inlet=T_in, tube_residence_s=round(tube_tau, 3),
               cell_residence_s=round(tau, 1), gas_volume_L=round(float(V.sum()) * 1e3, 3),
               volume_above_700C_L=round(float(V[T > 973.15].sum()) * 1e3, 4),
               gas_T_bins_K=[round(float(x), 1) for x in Tb], gas_V_bins_mL=[round(float(x) * 1e6, 3) for x in Vb],
               q_W_m3=[round(float(x), 2) for x in q], chemical_heat_W=round(Q_total, 3),
               X_after_tube={s: X_after_tube[s] for s in sorted(X_after_tube, key=lambda k: -X_after_tube[k])[:12]},
               X_at_catalyst={s: X[s] for s in sorted(X, key=lambda k: -X[k])[:16]},
               carbon_species_ppm={s: round(X.get(s, 0.0) * 1e6, 2) for s in CARBON_SPECIES},
               carbon_per_molecule_in=round(carbon_in, 4), steady_residual=resid, rhs_evaluations=nfev,
               mechanism="CRECK C1-C3 HT (run 3), " + str(MECH.name))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{case_name}{tag}.json").write_text(json.dumps(res, indent=1) + "\n")
    if write_source:
        write_coded_source(case, Tb, q)
    return res


def write_coded_source(case: Path, Tb, q):
    """Append a coded fvOption to the gas region's fvOptions: h source = q'''(T) V, linear in T between bins."""
    tt = ", ".join(f"{x:.3f}" for x in Tb)
    qq = ", ".join(f"{x:.6g}" for x in q)
    body = """
chemHeat
{
    type            scalarCodedSource;
    selectionMode   all;
    fields          (h);
    name            chemHeat;
    codeInclude
    #{
        #include "interpolateXY.H"
    #};
    codeCorrect
    #{
    #};
    codeConstrain
    #{
    #};
    codeAddSupRho
    #{
        const scalarField& V = mesh_.V();
        const volScalarField& T = mesh_.lookupObject<volScalarField>("T");
        static const scalarField Tt({%s});
        static const scalarField qt({%s});
        scalarField& src = eqn.source();
        forAll(T, i)
        {
            src[i] -= interpolateXY(T[i], Tt, qt)*V[i];
        }
    #};
    codeAddSup
    #{
        const scalarField& V = mesh_.V();
        const volScalarField& T = mesh_.lookupObject<volScalarField>("T");
        static const scalarField Tt({%s});
        static const scalarField qt({%s});
        scalarField& src = eqn.source();
        forAll(T, i)
        {
            src[i] -= interpolateXY(T[i], Tt, qt)*V[i];
        }
    #};
}
""" % (tt, qq, tt, qq)
    f = case / "constant" / "gas" / "fvOptions"
    txt = f.read_text()
    txt = re.sub(r"\nchemHeat\n\{.*?\n\}\n", "\n", txt, flags=re.S)
    f.write_text(txt.rstrip() + "\n" + body)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("--source", action="store_true")
    ap.add_argument("--bins", type=int, default=24)
    ap.add_argument("--tag", default="", help="suffix for out/chem/<case><tag>.json (loop iterations)")
    ap.add_argument("--continue-iters", type=int, default=0,
                    help="after writing the source, continue the CHT case this many iterations")
    ap.add_argument("--np", type=int, default=2)
    a = ap.parse_args()
    r = run(a.case, a.source, a.bins, a.tag)
    if a.source and a.continue_iters:
        r["continue_returncode"] = continue_case(RUNS / a.case, a.continue_iters, a.np)
    print(json.dumps({k: r[k] for k in ("cell_residence_s", "tube_residence_s", "chemical_heat_W",
                                         "carbon_species_ppm", "steady_residual")}, indent=1))

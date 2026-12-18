#!/usr/bin/env python3
"""Known answers and convergence for the CVI model (simulation skill, rules 5 and 6).

  1. Steady profile against the analytic Thiele solution with a boundary-layer (Robin) top,
     c(z) = A cosh(m z), m = sqrt(S_v k_s / D_eff), at phi = 0.1, 1, 3 and 10, with the order of
     convergence in the cell count.
  2. Uniform limit (phi -> 0, no boundary layer): every tube thickens at v = n_C k_s c M_C / rho_PyC,
     so the deposited mass is rho_PyC H (eps0 - eps(r0 + v t)) exactly.
  3. Carbon conservation: the deposited mass equals the time integral of the carbon flux through
     the top (trapezoid on the stored outputs, so this also checks the output sampling).
  4. Mesh convergence of the deciding outputs (time to seal, fill fraction and bottom-to-top density
     at seal) for a skin-forming case, N = 25 to 400.
  5. Time-step convergence: rtol 1e-3 to 1e-8 at N = 100.
  6. The two arrangements agree before the coatings touch.

    python validate.py [--out out]

Writes out/validate.json and out/validate.md; exits 1 if any check fails. The kinetics here are
test values chosen to set phi, not the recipe's (those are in params.py).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

import cvi_model as cm
import gas_props as gp

HERE = Path(__file__).resolve().parent


def base():
    f = cm.Forest(H=500e-6, d_out=8e-9, d_in=4e-9, rho_f=20.0)
    p = cm.Process(T=1173.15, kinetics={"C2H4": cm.Kinetics(3e-7, 250e3, 1173.15)})
    return f, p


def check_thiele() -> dict:
    """1. Analytic steady profile with a Robin top boundary."""
    f, p = base()
    out = {"cases": []}
    ok = True
    for phi_target in (0.1, 1.0, 3.0, 10.0):
        # choose k_s so that phi = H sqrt(S_v k_s / D_eff) hits the target with the initial structure
        eps, sv = cm.structure(f, np.array([f.r0]))
        dm = gp.d_mix("C2H4", p.x, p.T, p.P)
        De = cm.d_eff(f, p, "C2H4", eps, sv, dm)[0]
        ks = (phi_target / f.H) ** 2 * De / sv[0]
        pp = replace(p, kinetics={"C2H4": cm.Kinetics(ks, 0.0, p.T)})
        m = math.sqrt(sv[0] * ks / De)
        km = dm / pp.delta_bl
        cinf = pp.x["C2H4"] * gp.concentration(pp.T, pp.P)
        A = km * cinf / (De * m * math.sinh(m * f.H) + km * math.cosh(m * f.H))
        errs = []
        for N in (25, 50, 100, 200, 400):
            nm = cm.Numerics(N=N)
            z = cm.mesh(f.H, nm)[1]
            st = cm.solve_gas(f, pp, nm, np.full(N, f.r0))
            exact = A * np.cosh(m * z)
            err = float(np.max(np.abs(st.c["C2H4"] - exact)) / cinf)
            errs.append(err)
        order = math.log(errs[-2] / errs[-1], 2) if errs[-1] > 0 else float("inf")
        good = errs[2] < 2e-3 * max(1.0, phi_target**2 / 10) and order > 1.8
        ok &= good
        out["cases"].append({"phi": phi_target, "k_s": ks, "max_err_rel_cinf_N25_to_400": errs,
                             "order_200_400": order, "pass": bool(good)})
    out["pass"] = bool(ok)
    return out


def check_uniform() -> dict:
    """2. Uniform limit: phi -> 0 and no boundary layer."""
    f, p = base()
    ks = 1e-9  # m/s: phi about 4e-3
    pp = replace(p, kinetics={"C2H4": cm.Kinetics(ks, 0.0, p.T)}, delta_bl=1e-9)
    nm = cm.Numerics(N=40, t_end=3.0e5, max_step=2e4, n_out=31)
    res = cm.simulate(f, pp, nm)
    cinf = pp.x["C2H4"] * gp.concentration(pp.T, pp.P)
    v = 2 * ks * cinf * cm.M_C / pp.rho_pyc
    eps0 = math.exp(-f.n * math.pi * f.r0**2)
    exact = pp.rho_pyc * f.H * (eps0 - np.exp(-f.n * math.pi * (f.r0 + v * res.t) ** 2))
    rel = np.abs(res.m_area[1:] - exact[1:]) / exact[1:]
    worst = float(rel.max())
    return {"phi0": float(res.phi[0]), "v_m_s": v, "t_end_s": nm.t_end,
            "max_rel_err_mass": worst, "pass": bool(worst < 5e-3)}


def check_conservation() -> dict:
    """3. Deposited mass against the integrated carbon flux through the top, compared at the last
    stored time before the top seals (deposition inside stops at the seal)."""
    f, p = base()
    pp = replace(p, kinetics={"C2H4": cm.Kinetics(3e-6, 0.0, p.T)})   # phi0 about 0.23, skin later
    nm = cm.Numerics(N=100, t_end=1500.0, n_out=3001)
    res = cm.simulate(f, pp, nm)
    t_stop = res.t_seal if np.isfinite(res.t_seal) else res.t[-1] + 1.0
    k_last = int(np.searchsorted(res.t, t_stop)) - 1
    fluxes = []
    for k in range(k_last + 1):
        st = cm.solve_gas(f, pp, nm, res.r[k])
        fluxes.append(sum(gp.SPECIES[s].nC * st.flux_top[s] for s in st.c) * cm.M_C)
    fluxes = np.array(fluxes)
    tt = res.t[: k_last + 1]
    integ = float(np.sum(0.5 * (fluxes[1:] + fluxes[:-1]) * np.diff(tt)))
    internal = float(res.m_area[k_last] - pp.rho_pyc * res.film[k_last])
    rel = abs(integ - internal) / internal
    return {"t_s": float(tt[-1]), "mass_kg_m2": internal, "flux_integral_kg_m2": integ,
            "rel_diff": float(rel), "t_seal_s": res.t_seal, "pass": bool(rel < 2e-3)}


def skin_case():
    f, p = base()
    # phi0 about 1: a skin forms
    return f, replace(p, kinetics={"C2H4": cm.Kinetics(6e-5, 0.0, p.T)})


def deciding(f, p, res) -> dict:
    s = cm.summarize(f, p, res)
    return {"t_seal_s": s["t_seal_s"], "fill_at_seal": s.get("fill_fraction_at_seal", float("nan")),
            "bottom_to_top_at_seal": s.get("bottom_to_top_added_density_at_seal", float("nan")),
            "phi0": s["phi0"]}


def check_mesh() -> dict:
    f, p = skin_case()
    rows = []
    for N in (25, 50, 100, 200, 400):
        t0 = time.time()
        res = cm.simulate(f, p, cm.Numerics(N=N, t_end=4000.0, rtol=1e-7, n_out=81, stop_at_seal=True))
        d = deciding(f, p, res)
        d.update({"N": N, "cpu_s": round(time.time() - t0, 2)})
        rows.append(d)
    ref = rows[-1]
    for r in rows:
        r["rel_change_vs_N400"] = {k: (r[k] / ref[k] - 1.0) for k in ("t_seal_s", "fill_at_seal", "bottom_to_top_at_seal")}
    r100 = rows[2]["rel_change_vs_N400"]
    ok = all(abs(v) < 0.02 for v in r100.values())
    return {"rows": rows, "criterion": "N = 100 within 2 % of N = 400 on every deciding output", "pass": bool(ok)}


def check_dt() -> dict:
    f, p = skin_case()
    rows = []
    for rtol in (1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8):
        t0 = time.time()
        res = cm.simulate(f, p, cm.Numerics(N=100, t_end=4000.0, rtol=rtol, n_out=81, stop_at_seal=True))
        d = deciding(f, p, res)
        d.update({"rtol": rtol, "nfev": res.info["nfev"], "cpu_s": round(time.time() - t0, 2)})
        rows.append(d)
    ref = rows[-1]
    for r in rows:
        r["rel_change_vs_1e-8"] = {k: (r[k] / ref[k] - 1.0) for k in ("t_seal_s", "fill_at_seal", "bottom_to_top_at_seal")}
    r6 = rows[3]["rel_change_vs_1e-8"]
    ok = all(abs(v) < 1e-3 for v in r6.values())
    return {"rows": rows, "criterion": "rtol = 1e-6 within 0.1 % of rtol = 1e-8", "pass": bool(ok)}


def check_arrangements() -> dict:
    f, _ = base()
    r = np.linspace(f.r0, math.sqrt(0.1 / (f.n * math.pi)), 50)   # solid fraction up to 0.1
    e1, s1 = cm.structure(f, r)
    e2, s2 = cm.structure(replace(f, arrangement="hex"), r)
    # before contact, hex: eps = 1 - n pi r^2; random: exp(-n pi r^2): they differ by (n pi r^2)^2 / 2
    # to leading order, so at solid fractions up to 0.1 by at most about 0.005
    de = float(np.max(np.abs(e1 - e2)))
    bound = float(np.max((f.n * math.pi * r**2) ** 2))
    return {"max_abs_eps_diff": de, "second_order_bound": bound, "pass": bool(de <= 0.51 * bound + 1e-12)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = {"thiele_analytic": check_thiele(), "uniform_limit": check_uniform(),
           "carbon_conservation": check_conservation(), "mesh_convergence": check_mesh(),
           "time_step_convergence": check_dt(), "arrangements": check_arrangements()}
    res["all_pass"] = all(v["pass"] for v in res.values() if isinstance(v, dict))
    res["cpu_s"] = round(time.time() - t0, 1)
    (a.out / "validate.json").write_text(json.dumps(res, indent=1, default=float))
    lines = ["# CVI model: known answers and convergence (simulation)", "",
             f"All checks pass: **{res['all_pass']}** ({res['cpu_s']} s on the runner). Source: `validate.py`.", "",
             "## 1. Steady profile against the analytic Thiele solution (Robin top)", "",
             "| phi | max error / c_inf, N = 25, 50, 100, 200, 400 | order (200 to 400) | pass |", "|---|---|---|---|"]
    for c in res["thiele_analytic"]["cases"]:
        lines.append(f"| {c['phi']:g} | {', '.join(f'{e:.1e}' for e in c['max_err_rel_cinf_N25_to_400'])} | "
                     f"{c['order_200_400']:.2f} | {c['pass']} |")
    u = res["uniform_limit"]
    lines += ["", "## 2. Uniform limit", "",
              f"phi0 = {u['phi0']:.1e}; deposited mass against rho_PyC H (eps0 - eps(r0 + v t)) over "
              f"{u['t_end_s']:.0f} s: worst relative error {u['max_rel_err_mass']:.1e} (pass: {u['pass']}).", "",
              "## 3. Carbon conservation", ""]
    c = res["carbon_conservation"]
    lines += [f"Deposited {c['mass_kg_m2']:.5e} kg/m2 against {c['flux_integral_kg_m2']:.5e} kg/m2 through the top "
              f"(relative difference {c['rel_diff']:.1e}; pass: {c['pass']}).", "",
              "## 4. Mesh convergence (skin-forming test case, phi0 about 1.3)", "",
              "| N | time to seal (s) | fill at seal | bottom/top added density at seal | CPU (s) |", "|---|---|---|---|---|"]
    for r in res["mesh_convergence"]["rows"]:
        lines.append(f"| {r['N']} | {r['t_seal_s']:.2f} | {r['fill_at_seal']:.4f} | {r['bottom_to_top_at_seal']:.4f} | {r['cpu_s']} |")
    lines += ["", f"{res['mesh_convergence']['criterion']}: {res['mesh_convergence']['pass']}.", "",
              "## 5. Time-step convergence (N = 100)", "",
              "| rtol | time to seal (s) | fill at seal | bottom/top at seal | RHS calls |", "|---|---|---|---|---|"]
    for r in res["time_step_convergence"]["rows"]:
        lines.append(f"| {r['rtol']:.0e} | {r['t_seal_s']:.3f} | {r['fill_at_seal']:.5f} | {r['bottom_to_top_at_seal']:.5f} | {r['nfev']} |")
    lines += ["", f"{res['time_step_convergence']['criterion']}: {res['time_step_convergence']['pass']}.", "",
              "## 6. Arrangements before contact", "",
              f"max |eps_random - eps_hex| = {res['arrangements']['max_abs_eps_diff']:.2e} "
              f"(second-order bound {res['arrangements']['second_order_bound']:.2e}; pass: {res['arrangements']['pass']})."]
    (a.out / "validate.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if res["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

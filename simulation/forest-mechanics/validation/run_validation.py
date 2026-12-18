#!/usr/bin/env python3
"""Validation and verification of the forest-mechanics solvers against closed forms and CalculiX.

    python simulation/forest-mechanics/validation/run_validation.py [--quick]

Writes out/validation/validation.json, convergence tables (CSV) and figures. Cases:
  V1  rigid flat punch on an isotropic half-space (Sneddon): in-house Q4 and CalculiX CAX8,
      mesh and domain convergence with Richardson extrapolation;
  V2  flat punch on transversely isotropic half-spaces (Delafargue and Ulm 2004), three forest-like
      anisotropies, both codes;
  V3  rigid sphere on an isotropic half-space (Hertz), active-set contact, two meshes and domains;
  V4  explicit solver against the implicit solver (small strain, anisotropic forest layer under a
      punch) and against the exact large-strain uniaxial-strain answer F = E A ln(H/(H - d));
  V5  punch on a forest layer of finite height on a rigid base against the shear-lag (Pasternak)
      formula, over punch size and anisotropy (CalculiX CAX8, converged mesh);
  V6  four-point bending of a bare 25 um foil strip and of a perfectly bonded two-layer strip
      against beam theory, and free thermal curl of a two-layer strip against Timoshenko (1925),
      CalculiX CPS8.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from forestfe import analytic as A  # noqa: E402
from forestfe import ccx as C  # noqa: E402
from forestfe import explicit as X  # noqa: E402
from forestfe import linear as L  # noqa: E402
from forestfe import mesh as M  # noqa: E402


def richardson(v_coarse, v_fine, order=1.0, ratio=2.0):
    return v_fine + (v_fine - v_coarse) / (ratio ** order - 1.0)


def v1_v2(out: Path, quick: bool, ccx_factor: float):
    a = 1e-3
    cases = [("isotropic E=10 MPa nu=0.3", 10e6, 10e6, 10e6 / 2.6, 0.3),
             ("Et/Ez=0.1 G/Ez=0.05 nu=0", 1e6, 10e6, 0.5e6, 0.0),
             ("Et/Ez=0.01 G/Ez=0.05 nu=0", 0.1e6, 10e6, 0.5e6, 0.0),
             ("Et/Ez=0.01 G/Ez=0.01 nu=0", 0.1e6, 10e6, 0.1e6, 0.0)]
    Ls = (20, 40) if quick else (20, 40, 80)
    hs = (10, 20) if quick else (10, 20, 40)
    rows = []
    summary = []
    for name, Et, Ez, G, nu in cases:
        D = L.D_transverse_iso(Et, Ez, G, nu, nu)
        F_an = A.flat_punch_force_aniso(a, 1e-6, Et, Ez, G, nu, nu)
        q4 = np.zeros((len(Ls), len(hs)))
        cx = np.full((len(Ls), 2), np.nan)
        for i, Lf in enumerate(Ls):
            for j, n in enumerate(hs):
                m = M.forest_mesh(R_out=Lf * a, H=Lf * a, a=a, h_fine=a / n, growth=1.15, z_top_fine=2 * a)
                F, _u, Fb = L.punch_problem(m, D, 1e-6)
                q4[i, j] = F / F_an
                rows.append({"case": name, "code": "Q4 (in-house)", "L_over_a": Lf, "a_over_h": n,
                             "nodes": int(m.x.shape[0]), "F_over_analytic": float(F / F_an),
                             "base_over_punch": float(Fb / F)})
                if j < 2:
                    inp, info = C.axisym_punch_inp(m.r_lines, m.z_lines, a, 1e-6,
                                                   {"E_t": Et, "E_z": Ez, "G_zt": G, "nu_tt": nu, "nu_zt": nu})
                    dat = C.run(inp, Path("/tmp/fm-ccx/v12"), "p")
                    Fc = -C.read_totals(dat)[0][1] * ccx_factor
                    cx[i, j] = Fc / F_an
                    rows.append({"case": name, "code": "CalculiX CAX8", "L_over_a": Lf, "a_over_h": n,
                                 "nodes": info["n_nodes"], "F_over_analytic": float(Fc / F_an)})
        # Richardson: first order in h for the punch-edge singularity (observed), first order in 1/L
        q4_h = np.array([richardson(q4[i, -2], q4[i, -1]) for i in range(len(Ls))])
        q4_hL = richardson(q4_h[-2], q4_h[-1])
        cx_h = np.array([richardson(cx[i, 0], cx[i, 1], order=1.0) for i in range(len(Ls))])
        cx_hL = richardson(cx_h[-2], cx_h[-1])
        summary.append({"case": name, "M3_over_Ez": float(A.indentation_modulus_M3(Et, Ez, G, nu, nu) / Ez),
                        "Q4_extrapolated_over_analytic": float(q4_hL),
                        "CAX8_extrapolated_over_analytic": float(cx_hL),
                        "Q4_finest_over_analytic": float(q4[-1, -1]),
                        "CAX8_finest_over_analytic": float(cx[-1, 1])})
        print(f"  V1/V2 {name}: Q4 extrapolated {q4_hL:.4f}, CAX8 extrapolated {cx_hL:.4f}", flush=True)
    import csv
    with open(out / "v1_v2_punch_convergence.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) + ["base_over_punch"])
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return summary


def v3(out: Path, quick: bool):
    E, nu = 10e6, 0.3
    D = L.D_transverse_iso(E, E, E / (2 * (1 + nu)), nu, nu)
    Rs = 0.5e-3
    surf = lambda r: np.where(r < Rs, Rs - np.sqrt(np.maximum(Rs ** 2 - r ** 2, 0)), np.inf)  # noqa: E731
    res = []
    for Lf, n in ([(20, 100), (40, 200)] if quick else [(20, 100), (20, 200), (40, 200)]):
        m = M.forest_mesh(R_out=Lf * Rs, H=Lf * Rs, a=0.2 * Rs, h_fine=Rs / n, growth=1.12, z_top_fine=0.3 * Rs)
        for d in (0.005 * Rs, 0.01 * Rs, 0.02 * Rs):
            F, ac, _u = L.rigid_indenter_problem(m, D, d, surf)
            res.append({"L_over_R": Lf, "R_over_h": n, "delta_over_R": d / Rs,
                        "F_over_hertz": float(F / A.hertz_sphere_force(Rs, d, E, nu)),
                        "contact_radius_over_hertz": float(ac / np.sqrt(Rs * d)),
                        "node_spacing_over_contact_radius": float((Rs / n) / np.sqrt(Rs * d))})
    print("  V3 Hertz:", [round(r["F_over_hertz"], 4) for r in res], flush=True)
    return res


def v4(out: Path):
    a, H = 0.25e-3, 1e-3
    m = M.forest_mesh(R_out=2e-3, H=H, a=a, h_fine=a / 8, growth=1.2)
    p = X.ForestParams(EA_z=10e6, EA_t=1e6, GA=0.5e6, linear=True, rho=50)
    D = L.D_transverse_iso(1e6, 10e6, 0.5e6)
    d = 1e-6
    F_lin, _u, _Fb = L.punch_problem(m, D, d)
    t0 = time.time()
    r = X.run(m, p, lambda s: d * (s * s * (3 - 2 * s)), X.Indenter("flat", a=a), n_out=50, xi=0.7)
    small = {"explicit_over_implicit": float(r.F[-1] / F_lin), "base_over_punch": float(r.F_base[-1] / r.F[-1]),
             "steps": int(r.steps), "seconds": round(time.time() - t0, 1)}
    R = 0.5e-3
    m = M.forest_mesh(R_out=R, H=H, a=R, h_fine=R / 6, growth=1.2)
    p = X.ForestParams(EA_z=10e6, EA_t=10e6, GA=10e6, linear=True, rho=50)
    r = X.run(m, p, lambda s: 0.5e-3 * s, X.Indenter("flat", a=R), n_out=20, xi=0.7)
    dd = np.array(r.delta)
    FF = np.array(r.F)
    exact = 10e6 * np.pi * R ** 2 * np.log(H / (H - dd))
    large = {"strain": [float(x) for x in dd[[5, 10, -1]] / H],
             "F_over_exact": [float(x) for x in FF[[5, 10, -1]] / exact[[5, 10, -1]]]}
    print("  V4 explicit:", small, large, flush=True)
    return {"small_strain_punch": small, "large_strain_column": large}


def v5(out: Path, quick: bool, ccx_factor: float):
    """Punch on a layer: CalculiX CAX8 (converged) against the Pasternak formula."""
    H = 1e-3
    Ez = 10e6
    rows = []
    a_list = [0.05e-3, 0.125e-3, 0.25e-3, 0.5e-3, 1.0e-3] if not quick else [0.05e-3, 0.25e-3, 1.0e-3]
    for Gr in (0.01, 0.05, 0.2):
        G = Gr * Ez
        Et = G
        for a in a_list:
            vals = []
            for n in (8, 16):
                h = min(a, H) / n
                m = M.forest_mesh(R_out=max(8 * a, 3 * H) + a, H=H, a=a, h_fine=h, growth=1.15,
                                  h_z=min(h * 2, H / 20))
                inp, info = C.axisym_punch_inp(m.r_lines, m.z_lines, a, 1e-6, {"E_t": Et, "E_z": Ez, "G_zt": G})
                dat = C.run(inp, Path("/tmp/fm-ccx/v5"), "p")
                vals.append(-C.read_totals(dat)[0][1] * ccx_factor / 1e-6)
            k = richardson(vals[0], vals[1])
            kp = A.punch_stiffness_pasternak(a, H, Ez, G)
            kc = A.column_stiffness(a, H, Ez)
            kh = 2 * a * A.indentation_modulus_M3(Et, Ez, G)
            rows.append({"G_over_Ez": Gr, "Et_over_Ez": Gr, "a_over_H": a / H, "k_FE_N_per_m": float(k),
                         "k_FE_coarse": float(vals[0]), "k_FE_fine": float(vals[1]),
                         "k_pasternak": float(kp), "k_column": float(kc), "k_halfspace": float(kh),
                         "FE_over_pasternak": float(k / kp), "FE_over_column": float(k / kc),
                         "mesh_change": float(abs(vals[1] - vals[0]) / vals[1])})
            print(f"  V5 G/Ez={Gr} a/H={a / H:.3f}: FE/Pasternak {k / kp:.3f}, FE/column {k / kc:.3f}, "
                  f"mesh change {abs(vals[1] - vals[0]) / vals[1]:.4f}", flush=True)
    import csv
    with open(out / "v5_layer_punch_vs_pasternak.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows


def v6(out: Path, quick: bool):
    """Bending of foil strips in CalculiX against beam theory."""
    Es, nus = 193e9, 0.29
    L_, Li, b, tf = 15e-3, 5e-3, 5e-3, 25e-6
    # CalculiX expands plane-stress elements into 3-D bricks across the section thickness; with the
    # real 5 mm width they act like plane strain (k 9.2 % high = 1/(1 - nu^2)). A 1 um section
    # (then scaled to 5 mm) gives true plane stress (checked: 5 um 1.0012, 1 um 1.0005, 0.2 um
    # ill-conditioned). The real 5 mm x 25 um strip sits between the two (anticlastic bending,
    # Searle parameter b^2 / (R t)); paired bare-then-coated measurements cancel it.
    wfe = 1e-6
    sc = b / wfe
    res = {"plane_stress_section_m": wfe}
    # bare foil: plane stress CPS8; beam theory (Euler-Bernoulli; shear deformation negligible at L/t = 600)
    vals = []
    for nx, nt in ((300, 2), (600, 4)):
        inp, info = C.bilayer_bend_inp(L_, Li, tf, 0.0, 0.0, {}, Es, nus, nx, nt, 0, delta=10e-6, width=wfe)
        dat = C.run(inp, Path("/tmp/fm-ccx/v6"), "b")
        vals.append(-C.read_totals(dat)[0][1] / 10e-6 * sc)
    EI = Es * b * tf ** 3 / 12
    a_ = (L_ - Li) / 2
    # deflection at the load points for four-point bending: d = F a^2 (3L - 4a) / (12 EI) with F the total
    k_load = 12 * EI / (a_ ** 2 * (3 * L_ - 4 * a_))
    res["bare_foil_4pt"] = {"k_FE_coarse": vals[0], "k_FE_fine": vals[1], "k_beam_load_point": k_load,
                            "FE_over_beam": vals[1] / k_load}
    # perfectly bonded bilayer over the full span (patch = L) with an isotropic stiff layer
    Ec, hc = 5e9, 100e-6
    vals = []
    for nx, nt, nc in ((300, 2, 4), (600, 4, 8)):
        inp, info = C.bilayer_bend_inp(L_, Li, tf, hc, L_ * 1.0001, {"E_x": Ec, "E_z": Ec, "G_xz": Ec / 2.0},
                                       Es, nus, nx, nt, nc, delta=10e-6, width=wfe)
        dat = C.run(inp, Path("/tmp/fm-ccx/v6"), "b2")
        vals.append(-C.read_totals(dat)[0][1] / 10e-6 * sc)
    EI2 = A.composite_EI([(Es, tf), (Ec, hc)]) * b
    k2 = 12 * EI2 / (a_ ** 2 * (3 * L_ - 4 * a_))
    res["bonded_bilayer_4pt"] = {"k_FE_fine": vals[1], "k_beam": k2, "FE_over_beam": vals[1] / k2,
                                 "mesh_change": abs(vals[1] - vals[0]) / vals[1]}
    # thermal curl: steel foil with a stiff layer, mismatch from a temperature change
    dT = -100.0
    al_s, al_c = 17.3e-6, 2.0e-6
    vals = []
    for nx, nt, nc in ((300, 2, 4), (600, 4, 8)):
        inp, info = C.bilayer_bend_inp(L_, Li, tf, hc, L_ * 1.0001, {"E_x": Ec, "E_z": Ec, "G_xz": Ec / 2.0},
                                       Es, 0.0, nx, nt, nc, delta=0.0, width=wfe,
                                       thermal={"dT": dT, "alpha_s": al_s, "alpha_c": al_c})
        inp = inp.replace("FOREST\n*ELASTIC, TYPE=ENGINEERING CONSTANTS", "FOREST\n*ELASTIC, TYPE=ENGINEERING CONSTANTS")
        dat = C.run(inp, Path("/tmp/fm-ccx/v6"), "th")
        txt = dat.read_text().splitlines()
        # midspan bottom deflection relative to the supports (supports held at z = 0)
        uz = None
        for i, l in enumerate(txt):
            if "displacements" in l.lower() and "midb" in l.lower():
                for k in range(i + 1, i + 5):
                    p = txt[k].split()
                    if len(p) >= 3:
                        try:
                            uz = float(p[2])
                            break
                        except ValueError:
                            continue
                break
        vals.append(uz)
    kappa_FE = 8 * vals[1] / L_ ** 2 if vals[1] is not None else None
    kappa_T = A.timoshenko_bimetal_curvature(Es, tf, Ec, hc, (al_c - al_s) * dT)
    res["thermal_curl"] = {"midspan_rise_FE_m": vals[1], "kappa_FE_per_m": kappa_FE, "kappa_timoshenko_per_m": kappa_T,
                           "FE_over_timoshenko": (kappa_FE / kappa_T) if kappa_FE else None,
                           "note": "plane stress, nu = 0 in the steel for a like-for-like check with the beam formula"}
    print("  V6:", json.dumps(res, default=float)[:400], flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", type=Path, default=HERE.parent / "out" / "validation")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    fac = C.calibrate_axisym_force(Path("/tmp/fm-ccx/calib"))
    print(f"CalculiX {C.ccx_version()}: axisymmetric total force factor {fac:.6f} (180 means per 2 degrees)", flush=True)
    res = {"ccx_version": C.ccx_version(), "ccx_axisym_force_factor": fac}
    res["V1_V2_flat_punch"] = v1_v2(a.out, a.quick, fac)
    res["V3_hertz"] = v3(a.out, a.quick)
    res["V4_explicit"] = v4(a.out)
    res["V5_layer_punch"] = v5(a.out, a.quick, fac)
    res["V6_bending"] = v6(a.out, a.quick)
    res["seconds"] = round(time.time() - t0, 1)
    (a.out / "validation.json").write_text(json.dumps(res, indent=1, default=float))
    print(f"done in {res['seconds']} s")


if __name__ == "__main__":
    main()

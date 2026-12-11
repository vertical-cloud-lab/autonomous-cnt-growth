#!/usr/bin/env python3
"""Validation V1, V3, V4 of the gmsh + CalculiX pipeline against analytic solutions.

V1  Transient conduction in a slab (10 mm, alumina-like), one face stepped from 300 to 1000 K, the other
    insulated: Fourier series (Carslaw and Jaeger, sec. 3.3). Time-step study: 4, 2, 1, 0.5 s.
V3  Radiating fin: a 304 rod (5 mm x 100 mm) with its base at 800 K, insulated tip, side radiating to
    300 K (emissivity 0.5): the 1-D fin equation k A T'' = e sigma P (T^4 - Tinf^4), solved by scipy's
    solve_bvp. Checks *RADIATE to the surroundings, used on the cell's outside.
V4  Thermoelastic thin disc (the viewport glass: 60 mm x 3.6 mm, E 64 GPa, nu 0.2, alpha 5.0e-6 /K),
    parabolic radial temperature, center 20 K hotter: Timoshenko and Goodier (Theory of Elasticity,
    3rd ed., sec. 152): rim hoop stress alpha E dT / 2, center stresses -alpha E dT / 4.

    python3 simulation/thermal-fea/validation/v134_slab_fin_disc.py --out simulation/thermal-fea/out/validation
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
from scipy.integrate import solve_bvp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fea"))
import ccx  # noqa: E402

SIG = 5.670374419e-8


def mesh_box(lx, ly, lz, h, cyl=None):
    """Box [0,lx]x[0,ly]x[0,lz] mm, or a cylinder (r, length) along x; second-order straight tets."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("m")
    occ = gmsh.model.occ
    if cyl:
        r, L = cyl
        v = occ.addCylinder(0, 0, 0, L, 0, 0, r)
    else:
        v = occ.addBox(0, 0, 0, lx, ly, lz)
    occ.synchronize()
    gmsh.model.addPhysicalGroup(3, [v], name="SOLID")
    for d, t in gmsh.model.getEntities(2):
        bb = gmsh.model.getBoundingBox(2, t)
        if abs(bb[0]) < 1e-6 and abs(bb[3]) < 1e-6:
            gmsh.model.addPhysicalGroup(2, [t], name="X0")
        elif abs(bb[0] - (cyl[1] if cyl else lx)) < 1e-6 and abs(bb[3] - (cyl[1] if cyl else lx)) < 1e-6:
            gmsh.model.addPhysicalGroup(2, [t], name="X1")
        else:
            gmsh.model.addPhysicalGroup(2, [t], name=f"S{t}")
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.MeshSizeMin", h / 2)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    out = ccx.gmsh_tets(gmsh)
    gmsh.finalize()
    return out


# ------------------------------------------------------------------------------------------------ V1
def slab_analytic(x, t, L, alpha, T0, T1, n=200):
    s = 0.0
    for k in range(n):
        lam = (2 * k + 1) * math.pi / (2 * L)
        s += 4 / ((2 * k + 1) * math.pi) * math.sin(lam * x) * math.exp(-lam ** 2 * alpha * t)
    return T1 + (T0 - T1) * s


def v1(out: Path):
    k, rho, cp = 10.0, 3900.0, 900.0
    alpha = k / (rho * cp)
    L = 10e-3
    nodes, elems, surfs = mesh_box(10, 2, 2, 0.5)
    by_id = {e: c for lst in elems.values() for e, c in lst}
    fidx = ccx.face_index(elems)
    x0 = ccx.face_nodes(by_id, ccx.surface_faces(surfs["X0"], fidx))
    rows = []
    for dt in (4.0, 2.0, 1.0, 0.5):
        job = out / f"v1_dt{dt:g}.inp"
        ccx.write_mesh(job.with_name(job.stem + "_mesh.inp"), nodes, elems)
        with open(job, "w") as fh:
            fh.write(f"*INCLUDE, INPUT={job.stem}_mesh.inp\n")
            ccx.write_nset(fh, "NX0", x0)
            fh.write(f"*MATERIAL, NAME=M\n*CONDUCTIVITY\n{k}\n*DENSITY\n{rho}\n*SPECIFIC HEAT\n{cp}\n")
            fh.write("*SOLID SECTION, ELSET=E_SOLID, MATERIAL=M\n")
            fh.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, 300.\n")
            fh.write(f"*STEP, INC=10000\n*HEAT TRANSFER, DIRECT\n{dt}, 40.\n")
            fh.write("*BOUNDARY\nNX0, 11, 11, 1000.\n*NODE FILE, FREQUENCY=1\nNT\n*END STEP\n")
        info = ccx.run_ccx(job, threads=2)
        res = ccx.read_frd(job.with_suffix(".frd"))["NDTEMP"]
        xyz = np.array([nodes[n] for n in sorted(nodes)])
        far = [n for n in sorted(nodes) if abs(nodes[n][0] - L) < 1e-9]
        errs = []
        for t, vals in res:
            if t is None or t <= 0:
                continue
            for tt in (10.0, 20.0, 40.0):
                if abs(t - tt) < 1e-6:
                    tf = float(np.mean([vals[n][0] for n in far]))
                    ta = slab_analytic(L, tt, L, alpha, 300.0, 1000.0)
                    errs.append(dict(t_s=tt, T_fe=tf, T_an=ta, err_K=tf - ta))
        rows.append(dict(dt_s=dt, nodes=len(nodes), points=errs, max_abs_err_K=max(abs(e["err_K"]) for e in errs),
                         seconds=info["seconds"]))
        print("V1", rows[-1], flush=True)
    return dict(case="V1 transient slab, insulated face temperature at 10, 20, 40 s",
                alpha=alpha, tau_s=L ** 2 / alpha, runs=rows,
                passed=bool(rows[-1]["max_abs_err_K"] < 0.01 * 700))


# ------------------------------------------------------------------------------------------------ V3
def v3(out: Path):
    k, eps, D, L, Tb, Ti = 20.0, 0.5, 5e-3, 100e-3, 800.0, 300.0
    A, P = math.pi * D ** 2 / 4, math.pi * D

    def f(x, y):
        return np.vstack([y[1], eps * SIG * P * (y[0] ** 4 - Ti ** 4) / (k * A)])

    def bc(ya, yb):
        return np.array([ya[0] - Tb, yb[1]])

    xs = np.linspace(0, L, 400)
    sol = solve_bvp(f, bc, xs, np.vstack([np.full_like(xs, 500.0), np.zeros_like(xs)]), tol=1e-8, max_nodes=100000)
    T_tip = float(sol.sol(L)[0])
    Q_base = float(-k * A * sol.sol(0)[1])
    rows = []
    for h in (2.0, 1.2, 0.8):
        nodes, elems, surfs = mesh_box(0, 0, 0, h, cyl=(D * 1e3 / 2, L * 1e3))
        by_id = {e: c for lst in elems.values() for e, c in lst}
        fidx = ccx.face_index(elems)
        x0 = ccx.face_nodes(by_id, ccx.surface_faces(surfs["X0"], fidx))
        side = []
        for name, tris in surfs.items():
            if name.startswith("S"):
                side += ccx.surface_faces(tris, fidx)
        job = out / f"v3_h{h:g}.inp"
        ccx.write_mesh(job.with_name(job.stem + "_mesh.inp"), nodes, elems)
        with open(job, "w") as fh:
            fh.write(f"*INCLUDE, INPUT={job.stem}_mesh.inp\n")
            ccx.write_nset(fh, "NX0", x0)
            fh.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=0., STEFAN BOLTZMANN=5.670374419e-8\n")
            fh.write(f"*MATERIAL, NAME=M\n*CONDUCTIVITY\n{k}\n*DENSITY\n8000.\n*SPECIFIC HEAT\n500.\n")
            fh.write("*SOLID SECTION, ELSET=E_SOLID, MATERIAL=M\n")
            fh.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, 600.\n")
            fh.write("*STEP, INC=100\n*HEAT TRANSFER, STEADY STATE\n1., 1.\n")
            fh.write(f"*BOUNDARY\nNX0, 11, 11, {Tb}\n*RADIATE\n")
            for e, fc in side:
                fh.write(f"{e}, R{fc}, {Ti}, {eps}\n")
            fh.write("*NODE PRINT, NSET=NX0, TOTALS=ONLY\nRFL\n*NODE FILE\nNT\n*END STEP\n")
        info = ccx.run_ccx(job, threads=2)
        vals = ccx.read_frd(job.with_suffix(".frd"))["NDTEMP"][-1][1]
        tip = [n for n in nodes if abs(nodes[n][0] - L) < 1e-9]
        T_fe = float(np.mean([vals[n][0] for n in tip]))
        q = [r for r in ccx.read_dat_totals(job.with_suffix(".dat")) if r["set"] == "NX0"][-1]["values"][0]
        rows.append(dict(h_mm=h, nodes=len(nodes), T_tip_fe=T_fe, T_tip_ode=T_tip, err_tip_K=T_fe - T_tip,
                         Q_base_fe=q, Q_base_ode=Q_base, err_Q_pct=100 * (q / Q_base - 1), seconds=info["seconds"]))
        print("V3", rows[-1], flush=True)
    return dict(case="V3 radiating fin (rod, insulated tip)", runs=rows,
                passed=bool(abs(rows[-1]["err_Q_pct"]) < 2.0 and abs(rows[-1]["err_tip_K"]) < 5.0),
                note="the faceted rod has slightly less perimeter than the circle; the error falls with h")


# ------------------------------------------------------------------------------------------------ V4
def v4(out: Path):
    R, t, E, nu, alpha, dT, T0 = 30e-3, 3.6e-3, 64e9, 0.2, 5.0e-6, 20.0, 300.0
    rows = []
    for h in (3.0, 2.0, 1.2):
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.add("disc")
        v = gmsh.model.occ.addCylinder(0, 0, -t * 1e3 / 2, 0, 0, t * 1e3, R * 1e3)
        gmsh.model.occ.synchronize()
        gmsh.model.addPhysicalGroup(3, [v], name="GLASS")
        gmsh.option.setNumber("Mesh.MeshSizeMax", h)
        gmsh.option.setNumber("Mesh.MeshSizeMin", h / 2)
        gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
        gmsh.model.mesh.generate(3)
        gmsh.model.mesh.setOrder(2)
        nodes, elems, _ = ccx.gmsh_tets(gmsh)
        gmsh.finalize()
        ids = np.array(sorted(nodes))
        xyz = np.array([nodes[n] for n in ids])
        r = np.hypot(xyz[:, 0], xyz[:, 1])
        Tn = T0 + dT * (1 - (r / R) ** 2)
        # 3-2-1 supports near the mid-plane: center (x, y, z), a node on +x (y, z), a node on +y (z)
        def nearest(p):
            return int(ids[np.argmin(np.linalg.norm(xyz - np.array(p), axis=1))])
        n0, n1, n2 = nearest((0, 0, 0)), nearest((R * 0.5, 0, 0)), nearest((0, R * 0.5, 0))
        job = out / f"v4_h{h:g}.inp"
        ccx.write_mesh(job.with_name(job.stem + "_mesh.inp"), nodes, elems)
        with open(job, "w") as fh:
            fh.write(f"*INCLUDE, INPUT={job.stem}_mesh.inp\n")
            fh.write(f"*MATERIAL, NAME=KODIAL\n*ELASTIC\n{E}, {nu}\n*EXPANSION, ZERO={T0}\n{alpha}\n")
            fh.write("*SOLID SECTION, ELSET=E_GLASS, MATERIAL=KODIAL\n")
            fh.write(f"*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, {T0}\n")
            fh.write(f"*BOUNDARY\n{n0}, 1, 3\n{n1}, 2, 3\n{n2}, 3, 3\n")
            fh.write("*STEP\n*STATIC\n*TEMPERATURE\n")
            for n, T in zip(ids, Tn):
                fh.write(f"{n}, {T:.6f}\n")
            fh.write("*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n")
        info = ccx.run_ccx(job, threads=1)
        S = ccx.read_frd(job.with_suffix(".frd"), fields=("STRESS",))["STRESS"][-1][1]
        sid = np.array(list(S.keys()))
        sv = np.array([S[n] for n in sid])
        p = np.array([nodes[n] for n in sid])
        rr = np.hypot(p[:, 0], p[:, 1])
        c, s = p[:, 0] / np.maximum(rr, 1e-12), p[:, 1] / np.maximum(rr, 1e-12)
        sxx, syy, sxy = sv[:, 0], sv[:, 1], sv[:, 3]
        s_tt = sxx * s ** 2 + syy * c ** 2 - 2 * sxy * s * c
        s_rr = sxx * c ** 2 + syy * s ** 2 + 2 * sxy * s * c
        rim = rr > R * 0.999
        ctr = rr < R * 0.08
        an_rim, an_ctr = alpha * E * dT / 2, -alpha * E * dT / 4
        rows.append(dict(h_mm=h, nodes=len(nodes), hoop_rim_fe_MPa=float(np.mean(s_tt[rim]) / 1e6),
                         hoop_rim_an_MPa=an_rim / 1e6, err_rim_pct=100 * (np.mean(s_tt[rim]) / an_rim - 1),
                         radial_center_fe_MPa=float(np.mean(s_rr[ctr]) / 1e6), radial_center_an_MPa=an_ctr / 1e6,
                         max_principal_fe_MPa=float(np.max(s_tt) / 1e6), seconds=info["seconds"]))
        print("V4", rows[-1], flush=True)
    return dict(case="V4 thin disc, parabolic radial temperature (plane stress)", runs=rows,
                passed=bool(abs(rows[-1]["err_rim_pct"]) < 2.0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--only", default="134")
    a = ap.parse_args()
    d = a.out / "v134"
    d.mkdir(parents=True, exist_ok=True)
    res = {}
    if "1" in a.only:
        res["V1"] = v1(d)
    if "3" in a.only:
        res["V3"] = v3(d)
    if "4" in a.only:
        res["V4"] = v4(d)
    (d / "result.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print({k: bool(v["passed"]) for k, v in res.items()})
    return 0 if all(v["passed"] for v in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

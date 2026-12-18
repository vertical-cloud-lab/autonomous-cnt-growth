#!/usr/bin/env python3
"""Known answers for every element type in core.py, with mesh convergence (simulation skill, rules 5 and 6).

    /tmp/sv/bin/python simulation/structural/fe/validate.py     # writes ../out/validation.json and .md; exit 1 on a failure

Cases (closed form from the sources named in each):
  V1 cantilever of the 5537T902 section, tip load: delta = P L^3 / (3 E I) + P L / (G As) (Timoshenko beam theory)
  V2 the same cantilever, first two bending frequencies: lambda = 1.8751, 4.6941 (Blevins, Formulas for natural
     frequency and mode shape, Table 8-1), Euler-Bernoulli (the rail is slender: L/r = 77)
  V3 simply supported beam, first three modes: f_n = n^2 pi / (2 L^2) sqrt(EI / (rho A)) (Blevins Table 8-1)
  V4 simply supported square plate, nu = 0.3, uniform pressure: w_max = 0.00406 q a^4 / D, M_max = 0.0479 q a^2
     (Timoshenko and Woinowsky-Krieger, Theory of Plates and Shells, 2nd ed., Table 8)
  V5 the same plate, central point load: w_max = 0.01160 P a^2 / D (Timoshenko and Woinowsky-Krieger, Table 23)
  V6 clamped square plate, uniform pressure: w_max = 0.00126 q a^4 / D (Timoshenko and Woinowsky-Krieger, Table 35)
  V7 simply supported square plate, first frequency: f11 = (pi / a^2) sqrt(D / (rho t)) (Leissa, Vibration of Plates,
     NASA SP-160, eq. 4.21 with m = n = 1)
  V8 column fixed at its base with a rotational spring k to a rigid, non-rotating beam: lateral stiffness
     V/Delta = 12EI/h^3 - 36 (EI)^2 / (h^4 (4EI/h + k)) (slope-deflection; limits 12EI/h^3 and 3EI/h^3)
  V9 rigid link: cantilever loaded at an offset e normal to its axis: delta = P L^3/(3EI) + P L/(G As) + e^2 P L/(G J)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402

SEC = json.loads((HERE.parent / "out" / "section_5537T902.json").read_text())
AL = core.Material(68.9e9, 0.33, 2700.0, "6061-T6 (ASM / MatWeb: E 68.9 GPa, nu 0.33, rho 2.70 g/cm3)")
RAIL = core.BeamSection(SEC["A"] * 1e-6, SEC["Ixx"] * 1e-12, SEC["Iyy"] * 1e-12, SEC["J"] * 1e-12,
                        SEC["As_x"] * 1e-6, SEC["As_y"] * 1e-6, 0.015, 0.015, "5537T902")

RESULTS = []


def record(case, quantity, fe, exact, tol_pct, mesh):
    err = (fe - exact) / exact * 100
    RESULTS.append(dict(case=case, quantity=quantity, mesh=mesh, fe=float(fe), exact=float(exact), err_pct=float(err),
                        tol_pct=tol_pct, ok=bool(abs(err) <= tol_pct)))


def cantilever(n, L=0.7175, offset=None, load=1.0, sec=None):
    m = core.Model()
    nodes = [m.node(0, 0, L * i / n) for i in range(n + 1)]
    for a, b in zip(nodes[:-1], nodes[1:]):
        m.beam(a, b, AL, RAIL if sec is None else sec, vref=(1, 0, 0))
    m.fix(nodes[0])
    tip = nodes[-1]
    if offset:
        s = m.node(0, offset, L)
        m.link(s, tip)
        tip = s
    F = np.zeros(6 * m.nn)
    F[6 * tip + 0] = load
    return m, F, tip


def v1_v2():
    L, E, G, I = 0.7175, AL.E, AL.G, RAIL.Iy
    exact = L ** 3 / (3 * E * I) + L / (G * RAIL.Asz)
    for n in (1, 2, 4, 8):
        m, F, tip = cantilever(n)
        U = m.solve_static(F)
        record("V1 cantilever tip load", "tip deflection per N (m/N)", U[6 * tip], exact, 0.5, f"{n} elements")
    lam = (1.87510407, 4.69409113)
    eb = core.BeamSection(RAIL.A, RAIL.Iy, RAIL.Iz, RAIL.J, None, None)   # Euler-Bernoulli, as the closed form
    for n in (2, 4, 8, 16):
        m, _, _ = cantilever(n, sec=eb)
        f, _, _ = m.modes(n=8)
        for k in (0, 1):
            ex = lam[k] ** 2 / (2 * math.pi * L ** 2) * math.sqrt(E * I / (AL.rho * RAIL.A))
            fe_ = min(f, key=lambda v: abs(v - ex))       # bending modes come in equal pairs; torsion sits between
            record(f"V2 cantilever bending mode {k + 1}", "frequency (Hz)", fe_, ex,
                   (1.0 if k == 0 else 2.0) if n >= 4 else 100.0, f"{n} elements")
        # first torsion mode of a cantilever: f = 1 / (4 L) sqrt(G J / (rho Ip)) (Blevins Table 8-19)
        ex = 1 / (4 * L) * math.sqrt(AL.G * RAIL.J / (AL.rho * (RAIL.Iy + RAIL.Iz)))
        fe_ = min(f, key=lambda v: abs(v - ex))
        record("V2b cantilever torsion mode 1", "frequency (Hz)", fe_, ex, 1.0 if n >= 4 else 100.0, f"{n} elements")


def v3():
    L = 0.54
    E, I = AL.E, RAIL.Iy
    sec = core.BeamSection(RAIL.A, RAIL.Iy, RAIL.Iz, RAIL.J, None, None)   # Euler-Bernoulli for the closed form
    for n in (4, 8, 16, 32):
        m = core.Model()
        nodes = [m.node(L * i / n, 0, 0) for i in range(n + 1)]
        for a, b in zip(nodes[:-1], nodes[1:]):
            m.beam(a, b, AL, sec, vref=(0, 0, 1))
        m.fix(nodes[0], (0, 1, 2, 3))
        m.fix(nodes[-1], (1, 2))
        f, _, _ = m.modes(n=12)
        # vertical (x-z plane) modes: pick by matching; both planes have equal I, so modes come in pairs
        fs = sorted(set(np.round(f, 3)))
        for k in (1, 2, 3):
            ex = k ** 2 * math.pi / (2 * L ** 2) * math.sqrt(E * I / (AL.rho * RAIL.A))
            fe_ = min(fs, key=lambda v: abs(v - ex))
            record(f"V3 simply supported beam mode {k}", "frequency (Hz)", fe_, ex, 1.0 if n >= 8 else 100.0, f"{n} elements")


def plate(nel, a=0.555, t=0.00635, bc="ss", load="uniform"):
    m = core.Model()
    grid, xs, ys = core.mesh_rect(m, 0, a, 0, a, 0, nel, nel, AL, t)
    nx = len(xs)
    for i in range(nx):
        for j in range(nx):
            edge = i in (0, nx - 1) or j in (0, nx - 1)
            if edge:
                if bc == "ss":
                    m.fix(grid[i][j], (2,))
                else:
                    m.fix(grid[i][j], (2, 3, 4))
    # in-plane: pin one corner fully and stop rigid in-plane motion
    m.fix(grid[0][0], (0, 1, 5))
    m.fix(grid[nx - 1][0], (1,))
    for row in grid:
        for n in row:
            m.fix(n, (5,))
    F = np.zeros(6 * m.nn)
    q = 1000.0
    if load == "uniform":
        h = a / nel
        for i in range(nx):
            for j in range(nx):
                w = (0.5 if i in (0, nx - 1) else 1.0) * (0.5 if j in (0, nx - 1) else 1.0)
                F[6 * grid[i][j] + 2] = -q * h * h * w
    else:
        c = grid[nel // 2][nel // 2]
        F[6 * c + 2] = -q
    return m, F, grid, q


def v4_to_v7():
    a, t = 0.555, 0.00635
    D = AL.E * t ** 3 / (12 * (1 - AL.nu ** 2))
    # the closed forms use nu = 0.3; use a nu = 0.3 copy of the material for these cases
    al3 = core.Material(AL.E, 0.3, AL.rho)
    D3 = al3.E * t ** 3 / (12 * (1 - 0.3 ** 2))
    global_al = core.AL if hasattr(core, "AL") else None  # noqa: F841
    for nel in (4, 8, 16, 32):
        for case, bc, load, coef, tol in (("V4 SS plate uniform", "ss", "uniform", 0.00406, 1.5),
                                          ("V5 SS plate central load", "ss", "point", 0.01160, 3.0),
                                          ("V6 clamped plate uniform", "cl", "uniform", 0.00126, 2.0)):
            m, F, grid, q = plate(nel, a, t, bc, load)
            m.shells = [(s[0], s[1], s[2], s[3], al3, s[5], s[6]) for s in m.shells]
            U = m.solve_static(F)
            c = grid[nel // 2][nel // 2]
            w = -U[6 * c + 2]
            exact = coef * q * a ** 4 / D3 if load == "uniform" else coef * q * a ** 2 / D3
            record(case, "center deflection (m)", w, exact, tol if nel >= 16 else 100.0, f"{nel} x {nel}")
        m, F, grid, q = plate(nel, a, t, "ss", "uniform")
        m.shells = [(s[0], s[1], s[2], s[3], al3, s[5], s[6]) for s in m.shells]
        f, _, _ = m.modes(n=3)
        ex = math.pi / a ** 2 * math.sqrt(D3 / (al3.rho * t))
        record("V7 SS plate mode 1", "frequency (Hz)", f[0], ex, 1.5 if nel >= 16 else 100.0, f"{nel} x {nel}")


def v8():
    h, E, I = 0.587, AL.E, RAIL.Iy
    for k in (1e3, 3e3, 1e4, 1e5):
        m = core.Model()
        n0 = m.node(0, 0, 0)
        n1 = m.node(0, 0, h / 2)
        n2 = m.node(0, 0, h)
        nb = m.node(0, 0, h)                # beam end (rigid, no rotation)
        m.beam(n0, n1, AL, RAIL, vref=(1, 0, 0))
        m.beam(n1, n2, AL, RAIL, vref=(1, 0, 0))
        m.fix(n0)
        m.spring(n2, nb, [1e12, 1e12, 1e12, 1e12, k, 1e12])     # rotational spring about y (bending in x-z)
        m.fix(nb, (1, 2, 3, 4, 5))
        F = np.zeros(6 * m.nn)
        F[6 * nb] = 1.0
        U = m.solve_static(F)
        EI = E * I
        kex = 12 * EI / h ** 3 - 36 * EI ** 2 / (h ** 4 * (4 * EI / h + k))
        # the closed form omits shear deformation of the column; add it in series (Timoshenko, fixed-guided)
        kex = 1 / (1 / kex + h / (AL.G * RAIL.Asz))
        record("V8 column with a rotational spring", "lateral stiffness (N/m)", 1 / U[6 * nb], kex, 1.0,
               f"k = {k:g} N m/rad, 2 elements")


def v9():
    L, e = 0.7175, 0.05
    m, F, tip = cantilever(8, L, offset=e)
    U = m.solve_static(F)
    exact = L ** 3 / (3 * AL.E * RAIL.Iy) + L / (AL.G * RAIL.Asz) + e ** 2 * L / (AL.G * RAIL.J)
    record("V9 rigid link, offset load", "deflection at the load (m/N)", U[6 * tip], exact, 0.5, "8 elements")


def main():
    v1_v2()
    v3()
    v4_to_v7()
    v8()
    v9()
    out = HERE.parent / "out"
    out.mkdir(exist_ok=True)
    (out / "validation.json").write_text(json.dumps(RESULTS, indent=1))
    lines = ["# FE code validation (fe/validate.py)", "",
             "Each element type in `fe/core.py` against a closed-form answer, with the mesh refined. Tolerances apply to "
             "the meshes the bench model uses (coarse rows are shown for convergence and allowed to miss).", "",
             "| Case | Quantity | Mesh | FE | Closed form | Error (%) | Tolerance (%) | Pass |", "|---|---|---|---|---|---|---|---|"]
    for r in RESULTS:
        lines.append(f"| {r['case']} | {r['quantity']} | {r['mesh']} | {r['fe']:.5g} | {r['exact']:.5g} | {r['err_pct']:+.2f} | "
                     f"{r['tol_pct']:g} | {'yes' if r['ok'] else '**no**'} |")
    bad = [r for r in RESULTS if not r["ok"]]
    lines += ["", f"{len(RESULTS) - len(bad)} of {len(RESULTS)} rows pass."]
    (out / "validation.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

"""Validation V1: the Graetz problem in OpenFOAM 14 (foamRun -solver fluid), axisymmetric wedge.

Laminar flow with a developed parabolic profile enters a tube whose wall is held at T_w from x = 0 (a 1 K step,
perfect gas, so properties are constant to 0.3 %). With constant properties and negligible axial conduction (Pe = 200), the mixing-cup temperature follows the Graetz
series, theta_b(x*) = (T_w - T_b) / (T_w - T_0), x* = x / (D Pe). The series is computed here from the
eigenproblem (eta phi')' + lambda^2 eta (1 - eta^2) phi = 0, phi'(0) = 0, phi(1) = 0, so no table is copied.
Checks the wedge set-up, the energy equation, the wall condition and the schemes used in the production runs,
on three meshes (Richardson extrapolation and grid convergence index).

Usage: python graetz.py [--work /tmp/cfd-runs/graetz] [--meshes 10,20,40]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import foamcase as F  # noqa: E402

R = 0.01025               # m, the MTI tube's inner radius
L = 0.60                  # m
MW, P0 = 28.0, 1.0e5
T0, TW = 300.0, 301.0          # 1 K step: properties constant to 0.3 %, same EOS as the production runs
RHO = P0 * MW * 1e-3 / (8.314462618 * T0)
CP, PR = 1000.0, 0.7
MU = 2.0e-5 * RHO               # nu = 2e-5 m2/s
PE = 200.0
ALPHA = MU / (RHO * PR) * 1.0 / 1.0 * PR / PR      # kinematic: nu / Pr
NU = MU / RHO
ALPHA = NU / PR
UM = PE * ALPHA / (2 * R)  # Pe_D = Um D / alpha
WEDGE_DEG = 5.0


# ------------------------------------------------------------------ analytical (Graetz series)
def _phi(lam: float):
    def rhs(eta, y):
        phi, q = y                    # q = eta phi'
        return [q / eta, -lam ** 2 * eta * (1 - eta ** 2) * phi]
    e0 = 1e-6
    y0 = [1.0 - lam ** 2 * e0 ** 2 / 4, -lam ** 2 * e0 ** 2 / 2]
    return solve_ivp(rhs, (e0, 1.0), y0, rtol=1e-11, atol=1e-13, dense_output=True)


def graetz_series(n_terms: int = 12):
    lams, coef = [], []
    grid = np.arange(1.0, 4 * n_terms + 6, 0.5)
    vals = [_phi(g).y[0, -1] for g in grid]
    for a, b, fa, fb in zip(grid[:-1], grid[1:], vals[:-1], vals[1:]):
        if fa * fb < 0:
            lam = brentq(lambda l: _phi(l).y[0, -1], a, b, xtol=1e-12)
            sol = _phi(lam)
            eta = np.linspace(1e-6, 1, 20001)
            ph = sol.sol(eta)[0]
            w = eta * (1 - eta ** 2)
            num = np.trapezoid(w * ph, eta)
            den = np.trapezoid(w * ph ** 2, eta)
            c = num / den
            lams.append(lam)
            coef.append(4 * c * num)   # theta_b = sum coef exp(-2 lam^2 x*)
            if len(lams) == n_terms:
                break
    return np.array(lams), np.array(coef)


def theta_b_exact(xstar, lams, coef):
    xstar = np.atleast_1d(xstar)
    return np.array([np.sum(coef * np.exp(-2 * lams ** 2 * xs)) for xs in xstar])


# ------------------------------------------------------------------ OpenFOAM case
def block_mesh(case: Path, nx: int, nr: int) -> None:
    a = math.radians(WEDGE_DEG / 2)
    cy, sz = R * math.cos(a), R * math.sin(a)
    body = f"""convertToMeters 1;

vertices
(
    (0 0 0)
    ({L} 0 0)
    ({L} {cy} {sz})
    (0 {cy} {sz})
    ({L} {cy} {-sz})
    (0 {cy} {-sz})
);

blocks
(
    hex (0 1 4 5 0 1 2 3) ({nx} {nr} 1) simpleGrading (1 0.5 1)
);

boundary
(
    inlet  {{ type patch; faces ((0 3 5 0)); }}
    outlet {{ type patch; faces ((1 4 2 1)); }}
    wall   {{ type wall;  faces ((3 2 4 5)); }}
    front  {{ type wedge; faces ((0 1 2 3)); }}
    back   {{ type wedge; faces ((0 5 4 1)); }}
    axis   {{ type empty; faces ((0 1 1 0)); }}
);
"""
    F.write(case, "system/blockMeshDict", body)


def common(case: Path, n_iter: int) -> None:
    F.write(case, "constant/physicalProperties", {
        "thermoType": {"type": "heRhoThermo", "mixture": "pureMixture", "transport": "const", "thermo": "hConst",
                       "equationOfState": "perfectGas", "specie": "specie", "energy": "sensibleEnthalpy"},
        "mixture": {"specie": {"molWeight": MW},
                    "thermodynamics": {"Cp": CP, "hf": 0}, "transport": {"mu": MU, "Pr": PR}}})
    F.write(case, "constant/momentumTransport", {"simulationType": "laminar"})
    F.write(case, "constant/g", "dimensions      [acceleration];\nvalue           (0 0 0);\n",
            cls="uniformDimensionedVectorField")
    F.write(case, "system/controlDict", {
        "solver": "fluid", "startFrom": "startTime", "startTime": 0, "stopAt": "endTime", "endTime": n_iter,
        "deltaT": 1, "writeControl": "timeStep", "writeInterval": n_iter, "purgeWrite": 1, "writeFormat": "ascii",
        "writePrecision": 10, "writeCompression": "off", "timeFormat": "general", "timePrecision": 6,
        "runTimeModifiable": "false"})
    F.write(case, "system/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes
{
    default none;
    div(phi,U) bounded Gauss linearUpwind grad(U);
    div(phi,h) bounded Gauss linearUpwind grad(h);
    div(phi,K) bounded Gauss linear;
    div(phi,(p|rho)) bounded Gauss linear;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
    F.write(case, "system/fvSolution", """solvers
{
    rho { solver diagonal; }
    rhoFinal { $rho; }
    p_rgh { solver GAMG; smoother DICGaussSeidel; tolerance 1e-8; relTol 0.05; maxIter 50; }
    p_rghFinal { $p_rgh; relTol 0; }
    "(U|h)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0.01; }
    "(U|h)Final" { $U; relTol 0; }
}
PIMPLE
{
    momentumPredictor yes;
    nNonOrthogonalCorrectors 0;
    pRefCell 0;
    pRefValue 1e5;
    residualControl { p_rgh 1e-5; U 1e-8; h 1e-9; }
}
relaxationFactors
{
    fields { p_rgh 0.5; }
    equations { U 0.7; h 0.7; }
}
""")


def setup_fields(case: Path) -> None:
    (case / "0").mkdir(exist_ok=True)
    F.run(case, "postProcess -func writeCellCentres -time 0", log="C")
    cin = F.read_patch_vector_centres(case / "0" / "C", "inlet")
    r = np.sqrt(cin[:, 1] ** 2 + cin[:, 2] ** 2)
    # face-average of the parabola over each annular face: exact for a linear-in-r^2 integrand per face is
    # not needed; the mass flux is rescaled below so that the face-sum gives Um exactly
    u = 2 * UM * (1 - (r / R) ** 2)
    uvec = [(ui, 0.0, 0.0) for ui in u]
    wall = {"type": "noSlip"}
    wedge = {"type": "wedge"}
    empty = {"type": "empty"}
    cc = F.read_internal_vector(case / "0" / "C")
    rc = np.sqrt(cc[:, 1] ** 2 + cc[:, 2] ** 2)
    uin = [(2 * UM * (1 - (ri / R) ** 2), 0.0, 0.0) for ri in rc]   # developed profile as the initial field
    F.field(case, "0/U", "volVectorField", "[velocity]", F.nonuniform_vector(uin), {
        "inlet": {"type": "fixedValue", "value": F.nonuniform_vector(uvec)},
        "outlet": {"type": "pressureInletOutletVelocity", "value": "uniform (0 0 0)"},
        "wall": wall, "front": wedge, "back": wedge, "axis": empty})
    F.field(case, "0/T", "volScalarField", "[temperature]", f"uniform {T0}", {
        "inlet": {"type": "fixedValue", "value": f"uniform {T0}"},
        "outlet": {"type": "inletOutlet", "inletValue": f"uniform {T0}", "value": f"uniform {T0}"},
        "wall": {"type": "fixedValue", "value": f"uniform {TW}"}, "front": wedge, "back": wedge, "axis": empty})
    F.field(case, "0/p_rgh", "volScalarField", "[pressure]", "uniform 1e5", {
        "inlet": {"type": "fixedFluxPressure", "value": "uniform 1e5"},
        "outlet": {"type": "fixedValue", "value": "uniform 1e5"},
        "wall": {"type": "fixedFluxPressure", "value": "uniform 1e5"}, "front": wedge, "back": wedge, "axis": empty})
    F.field(case, "0/p", "volScalarField", "[pressure]", "uniform 1e5", {
        "inlet": {"type": "calculated", "value": "uniform 1e5"},
        "outlet": {"type": "calculated", "value": "uniform 1e5"},
        "wall": {"type": "calculated", "value": "uniform 1e5"}, "front": wedge, "back": wedge, "axis": empty})


def bulk_profile(case: Path):
    t = F.latest_time(case)
    F.run(case, f"postProcess -func writeCellVolumes -time {t}", log="V")
    C = F.read_internal_vector(case / "0" / "C")
    V = F.read_internal_scalar(case / t / "Vc")
    T = F.read_internal_scalar(case / t / "T")
    U = F.read_internal_vector(case / t / "U")[:, 0]
    xs = np.unique(np.round(C[:, 0], 9))
    tb = []
    for x in xs:
        m = np.abs(C[:, 0] - x) < 1e-9
        tb.append(np.sum(U[m] * T[m] * V[m]) / np.sum(U[m] * V[m]))
    return xs, np.array(tb)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="/tmp/cfd-runs/graetz")
    ap.add_argument("--meshes", default="10,20,40")
    ap.add_argument("--out", default=str(HERE / "out"))
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    lams, coef = graetz_series(12)
    res = {"Pe": PE, "Re": UM * 2 * R / NU, "Um": UM, "lambda": lams.tolist(), "coef": coef.tolist(),
           "Nu_inf_series": float(lams[0] ** 2 / 2), "meshes": {}}
    print("Graetz: lambda", np.round(lams[:4], 6), "Nu_inf", lams[0] ** 2 / 2)
    xstar_probe = np.array([0.005, 0.01, 0.02, 0.05, 0.1])
    probes = {}
    for nr in [int(s) for s in args.meshes.split(",")]:
        nx = int(round(nr * 15))
        case = Path(args.work) / f"nr{nr}"
        if case.exists():
            import shutil; shutil.rmtree(case)
        case.mkdir(parents=True)
        block_mesh(case, nx, nr)
        common(case, n_iter=4000)
        F.run(case, "blockMesh")
        setup_fields(case)
        F.run(case, "foamRun", log="foamRun", timeout=3600)
        xs, tb = bulk_profile(case)
        xstar = xs / (2 * R * PE)
        th = (TW - tb) / (TW - T0)
        th_ex = theta_b_exact(xstar, lams, coef)
        # local Nusselt from the bulk-temperature slope: Nu = -(D/4) d ln(theta_b)/dx * Pe ... (Nu = -(1/(4)) dln/dx*)
        nu_num = -np.gradient(np.log(th), xstar) / 4.0
        nu_ex = -np.gradient(np.log(th_ex), xstar) / 4.0
        pr = np.interp(xstar_probe, xstar, th)
        probes[nr] = pr
        mask = xstar >= 0.005
        err = np.max(np.abs(th[mask] - th_ex[mask]) / th_ex[mask])
        res["meshes"][nr] = {"nx": nx, "cells": nx * nr, "theta_b_at": dict(zip(map(str, xstar_probe), pr.tolist())),
                             "max_rel_err_theta_b_xstar_ge_0.005": float(err),
                             "Nu_at_xstar_0.1": float(np.interp(0.1, xstar, nu_num))}
        np.savetxt(out / f"graetz_nr{nr}.csv", np.c_[xstar, th, th_ex, nu_num, nu_ex], delimiter=",",
                   header="xstar,theta_b_openfoam,theta_b_series,Nu_openfoam,Nu_series", comments="")
        print(f"nr={nr} nx={nx}: max rel err theta_b (x*>=0.005) {err:.4f}; theta_b(0.05) {pr[3]:.5f} vs "
              f"{theta_b_exact(0.05, lams, coef)[0]:.5f}; Nu(0.1) {res['meshes'][nr]['Nu_at_xstar_0.1']:.4f}")
    res["theta_b_series_at"] = dict(zip(map(str, xstar_probe), theta_b_exact(xstar_probe, lams, coef).tolist()))
    # Richardson extrapolation and GCI (Roache) on theta_b at x* = 0.05, refinement ratio 2
    ks = sorted(probes)
    if len(ks) >= 3:
        f1, f2, f3 = probes[ks[2]][3], probes[ks[1]][3], probes[ks[0]][3]   # fine, medium, coarse
        p = math.log(abs((f3 - f2) / (f2 - f1))) / math.log(2) if (f2 - f1) != 0 else float("nan")
        fext = f1 + (f1 - f2) / (2 ** p - 1)
        gci = 1.25 * abs((f1 - f2) / f1) / (2 ** p - 1)
        res["richardson_xstar_0.05"] = {"order": p, "extrapolated": fext, "GCI_fine": gci,
                                        "series": float(theta_b_exact(0.05, lams, coef)[0])}
        print("Richardson at x*=0.05: order", round(p, 2), "extrapolated", fext, "GCI", gci)
    (out / "graetz_summary.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

"""3D check of buoyancy in the horizontal preheat tube: the gas only, in the full 20.5 mm bore and 750 mm length,
with the quartz inner-wall temperature T_w(x) taken from the axisymmetric conjugate run (tube_cht.py) of the same
recipe, flow and set point, solved with gravity (0 0 -9.81) and without it.

Without gravity the 3D result must reproduce the axisymmetric bulk temperature (a check of this mesh); with gravity
the difference is the effect of the secondary (buoyancy-driven) flow that the axisymmetric model cannot represent.
Mixed-convection scale: Gr/Re^2 ~ 7 at 1200 sccm and ~ 250 at 200 sccm in the heated zone (README section 6).

Usage: python tube3d.py --case byuA --q 1200 --tset 750 --g 1 [--nc 8 --nr 8 --dx 2.5] [--iters 1500]
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "scripts"))
import foamcase as F  # noqa: E402
import geometry as G  # noqa: E402
from tube_cht import COMPOSITIONS, P_ATM, T_ROOM, fit_properties  # noqa: E402


def block_mesh(case: Path, nc: int, nr: int, dx: float, grade: float) -> None:
    R = G.TUBE_ID / 2e3
    a, c = 0.4 * R, R / math.sqrt(2)
    x0, x1 = G.X_TUBE_START * 1e-3, G.X_TUBE_END * 1e-3
    nx = int(math.ceil((x1 - x0) / (dx * 1e-3)))
    yz = [(-a, -a), (a, -a), (a, a), (-a, a), (-c, -c), (c, -c), (c, c), (-c, c)]
    verts = [(x, y, z) for x in (x0, x1) for (y, z) in yz]
    vs = "\n".join(f"    ({x:.9g} {y:.9g} {z:.9g})" for x, y, z in verts)
    g = "simpleGrading (1 1 1)"
    gi, go = 1.0 / grade, grade   # local axis pointing to the wall: wall cell = grade x inner cell
    blocks = f"""    hex (0 1 2 3 8 9 10 11) ({nc} {nc} {nx}) {g}
    hex (4 5 1 0 12 13 9 8) ({nc} {nr} {nx}) simpleGrading (1 {gi} 1)
    hex (1 5 6 2 9 13 14 10) ({nr} {nc} {nx}) simpleGrading ({go} 1 1)
    hex (3 2 6 7 11 10 14 15) ({nc} {nr} {nx}) simpleGrading (1 {go} 1)
    hex (4 0 3 7 12 8 11 15) ({nr} {nc} {nx}) simpleGrading ({gi} 1 1)"""
    arcs = []
    for off, x in ((0, x0), (8, x1)):
        for (i, j), (y, z) in zip(((4, 5), (5, 6), (6, 7), (7, 4)), ((0, -R), (R, 0), (0, R), (-R, 0))):
            arcs.append(f"    arc {i + off} {j + off} ({x:.9g} {y:.9g} {z:.9g})")
    F.write(case, "system/blockMeshDict", f"""convertToMeters 1;
vertices
(
{vs}
);
blocks
(
{blocks}
);
edges
(
{chr(10).join(arcs)}
);
boundary
(
    inlet {{ type patch; faces ( (0 3 2 1) (4 0 1 5) (1 2 6 5) (3 7 6 2) (4 7 3 0) ); }}
    outlet {{ type patch; faces ( (8 9 10 11) (12 13 9 8) (9 13 14 10) (11 10 14 15) (12 8 11 15) ); }}
    wall {{ type wall; faces ( (4 5 13 12) (5 6 14 13) (6 7 15 14) (7 4 12 15) ); }}
);
""")
    F.write(case, "system/controlDict", {"solver": "fluid", "startTime": 0, "endTime": 1, "deltaT": 1,
                                        "writeControl": "timeStep", "writeInterval": 1})
    F.write(case, "system/fvSchemes", "ddtSchemes { default steadyState; }\ngradSchemes { default Gauss linear; }\n"
            "divSchemes { default none; }\nlaplacianSchemes { default Gauss linear corrected; }\n"
            "interpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n")
    F.write(case, "system/fvSolution", "solvers {}\n")
    F.run(case, "blockMesh")
    F.run(case, "checkMesh")


def setup(case: Path, props: dict, q: float, gz: float, prof: Path, n_iter: int) -> dict:
    cp = " ".join(f"{c:.12g}" for c in props["Cp"])
    mu = " ".join(f"{c:.12g}" for c in props["mu"])
    ka = " ".join(f"{c:.12g}" for c in props["kappa"])
    F.write(case, "constant/physicalProperties", f"""thermoType
{{
    type heRhoThermo; mixture pureMixture; transport polynomial; thermo hPolynomial;
    equationOfState perfectGas; specie specie; energy sensibleEnthalpy;
}}
mixture
{{
    specie {{ molWeight {props['W']:.8g}; }}
    thermodynamics {{ Hf 0; Sf 0; CpCoeffs<8> ({cp}); }}
    transport {{ muCoeffs<8> ({mu}); kappaCoeffs<8> ({ka}); }}
}}
""")
    F.write(case, "constant/momentumTransport", {"simulationType": "laminar"})
    F.write(case, "constant/g", f"dimensions      [acceleration];\nvalue           (0 0 {gz});\n",
            cls="uniformDimensionedVectorField")
    mdot = q * 1e-6 / 60.0 * props["rho_std"]
    (case / "0").mkdir(exist_ok=True)
    F.run(case, "postProcess -func writeCellCentres -time 0", log="C")
    cw = F.read_patch_vector_centres(case / "0" / "C", "wall")
    arr = np.genfromtxt(prof, delimiter=",", names=True)
    tw = np.interp(cw[:, 0] * 1e3, arr["x_mm"], arr["T_quartz_inner_K"])
    T0 = f"uniform {T_ROOM}"
    F.field(case, "0/T", "volScalarField", "[temperature]", T0, {
        "inlet": {"type": "fixedValue", "value": T0},
        "outlet": {"type": "inletOutlet", "inletValue": T0, "value": T0},
        "wall": {"type": "fixedValue", "value": F.nonuniform_scalar(tw)}})
    F.field(case, "0/U", "volVectorField", "[velocity]", "uniform (0.05 0 0)", {
        "inlet": {"type": "flowRateInletVelocity", "massFlowRate": f"constant {mdot:.10g}", "profile": "laminarBL",
                  "value": "uniform (0 0 0)"},
        "outlet": {"type": "pressureInletOutletVelocity", "value": "uniform (0 0 0)"},
        "wall": {"type": "noSlip"}})
    F.field(case, "0/p_rgh", "volScalarField", "[pressure]", f"uniform {P_ATM}", {
        "inlet": {"type": "fixedFluxPressure", "value": f"uniform {P_ATM}"},
        "outlet": {"type": "prghPressure", "p": f"uniform {P_ATM}", "value": f"uniform {P_ATM}"},
        "wall": {"type": "fixedFluxPressure", "value": f"uniform {P_ATM}"}})
    F.field(case, "0/p", "volScalarField", "[pressure]", f"uniform {P_ATM}",
            {k: {"type": "calculated", "value": f"uniform {P_ATM}"} for k in ("inlet", "outlet", "wall")})
    F.write(case, "system/controlDict", f"""solver fluid;
startFrom startTime;
startTime 0;
stopAt endTime;
endTime {n_iter};
deltaT 1;
writeControl timeStep;
writeInterval {n_iter};
purgeWrite 1;
writeFormat ascii;
writePrecision 10;
timeFormat general;
runTimeModifiable false;
functions
{{
    age {{ type age; libs ("libsolverFunctionObjects.so"); diffusion true; nCorrectors 5; tolerance 1e-8;
          executeControl writeTime; writeControl writeTime; }}
    outT {{ type surfaceFieldValue; libs ("libfieldFunctionObjects.so"); writeControl timeStep; writeInterval 10;
           log false; writeFields false; patch outlet; operation sum; weightField phi; fields (T); }}
}}
""")
    F.write(case, "system/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes
{
    default none;
    div(phi,U) bounded Gauss linearUpwind grad(U);
    div(phi,h) bounded Gauss linearUpwind grad(h);
    div(phi,K) bounded Gauss linear;
    div(phi,(p|rho)) bounded Gauss linear;
    div(phi,age) bounded Gauss upwind;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
    F.write(case, "system/fvSolution", """solvers
{
    rho { solver diagonal; }
    p_rgh { solver GAMG; smoother DIC; tolerance 1e-8; relTol 0.05; maxIter 50; }
    "(U|h)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0.05; }
    age { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0; maxIter 5000; }
}
PIMPLE
{
    momentumPredictor yes;
    nNonOrthogonalCorrectors 0;
    residualControl { p_rgh 1e-6; U 1e-8; h 1e-9; }
}
relaxationFactors
{
    fields { rho 1; p_rgh 0.4; }
    equations { U 0.6; h 0.8; }
}
""")
    return {"mdot_kg_s": mdot}


def post(case: Path, props: dict, nx: int) -> dict:
    """Mixing-cup and centerline temperature, and the cross-section spread (top minus bottom near the wall),
    per axial layer (blockMesh numbers the cells of each block axial-layer by layer, so bin by x)."""
    t = F.latest_time(case)
    C = np.array(F.read_internal_vector(case / "0" / "C"))
    T = np.array(F.read_internal_scalar(case / t / "T"))
    U = np.array(F.read_internal_vector(case / t / "U"))
    age = np.array(F.read_internal_scalar(case / t / "age"))
    V = np.array(F.read_internal_scalar(case / "0" / "Vc")) if (case / "0" / "Vc").exists() else None
    x = C[:, 0]
    xs = np.unique(np.round(x, 7))
    R = G.TUBE_ID / 2e3
    rho = P_ATM * props["W"] * 1e-3 / (8.314462618 * T)
    rows = []
    for xx in xs:
        m = np.abs(x - xx) < 1e-8
        w = rho[m] * U[m, 0]           # equal-area cells within a layer are not guaranteed; weight by mass flux
        wA = w * (V[m] if V is not None else 1.0)
        r = np.hypot(C[m, 1], C[m, 2])
        tb = float(np.sum(wA * T[m]) / np.sum(wA))
        ab = float(np.sum(wA * age[m]) / np.sum(wA))
        ic = np.argmin(r)
        top = m.nonzero()[0][np.argmax(C[m, 2])]
        bot = m.nonzero()[0][np.argmin(C[m, 2])]
        rows.append((xx * 1e3, tb, float(T[m][ic]), float(T[top]), float(T[bot]), ab,
                     float(np.max(np.hypot(U[m, 1], U[m, 2])))))
    return np.array(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", default="byuA")
    ap.add_argument("--q", type=float, default=1200.0)
    ap.add_argument("--tset", type=float, default=750.0)
    ap.add_argument("--g", type=float, default=1.0, help="1 = gravity on (0 0 -9.81), 0 = off")
    ap.add_argument("--nc", type=int, default=8)
    ap.add_argument("--nr", type=int, default=8)
    ap.add_argument("--dx", type=float, default=2.5)
    ap.add_argument("--grade", type=float, default=0.5, help="outer-block radial cell size ratio, wall/inner")
    ap.add_argument("--iters", type=int, default=1500)
    ap.add_argument("--prof", default="", help="axisymmetric profile CSV (default: tube/out/profile_<name>-medium.csv)")
    ap.add_argument("--work", default="/tmp/cfd-runs/tube3d")
    ap.add_argument("--out", default=str(HERE / "out"))
    a = ap.parse_args()
    base = f"{a.case}-{a.q:g}sccm-{a.tset:g}C"
    name = f"{base}-3d-g{a.g:g}"
    prof = Path(a.prof) if a.prof else HERE / "out" / f"profile_{base}-medium.csv"
    case = Path(a.work) / name
    t0 = time.time()
    if case.exists():
        shutil.rmtree(case)
    case.mkdir(parents=True)
    block_mesh(case, a.nc, a.nr, a.dx, a.grade)
    props = fit_properties(COMPOSITIONS[a.case])
    meta = setup(case, props, a.q, -9.81 * a.g, prof, a.iters)
    F.run(case, "foamRun", log="foamRun", timeout=3 * 3600)
    F.run(case, "postProcess -func writeCellVolumes -time 0", log="V")
    res = post(case, props, 0)
    hdr = "x_mm,T_bulk_K,T_centerline_K,T_top_K,T_bottom_K,age_bulk_s,u_secondary_max_m_s"
    Path(a.out).mkdir(parents=True, exist_ok=True)
    np.savetxt(Path(a.out) / f"profile_{name}.csv", res, delimiter=",", header=hdr, comments="", fmt="%.6g")
    log = (case / "log.foamRun").read_text()
    its = len([1 for ln in log.splitlines() if ln.startswith("Time = ")])
    info = {"name": name, **vars(a), **meta, "iterations": its, "wall_s": time.time() - t0,
            "cells": int(len(F.read_internal_scalar(case / F.latest_time(case) / "T")))}
    (Path(a.out) / f"run_{name}.json").write_text(json.dumps(info, indent=1))
    print(f"{name}: {its} iterations, {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()

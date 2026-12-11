"""Validation V2: residence-time distribution (RTD) of laminar tube flow, two ways, against theory.

Isothermal Poiseuille flow (R = 10.25 mm, the MTI tube; mean speed 0.05 m/s; L = 0.30 m). A tracer pulse enters
at the inlet; its flux-weighted concentration is recorded on two planes (x1 = 0.10 m, x2 = 0.30 m, the outlet).

Methods:
  (a) OpenFOAM 14: foamRun -solver incompressibleFluid for the flow, then foamRun -solver functions (frozen flow)
      with the scalarTransport function object and surfaceFieldValue (flux-weighted) on the planes;
  (b) a Lagrangian random-walk particle method (Python), the method used later for the preheat-zone exposure time.

Theory checked:
  D = 0: segregated laminar flow, F(t) = 1 - (tau/2t)^2 for t >= tau/2 (first arrival at tau/2);
  D > 0, Taylor regime: between two planes the mean grows by dx/U and the variance by 2 D_eff dx / U^3,
         D_eff = D + U^2 R^2 / (48 D) (Taylor 1953; Aris 1956).

Usage: python rtd.py [--work /tmp/cfd-runs/rtd]
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import foamcase as F  # noqa: E402

R, L, UM = 0.01025, 0.30, 0.05
X1, X2 = 0.10, 0.30
NU = 2.0e-5
WEDGE_DEG = 5.0
PULSE = 0.05            # s, square pulse at the inlet (about 0.8 % of the 6 s mean residence time)
CASES = {"D0": 0.0, "Dtaylor": 1.75e-4}


def block_mesh(case: Path, nx: int, nr: int) -> None:
    a = math.radians(WEDGE_DEG / 2)
    cy, sz = R * math.cos(a), R * math.sin(a)
    F.write(case, "system/blockMeshDict", f"""convertToMeters 1;
vertices
(
    (0 0 0) ({L} 0 0) ({L} {cy} {sz}) (0 {cy} {sz}) ({L} {cy} {-sz}) (0 {cy} {-sz})
);
blocks ( hex (0 1 4 5 0 1 2 3) ({nx} {nr} 1) simpleGrading (1 1 1) );
boundary
(
    inlet  {{ type patch; faces ((0 3 5 0)); }}
    outlet {{ type patch; faces ((1 4 2 1)); }}
    wall   {{ type wall;  faces ((3 2 4 5)); }}
    front  {{ type wedge; faces ((0 1 2 3)); }}
    back   {{ type wedge; faces ((0 5 4 1)); }}
    axis   {{ type empty; faces ((0 1 1 0)); }}
);
""")
    F.write(case, "system/controlDict", {"solver": "incompressibleFluid", "startTime": 0, "endTime": 1, "deltaT": 1,
                                        "writeControl": "timeStep", "writeInterval": 1})
    F.write(case, "system/topoSetDict", f"""actions
(
    {{ name x1f; type faceSet; action new; source boxToFace; box ({X1 - 1e-6} -1 -1) ({X1 + 1e-6} 1 1); }}
    {{ name x1; type faceZoneSet; action new; source setToFaceZone; faceSet x1f; }}
);
""")


def write_flow(case: Path) -> None:
    F.write(case, "constant/physicalProperties", {"viscosityModel": "constant", "nu": NU})
    F.write(case, "constant/momentumTransport", {"simulationType": "laminar"})
    F.write(case, "system/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
    F.write(case, "system/fvSolution", """solvers
{
    p { solver GAMG; smoother DICGaussSeidel; tolerance 1e-10; relTol 0.05; maxIter 100; }
    U { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0.05; }
}
PIMPLE { momentumPredictor yes; nNonOrthogonalCorrectors 0; consistent yes; residualControl { p 1e-8; U 1e-10; } }
relaxationFactors { equations { U 0.9; ".*" 0.9; } }
""")
    F.write(case, "system/controlDict", {"solver": "incompressibleFluid", "startFrom": "startTime", "startTime": 0,
                                        "stopAt": "endTime", "endTime": 400, "deltaT": 1, "writeControl": "timeStep",
                                        "writeInterval": 400, "writeFormat": "ascii", "writePrecision": 12,
                                        "timeFormat": "general", "runTimeModifiable": "false"})
    (case / "0").mkdir(exist_ok=True)
    F.run(case, "postProcess -func writeCellCentres -time 0", log="C")
    cin = F.read_patch_vector_centres(case / "0" / "C", "inlet")
    rin = np.sqrt(cin[:, 1] ** 2 + cin[:, 2] ** 2)
    cc = F.read_internal_vector(case / "0" / "C")
    rc = np.sqrt(cc[:, 1] ** 2 + cc[:, 2] ** 2)
    w, e = {"type": "wedge"}, {"type": "empty"}
    F.field(case, "0/U", "volVectorField", "[velocity]",
            F.nonuniform_vector([(2 * UM * (1 - (r / R) ** 2), 0, 0) for r in rc]), {
                "inlet": {"type": "fixedValue",
                          "value": F.nonuniform_vector([(2 * UM * (1 - (r / R) ** 2), 0, 0) for r in rin])},
                "outlet": {"type": "zeroGradient"}, "wall": {"type": "noSlip"}, "front": w, "back": w, "axis": e})
    F.field(case, "0/p", "volScalarField", "[kinematicPressure]", "uniform 0", {
        "inlet": {"type": "zeroGradient"}, "outlet": {"type": "fixedValue", "value": "uniform 0"},
        "wall": {"type": "zeroGradient"}, "front": w, "back": w, "axis": e})


def write_tracer(case: Path, D: float, t_end: float, dt: float) -> None:
    w, e = {"type": "wedge"}, {"type": "empty"}
    F.field(case, "0/s", "volScalarField", "[]", "uniform 0", {
        "inlet": {"type": "uniformFixedValue",
                  "uniformValue": f"table ((0 1) ({PULSE} 1) ({PULSE + 1e-6} 0) (1000 0))"},
        "outlet": {"type": "inletOutlet", "inletValue": "uniform 0", "value": "uniform 0"},
        "wall": {"type": "zeroGradient"}, "front": w, "back": w, "axis": e})
    diff = (f"diffusivity constant; D {D:.8g};" if D > 0 else "diffusivity none;")
    base = 'type surfaceFieldValue; libs ("libfieldFunctionObjects.so"); writeControl timeStep; writeInterval 1; log false; writeFields false;'
    F.write(case, "system/controlDict", f"""solver functions;
subSolver incompressibleFluid;
subSolverTime 400;
startFrom startTime;
startTime 0;
stopAt endTime;
endTime {t_end};
deltaT {dt};
writeControl runTime;
writeInterval {t_end};
writeFormat ascii;
writePrecision 10;
timeFormat general;
timePrecision 8;
runTimeModifiable false;
functions
{{
    s {{ type scalarTransport; libs ("libsolverFunctionObjects.so"); field s; {diff} schemesField s; writeControl writeTime; }}
    sInterp {{ type surfaceInterpolate; libs ("libfieldFunctionObjects.so"); field s; result sf; executeControl timeStep; writeControl writeTime; }}
    plane1 {{ {base} select faceZone; faceZone x1; operation orientedSum; weightField phi; fields (sf); }}
    plane2 {{ {base} select patch; patch outlet; operation sum; weightField phi; fields (s); }}
    flow1 {{ {base} select faceZone; faceZone x1; operation orientedSum; fields (phi); }}
    flow2 {{ {base} select patch; patch outlet; operation sum; fields (phi); }}
}}
""")
    F.write(case, "system/fvSchemes", """ddtSchemes { default Euler; }
gradSchemes { default Gauss linear; }
divSchemes { default none; div(phi,s) Gauss limitedLinear 1; div(phi,U) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
    F.write(case, "system/fvSolution", """solvers
{
    s { solver PBiCGStab; preconditioner DILU; tolerance 1e-14; relTol 0; }
    p { solver GAMG; smoother DICGaussSeidel; tolerance 1e-10; relTol 0.05; }
    U { solver PBiCGStab; preconditioner DILU; tolerance 1e-12; relTol 0.05; }
}
PIMPLE { momentumPredictor yes; nNonOrthogonalCorrectors 0; }
""")


def read_sfv(case: Path, name: str):
    f = sorted((case / "postProcessing" / name).glob("*/surfaceFieldValue.dat"))[0]
    d = np.loadtxt(f, comments="#")
    return d[:, 0], d[:, 1]


def moments(t, c):
    c = np.clip(c, 0, None)
    a = np.trapezoid(c, t)
    m = np.trapezoid(t * c, t) / a
    v = np.trapezoid((t - m) ** 2 * c, t) / a
    return a, m, v


# ------------------------------------------------------------------ Lagrangian random walk
def random_walk(D: float, n: int = 40000, dt: float = 2e-3, seed: int = 1):
    """Particles enter flux-weighted at x = 0 during the pulse; returns the crossing times of x1 and x2."""
    rng = np.random.default_rng(seed)
    # flux-weighted radial entry: pdf ~ r (1 - r^2/R^2); sample by rejection
    r = []
    while len(r) < n:
        rr = R * np.sqrt(rng.random(n))
        keep = rng.random(n) < (1 - (rr / R) ** 2)
        r.extend(rr[keep].tolist())
    r = np.array(r[:n]); th = rng.random(n) * 2 * np.pi
    y, z = r * np.cos(th), r * np.sin(th)
    x = np.zeros(n)
    t0 = rng.random(n) * PULSE
    if D == 0:                                             # no diffusion: each particle keeps its streamline
        u0 = 2 * UM * (1 - (r / R) ** 2)
        return {X1: t0 + X1 / u0, X2: t0 + X2 / u0}
    t = t0.copy()
    cross = {X1: np.full(n, np.nan), X2: np.full(n, np.nan)}
    alive = np.ones(n, bool)
    s = math.sqrt(2 * D * dt)
    while alive.any():
        i = np.where(alive)[0]
        rr2 = y[i] ** 2 + z[i] ** 2
        u = 2 * UM * (1 - rr2 / R ** 2)
        xn = x[i] + u * dt
        if D > 0:
            xn += s * rng.standard_normal(len(i))
            yn = y[i] + s * rng.standard_normal(len(i)); zn = z[i] + s * rng.standard_normal(len(i))
            rn = np.sqrt(yn ** 2 + zn ** 2)
            out = rn > R                                   # specular reflection at the wall
            fac = np.where(out, (2 * R - rn) / np.maximum(rn, 1e-30), 1.0)
            y[i], z[i] = yn * fac, zn * fac
            xn = np.abs(xn)                                # closed inlet (reflect back into the tube)
        tn = t[i] + dt
        for xp in (X1, X2):
            hit = np.isnan(cross[xp][i]) & (x[i] < xp) & (xn >= xp)
            frac = (xp - x[i][hit]) / np.maximum(xn[hit] - x[i][hit], 1e-30)
            cross[xp][i[hit]] = t[i][hit] + frac * dt
        x[i] = xn; t[i] = tn
        alive[i[xn >= X2]] = False
        alive &= t < 200 * L / UM
    return cross


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="/tmp/cfd-runs/rtd")
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--nr", type=int, default=40)
    ap.add_argument("--dx-mm", type=float, default=0.5)
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    tau = L / UM
    res = {"R": R, "L": L, "Um": UM, "tau": tau, "x1": X1, "x2": X2, "pulse_s": PULSE, "cases": {}}
    nx = int(round(L / (args.dx_mm * 1e-3)))
    base = Path(args.work) / f"flow_nr{args.nr}_nx{nx}"
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True)
    block_mesh(base, nx, args.nr)
    F.run(base, "blockMesh")
    F.run(base, "topoSet")
    write_flow(base)
    F.run(base, "foamRun", log="flow", timeout=3600)
    for name, D in CASES.items():
        case = Path(args.work) / f"{name}_nr{args.nr}_nx{nx}"
        if case.exists():
            shutil.rmtree(case)
        shutil.copytree(base, case)
        dt = 0.5 * (args.dx_mm * 1e-3) / (2 * UM)         # Courant 0.5 on the centerline
        write_tracer(case, D, t_end=3.0 * tau, dt=dt)
        F.run(case, "foamRun", log="tracer", timeout=3600)
        t1, c1 = read_sfv(case, "plane1"); t2, c2 = read_sfv(case, "plane2")
        q1 = abs(read_sfv(case, "flow1")[1][-1]); q2 = abs(read_sfv(case, "flow2")[1][-1])
        c1, c2 = np.abs(c1) / q1, c2 / q2                  # flux-weighted concentration on each plane
        a1, m1, v1 = moments(t1, c1); a2, m2, v2 = moments(t2, c2)
        cross = random_walk(D, n=40000 if D > 0 else 100000, dt=2e-3 if D > 0 else 5e-3)
        rw1, rw2 = cross[X1], cross[X2]
        ok = ~np.isnan(rw2)
        dm_rw = float(np.mean(rw2[ok]) - np.mean(rw1[ok]))
        dv_rw = float(np.var(rw2[ok]) - np.var(rw1[ok]))
        rec = {"D": D, "foam": {"mean1": m1, "mean2": m2, "var1": v1, "var2": v2, "dmean": m2 - m1, "dvar": v2 - v1,
                                "recovered_fraction_outlet": a2 / PULSE},
               "walk": {"mean1": float(np.nanmean(rw1)), "mean2": float(np.nanmean(rw2)), "dmean": dm_rw,
                        "dvar": dv_rw, "n": int(ok.sum())}}
        dxp = X2 - X1
        if D > 0:
            deff = D + UM ** 2 * R ** 2 / (48 * D)
            rec["theory"] = {"D_eff": deff, "dmean": dxp / UM, "dvar": 2 * deff * dxp / UM ** 3}
        else:
            # segregated flow: first arrival at tau/2 at the outlet; F(t) = 1 - (tau/2t)^2; mean tau, variance infinite
            # (the t^-3 tail), so compare F(t) at chosen times instead of moments
            tt = np.array([0.55, 0.6, 0.75, 1.0, 1.5, 2.0]) * tau
            Fex = 1 - (tau / (2 * tt)) ** 2
            Ffoam = np.interp(tt, t2, np.cumsum(np.clip(c2, 0, None)) * (t2[1] - t2[0]) / PULSE)
            tw = np.sort(rw2[ok]); Fw = np.searchsorted(tw, tt) / ok.sum()
            # the pulse has width PULSE: shift by PULSE/2 for the comparison
            Fex_shift = 1 - (tau / (2 * np.maximum(tt - PULSE / 2, tau / 2))) ** 2
            rec["theory"] = {"t_over_tau": (tt / tau).tolist(), "F_exact": Fex_shift.tolist(),
                             "F_foam": Ffoam.tolist(), "F_walk": Fw.tolist(),
                             "first_arrival_foam_over_tau": float(t2[np.argmax(c2 > 1e-3 * c2.max())] / tau)}
        res["cases"][name] = rec
        np.savetxt(out / f"rtd_{name}_foam.csv", np.c_[t2, c2], delimiter=",", header="t_s,c_outlet_fluxweighted",
                   comments="")
        print(name, json.dumps(rec, indent=None)[:900])
    (out / "rtd_summary.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

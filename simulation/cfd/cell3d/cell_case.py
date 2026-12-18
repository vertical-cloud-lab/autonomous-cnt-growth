"""3D CFD of the reaction cell (OpenFOAM 14, foamRun -solver fluid): the jet from the preheat tube, the buoyant plume
over the heated stage, the cold walls, the exhaust, and gas exchange with the viewport arm.

Steps: make_geometry.py (labeled STL) -> blockMesh (background) -> surfaceFeatures -> snappyHexMesh -> fields ->
500 steady buoyant laminar iterations as a start -> transient restart (PIMPLE, Courant-limited time step, maxCo 5)
with the time average of U, T, p_rgh, phi and the wall heat flux over its last 3 s -> on that mean flow, the steady
feed tracer s (1 in the tube gas, 0 in purge gas), the hot-surface contact tracer hz and the mean age of the gas.
The steady iterations alone oscillate: the plume over the 800 C heater is unsteady (Ra ~ 1e6 in the cell).

Boundary conditions (agent-set; sources and brackets in ../README.md, section 5):
  inlet (tube bore at x = -32 mm): the recipe's mass flow, developed laminar profile, at the tube outlet's bulk
      temperature from the conjugate tube model (--tin);
  substrate: --tsub (K); carrier: tsub - 30 K; heater button and stem: tsub + 50 K at the button, falling linearly to
      the flange temperature at the flange (posts and shields simplified);
  water-cooled cross walls, flanges, gate and top blank: 303 K; window: 323 K; tube outer wall: --ttube (K);
  exhaust: the KF40 end of the CF-to-KF40 adapter, 1 atm, no backflow (the vent line ends in a check valve);
  gravity -z. A purge (sccm) enters uniformly over the window disk when --purge > 0.
  Purged sleeve (--sleeve-r > 0, mm): a plug fills the last --sleeve-l mm of the viewport arm, leaving a bore of that
  radius on the arm's axis; the window is the bore's far end (the purge enters there) and the plug's faces are the
  wall patch 'sleeve' (303 K, inert to the tracers).
Gas: the recipe's mixture as one pseudo-species (Cantera-fitted Cp, mu, k; perfect gas), frozen composition; purge
gas is the same mixture (a split of the feed, as in Saedi et al. 2020), so its buoyancy is the feed's.

Usage (the baseline, as run):
  python cell_case.py --name m4 --base 4 --level 2 --np 1 --setup-only                     # mesh
  python cell_case.py --name base-m4 --mesh-from /tmp/cfd-runs/cell3d/m4 --q 1200 --tin 315 --ttube 315 \
      --tsub 1023.15 --np 2 --iters 500 --no-tracers                                     # steady start
  python cell_case.py --name base-m4 --transient 6 --t-avg 3 --np 4                       # transient, tracers
  python cell_case.py --name purge200-m4 --from-case /tmp/cfd-runs/cell3d/base-m4 --purge 200 \
      --transient 2 --t-avg 0.5 --np 4                                                     # purge restart
  python cell_case.py --name sleeve5-purge200-m4 --base 4 --level 2 --sleeve-r 5 --sleeve-l 30 --purge 200 \
      --map-from /tmp/cfd-runs/cell3d/base-m4:6 --setup-only                                # sleeve: mesh, mapped start
  python cell_case.py --name sleeve5-purge200-m4 --purge 200 --from-time 0 --transient 1.5 --t-avg 0.5 --np 4
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "scripts"))
sys.path.insert(0, str(HERE.parent / "tube"))
import foamcase as F  # noqa: E402
import geometry as G  # noqa: E402
from make_geometry import C, X_OUT, X_TIP, Y_GATE, Z_TOP, Z_PL, BTN_H, SW, SY0, build as build_stl  # noqa: E402
from tube_cht import COMPOSITIONS, fit_properties  # noqa: E402

PATCHES = ["inlet", "walls", "outlet", "window", "stage_flange", "gate", "flange_in", "heater", "tube_wall",
           "top_blank", "carrier", "substrate", "sleeve"]
T_WALL, T_WINDOW = 303.15, 323.15
SC = 1.05   # Schmidt number of a C2H4 tracer in the BYU A gas (Blanc's law, Cantera; 1.04 to 1.06 over 300-1000 K)


def mesh_patches(case: Path) -> set:
    """Names of the patches in the case's mesh (the 'sleeve' patch exists only in sleeve meshes)."""
    txt = (case / "constant" / "polyMesh" / "boundary").read_text()
    return set(re.findall(r"\n    (\w+)\n    \{", txt))


def mesh(case: Path, base: float, level: int, np_: int, stl: Path, sleeve: bool = False) -> None:
    (case / "constant" / "geometry").mkdir(parents=True, exist_ok=True)
    shutil.copy(stl, case / "constant" / "geometry" / "cell.stl")
    lo = np.array([-C - 1.5, Y_GATE - 1.5, -C - 1.5]) * 1e-3
    hi = np.array([X_OUT + 1.5, C + 1.5, Z_TOP + 1.5]) * 1e-3
    n = np.ceil((hi - lo) / (base * 1e-3)).astype(int)
    F.write(case, "system/blockMeshDict", f"""convertToMeters 1;
vertices ( ({lo[0]} {lo[1]} {lo[2]}) ({hi[0]} {lo[1]} {lo[2]}) ({hi[0]} {hi[1]} {lo[2]}) ({lo[0]} {hi[1]} {lo[2]})
           ({lo[0]} {lo[1]} {hi[2]}) ({hi[0]} {lo[1]} {hi[2]}) ({hi[0]} {hi[1]} {hi[2]}) ({lo[0]} {hi[1]} {hi[2]}) );
blocks ( hex (0 1 2 3 4 5 6 7) ({n[0]} {n[1]} {n[2]}) simpleGrading (1 1 1) );
boundary ( background {{ type patch; faces ( (0 3 2 1) (4 5 6 7) (0 1 5 4) (2 3 7 6) (0 4 7 3) (1 2 6 5) ); }} );
""")
    F.write(case, "system/surfaceFeaturesDict", """surfaces ("cell.stl");
includedAngle 150;
trimFeatures { minElem 10; }
writeObj no;
""")
    L = level
    reg = {"inlet": (L, L, "patch"), "outlet": (0, 0, "patch"), "window": (1, 1, "patch"), "substrate": (L, L, "wall"),
           "carrier": (L, L, "wall"), "heater": (L - 1, L, "wall"), "tube_wall": (L - 1, L, "wall"),
           "walls": (0, 0, "wall"), "stage_flange": (0, 0, "wall"), "gate": (0, 0, "wall"),
           "flange_in": (0, 0, "wall"), "top_blank": (0, 0, "wall")}
    if sleeve:   # the bore (10 mm across for the 5 mm option) needs about ten cells across: 1 mm at level 2
        reg["window"] = (L, L, "patch")
        reg["sleeve"] = (L, L, "wall")
    regs = "\n".join(f"                {k} {{ level ({a} {b}); patchInfo {{ type {t}; }} }}"
                     for k, (a, b, t) in reg.items())
    names = "\n".join(f"            {k} {{ name {k}; }}" for k in reg)
    F.write(case, "system/snappyHexMeshDict", f"""#includeEtc "caseDicts/mesh/generation/snappyHexMeshDict.cfg"
castellatedMesh true;
snap            true;
addLayers       false;
geometry
{{
    cell
    {{
        type triSurface;
        file "cell.stl";
        regions
        {{
{names}
        }}
    }}
    core
    {{
        type box;
        min (-0.045 -0.030 -0.030);
        max ( 0.035  0.035  0.020);
    }}
    plume
    {{
        type box;
        min (-0.035 -0.035 -0.030);
        max ( 0.035  0.040  0.110);
    }}
}};
castellatedMeshControls
{{
    maxLocalCells 3000000;
    maxGlobalCells 8000000;
    nCellsBetweenLevels 3;
    features ( {{ file "cell.eMesh"; level {L}; }} );
    refinementSurfaces
    {{
        cell
        {{
            level (0 0);
            regions
            {{
{regs}
            }}
        }}
    }}
    refinementRegions
    {{
        core {{ mode inside; level {L - 1}; }}
        plume {{ mode inside; level 1; }}
    }}
    insidePoint (0.0 0.0 0.03);
}}
snapControls
{{
    explicitFeatureSnap true;
    implicitFeatureSnap false;
}}
addLayersControls
{{
    layers {{ }}
    relativeSizes true;
    expansionRatio 1.2;
    finalLayerThickness 0.5;
    minThickness 0.1;
}}
mergeTolerance 1e-6;
""")
    F.write(case, "system/meshQualityDict", '#includeEtc "caseDicts/mesh/generation/meshQualityDict.cfg"\n')
    F.write(case, "system/controlDict", {"solver": "fluid", "startTime": 0, "endTime": 1, "deltaT": 1,
                                        "writeControl": "timeStep", "writeInterval": 1})
    F.write(case, "system/decomposeParDict", f"numberOfSubdomains {np_};\nmethod scotch;\n")
    F.write(case, "system/fvSchemes", "ddtSchemes { default steadyState; }\ngradSchemes { default Gauss linear; }\n"
            "divSchemes { default none; }\nlaplacianSchemes { default Gauss linear corrected; }\n"
            "interpolationSchemes { default linear; }\nsnGradSchemes { default corrected; }\n")
    F.write(case, "system/fvSolution", "solvers {}\n")
    F.run(case, "blockMesh")
    F.run(case, "surfaceFeatures")
    if np_ > 1:
        F.run(case, "decomposePar -force", log="decomposeMesh")
        F.run(case, f"mpirun --use-hwthread-cpus -np {np_} snappyHexMesh -overwrite -parallel", log="snappyHexMesh", timeout=7200)
        F.run(case, "reconstructPar -constant", log="reconstructMesh")
        for d in case.glob("processor*"):
            shutil.rmtree(d)
    else:
        F.run(case, "snappyHexMesh -overwrite", log="snappyHexMesh", timeout=7200)
    F.run(case, "checkMesh", log="checkMesh")


def _only(bcs: dict, present: set) -> dict:
    return {k: v for k, v in bcs.items() if k in present}


def setup(case: Path, props: dict, q: float, tin: float, tsub: float, ttube: float, purge: float,
          n_iter: int, np_: int) -> dict:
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
    F.write(case, "constant/g", "dimensions      [acceleration];\nvalue           (0 0 -9.81);\n",
            cls="uniformDimensionedVectorField")
    mdot = q * 1e-6 / 60.0 * props["rho_std"]
    # purge: the same sccm basis (0 C, 1 atm) of this gas, through the whole window disk
    mdot_p = purge * 1e-6 / 60.0 * props["rho_std"]
    (case / "0").mkdir(exist_ok=True)
    F.run(case, "postProcess -func writeCellCentres -time 0", log="C")
    ch = F.read_patch_vector_centres(case / "0" / "C", "heater")
    zb = Z_PL * 1e-3 - BTN_H * 1e-3
    t_btn = tsub + 50.0
    frac = np.clip((ch[:, 2] + C * 1e-3) / (zb + C * 1e-3), 0, 1)
    th = np.where(ch[:, 2] >= zb - 1e-6, t_btn, T_WALL + (t_btn - T_WALL) * frac)
    fixedT = {"walls": T_WALL, "stage_flange": T_WALL, "gate": T_WALL, "flange_in": T_WALL, "top_blank": T_WALL,
              "tube_wall": ttube, "substrate": tsub, "carrier": tsub - 30.0, "sleeve": T_WALL}
    present = mesh_patches(case)
    TB = {k: {"type": "fixedValue", "value": f"uniform {v}"} for k, v in fixedT.items()}
    TB["heater"] = {"type": "fixedValue", "value": F.nonuniform_scalar(th)}
    TB["inlet"] = {"type": "fixedValue", "value": f"uniform {tin}"}
    TB["outlet"] = {"type": "inletOutlet", "inletValue": f"uniform {T_WALL}", "value": f"uniform {T_WALL}"}
    TB["window"] = {"type": "fixedValue", "value": f"uniform {T_WINDOW}"}
    F.field(case, "0/T", "volScalarField", "[temperature]", f"uniform {T_WALL}", _only(TB, present))
    UB = {k: {"type": "noSlip"} for k in PATCHES}
    UB["inlet"] = {"type": "flowRateInletVelocity", "massFlowRate": f"constant {mdot:.10g}", "profile": "laminarBL",
                   "value": "uniform (0 0 0)"}
    # exhaust: no backflow (the vent line ends in a check valve; an open face would draw cold gas back in)
    UB["outlet"] = {"type": "inletOutlet", "inletValue": "uniform (0 0 0)", "value": "uniform (0 0 0)"}
    if purge > 0:
        UB["window"] = {"type": "flowRateInletVelocity", "massFlowRate": f"constant {mdot_p:.10g}",
                        "value": "uniform (0 0 0)"}
    F.field(case, "0/U", "volVectorField", "[velocity]", "uniform (0 0 0)", _only(UB, present))
    PB = {k: {"type": "fixedFluxPressure", "value": "uniform 101325"} for k in PATCHES}
    PB["outlet"] = {"type": "prghPressure", "p": "uniform 101325", "value": "uniform 101325"}
    F.field(case, "0/p_rgh", "volScalarField", "[pressure]", "uniform 101325", _only(PB, present))
    F.field(case, "0/p", "volScalarField", "[pressure]", "uniform 101325",
            {k: {"type": "calculated", "value": "uniform 101325"} for k in PATCHES if k in present})
    SB = {k: {"type": "zeroGradient"} for k in PATCHES}
    SB["inlet"] = {"type": "fixedValue", "value": "uniform 1"}
    SB["outlet"] = {"type": "inletOutlet", "inletValue": "uniform 0", "value": "uniform 0"}
    if purge > 0:
        SB["window"] = {"type": "fixedValue", "value": "uniform 0"}
    F.field(case, "0/s", "volScalarField", "[]", "uniform 1", _only(SB, present))
    # hz: contact tracer, 1 at the hot surfaces (substrate, carrier, heater), carried off by the gas: a stand-in for
    # products formed at or near the hot stage (deposit precursors); every other wall is inert (zero flux)
    HB = {k: {"type": "zeroGradient"} for k in PATCHES}
    for k in ("substrate", "carrier", "heater"):
        HB[k] = {"type": "fixedValue", "value": "uniform 1"}
    HB["inlet"] = {"type": "fixedValue", "value": "uniform 0"}
    HB["outlet"] = {"type": "inletOutlet", "inletValue": "uniform 0", "value": "uniform 0"}
    if purge > 0:
        HB["window"] = {"type": "fixedValue", "value": "uniform 0"}
    F.field(case, "0/hz", "volScalarField", "[]", "uniform 0", _only(HB, present))
    F.write(case, "system/controlDict", f"""solver fluid;
startFrom latestTime;
startTime 0;
stopAt endTime;
endTime {n_iter};
deltaT 1;
writeControl timeStep;
writeInterval 500;
purgeWrite 2;
writeFormat ascii;
writePrecision 10;
timeFormat general;
runTimeModifiable true;
functions
{{
    outT {{ {SFV} patch outlet; operation sum; weightField phi; fields (T); }}
    outPhi {{ {SFV} patch outlet; operation sum; fields (phi); }}
    wallHeatFlux {{ type wallHeatFlux; libs ("libfieldFunctionObjects.so"); executeControl writeTime;
                   writeControl writeTime; log false; }}
    subQ {{ {SFV} patch substrate; operation areaIntegrate; fields (wallHeatFlux); executeControl writeTime;
           writeControl writeTime; }}
    probesZ {{ type probes; libs ("libsampling.so"); writeControl timeStep; writeInterval 10; fields (T U);
              probeLocations ({PROBES}); }}
}}
""")
    F.write(case, "system/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; grad(h) cellLimited Gauss linear 1; }
divSchemes
{
    default none;
    div(phi,U) bounded Gauss linearUpwind grad(U);
    div(phi,h) bounded Gauss linearUpwind grad(h);
    div(phi,K) bounded Gauss linear;
    div(phi,(p|rho)) bounded Gauss linear;
    div(phi,s) bounded Gauss limitedLinear 1;
    div(phi,age) bounded Gauss upwind;
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
""")
    F.write(case, "system/fvSolution", """solvers
{
    rho { solver diagonal; }
    p_rgh { solver GAMG; smoother DIC; tolerance 1e-8; relTol 0.05; maxIter 50; }
    "(U|h)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0.05; }
    "(s|hz|age)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0; maxIter 3000; }
}
PIMPLE
{
    momentumPredictor yes;
    nNonOrthogonalCorrectors 1;
    residualControl { p_rgh 1e-5; U 1e-6; h 1e-7; }
}
relaxationFactors
{
    fields { rho 1; p_rgh 0.3; }
    equations { U 0.5; h 0.7; s 0.9; }
}
""")
    F.write(case, "system/decomposeParDict", f"numberOfSubdomains {np_};\nmethod scotch;\n")
    return {"mdot_kg_s": mdot, "mdot_purge_kg_s": mdot_p, "t_button_K": t_btn}


SFV = ('type surfaceFieldValue; libs ("libfieldFunctionObjects.so"); writeControl timeStep; writeInterval 10; '
       'log false; writeFields false;')
PROBES = ("(0 0.004 -0.0085) (0 0.004 -0.007) (0 0.004 -0.004) (0 0.004 0.0) (0 0.004 0.01) (0 0.004 0.03) "
          "(-0.009 0.004 -0.0085) (0.009 0.004 -0.0085) (0 0.03 0) (0 0.06 0) (0 0.1 0) (0.06 0 0) (0 0 0.08)")


def tracers(case: Path, t_flow: str, n: int = 12) -> None:
    """Feed tracer s, hot-surface contact tracer hz and the mean age, solved as steady linear problems on the
    converged flow (foamRun -solver functions), then cut planes and the viewport and exhaust averages."""
    zs = (Z_PL + 1.6 + 0.5 + 1.0) * 1e-3
    SFV = globals()["SFV"].replace("writeControl timeStep; writeInterval 10;", "writeControl writeTime;")
    # OpenFOAM 14 has no readFields function; post_cell.py reads the time-mean wall heat flux (wallHeatFluxMean) from
    # the mean-flow folder itself. wallHeatFlux here is the flux of the time-mean temperature field.
    rd = ""
    cut_fields = "T U s hz age wallHeatFlux"
    # the tracer problems are steady (the cell holds about 90 s of flow at 1200 sccm, far longer than any transient
    # run), so restore steady time schemes after a transient run, and write to a time that no flow result uses
    # linearUpwind: an upwind matrix (always solvable) plus an explicit correction converged by the outer iterations;
    # limitedLinear reverts to central weights on a uniform starting field, and its first solve can diverge
    sch = case / "system" / "fvSchemes"
    sch_orig = sch.read_text()
    txt = re.sub(r"ddtSchemes\s*\{[^}]*\}", "ddtSchemes { default steadyState; }", sch_orig, count=1)
    txt = re.sub(r"div\(phi,s\)[^;]*;", "div(phi,s) bounded Gauss linearUpwind grad(s);", txt, count=1)
    txt = re.sub(r"div\(phi,age\)[^;]*;", "div(phi,age) bounded Gauss upwind;", txt, count=1)
    sch.write_text(txt)
    while (case / str(n)).exists():
        n += 1
    zs0, zl = (Z_PL + 1.6 + 0.5 + 0.05) * 1e-3, (Z_PL + 1.6 + 0.5 + 1.0) * 1e-3
    F.write(case, "system/controlDict", f"""solver functions;
subSolver fluid;
subSolverTime {t_flow};
startFrom startTime;
startTime 0;
stopAt endTime;
endTime {n};
deltaT 1;
writeControl timeStep;
writeInterval {n};
writeFormat ascii;
writePrecision 10;
timeFormat general;
runTimeModifiable false;
functions
{{
    {rd}
    s {{ type scalarTransport; libs ("libsolverFunctionObjects.so"); field s; diffusivity viscosity; alphal {1/SC:.6g};
        alphat 0; schemesField s; writeControl writeTime; }}
    hz {{ type scalarTransport; libs ("libsolverFunctionObjects.so"); field hz; diffusivity viscosity; alphal {1/SC:.6g};
        alphat 0; schemesField s; writeControl writeTime; }}
    age {{ type age; libs ("libsolverFunctionObjects.so"); diffusion true; nCorrectors 12; tolerance 1e-8;
          executeControl writeTime; writeControl writeTime; }}
    wallHeatFlux {{ type wallHeatFlux; libs ("libfieldFunctionObjects.so"); executeControl writeTime;
                   writeControl writeTime; log false; }}
    outT {{ {SFV} patch outlet; operation sum; weightField phi; fields (T s hz); }}
    outPhi {{ {SFV} patch outlet; operation sum; fields (phi); }}
    winP {{ {SFV} patch window; operation areaAverage; fields (s hz T); }}
    winS {{ {SFV} sampledSurface {{ type cutPlane; point (0 {(C - 3.0) * 1e-3} 0); normal (0 1 0); interpolate false; }}
           operation areaAverage; fields (s hz T); }}
    subQ {{ {SFV} patch substrate; operation areaIntegrate; fields (wallHeatFlux); executeControl writeTime;
           writeControl writeTime; }}
    probesZ {{ type probes; libs ("libsampling.so"); writeControl writeTime; fields (T U s hz age);
              probeLocations ({PROBES}); }}
    lines
    {{
        type sets; libs ("libsampling.so"); writeControl writeTime; interpolationScheme cellPoint; setFormat raw;
        fields (T U s hz age);
        sets
        {{
            axis {{ type lineUniform; axis x; start ({X_TIP * 1e-3 + 1e-4} 0 0); end ({(X_OUT - 0.5) * 1e-3} 0 0);
                    nPoints 373; }}
            above {{ type lineUniform; axis z; start (0 {SY0 * 1e-3} {zs0}); end (0 {SY0 * 1e-3} 0.12); nPoints 260; }}
            surf {{ type lineUniform; axis x; start ({-(SW / 2 + 15) * 1e-3} {SY0 * 1e-3} {zl});
                    end ({(SW / 2 + 15) * 1e-3} {SY0 * 1e-3} {zl}); nPoints 101; }}
        }}
    }}
    cuts
    {{
        type surfaces; libs ("libsampling.so"); writeControl writeTime; surfaceFormat raw; interpolationScheme cell;
        fields ({cut_fields});
        surfaces
        (
            y0 {{ type cutPlane; point (0 0 0); normal (0 1 0); interpolate false; }}
            ysub {{ type cutPlane; point (0 0.004 0); normal (0 1 0); interpolate false; }}
            x0 {{ type cutPlane; point (0 0 0); normal (1 0 0); interpolate false; }}
            z0 {{ type cutPlane; point (0 0 0); normal (0 0 1); interpolate false; }}
            zsub {{ type cutPlane; point (0 0 {zs}); normal (0 0 1); interpolate false; }}
            yarm {{ type cutPlane; point (0 0.06 0); normal (0 1 0); interpolate false; }}
            ywin {{ type cutPlane; point (0 0.1 0); normal (0 1 0); interpolate false; }}
            sub {{ type patch; patches (substrate); interpolate false; }}
            car {{ type patch; patches (carrier); interpolate false; }}
            win {{ type patch; patches (window); interpolate false; }}
        );
    }}
}}
""")
    # no equation relaxation for the tracers: OpenFOAM's fvMatrix::relax enforces diagonal dominance, which turns each
    # steady solve into one pseudo-time step (six of them moved the contact tracer only a few cells off the hot walls)
    sol = case / "system" / "fvSolution"
    sol_orig = sol.read_text()
    sol.write_text(re.sub(r"relaxationFactors\s*\{(?:[^{}]|\{[^{}]*\})*\}", "", sol_orig))
    try:
        F.run(case, "foamRun", log="tracers", timeout=3600)
    finally:
        sol.write_text(sol_orig)
        sch.write_text(sch_orig)


def step_response(case: Path, t_flow: str = "1000", dt: float = 0.5, t_end: float = 300.0) -> None:
    """Response of the cell to a step in the feed: a tracer 'sr' is 0 everywhere at t = 0 and 1 in the gas leaving the
    tube from then on (0 in any purge gas), transported time-accurately (Euler, dt) by the time-mean flow with molecular
    diffusion. Probes 1.4 mm above the coupon and the exhaust's mass-weighted mean give F(t) for REQ-304."""
    z = case / "0"
    txt = (z / "s").read_text()
    txt = re.sub(r"(object\s+)s;", r"\g<1>sr;", txt, count=1)
    txt = re.sub(r"internalField\s+[^;]*;", "internalField uniform 0;", txt, count=1)
    (z / "sr").write_text(txt)
    for d in list((case / "postProcessing").glob("step*")):
        shutil.rmtree(d)
    sch = case / "system" / "fvSchemes"
    sch_orig = sch.read_text()
    txt = re.sub(r"ddtSchemes\s*\{[^}]*\}", "ddtSchemes { default Euler; }", sch_orig, count=1)
    # upwind: at Courant numbers of 100 or more only an upwind matrix is safe; its extra diffusion makes the early
    # arrival at the coupon, and so the REQ-304 estimate, slightly optimistic
    sch.write_text(re.sub(r"div\(phi,s\)[^;]*;", "div(phi,s) bounded Gauss upwind;", txt, count=1))
    sol = case / "system" / "fvSolution"
    sol_orig = sol.read_text()
    sol.write_text(re.sub(r"relaxationFactors\s*\{(?:[^{}]|\{[^{}]*\})*\}", "", sol_orig).replace(
        '"(s|hz|age)"', '"(s|hz|age|sr)"'))
    SFV1 = SFV.replace("writeControl timeStep; writeInterval 10;", "writeControl timeStep; writeInterval 1;")
    cd = case / "system" / "controlDict"
    cd_orig = cd.read_text()
    F.write(case, "system/controlDict", f"""solver functions;
subSolver fluid;
subSolverTime {t_flow};
startFrom startTime;
startTime 0;
stopAt endTime;
endTime {t_end};
deltaT {dt};
writeControl runTime;
writeInterval {t_end};
writeFormat ascii;
writePrecision 8;
timeFormat general;
runTimeModifiable false;
functions
{{
    sr {{ type scalarTransport; libs ("libsolverFunctionObjects.so"); field sr; diffusivity viscosity;
         alphal {1/SC:.6g}; alphat 0; schemesField s; writeControl writeTime; }}
    stepOut {{ {SFV1} patch outlet; operation sum; weightField phi; fields (sr); }}
    stepPhi {{ {SFV1} patch outlet; operation sum; fields (phi); }}
    stepSub {{ {SFV1} patch substrate; operation areaAverage; fields (sr); }}
    stepWin {{ {SFV1} patch window; operation areaAverage; fields (sr); }}
    stepProbes {{ type probes; libs ("libsampling.so"); writeControl timeStep; writeInterval 1; fields (sr);
                 probeLocations ({PROBES}); }}
}}
""")
    try:
        F.run(case, "foamRun", log="step", timeout=3600)
    finally:
        sch.write_text(sch_orig)
        sol.write_text(sol_orig)
        cd.write_text(cd_orig)
    # keep each time step's output apart (post_cell.step_summary merges postProcessing_step_dt*)
    tag = f"step_dt{dt:g}"
    dst = case / f"postProcessing_{tag}"
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir()
    for d in list((case / "postProcessing").glob("step*")):
        shutil.move(str(d), str(dst / d.name))
    if (case / "log.step").exists():
        (case / "log.step").replace(case / f"log.{tag}")
    tdir = case / f"{t_end:g}"
    if tdir.exists():
        tdst = case / f"time_{t_end:g}_{tag}"
        if tdst.exists():
            shutil.rmtree(tdst)
        tdir.rename(tdst)


def transient(case: Path, from_time: str, t_end: float, t_avg: float, purge: float | None = None,
              props: dict | None = None, frames: float = 0.2, max_co: float = 5.0) -> None:
    """Restart a case as a transient run (PIMPLE, Courant-limited time step) from the fields at from_time (time reset
    to 0), averaging U, T, p_rgh, phi and the wall heat flux from t_avg to t_end, and writing the y = 0 and x = 0 planes
    every 'frames' seconds for the animation. The steady iterations of a buoyant plume oscillate (Ra ~ 1e6 in the
    cell), so the time mean of the transient run is the result."""
    src = case / from_time
    z = case / "0"
    if src.resolve() != z.resolve():
        for f in src.iterdir():
            if f.is_file() and f.name in ("U", "T", "p", "p_rgh", "phi"):
                shutil.copy(f, z / f.name)
    for d in list(case.iterdir()):
        if d.is_dir() and d.name not in ("0", "constant", "system", "dynamicCode") and d.name[0].isdigit():
            shutil.rmtree(d)
    if (case / "postProcessing").exists():
        shutil.rmtree(case / "postProcessing")
    if purge is not None and purge > 0:
        mdot_p = purge * 1e-6 / 60.0 * props["rho_std"]
        txt = (z / "U").read_text()
        txt = re.sub(r"(window\s*\{)[^}]*\}", r"\1 type flowRateInletVelocity; massFlowRate constant "
                     + f"{mdot_p:.10g}" + r"; value uniform (0 0 0); }", txt, count=1)
        (z / "U").write_text(txt)
        m = json.loads((case / "meta.json").read_text())
        rs = m.get("sleeve_r", 0.0) * 1e-3
        danckwerts_window(case, props, mdot_p, area=math.pi * rs ** 2 if rs > 0 else 2.839e-3)
        m["purge"], m["mdot_purge_kg_s"] = purge, mdot_p
        (case / "meta.json").write_text(json.dumps(m, indent=1))
    F.write(case, "system/controlDict", f"""solver fluid;
startFrom startTime;
startTime 0;
stopAt endTime;
endTime {t_end};
deltaT 0.002;
adjustTimeStep yes;
maxCo {max_co:g};
maxDeltaT {0.004 * max_co:g};
writeControl adjustableRunTime;
writeInterval {t_end / 2};
purgeWrite 0;
writeFormat ascii;
writePrecision 10;
timeFormat general;
timePrecision 6;
runTimeModifiable true;
functions
{{
    wallHeatFlux {{ type wallHeatFlux; libs ("libfieldFunctionObjects.so"); executeControl timeStep;
                   writeControl writeTime; log false; }}
    avg {{ type fieldAverage; libs ("libfieldFunctionObjects.so"); writeControl writeTime; timeStart {t_avg};
          fields (U T p_rgh phi wallHeatFlux); mean yes; prime2Mean no; }}
    outT {{ {SFV} patch outlet; operation sum; weightField phi; fields (T); }}
    outPhi {{ {SFV} patch outlet; operation sum; fields (phi); }}
    subQ {{ {SFV} patch substrate; operation areaAverage; fields (wallHeatFlux); }}
    probesZ {{ type probes; libs ("libsampling.so"); writeControl timeStep; writeInterval 5; fields (T U);
              probeLocations ({PROBES}); }}
    frames
    {{
        type surfaces; libs ("libsampling.so"); writeControl adjustableRunTime; writeInterval {frames};
        surfaceFormat raw; interpolationScheme cell; fields (T U);
        surfaces
        (
            y0 {{ type cutPlane; point (0 0 0); normal (0 1 0); interpolate false; }}
            x0 {{ type cutPlane; point (0 0 0); normal (1 0 0); interpolate false; }}
        );
    }}
}}
""")
    txt = (case / "system" / "fvSchemes").read_text()
    txt = txt.replace("ddtSchemes { default steadyState; }", "ddtSchemes { default Euler; }")
    txt = txt.replace("bounded Gauss", "Gauss")
    (case / "system" / "fvSchemes").write_text(txt)
    F.write(case, "system/fvSolution", """solvers
{
    "rho.*" { solver diagonal; }
    p_rgh { solver GAMG; smoother DIC; tolerance 1e-7; relTol 0.01; }
    p_rghFinal { $p_rgh; relTol 0; }
    "(U|h)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-9; relTol 0.05; }
    "(U|h)Final" { $U; relTol 0; }
    "(s|hz|age)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0; maxIter 3000; }
}
PIMPLE
{
    momentumPredictor yes;
    nOuterCorrectors 2;
    nCorrectors 2;
    nNonOrthogonalCorrectors 1;
}
relaxationFactors { equations { ".*" 1; } }
""")


def danckwerts_window(case: Path, props: dict, mdot_p: float, area: float = 2.839e-3) -> None:
    """Tracer boundary condition on the purged window: zero total (advective plus diffusive) flux of tube gas (s) and
    of hot-contacted gas (hz) through the face, the Danckwerts inlet condition, written as OpenFOAM's 'mixed' type with
    s_b = (1 - f) s_P and f = 1 / (1 + (mu/Sc) delta / G) per face (delta: inverse distance from the face to its cell
    center; G: purge mass flux). A fixed s = 0 would let tube gas diffuse out through the window as if the purge supply
    absorbed it: at 1.3 mm/s the purge is diffusion-dominated at the cell scale, and that sink lost 24 % of the tube's
    tracer in the first 200 sccm run."""
    pm = case / "constant" / "polyMesh"
    btxt = (pm / "boundary").read_text()
    blk = btxt[btxt.index("\n    window\n"):]
    n_f = int(re.search(r"nFaces\s+(\d+);", blk).group(1))
    s_f = int(re.search(r"startFace\s+(\d+);", blk).group(1))
    otxt = (pm / "owner").read_text()
    m = re.search(r"\n(\d+)\s*\n\(", otxt)
    owner = np.array(otxt[m.end(): otxt.index(")", m.end())].split(), dtype=int)[s_f: s_f + n_f]
    if not (case / "0" / "C").exists():
        F.run(case, "foamPostProcess -func writeCellCentres -time 0", log="C")
    cc = F.read_internal_vector(case / "0" / "C")
    cf = np.atleast_2d(F.read_patch_vector_centres(case / "0" / "C", "window"))
    delta = 1.0 / np.abs(cf[:, 1] - cc[owner, 1])            # the window is the plane y = C (normal +y)
    # area: window patch area, m2 (open window: 2.839e-3 from the surfaceFieldValue header of the window average;
    # sleeve: the bore's cross-section)
    mu = np.polynomial.polynomial.polyval(T_WINDOW, props["mu"])
    f = 1.0 / (1.0 + (mu / SC) * delta / (mdot_p / area))
    bc = ("type mixed; refValue uniform 0; refGradient uniform 0; valueFraction "
          + F.nonuniform_scalar(f) + "; value uniform 0;")
    for fld in ("s", "hz"):
        txt = (case / "0" / fld).read_text()
        txt = re.sub(r"(window\s*\{)[^}]*\}", lambda mm: mm.group(1) + " " + bc + " }", txt, count=1)
        (case / "0" / fld).write_text(txt)
    print(f"window tracer BC: valueFraction {f.min():.3f} to {f.max():.3f} (mean {f.mean():.3f})")


def zero_window_flux(case: Path, t_name: str) -> None:
    """Without a purge the window is a no-slip 'patch', and the averaged flux on it is floating-point residue of either
    sign (about 1e-25 kg/s per face); OpenFOAM's age function treats the faces with negative flux as inlets and pins
    the age to zero there. Write an exact zero."""
    meta = json.loads((case / "meta.json").read_text())
    if meta.get("purge", 0) > 0:
        return
    f = case / t_name / "phi"
    txt = f.read_text()
    i = txt.index("boundaryField")
    j = txt.index("\n    window\n", i)
    k = txt.index("\n    }\n", j)
    f.write_text(txt[:j] + "\n    window\n    {\n        type            calculated;\n        value           uniform 0;"
                 + txt[k:])


def mean_flow_time(case: Path, t_name: str = "1000") -> str:
    """Write the time-averaged U, T, p_rgh and phi as a time directory the tracer stage can read."""
    last = F.latest_time(case)
    d = case / t_name
    d.mkdir(exist_ok=True)
    for f in ("p",):
        shutil.copy(case / last / f, d / f)
    for f in ("U", "T", "p_rgh", "phi"):
        txt = (case / last / f"{f}Mean").read_text()
        txt = re.sub(r"(object\s+)\w+;", rf"\g<1>{f};", txt, count=1)
        (d / f).write_text(txt)
    zero_window_flux(case, t_name)
    txt = (case / last / "wallHeatFluxMean").read_text()
    (d / "wallHeatFluxMean").write_text(txt)
    (case / "0" / "wallHeatFluxMean").write_text(txt)
    # keep the transient run's monitors apart from the tracer stage's
    pp, keep = case / "postProcessing", case / "postProcessing_transient"
    if pp.exists():
        if keep.exists():
            shutil.rmtree(keep)
        pp.rename(keep)
    return t_name


def map_start(case: Path, src: Path, t_src: str) -> None:
    """Start from another case's developed flow: map its U, T, p and p_rgh onto this mesh (mapFields, the source's
    internal field interpolated to this mesh's cells) and keep only the internal fields, so every boundary condition
    and the tracers stay as setup() wrote them. Used for the sleeve case, whose mesh differs from the baseline's only
    at the end of the viewport arm."""
    z = case / "0"
    keep = {f.name: f.read_text() for f in z.iterdir() if f.is_file()}
    common = sorted(mesh_patches(case) & mesh_patches(src))
    cut = sorted(mesh_patches(case) - mesh_patches(src))
    F.write(case, "system/mapFieldsDict", f"patchMap ({' '.join(f'{k} {k}' for k in common)});\n"
            f"cuttingPatches ({' '.join(cut)});\n")
    F.run(case, f"mapFields {src} -sourceTime {t_src}", log="mapFields")
    for f in list(z.iterdir()):
        if f.is_file() and f.name not in keep:
            f.unlink()
    for name, txt in keep.items():
        if name in ("U", "T", "p", "p_rgh"):
            new = (z / name).read_text()
            i, j = new.index("internalField"), new.index("boundaryField")
            k, m = txt.index("internalField"), txt.index("boundaryField")
            txt = txt[:k] + new[i:j] + txt[m:]
        (z / name).write_text(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="base")
    ap.add_argument("--comp", default="byuA")
    ap.add_argument("--q", type=float, default=1200.0)
    ap.add_argument("--tin", type=float, default=315.0)
    ap.add_argument("--tsub", type=float, default=1023.15)
    ap.add_argument("--ttube", type=float, default=323.15)
    ap.add_argument("--purge", type=float, default=0.0)
    ap.add_argument("--base", type=float, default=3.0, help="background cell size, mm")
    ap.add_argument("--level", type=int, default=2)
    ap.add_argument("--np", type=int, default=4)
    ap.add_argument("--iters", type=int, default=2500)
    ap.add_argument("--mesh-from", default="", help="reuse constant/polyMesh (and its meta.json base/level) from this case")
    ap.add_argument("--work", default="/tmp/cfd-runs/cell3d")
    ap.add_argument("--setup-only", action="store_true")
    ap.add_argument("--no-tracers", action="store_true", help="steady flow only (a start for --transient)")
    ap.add_argument("--step-response", default="", help="time folder of the mean flow (1000): feed-step response")
    ap.add_argument("--step-dt", type=float, default=0.5)
    ap.add_argument("--step-end", type=float, default=300.0)
    ap.add_argument("--tracers-only", default="", help="flow time to run the tracer stage on (existing case)")
    ap.add_argument("--transient", type=float, default=0.0, help="restart an existing case as transient to this time")
    ap.add_argument("--from-case", default="", help="copy this case (mesh and fields) before the transient restart")
    ap.add_argument("--from-time", default="", help="fields to restart from (default: latest)")
    ap.add_argument("--t-avg", type=float, default=5.0, help="start of the time average (s)")
    ap.add_argument("--frames", type=float, default=0.2, help="animation frame interval (s)")
    ap.add_argument("--max-co", type=float, default=5.0, help="Courant limit of the transient (time-step check)")
    ap.add_argument("--sleeve-r", type=float, default=0.0, help="purged sleeve bore radius, mm (0: open window)")
    ap.add_argument("--sleeve-l", type=float, default=30.0, help="purged sleeve length, mm")
    ap.add_argument("--map-from", default="", help="CASE:TIME, map U, T, p, p_rgh from there as the start (new case)")
    a = ap.parse_args()
    case = Path(a.work) / a.name
    t0 = time.time()
    if a.step_response:
        step_response(case, a.step_response, dt=a.step_dt, t_end=a.step_end)
        print(f"{a.name}: step response done in {(time.time() - t0) / 60:.1f} min")
        return
    if a.tracers_only:
        tracers(case, a.tracers_only)
        print(f"{a.name}: tracers done in {(time.time() - t0) / 60:.1f} min")
        return
    if a.transient > 0:
        if a.from_case:
            if case.exists():
                shutil.rmtree(case)
            src = Path(a.from_case)
            ft = a.from_time or F.latest_time(src)
            shutil.copytree(src, case, ignore=shutil.ignore_patterns("processor*", "postProcessing*", "log.*", "time_*"))
            for d in list(case.iterdir()):
                if d.is_dir() and d.name[0].isdigit() and d.name not in ("0", ft):
                    shutil.rmtree(d)
        else:
            ft = a.from_time or F.latest_time(case)
        props = fit_properties(COMPOSITIONS[a.comp])
        transient(case, ft, a.transient, a.t_avg, purge=a.purge if a.purge > 0 else None, props=props,
                  frames=a.frames, max_co=a.max_co)
        F.write(case, "system/decomposeParDict", f"numberOfSubdomains {a.np};\nmethod scotch;\n")
        for d in case.glob("processor*"):
            shutil.rmtree(d)
        if a.np > 1:
            F.run(case, "decomposePar -force", log="decompose")
            F.run(case, f"mpirun --use-hwthread-cpus -np {a.np} foamRun -parallel", log="foamRun", timeout=5 * 3600)
            F.run(case, "reconstructPar", log="reconstruct")
        else:
            F.run(case, "foamRun", log="foamRun", timeout=5 * 3600)
        shutil.copy(case / "system" / "controlDict", case / "system" / "controlDict.flow")
        tracers(case, mean_flow_time(case))
        print(f"{a.name}: transient and tracers done in {(time.time() - t0) / 60:.1f} min")
        return
    if case.exists():
        shutil.rmtree(case)
    case.mkdir(parents=True)
    if a.mesh_from:
        shutil.copytree(Path(a.mesh_from) / "constant" / "polyMesh", case / "constant" / "polyMesh")
        src = json.loads((Path(a.mesh_from) / "meta.json").read_text())
        a.base, a.level = src["base"], src["level"]
        F.write(case, "system/controlDict", {"solver": "fluid", "startTime": 0, "endTime": 1, "deltaT": 1,
                                            "writeControl": "timeStep", "writeInterval": 1})
    else:
        stl = Path(a.work) / ("cell.stl" if a.sleeve_r <= 0 else f"cell_sleeve{a.sleeve_r:g}x{a.sleeve_l:g}.stl")
        if not stl.exists():
            build_stl(stl, 3.0, 0.6, 0.0, a.sleeve_r, a.sleeve_l)
        mesh(case, a.base, a.level, a.np, stl, sleeve=a.sleeve_r > 0)
    props = fit_properties(COMPOSITIONS[a.comp])
    meta = setup(case, props, a.q, a.tin, a.tsub, a.ttube, a.purge, a.iters, a.np)
    (case / "meta.json").write_text(json.dumps({**vars(a), **meta, "W": props["W"], "X": props["X"]}, indent=1))
    if a.map_from:
        src, t_src = a.map_from.rsplit(":", 1)
        map_start(case, Path(src), t_src)
    if a.setup_only:
        return
    if a.np > 1:
        F.run(case, "decomposePar -force", log="decompose")
        F.run(case, f"mpirun --use-hwthread-cpus -np {a.np} foamRun -parallel", log="foamRun", timeout=4 * 3600)
        F.run(case, "reconstructPar -latestTime", log="reconstruct")
    else:
        F.run(case, "foamRun", log="foamRun", timeout=4 * 3600)
    shutil.copy(case / "system" / "controlDict", case / "system" / "controlDict.flow")
    if not a.no_tracers:
        tracers(case, F.latest_time(case))
    print(f"{a.name}: done in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()

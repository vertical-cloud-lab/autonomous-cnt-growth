"""3D CFD of the reaction cell (OpenFOAM 14, foamRun -solver fluid): the jet from the preheat tube, the buoyant plume
over the heated stage, the cold walls, the exhaust, and gas exchange with the viewport arm.

Steps: make_geometry.py (labeled STL) -> blockMesh (background) -> surfaceFeatures -> snappyHexMesh -> fields ->
steady buoyant laminar solve with a feed tracer (s = 1 in the tube gas, 0 in the purge gas), the mean age of the
gas, and wall heat fluxes. A purge flow (sccm) enters uniformly over the window disk when --purge > 0.

Boundary conditions (agent-set; sources and brackets in ../README.md, section 5):
  inlet (tube bore at x = -32 mm): the recipe's mass flow, developed laminar profile, at the tube outlet's bulk
      temperature from the conjugate tube model (--tin);
  substrate: --tsub (K); carrier: tsub - 30 K; heater button and stem: tsub + 50 K at the button, falling linearly to
      the flange temperature at the flange (posts and shields simplified);
  water-cooled cross walls, flanges, gate and top blank: 303 K; window: 323 K; tube outer wall: --ttube (K);
  exhaust: 1 atm, gravity -z.
Gas: the recipe's mixture as one pseudo-species (Cantera-fitted Cp, mu, k; perfect gas), frozen composition; the
purge gas is given the same properties (its density difference is not modeled).

Usage: python cell_case.py --name base --q 1200 --tin 315 --tsub 1023.15 [--purge 0] [--level 2] [--np 4]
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
sys.path.insert(0, str(HERE.parent / "tube"))
import foamcase as F  # noqa: E402
import geometry as G  # noqa: E402
from make_geometry import C, Y_GATE, Z_TOP, Z_PL, BTN_H, build as build_stl  # noqa: E402
from tube_cht import COMPOSITIONS, fit_properties  # noqa: E402

PATCHES = ["inlet", "walls", "outlet", "window", "stage_flange", "gate", "flange_in", "heater", "tube_wall",
           "top_blank", "carrier", "substrate"]
T_WALL, T_WINDOW = 303.15, 323.15
SC = 1.05   # Schmidt number of a C2H4 tracer in the BYU A gas (Blanc's law, Cantera; 1.04 to 1.06 over 300-1000 K)


def mesh(case: Path, base: float, level: int, np_: int, stl: Path) -> None:
    (case / "constant" / "geometry").mkdir(parents=True, exist_ok=True)
    shutil.copy(stl, case / "constant" / "geometry" / "cell.stl")
    lo = np.array([-C - 1.5, Y_GATE - 1.5, -C - 1.5]) * 1e-3
    hi = np.array([C + 1.5, C + 1.5, Z_TOP + 1.5]) * 1e-3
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
        F.run(case, f"mpirun -np {np_} snappyHexMesh -overwrite -parallel", log="snappyHexMesh", timeout=7200)
        F.run(case, "reconstructPar -constant", log="reconstructMesh")
        for d in case.glob("processor*"):
            shutil.rmtree(d)
    else:
        F.run(case, "snappyHexMesh -overwrite", log="snappyHexMesh", timeout=7200)
    F.run(case, "checkMesh", log="checkMesh")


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
              "tube_wall": ttube, "substrate": tsub, "carrier": tsub - 30.0}
    TB = {k: {"type": "fixedValue", "value": f"uniform {v}"} for k, v in fixedT.items()}
    TB["heater"] = {"type": "fixedValue", "value": F.nonuniform_scalar(th)}
    TB["inlet"] = {"type": "fixedValue", "value": f"uniform {tin}"}
    TB["outlet"] = {"type": "inletOutlet", "inletValue": f"uniform {T_WALL}", "value": f"uniform {T_WALL}"}
    TB["window"] = {"type": "fixedValue", "value": f"uniform {T_WINDOW}"}
    F.field(case, "0/T", "volScalarField", "[temperature]", f"uniform {T_WALL}", TB)
    UB = {k: {"type": "noSlip"} for k in PATCHES}
    UB["inlet"] = {"type": "flowRateInletVelocity", "massFlowRate": f"constant {mdot:.10g}", "profile": "laminarBL",
                   "value": "uniform (0 0 0)"}
    UB["outlet"] = {"type": "pressureInletOutletVelocity", "value": "uniform (0 0 0)"}
    if purge > 0:
        UB["window"] = {"type": "flowRateInletVelocity", "massFlowRate": f"constant {mdot_p:.10g}",
                        "value": "uniform (0 0 0)"}
    F.field(case, "0/U", "volVectorField", "[velocity]", "uniform (0 0 0)", UB)
    PB = {k: {"type": "fixedFluxPressure", "value": "uniform 101325"} for k in PATCHES}
    PB["outlet"] = {"type": "prghPressure", "p": "uniform 101325", "value": "uniform 101325"}
    F.field(case, "0/p_rgh", "volScalarField", "[pressure]", "uniform 101325", PB)
    F.field(case, "0/p", "volScalarField", "[pressure]", "uniform 101325",
            {k: {"type": "calculated", "value": "uniform 101325"} for k in PATCHES})
    SB = {k: {"type": "zeroGradient"} for k in PATCHES}
    SB["inlet"] = {"type": "fixedValue", "value": "uniform 1"}
    SB["outlet"] = {"type": "inletOutlet", "inletValue": "uniform 0", "value": "uniform 0"}
    if purge > 0:
        SB["window"] = {"type": "fixedValue", "value": "uniform 0"}
    F.field(case, "0/s", "volScalarField", "[]", "uniform 1", SB)
    # hz: contact tracer, 1 at the hot surfaces (substrate, carrier, heater), carried off by the gas: a stand-in for
    # products formed at or near the hot stage (deposit precursors); every other wall is inert (zero flux)
    HB = {k: {"type": "zeroGradient"} for k in PATCHES}
    for k in ("substrate", "carrier", "heater"):
        HB[k] = {"type": "fixedValue", "value": "uniform 1"}
    HB["inlet"] = {"type": "fixedValue", "value": "uniform 0"}
    HB["outlet"] = {"type": "inletOutlet", "inletValue": "uniform 0", "value": "uniform 0"}
    if purge > 0:
        HB["window"] = {"type": "fixedValue", "value": "uniform 0"}
    F.field(case, "0/hz", "volScalarField", "[]", "uniform 0", HB)
    sfv = ('type surfaceFieldValue; libs ("libfieldFunctionObjects.so"); writeControl timeStep; writeInterval 20; '
           'log false; writeFields false;')
    F.write(case, "system/controlDict", f"""solver fluid;
startFrom latestTime;
startTime 0;
stopAt endTime;
endTime {n_iter};
deltaT 1;
writeControl timeStep;
writeInterval {n_iter};
purgeWrite 2;
writeFormat ascii;
writePrecision 10;
timeFormat general;
runTimeModifiable true;
functions
{{
    s {{ type scalarTransport; libs ("libsolverFunctionObjects.so"); field s; diffusivity viscosity; alphal {1/SC:.6g};
        alphat 0; schemesField s; writeControl writeTime; }}
    hz {{ type scalarTransport; libs ("libsolverFunctionObjects.so"); field hz; diffusivity viscosity; alphal {1/SC:.6g};
        alphat 0; schemesField s; writeControl writeTime; }}
    age {{ type age; libs ("libsolverFunctionObjects.so"); diffusion true; nCorrectors 5; tolerance 1e-6;
          executeControl writeTime; writeControl writeTime; }}
    wallHeatFlux {{ type wallHeatFlux; libs ("libfieldFunctionObjects.so"); executeControl writeTime;
                   writeControl writeTime; log false; }}
    subT {{ {sfv} select patch; patch substrate; operation areaAverage; fields (wallHeatFlux); executeControl writeTime;
           writeControl writeTime; }}
    outT {{ {sfv} select patch; patch outlet; operation sum; weightField phi; fields (T s hz); }}
    outPhi {{ {sfv} select patch; patch outlet; operation sum; fields (phi); }}
    winP {{ {sfv} select patch; patch window; operation areaAverage; fields (s hz T); }}
    subP {{ {sfv} select patch; patch substrate; operation areaIntegrate; fields (wallHeatFlux); executeControl writeTime;
           writeControl writeTime; }}
    cuts
    {{
        type surfaces; libs ("libsampling.so"); writeControl writeTime; surfaceFormat raw; interpolationScheme cell;
        fields (T U s hz age wallHeatFlux);
        surfaces
        (
            y0 {{ type cutPlane; point (0 0 0); normal (0 1 0); interpolate false; }}
            x0 {{ type cutPlane; point (0 0 0); normal (1 0 0); interpolate false; }}
            z0 {{ type cutPlane; point (0 0 0); normal (0 0 1); interpolate false; }}
            zsub {{ type cutPlane; point (0 0 {(Z_PL + 1.6 + 0.5 + 1.0) * 1e-3}); normal (0 0 1); interpolate false; }}
            sub {{ type patch; patches (substrate); interpolate false; }}
            win {{ type patch; patches (window); interpolate false; }}
        );
    }}
    winS {{ {sfv} sampledSurface {{ type cutPlane; point (0 {(C - 3.0) * 1e-3} 0);
           normal (0 1 0); interpolate false; }} operation areaAverage; fields (s T); }}
    probesZ {{ type probes; libs ("libsampling.so"); writeControl timeStep; writeInterval 20;
              fields (T U s);
              probeLocations ( (0 0.004 -0.0085) (0 0.004 -0.007) (0 0.004 -0.004) (0 0.004 0.0) (0 0.004 0.01)
                               (-0.009 0.004 -0.0085) (0.009 0.004 -0.0085) (0 0.06 0) (0 0.1 0) ); }}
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
    "(U|h|s|hz|age)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0.05; }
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
    a = ap.parse_args()
    case = Path(a.work) / a.name
    t0 = time.time()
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
        stl = Path(a.work) / "cell.stl"
        if not stl.exists():
            build_stl(stl, 3.0, 0.6)
        mesh(case, a.base, a.level, a.np, stl)
    props = fit_properties(COMPOSITIONS[a.comp])
    meta = setup(case, props, a.q, a.tin, a.tsub, a.ttube, a.purge, a.iters, a.np)
    (case / "meta.json").write_text(json.dumps({**vars(a), **meta, "W": props["W"], "X": props["X"]}, indent=1))
    if a.setup_only:
        return
    if a.np > 1:
        F.run(case, "decomposePar -force", log="decompose")
        F.run(case, f"mpirun -np {a.np} foamRun -parallel", log="foamRun", timeout=4 * 3600)
        F.run(case, "reconstructPar -latestTime", log="reconstruct")
    else:
        F.run(case, "foamRun", log="foamRun", timeout=4 * 3600)
    print(f"{a.name}: done in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()

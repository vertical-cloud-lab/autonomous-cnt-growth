#!/usr/bin/env python3
"""Option C: OpenFOAM v2412 chtMultiRegionSimpleFoam case of the hot-wall tube's growth zone (the whole tube
cross-section), on the mesh from options/c_mesh.py, in the same solver image and with the same gas, solid and
radiation models as the cell (cht/case.py): laminar buoyant gas with Cantera mixture properties (props.py), fvDOM
radiation with 24 directions, gray diffuse walls (quartz 0.75, silicon 0.65), temperature-dependent solid
properties.

Outside boundary (the furnace), per patch of c_mesh.py:
- flat_out (|x| <= 100, and the square section away from the slot): radiation to the heater channel's wall at the
  set point with the concentric-cylinder effective emissivity (tube 0.75, channel 0.85, 50 in 60 mm: 0.675) plus
  conduction across the 5 mm air gap (h = k_air / (r ln(30/25)), 15.4 W/m2 K at 750 C);
- tpm00..tpm11, tpp00..tpp11 (10 mm bands, 100 < |x| < 220): the same, to the channel's local temperature from the
  cos^2 profile of options/c_gas1d.py at the band's center;
- room_out (|x| > 220, outside the furnace body): natural convection 6 W/m2 K and radiation (0.75) to the room;
- slot (the furnace's viewing slot on the square section's flat): radiation (0.75) to the room at 300 K through the
  1 mm fused-silica cover, plus 3 W/m2 K of still air: the upper bound on the slot's loss (the slot's own walls,
  which see the tube with most of its view, are taken as the room);
- tube_cut (the tube's cut ends at x = +-250): adiabatic (sym, the y = 0 symmetry plane, only on a half-model mesh,
  which fvDOM cannot solve).
Gas: the BYU recipe A mass flow (half of it on a half-model mesh) enters at x = -250 at the 1D model's gas
temperature there; the outlet at +250 is a pressure outlet whose back-flow enters at the 1D model's gas temperature at +250.

    python options/c_case.py '{"name": "c_pre750", "preheat": "750"}'   # case in $CHT_RUNS/<name>, summary by c_post.py
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cht"))
sys.path.insert(0, str(HERE))
import props as P  # noqa: E402
from case import docker, fmt, gas_thermo, read_boundary, set_patch_types, solid_thermo, write  # noqa: E402
import c_gas1d as G1  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
NP = int(os.environ.get("CHT_NP", "3"))
SPEC = dict(name="c_pre750", mesh="c_coarse", preheat="750", T_growth_C=750.0, gas={"H2": 500, "C2H4": 700},
            sccm=1200.0, P=101325.0, iters=3000, writeInterval=500, nPhi=2, nTheta=3, solverFreq=10, T_room=295.15,
            h_air=6.0, h_slot=3.0, T_slot=300.0, eps_channel=0.85, init_T=1000.0)
FLUID = "gas"
MAT = {"tube": "quartz", "sled": "quartz", "carrier": "quartz", "coupon": "silicon"}
SIGMA = 5.670374419e-8


def setup_mesh(case: Path, mesh_name: str):
    src = HERE / "out" / "mesh" / mesh_name / "cell.msh"
    if not src.exists():
        raise SystemExit(f"no mesh {src}; run options/c_mesh.py first")
    (case / "system").mkdir(parents=True, exist_ok=True)
    (case / "constant").mkdir(parents=True, exist_ok=True)
    write(case / "system" / "controlDict", "dictionary", "controlDict",
          dict(application="chtMultiRegionSimpleFoam", startFrom="latestTime", startTime=0, stopAt="endTime",
               endTime=1, deltaT=1, writeControl="timeStep", writeInterval=1, writeFormat="ascii"))
    write(case / "system" / "fvSchemes", "dictionary", "fvSchemes", {"ddtSchemes": {"default": "steadyState"},
          "gradSchemes": {"default": "Gauss linear"}, "divSchemes": {"default": "none"},
          "laplacianSchemes": {"default": "Gauss linear corrected"}, "interpolationSchemes": {"default": "linear"},
          "snGradSchemes": {"default": "corrected"}})
    write(case / "system" / "fvSolution", "dictionary", "fvSolution", {})
    shutil.copy(src, case / "cell.msh")
    docker(case, "gmshToFoam cell.msh && splitMeshRegions -cellZonesOnly -overwrite", "log.mesh")
    (case / "cell.msh").unlink()
    for f in list(case.glob("0/*/cellToRegion")) + list(case.glob("0/cellToRegion")) + \
            list(case.glob("constant/cellToRegion")):
        f.unlink() if f.is_file() else shutil.rmtree(f)
    shutil.rmtree(case / "constant" / "polyMesh", ignore_errors=True)
    regions = sorted(d.name for d in (case / "constant").iterdir() if (d / "polyMesh").is_dir())
    for r in regions:
        bd = read_boundary(case / "constant" / r / "polyMesh")
        types = {n: "wall" for n in bd if n not in ("inlet", "outlet", "sym") and "_to_" not in n}
        types.update({n: "symmetryPlane" for n in bd if n == "sym"})
        set_patch_types(case / "constant" / r / "polyMesh", types)
    info = dict(regions=regions)
    (case / "mesh_setup.json").write_text(json.dumps(info, indent=1))
    return info


def channel_T(patch: str, band_x: dict, t_growth_K: float) -> float:
    """The heater channel's temperature (K) seen by an outside patch of the tube."""
    if patch in ("flat_out",):
        return t_growth_K
    x0, x1 = band_x[patch]
    xc = 0.5 * (x0 + x1)
    T, inside = G1.channel(np.array([xc]), None, t_growth_K)
    return float(T[0])


def write_case(case: Path, spec: dict, regions: list[str]):
    info = json.loads((HERE / "out" / "mesh" / spec["mesh"] / "info.json").read_text())
    band_x = info["band_x_mm"]
    solids = [r for r in regions if r != FLUID]
    fits = P.gas_fits(spec["gas"], spec["P"])
    half = bool(info["geometry"].get("half_model"))
    mdot = P.mass_flow(spec["gas"], spec["sccm"]) / (2.0 if half else 1.0)
    g1_csv = spec.get("gas1d_csv") or HERE / "out" / f"c_gas1d_{spec['preheat']}.csv"   # sweep-c passes its own
    g1 = np.loadtxt(g1_csv, delimiter=",", skiprows=1)
    T_in = float(np.interp(-250.0, g1[:, 0], g1[:, 4])) + 273.15
    T_back = float(np.interp(250.0, g1[:, 0], g1[:, 4])) + 273.15
    spec.update(T_inlet=round(T_in, 2), T_backflow=round(T_back, 2), mdot_kg_s=mdot, half_model=half)
    (case / "gas_fits.json").write_text(json.dumps(dict(fits, mdot_kg_s=mdot), indent=1))
    t_g = spec["T_growth_C"] + 273.15
    Ro, Rch = 0.025, 0.030
    eps_eff = 1.0 / (1.0 / P.EPS_OUT["quartz"] + (Ro / Rch) * (1.0 / spec["eps_channel"] - 1.0))
    # ---------------------------------------------------------------- system
    ctrl = dict(application="chtMultiRegionSimpleFoam", startFrom="latestTime", startTime=0, stopAt="endTime",
                endTime=spec["iters"], deltaT=1, writeControl="timeStep", writeInterval=spec["writeInterval"],
                purgeWrite=2, writeFormat="ascii", writePrecision=8, writeCompression="off", timeFormat="general",
                timePrecision=8, runTimeModifiable="true")
    zc = -5.8e-3
    funcs = {
        "residuals": dict(type="solverInfo", libs=["utilityFunctionObjects"], region=FLUID,
                          fields=["U", "p_rgh", "h"], writeControl="timeStep", writeInterval=1),
        "probesCoupon": dict(type="probes", libs=["sampling"], region="coupon", fields=["T"],
                             probeLocations="((0 0.0002 %g) (0.007 0.0002 %g) (-0.007 0.0002 %g) (0 0.007 %g))"
                             % (zc - 1e-4, zc - 1e-4, zc - 1e-4, zc - 1e-4), writeControl="timeStep", writeInterval=10),
        "probesTube": dict(type="probes", libs=["sampling"], region="tube", fields=["T"],
                           probeLocations="((0 0.0245 -0.004) (0 0.0235 -0.004) (0.03 0.0235 -0.004) (0 0.0002 0.0235)"
                                          " (0.2 0.0002 0.0235))", writeControl="timeStep", writeInterval=10),
        "probesGas": dict(type="probes", libs=["sampling"], region=FLUID, fields=["T", "U"],
                          probeLocations="((-0.1 0.0002 0) (0 0.0002 0.0) (0 0.0002 -0.004) (0.1 0.0002 0))",
                          writeControl="timeStep", writeInterval=10),
    }
    for r in solids:
        funcs[f"wallQ_{r}"] = dict(type="wallHeatFlux", libs=["fieldFunctionObjects"], region=r,
                                   writeControl="writeTime", writeFields=False)
    funcs["wallQ_tube"].update(writeControl="timeStep", writeInterval=10)
    funcs["wallQ_gas"] = dict(type="wallHeatFlux", libs=["fieldFunctionObjects"], region=FLUID, qr="qr",
                              writeControl="writeTime", writeFields=False)
    ctrl["functions"] = funcs
    write(case / "system" / "controlDict", "dictionary", "controlDict", ctrl)
    for r in [""] + regions:
        write(case / "system" / r / "decomposeParDict", "dictionary", "decomposeParDict",
              dict(numberOfSubdomains=NP, method="scotch"))
    write(case / "system" / "fvSolution", "dictionary", "fvSolution", {})
    write(case / "system" / "fvSchemes", "dictionary", "fvSchemes", {})
    write(case / "constant" / "regionProperties", "dictionary", "regionProperties",
          "regions\n(\n    fluid (%s)\n    solid (%s)\n);\n" % (FLUID, " ".join(solids)))
    bds = {r: read_boundary(case / "constant" / r / "polyMesh") for r in regions}
    # ---------------------------------------------------------------- gas
    g = case / "constant" / FLUID
    write(g / "thermophysicalProperties", "dictionary", "thermophysicalProperties", gas_thermo(fits))
    for d in (g, case / "constant"):
        write(d / "g", "uniformDimensionedVectorField", "g", "dimensions [0 1 -2 0 0 0 0];\nvalue (0 0 -9.81);\n")
        write(d / "hRef", "uniformDimensionedScalarField", "hRef", "dimensions [0 1 0 0 0 0 0];\nvalue 0;\n")
    write(g / "turbulenceProperties", "dictionary", "turbulenceProperties", dict(simulationType="laminar"))
    write(g / "fvOptions", "dictionary", "fvOptions", {
        "limitT": {"type": "limitTemperature", "active": "yes", "selectionMode": "all", "min": 285.0, "max": 1440.0}})
    write(g / "radiationProperties", "dictionary", "radiationProperties", {
        "radiation": "on", "radiationModel": "fvDOM",
        "fvDOMCoeffs": dict(nPhi=spec["nPhi"], nTheta=spec["nTheta"], tolerance=1e-3, maxIter=3),
        "solverFreq": spec["solverFreq"], "absorptionEmissionModel": "none", "scatterModel": "none",
        "sootModel": "none"})
    brp = {}
    for pn in bds[FLUID]:
        if pn == "sym":
            continue
        if pn in ("inlet", "outlet"):
            eps = 1.0
        else:
            eps = P.EPS_IN[MAT[pn.split("_to_")[1]]]
        brp[pn] = {"type": "opaqueDiffusive",
                   "wallAbsorptionEmissionModel": dict(type="constantAbsorption", absorptivity=eps, emissivity=eps)}
    write(g / "boundaryRadiationProperties", "dictionary", "boundaryRadiationProperties", brp)
    gz = case / "0" / FLUID
    fT, fU, fp, fprgh, fI = {}, {}, {}, {}, {}
    T0 = spec["init_T"]
    for pn in bds[FLUID]:
        if pn == "sym":
            for d in (fT, fU, fp, fprgh, fI):
                d[pn] = dict(type="symmetryPlane")
            continue
        if pn == "inlet":
            fU[pn] = dict(type="flowRateInletVelocity", massFlowRate=f"constant {mdot:.8g}", rhoInlet=0.3,
                          value="uniform (0 0 0)")
            fT[pn] = dict(type="fixedValue", value=f"uniform {T_in:.2f}")
            fprgh[pn] = dict(type="fixedFluxPressure", value=f"uniform {spec['P']}")
            fp[pn] = dict(type="calculated", value=f"uniform {spec['P']}")
        elif pn == "outlet":
            fU[pn] = dict(type="inletOutlet", inletValue="uniform (0 0 0)", value="uniform (0 0 0)")
            fT[pn] = dict(type="inletOutlet", inletValue=f"uniform {T_back:.2f}", value=f"uniform {T_back:.2f}")
            fprgh[pn] = dict(type="prghPressure", p=f"uniform {spec['P']}", value=f"uniform {spec['P']}")
            fp[pn] = dict(type="calculated", value=f"uniform {spec['P']}")
        else:
            fU[pn] = dict(type="noSlip")
            fT[pn] = {"type": "compressible::turbulentTemperatureRadCoupledMixed", "Tnbr": "T", "qrNbr": "none",
                      "qr": "qr", "kappaMethod": "fluidThermo", "value": f"uniform {T0}"}
            fprgh[pn] = dict(type="fixedFluxPressure", value=f"uniform {spec['P']}")
            fp[pn] = dict(type="calculated", value=f"uniform {spec['P']}")
        fI[pn] = dict(type="greyDiffusiveRadiation", value="uniform 0")
    write(gz / "U", "volVectorField", "U", "dimensions [0 1 -1 0 0 0 0];\ninternalField uniform (0 0 0);\n"
          "boundaryField\n{\n" + fmt(fU, 1) + "}\n")
    write(gz / "T", "volScalarField", "T", f"dimensions [0 0 0 1 0 0 0];\ninternalField uniform {T0};\n"
          "boundaryField\n{\n" + fmt(fT, 1) + "}\n")
    for nm, d in (("p", fp), ("p_rgh", fprgh)):
        write(gz / nm, "volScalarField", nm, f"dimensions [1 -1 -2 0 0 0 0];\ninternalField uniform {spec['P']};\n"
              "boundaryField\n{\n" + fmt(d, 1) + "}\n")
    write(gz / "IDefault", "volScalarField", "IDefault", "dimensions [1 0 -3 0 0 0 0];\ninternalField uniform 0;\n"
          "boundaryField\n{\n" + fmt(fI, 1) + "}\n")
    sg = case / "system" / FLUID
    write(sg / "fvSchemes", "dictionary", "fvSchemes", {
        "ddtSchemes": {"default": "steadyState"},
        "gradSchemes": {"default": "Gauss linear", "grad(U)": "cellLimited Gauss linear 1",
                        "grad(h)": "cellLimited Gauss linear 1"},
        "divSchemes": {"default": "none", "div(phi,U)": "bounded Gauss linearUpwind grad(U)",
                       "div(phi,h)": "bounded Gauss linearUpwind grad(h)", "div(phi,K)": "bounded Gauss linear",
                       "div(phi,Ekp)": "bounded Gauss linear", "div(Ji,Ii_h)": "bounded Gauss upwind",
                       "div(((rho*nuEff)*dev2(T(grad(U)))))": "Gauss linear"},
        "laplacianSchemes": {"default": "Gauss linear limited corrected 0.33"},
        "interpolationSchemes": {"default": "linear"},
        "snGradSchemes": {"default": "limited corrected 0.33"}})
    write(sg / "fvSolution", "dictionary", "fvSolution", {
        "solvers": {"rho.*": dict(solver="diagonal"),
                    "p_rgh": dict(solver="GAMG", smoother="GaussSeidel", tolerance=1e-7, relTol=0.01),
                    "(U|h)": dict(solver="PBiCGStab", preconditioner="DILU", tolerance=1e-8, relTol=0.1),
                    "Ii": dict(solver="GAMG", smoother="symGaussSeidel", tolerance=1e-4, relTol=0, maxIter=6,
                               nPostSweeps=1)},
        "SIMPLE": dict(momentumPredictor="yes", nNonOrthogonalCorrectors=0, rhoMin=0.05, rhoMax=1.5),
        "relaxationFactors": {"fields": {"rho": 1.0, "p_rgh": 0.3}, "equations": {"U": 0.2, "h": 0.3, "Ii": 1.0}}})
    # ---------------------------------------------------------------- solids
    patch_bc = {}
    for r in solids:
        mat = MAT[r]
        cr = case / "constant" / r
        write(cr / "thermophysicalProperties", "dictionary", "thermophysicalProperties", solid_thermo(mat))
        fT = {}
        for pn in bds[r]:
            if pn == "sym":
                fT[pn] = dict(type="symmetryPlane")
            elif "_to_" in pn:
                nbr = pn.split("_to_")[1]
                fT[pn] = {"type": "compressible::turbulentTemperatureRadCoupledMixed", "Tnbr": "T",
                          "qrNbr": "qr" if nbr == FLUID else "none", "qr": "none", "kappaMethod": "solidThermo",
                          "value": f"uniform {T0}"}
            elif pn == "tube_cut":
                fT[pn] = dict(type="zeroGradient")
            else:
                if pn == "slot":
                    Ta, h, e = spec["T_slot"], spec["h_slot"], P.EPS_OUT["quartz"]
                elif pn == "room_out":
                    Ta, h, e = spec["T_room"], spec["h_air"], P.EPS_OUT["quartz"]
                else:
                    Ta = channel_T(pn, band_x, t_g)
                    k_air, _ = G1.air(0.5 * (Ta + min(Ta, t_g)))
                    h, e = k_air / (Ro * math.log(Rch / Ro)), eps_eff
                fT[pn] = {"type": "externalWallHeatFluxTemperature", "mode": "coefficient", "Ta": f"constant {Ta:.3f}",
                          "h": f"uniform {h:.5g}", "emissivity": round(e, 4), "kappaMethod": "solidThermo",
                          "value": f"uniform {T0}"}
                patch_bc[pn] = dict(Ta_K=round(Ta, 2), h_W_m2K=round(h, 3), emissivity=round(e, 4))
        z0 = case / "0" / r
        write(z0 / "T", "volScalarField", "T", f"dimensions [0 0 0 1 0 0 0];\ninternalField uniform {T0};\n"
              "boundaryField\n{\n" + fmt(fT, 1) + "}\n")
        write(z0 / "p", "volScalarField", "p", f"dimensions [1 -1 -2 0 0 0 0];\ninternalField uniform {spec['P']};\n"
              "boundaryField\n{\n    \".*\"\n    {\n        type calculated;\n        value uniform 1e5;\n    }\n"
              "    sym\n    {\n        type symmetryPlane;\n    }\n}\n")
        ss = case / "system" / r
        write(ss / "fvSchemes", "dictionary", "fvSchemes", {
            "ddtSchemes": {"default": "steadyState"}, "gradSchemes": {"default": "Gauss linear"},
            "divSchemes": {"default": "none"}, "laplacianSchemes": {"default": "Gauss linear limited corrected 0.5"},
            "interpolationSchemes": {"default": "linear"}, "snGradSchemes": {"default": "limited corrected 0.5"}})
        write(ss / "fvSolution", "dictionary", "fvSolution", {
            "solvers": {"h": dict(solver="PCG", preconditioner="DIC", tolerance=1e-9, relTol=0.05),
                        "hFinal": dict(solver="PCG", preconditioner="DIC", tolerance=1e-9, relTol=0)},
            "SIMPLE": dict(nNonOrthogonalCorrectors=1), "relaxationFactors": {"equations": {"h": 0.9}}})
    spec["patch_bc"] = patch_bc
    spec["eps_eff"] = round(eps_eff, 4)
    return spec


def run(spec: dict, fresh=False):
    case = RUNS / spec["name"]
    if fresh and case.exists():
        shutil.rmtree(case)
    case.mkdir(parents=True, exist_ok=True)
    for d in list(case.iterdir()):
        if d.is_dir() and (d.name.startswith("processor") or d.name == "postProcessing"
                           or (d.name.replace(".", "", 1).isdigit() and float(d.name) > 0)):
            shutil.rmtree(d)
    t0 = time.time()
    if not (case / "mesh_setup.json").exists():
        setup_mesh(case, spec["mesh"])
    regions = json.loads((case / "mesh_setup.json").read_text())["regions"]
    spec = write_case(case, spec, regions)
    (case / "spec.json").write_text(json.dumps(spec, indent=1))
    t_set = time.time()
    docker(case, "decomposePar -allRegions -force", "log.decompose")
    rc = docker(case, f"mpirun --oversubscribe -np {NP} chtMultiRegionSimpleFoam -parallel", "log.solve", check=False)
    wi, end = int(spec["writeInterval"]), int(spec["iters"])
    times = ",".join(str(x) for x in (end - wi, end) if x > 0)
    docker(case, f"reconstructPar -allRegions -time '{times}'", "log.reconstruct", check=False)
    return case, dict(setup_s=round(t_set - t0, 1), solve_s=round(time.time() - t_set, 1), returncode=rc)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", nargs="?", help="JSON file or inline JSON overriding SPEC")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--setup-only", action="store_true")
    a = ap.parse_args()
    spec = dict(SPEC)
    if a.spec:
        spec.update(json.loads(Path(a.spec).read_text()) if Path(a.spec).exists() else json.loads(a.spec))
    if a.setup_only:
        case = RUNS / spec["name"]
        if a.fresh and case.exists():
            shutil.rmtree(case)
        case.mkdir(parents=True, exist_ok=True)
        if not (case / "mesh_setup.json").exists():
            setup_mesh(case, spec["mesh"])
        regions = json.loads((case / "mesh_setup.json").read_text())["regions"]
        s = write_case(case, spec, regions)
        (case / "spec.json").write_text(json.dumps(s, indent=1))
        print(json.dumps({k: s[k] for k in ("T_inlet", "T_backflow", "mdot_kg_s", "eps_eff")}))
        sys.exit(0)
    case, info = run(spec, fresh=a.fresh)
    print(json.dumps(info))

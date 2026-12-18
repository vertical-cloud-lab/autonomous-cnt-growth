#!/usr/bin/env python3
"""OpenFOAM v2412 conjugate heat transfer case of the reaction cell (chtMultiRegionSimpleFoam / chtMultiRegionFoam).

One fluid region (the gas, laminar, buoyant, compressible ideal gas with Cantera mixture properties) and eleven
solid regions grouped by material, on the conformal tet mesh from mesh/make_mesh.py. Radiation: fvDOM in the gas
(transparent gas, gray diffuse walls with run 1's emissivities). The heater layer (region "element") is held at the
set point by a fixedTemperatureConstraint; its heat flow is the heater power. Outside: natural convection and
radiation to the room, and the water coil's bands on the cross (run 1's model).

Runs inside the cnt-cht:2412 image (docker/Dockerfile). Cases live outside the repo (they are large):
/home/runner/work/cht-runs/<name>. The summary JSON is copied to out/cht/<name>.json.

    python simulation/coupled-cht/cht/case.py spec.json        # or --name ... --mesh ... (see SPEC below)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import props as P  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
IMAGE = os.environ.get("CHT_IMAGE", "cnt-cht:2412-ob")   # docker/Dockerfile (with OpenBLAS for CalculiX)
OUT = ROOT / "out" / "cht"
NP = int(os.environ.get("CHT_NP", "4"))

SPEC = dict(
    name="byua_950_coarse_bare", mesh="coarse_bare", gas={"H2": 500, "C2H4": 700}, sccm=1200.0, T_inlet=315.0,
    T_set_C=950.0, carrier="quartz", coil="bare", nPhi=2, nTheta=3, solverFreq=10, iters=1500, P=101325.0,
    T_room=295.15, T_water=293.15, h_air=6.0, glass="kodial", window_band=None, steady=True, q_react=None,
)

FLUID = "gas"
SOLIDS = ["steel", "alu", "glass", "kovar", "quartz", "carrier", "alumina", "element", "moly", "peek", "coupon",
          "forest", "gap"]


# ------------------------------------------------------------------------------------------------ writing helpers
def header(cls: str, obj: str, loc: str = "") -> str:
    l = f'    location    "{loc}";\n' if loc else ""
    return ("FoamFile\n{\n    version     2.0;\n    format      ascii;\n"
            f"    class       {cls};\n{l}    object      {obj};\n}}\n\n")


def fmt(v, ind=0) -> str:
    sp = "    " * ind
    if isinstance(v, dict):
        s = ""
        for k, x in v.items():
            if any(ch in k for ch in "()|*") and not k.startswith('"') and not k.startswith("div(") \
                    and not k.startswith("grad(") and "Coeffs<" not in k:
                k = f'"{k}"'
            elif k.startswith("div(((rho"):
                pass
            if isinstance(x, dict):
                s += f"{sp}{k}\n{sp}{{\n{fmt(x, ind + 1)}{sp}}}\n"
            elif isinstance(x, (list, tuple)) and k.startswith("#raw"):
                s += "".join(f"{sp}{r}\n" for r in x)
            else:
                s += f"{sp}{k} {fmt(x)};\n"
        return s
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (list, tuple)):
        return "(" + " ".join(fmt(x) for x in v) + ")"
    if isinstance(v, float):
        return f"{v:.10g}"
    return str(v)


def write(path: Path, cls: str, obj: str, body: dict | str, loc: str = ""):
    path.parent.mkdir(parents=True, exist_ok=True)
    txt = body if isinstance(body, str) else fmt(body)
    path.write_text(header(cls, obj, loc) + txt)


def docker(case: Path, cmd: str, log: str, check=True, timeout=None) -> int:
    """Run an OpenFOAM/CalculiX command in the solver container with the case mounted at /case.
    CHT_RUNNER=apptainer (ORC, where Docker is not available) runs the same image as a SIF file (CHT_SIF)."""
    full = (f"source /usr/lib/openfoam/openfoam2412/etc/bashrc > /dev/null 2>&1; export HOME=/tmp; "
            f"export OMPI_MCA_btl_vader_single_copy_mechanism=none; cd /case && {cmd}")
    if os.environ.get("CHT_RUNNER") == "apptainer":
        args = ["apptainer", "exec", "--cleanenv", "--bind", f"{case}:/case", os.environ["CHT_SIF"],
                "bash", "-c", full]
    else:
        args = ["docker", "run", "--rm", "--user", f"{os.getuid()}:{os.getgid()}", "--shm-size=1g",
                "-v", f"{case}:/case", IMAGE, "bash", "-c", full]
    with open(case / log, "w") as fh:
        r = subprocess.run(args, stdout=fh, stderr=subprocess.STDOUT, timeout=timeout)
    if check and r.returncode != 0:
        tail = (case / log).read_text().splitlines()[-25:]
        raise SystemExit(f"{cmd} failed ({r.returncode}); {log}:\n" + "\n".join(tail))
    return r.returncode


# ------------------------------------------------------------------------------------------------ polyMesh reading
def _read_list(path: Path):
    txt = path.read_text()
    body = txt[txt.index("\n(", txt.index("FoamFile")) - 12:]
    m = re.search(r"\n(\d+)\s*\n\(", txt)
    n = int(m.group(1))
    return n, txt[m.end():]


def read_points(mesh: Path) -> np.ndarray:
    n, rest = _read_list(mesh / "points")
    nums = np.array(re.findall(r"[-+0-9.eE]+", rest[: rest.rindex(")")]), dtype=float)
    return nums[: 3 * n].reshape(n, 3)


def read_faces(mesh: Path):
    n, rest = _read_list(mesh / "faces")
    out = []
    for m in re.finditer(r"(\d+)\(([^)]*)\)", rest):
        out.append([int(x) for x in m.group(2).split()])
        if len(out) == n:
            break
    return out


def read_boundary(mesh: Path) -> dict:
    txt = (mesh / "boundary").read_text()
    out = {}
    for m in re.finditer(r"\n\s*([A-Za-z0-9_]+)\s*\n\s*\{([^}]*)\}", txt[txt.index("(", txt.index("}")):]):
        d = dict(re.findall(r"(\w+)\s+([^;]+);", m.group(2)))
        out[m.group(1)] = dict(type=d.get("type"), nFaces=int(d.get("nFaces", 0)), startFace=int(d.get("startFace", 0)),
                               raw=d)
    return out


def set_patch_types(mesh: Path, types: dict):
    p = mesh / "boundary"
    txt = p.read_text()
    for name, typ in types.items():
        txt = re.sub(rf"(\n\s*{name}\s*\n\s*\{{[^}}]*?type\s+)\w+;", rf"\g<1>{typ};", txt)
    p.write_text(txt)


# ------------------------------------------------------------------------------------------------ mesh
def setup_mesh(case: Path, mesh_name: str, coil_pos=(40.0, 48.0)):
    src = ROOT / "out" / "mesh" / mesh_name / "cell.msh"
    if not src.exists():
        raise SystemExit(f"no mesh {src}; run mesh/make_mesh.py first")
    (case / "system").mkdir(parents=True, exist_ok=True)
    (case / "constant").mkdir(parents=True, exist_ok=True)
    write(case / "system" / "controlDict", "dictionary", "controlDict",
          dict(application="chtMultiRegionSimpleFoam", startFrom="latestTime", startTime=0, stopAt="endTime",
               endTime=1, deltaT=1, writeControl="timeStep", writeInterval=1, writeFormat="ascii",
               writePrecision=10, writeCompression="off", timeFormat="general", runTimeModifiable="false"))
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
    # patch types: outside faces are walls
    for r in regions:
        bd = read_boundary(case / "constant" / r / "polyMesh")
        set_patch_types(case / "constant" / r / "polyMesh",
                        {n: "wall" for n in bd if n.endswith("_out") or n == "quartz_cut"})
    # the water coil: bands of the cross's outside, 7 mm wide at 40 and 48 mm from the center on +-x, +-y, +z
    m = case / "constant" / "steel" / "polyMesh"
    bd = read_boundary(m)
    pts = read_points(m)
    faces = read_faces(m)
    so = bd["steel_out"]
    RO = 63.5 / 2 * 1e-3
    sel, area = [], 0.0
    axes = {"+x": (0, 1), "-x": (0, -1), "+y": (1, 1), "-y": (1, -1), "+z": (2, 1)}
    for fi in range(so["startFace"], so["startFace"] + so["nFaces"]):
        f = faces[fi]
        p = pts[f]
        c = p.mean(axis=0)
        a = 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))
        for arm, (ax, sg) in axes.items():
            rr = math.hypot(*[c[i] for i in range(3) if i != ax])
            if abs(rr - RO) > 1.0e-3 or c[ax] * sg <= 0:
                continue
            if any(abs(abs(c[ax]) * 1e3 - pos) < 3.5 for pos in coil_pos):
                sel.append(fi)
                area += a
                break
    sets = m / "sets"
    sets.mkdir(exist_ok=True)
    (sets / "coilFaces").write_text(header("faceSet", "coilFaces", "constant/steel/polyMesh/sets")
                                    + f"{len(sel)}\n(\n" + "\n".join(map(str, sel)) + "\n)\n")
    write(case / "system" / "steel" / "createPatchDict", "dictionary", "createPatchDict",
          "pointSync false;\npatches\n(\n    {\n        name coil;\n        patchInfo { type wall; }\n"
          "        constructFrom set;\n        set coilFaces;\n    }\n);\n")
    docker(case, "createPatch -region steel -overwrite", "log.createPatch")
    info = dict(regions=regions, coil_faces=len(sel), coil_area_m2=area,
                n_turns=len(coil_pos) * 5)
    (case / "mesh_setup.json").write_text(json.dumps(info, indent=1))
    return info


# ------------------------------------------------------------------------------------------------ dictionaries
def solid_thermo(mat: str) -> dict:
    M = P.MAT[mat]
    return {
        "thermoType": dict(type="heSolidThermo", mixture="pureMixture", transport="polynomial", thermo="hPolynomial",
                           equationOfState="rhoConst", specie="specie", energy="sensibleEnthalpy"),
        "mixture": {
            "specie": dict(molWeight=50.0),
            "equationOfState": dict(rho=float(M["rho"])),
            "transport": {"kappaCoeffs<8>": P.quad3(M["k"])},
            "thermodynamics": {"Hf": 0.0, "Sf": 0.0, "CpCoeffs<8>": P.quad3(M["cp"])},
        },
    }


def gas_thermo(fits: dict) -> dict:
    return {
        "thermoType": dict(type="heRhoThermo", mixture="pureMixture", transport="polynomial", thermo="hPolynomial",
                           equationOfState="perfectGas", specie="specie", energy="sensibleEnthalpy"),
        "dpdt": "no",
        "mixture": {
            "specie": dict(molWeight=fits["W"]),
            "equationOfState": {},
            "thermodynamics": {"Hf": 0.0, "Sf": 0.0, "CpCoeffs<8>": fits["cp"]},
            "transport": {"muCoeffs<8>": fits["mu"], "kappaCoeffs<8>": fits["k"]},
        },
    }


def gap_thermo(spec: dict, fits: dict) -> dict:
    """The sealed 1.35 mm recess under the carrier: the gas's conductivity plus the radiative conductance between the
    recess floor (alumina) and the carrier's underside, 4 sigma T^3 L / (1/e1 + 1/e2 - 1), as a polynomial in T."""
    e1 = P.EPS_IN["alumina"]
    e2 = P.EPS_IN[region_mat(spec, "carrier")]
    L = spec.get("gap_mm", 1.35) * 1e-3
    krad3 = 4 * 5.670374419e-8 * L / (1 / e1 + 1 / e2 - 1)
    kc = list(fits["k"])
    kc[3] += krad3
    rho_m = 101325.0 * fits["W"] / 1000.0 / (8.314462618 * 700.0)
    return {
        "thermoType": dict(type="heSolidThermo", mixture="pureMixture", transport="polynomial", thermo="hPolynomial",
                           equationOfState="rhoConst", specie="specie", energy="sensibleEnthalpy"),
        "mixture": {"specie": dict(molWeight=fits["W"]), "equationOfState": dict(rho=rho_m),
                    "transport": {"kappaCoeffs<8>": kc},
                    "thermodynamics": {"Hf": 0.0, "Sf": 0.0, "CpCoeffs<8>": fits["cp"]}},
    }


def region_mat(spec: dict, r: str) -> str:
    if r == "carrier":
        return spec.get("carrier", "quartz")
    if r == "glass":
        return spec.get("glass", "kodial")
    if r == "gap":
        return "gap"
    return P.REGION_MAT[r]


def write_case(case: Path, spec: dict, regions: list[str], minfo: dict):
    steady = spec.get("steady", True)
    fluid = [r for r in regions if r == FLUID]
    solids = [r for r in regions if r != FLUID]
    T_set = spec["T_set_C"] + 273.15
    fits = P.gas_fits(spec["gas"], spec["P"])
    mdot = P.mass_flow(spec["gas"], spec["sccm"])
    (case / "gas_fits.json").write_text(json.dumps(dict(fits, mdot_kg_s=mdot), indent=1))
    # ---------------------------------------------------------------- system
    app = "chtMultiRegionSimpleFoam" if steady else "chtMultiRegionFoam"
    ctrl = dict(application=app, startFrom="latestTime", startTime=0, stopAt="endTime",
                endTime=spec["iters"] if steady else spec["endTime"], deltaT=1 if steady else spec["deltaT"],
                writeControl="timeStep" if steady else "adjustableRunTime",
                writeInterval=spec.get("writeInterval", 500 if steady else 30),
                purgeWrite=spec.get("purgeWrite", 2 if steady else 0),
                writeFormat="ascii", writePrecision=8, writeCompression="off", timeFormat="general",
                timePrecision=8, runTimeModifiable="true")
    if not steady:
        ctrl.update(adjustTimeStep="yes", maxCo=spec.get("maxCo", 5.0), maxDi=spec.get("maxDi", 1e4),
                    maxDeltaT=spec.get("maxDeltaT", 0.5))
    zc = (-12.0 + 1.6 + 0.5) * 1e-3          # coupon top (model frame, m)
    funcs = {
        "residuals": dict(type="solverInfo", libs=["utilityFunctionObjects"], region=FLUID,
                          fields=["U", "p_rgh", "h"], writeControl="timeStep", writeInterval=1),
        "probesCoupon": dict(type="probes", libs=["sampling"], region="coupon", fields=["T"],
                             probeLocations="((0 0 %g) (0.009 0 %g) (0 0.009 %g) (-0.009 -0.009 %g))"
                             % (zc - 1e-4, zc - 1e-4, zc - 1e-4, zc - 1e-4),
                             writeControl="timeStep", writeInterval=10),
        "probesGas": dict(type="probes", libs=["sampling"], region=FLUID, fields=["T", "U"],
                          probeLocations="((0 0 %g) (0 0 0.02) (0 0 0.06) (-0.03 0 0))" % (zc + 1.4e-3),
                          writeControl="timeStep", writeInterval=10),
        "minMax": dict(type="fieldMinMax", libs=["fieldFunctionObjects"], region="coupon", fields=["T"],
                       writeControl="timeStep", writeInterval=10),
    }
    # outside heat flow of every solid (plus the coil) and the gas's own walls
    for r in solids:
        funcs[f"wallQ_{r}"] = dict(type="wallHeatFlux", libs=["fieldFunctionObjects"], region=r,
                                   writeControl="writeTime", writeFields=True)
        if r in ("element", "element_top"):     # the heater power, logged every 10 iterations
            funcs[f"wallQ_{r}"].update(writeControl="timeStep", writeInterval=10, writeFields=False)
    funcs["wallQ_gas"] = dict(type="wallHeatFlux", libs=["fieldFunctionObjects"], region=FLUID, qr="qr",
                              writeControl="writeTime", writeFields=True)
    funcs["outletH"] = {"type": "surfaceFieldValue", "libs": ["fieldFunctionObjects"], "region": FLUID,
                        "regionType": "patch", "name": "outlet", "operation": "sum", "fields": ["phi"],
                        "writeFields": False, "writeControl": "writeTime"}
    ctrl["functions"] = funcs
    write(case / "system" / "controlDict", "dictionary", "controlDict", ctrl)
    for r in [""] + regions:
        write(case / "system" / r / "decomposeParDict", "dictionary", "decomposeParDict",
              dict(numberOfSubdomains=NP, method="scotch"))
    write(case / "system" / "fvSolution", "dictionary", "fvSolution",
          {"PIMPLE": dict(nOuterCorrectors=spec.get("nOuter", 2))} if not steady else {})
    write(case / "system" / "fvSchemes", "dictionary", "fvSchemes", {})
    write(case / "constant" / "regionProperties", "dictionary", "regionProperties",
          "regions\n(\n    fluid (%s)\n    solid (%s)\n);\n" % (" ".join(fluid), " ".join(solids)))
    # ---------------------------------------------------------------- per-region boundaries
    bds = {r: read_boundary(case / "constant" / r / "polyMesh") for r in regions}
    coil_h = 0.0
    gp = P.COIL_GP[spec["coil"]]
    if gp > 0:
        gtot = 1.0 / (1.0 / gp + 1.0 / P.coil_water_side())
        coil_h = minfo["n_turns"] * gtot * 2 * math.pi * (63.5 / 2e3) / minfo["coil_area_m2"]
    spec["_coil_h"] = coil_h
    # ---------------------------------------------------------------- the gas
    g = case / "constant" / FLUID
    write(g / "thermophysicalProperties", "dictionary", "thermophysicalProperties", gas_thermo(fits))
    write(g / "g", "uniformDimensionedVectorField", "g", "dimensions [0 1 -2 0 0 0 0];\nvalue (0 0 -9.81);\n")
    write(g / "hRef", "uniformDimensionedScalarField", "hRef", "dimensions [0 1 0 0 0 0 0];\nvalue 0;\n")
    write(case / "constant" / "g", "uniformDimensionedVectorField", "g", "dimensions [0 1 -2 0 0 0 0];\nvalue (0 0 -9.81);\n")
    write(case / "constant" / "hRef", "uniformDimensionedScalarField", "hRef", "dimensions [0 1 0 0 0 0 0];\nvalue 0;\n")
    write(g / "turbulenceProperties", "dictionary", "turbulenceProperties", dict(simulationType="laminar"))
    fvo = {"limitT": {"type": "limitTemperature", "active": "yes", "selectionMode": "all", "min": 285.0,
                      "max": 1440.0}}
    if spec.get("UMax"):
        # damps velocities above UMax only (the converged coarse field peaks at 0.8 m/s): holds the runaway pocket
        # beside a stage post on the medium mesh; post.py reports whether any cell ends above UMax
        fvo["dampU"] = {"type": "velocityDampingConstraint", "active": "yes", "selectionMode": "all",
                        "UMax": float(spec["UMax"])}
    write(g / "fvOptions", "dictionary", "fvOptions", fvo)
    write(g / "radiationProperties", "dictionary", "radiationProperties", {
        "radiation": "on", "radiationModel": "fvDOM",
        "fvDOMCoeffs": dict(nPhi=spec["nPhi"], nTheta=spec["nTheta"], tolerance=1e-3, maxIter=3),
        "solverFreq": spec["solverFreq"], "absorptionEmissionModel": "none", "scatterModel": "none",
        "sootModel": "none"})
    brp = {}
    for pn in bds[FLUID]:
        if pn in ("inlet", "outlet"):
            eps = 1.0                                   # open ends: black at the gas temperature
        else:
            nbr = pn.split("_to_")[1]
            eps = P.EPS_IN.get(region_mat(spec, nbr), 0.5)
        brp[pn] = {"type": "opaqueDiffusive",
                   "wallAbsorptionEmissionModel": dict(type="constantAbsorption", absorptivity=eps, emissivity=eps)}
    write(g / "boundaryRadiationProperties", "dictionary", "boundaryRadiationProperties", brp)
    gz = case / "0" / FLUID
    fT, fU, fp, fprgh, fI = {}, {}, {}, {}, {}
    for pn in bds[FLUID]:
        if pn == "inlet":
            fU[pn] = dict(type="flowRateInletVelocity", massFlowRate=f"constant {mdot:.8g}", rhoInlet=0.5,
                          value="uniform (0 0 0)")
            fT[pn] = dict(type="fixedValue", value=f"uniform {spec['T_inlet']}")
            fprgh[pn] = dict(type="fixedFluxPressure", value="uniform 1e5")
            fp[pn] = dict(type="calculated", value="uniform 1e5")
        elif pn == "outlet":
            fU[pn] = dict(type="inletOutlet", inletValue="uniform (0 0 0)", value="uniform (0 0 0)")
            # gas drawn back in from the exhaust line (the outlet carries a buoyant exchange flow) comes from an
            # unheated line near room temperature, not from the preheater: 315 K unless the spec says otherwise
            t_back = float(spec.get("T_backflow", 315.0))
            fT[pn] = dict(type="inletOutlet", inletValue=f"uniform {t_back}", value=f"uniform {t_back}")
            fprgh[pn] = dict(type="prghPressure", p=f"uniform {spec['P']}", value=f"uniform {spec['P']}")
            fp[pn] = dict(type="calculated", value=f"uniform {spec['P']}")
        else:
            fU[pn] = dict(type="noSlip")
            fT[pn] = {"type": "compressible::turbulentTemperatureRadCoupledMixed", "Tnbr": "T", "qrNbr": "none",
                      "qr": "qr", "kappaMethod": "fluidThermo", "value": "uniform 300"}
            fprgh[pn] = dict(type="fixedFluxPressure", value=f"uniform {spec['P']}")
            fp[pn] = dict(type="calculated", value=f"uniform {spec['P']}")
        fI[pn] = dict(type="greyDiffusiveRadiation", value="uniform 0")
    write(gz / "U", "volVectorField", "U", "dimensions [0 1 -1 0 0 0 0];\ninternalField uniform (0 0 0);\n"
          "boundaryField\n{\n" + fmt(fU, 1) + "}\n")
    write(gz / "T", "volScalarField", "T", f"dimensions [0 0 0 1 0 0 0];\ninternalField uniform {spec['T_inlet']};\n"
          "boundaryField\n{\n" + fmt(fT, 1) + "}\n")
    for nm, d in (("p", fp), ("p_rgh", fprgh)):
        write(gz / nm, "volScalarField", nm, f"dimensions [1 -1 -2 0 0 0 0];\ninternalField uniform {spec['P']};\n"
              "boundaryField\n{\n" + fmt(d, 1) + "}\n")
    write(gz / "IDefault", "volScalarField", "IDefault", "dimensions [1 0 -3 0 0 0 0];\ninternalField uniform 0;\n"
          "boundaryField\n{\n" + fmt(fI, 1) + "}\n")
    sg = case / "system" / FLUID
    write(sg / "fvSchemes", "dictionary", "fvSchemes", {
        "ddtSchemes": {"default": "steadyState" if steady else "Euler"},
        "gradSchemes": {"default": "Gauss linear", "grad(U)": "cellLimited Gauss linear 1",
                        "grad(h)": "cellLimited Gauss linear 1"},
        "divSchemes": {"default": "none", "div(phi,U)": "bounded Gauss linearUpwind grad(U)",
                       "div(phi,h)": "bounded Gauss linearUpwind grad(h)", "div(phi,K)": "bounded Gauss linear",
                       "div(phi,Ekp)": "bounded Gauss linear", "div(Ji,Ii_h)": "bounded Gauss upwind",
                       "div(((rho*nuEff)*dev2(T(grad(U)))))": "Gauss linear"},
        "laplacianSchemes": {"default": "Gauss linear limited corrected 0.33"},
        "interpolationSchemes": {"default": "linear"},
        "snGradSchemes": {"default": "limited corrected 0.33"}})
    if steady:
        fsol = {
            "solvers": {"rho.*": dict(solver="diagonal"),
                        "p_rgh": dict(solver="GAMG", smoother="GaussSeidel", tolerance=1e-7, relTol=0.01),
                        "(U|h)": dict(solver="PBiCGStab", preconditioner="DILU", tolerance=1e-8, relTol=0.1),
                        "Ii": dict(solver="GAMG", smoother="symGaussSeidel", tolerance=1e-4, relTol=0,
                                   maxIter=6, nPostSweeps=1)},
            "SIMPLE": dict(momentumPredictor="yes", nNonOrthogonalCorrectors=spec.get("nNonOrth", 0),
                           rhoMin=spec.get("rhoMin", 0.1), rhoMax=spec.get("rhoMax", 1.2)),
            "relaxationFactors": {"fields": {"rho": 1.0, "p_rgh": spec.get("relax_p", 0.3)},
                                  "equations": {"U": spec.get("relax_U", 0.2), "h": spec.get("relax_h", 0.3),
                                                "Ii": 1.0}}}
    else:
        fsol = {
            "solvers": {"rho.*": dict(solver="diagonal"),
                        "p_rgh": dict(solver="GAMG", smoother="GaussSeidel", tolerance=1e-7, relTol=0.01),
                        "p_rghFinal": dict(solver="GAMG", smoother="GaussSeidel", tolerance=1e-7, relTol=0),
                        "(U|h)": dict(solver="PBiCGStab", preconditioner="DILU", tolerance=1e-8, relTol=0.1),
                        "(U|h)Final": dict(solver="PBiCGStab", preconditioner="DILU", tolerance=1e-8, relTol=0),
                        "Ii": dict(solver="GAMG", smoother="symGaussSeidel", tolerance=1e-4, relTol=0,
                                   maxIter=6, nPostSweeps=1)},
            "PIMPLE": dict(momentumPredictor="yes", nCorrectors=2, nNonOrthogonalCorrectors=1, rhoMin=0.02,
                           rhoMax=3.0),
            "relaxationFactors": {"equations": {".*": 1.0}}}
    write(sg / "fvSolution", "dictionary", "fvSolution", fsol)
    # ---------------------------------------------------------------- solids
    init = {"element": T_set, "alumina": 0.5 * (T_set + 300), "carrier": 0.5 * (T_set + 300),
            "coupon": 0.5 * (T_set + 300), "forest": 0.5 * (T_set + 300), "moly": 400.0, "quartz": 300.0,
            "gap": 0.5 * (T_set + 300)}
    if spec.get("T_set_top_C") is not None:     # options-B: the top heater's layer starts at its own set point
        init["element_top"] = spec["T_set_top_C"] + 273.15
    init.update(spec.get("init", {}))
    for r in solids:
        mat = region_mat(spec, r)
        cr = case / "constant" / r
        write(cr / "thermophysicalProperties", "dictionary", "thermophysicalProperties",
              gap_thermo(spec, fits) if r == "gap" else solid_thermo(mat))
        fT = {}
        for pn, b in bds[r].items():
            if "_to_" in pn:
                nbr = pn.split("_to_")[1]
                fT[pn] = {"type": "compressible::turbulentTemperatureRadCoupledMixed", "Tnbr": "T",
                          "qrNbr": "qr" if nbr == FLUID else "none", "qr": "none", "kappaMethod": "solidThermo",
                          "value": f"uniform {init.get(r, 300.0)}"}
            elif pn == "coil":
                fT[pn] = {"type": "externalWallHeatFluxTemperature", "mode": "coefficient",
                          "Ta": f"constant {spec['T_water']}", "h": f"uniform {coil_h:.6g}",
                          "emissivity": P.EPS_OUT.get(mat, 0.3), "kappaMethod": "solidThermo",
                          "value": "uniform 300"}
            elif pn.endswith("_out"):
                fT[pn] = {"type": "externalWallHeatFluxTemperature", "mode": "coefficient",
                          "Ta": f"constant {spec['T_room']}", "h": f"uniform {spec['h_air']}",
                          "emissivity": P.EPS_OUT.get(mat, 0.3), "kappaMethod": "solidThermo",
                          "value": "uniform 300"}
            else:                                           # quartz_cut: adiabatic (run 1)
                fT[pn] = dict(type="zeroGradient")
        z0 = case / "0" / r
        write(z0 / "T", "volScalarField", "T", f"dimensions [0 0 0 1 0 0 0];\ninternalField uniform {init.get(r, 300.0)};\n"
              "boundaryField\n{\n" + fmt(fT, 1) + "}\n")
        write(z0 / "p", "volScalarField", "p", f"dimensions [1 -1 -2 0 0 0 0];\ninternalField uniform {spec['P']};\n"
              "boundaryField\n{\n    \".*\"\n    {\n        type calculated;\n        value uniform 1e5;\n    }\n}\n")
        ss = case / "system" / r
        write(ss / "fvSchemes", "dictionary", "fvSchemes", {
            "ddtSchemes": {"default": "steadyState" if steady else "Euler"},
            "gradSchemes": {"default": "Gauss linear"}, "divSchemes": {"default": "none"},
            "laplacianSchemes": {"default": "Gauss linear limited corrected 0.5"},
            "interpolationSchemes": {"default": "linear"}, "snGradSchemes": {"default": "limited corrected 0.5"}})
        write(ss / "fvSolution", "dictionary", "fvSolution", {
            "solvers": {"h": dict(solver="PCG", preconditioner="DIC", tolerance=1e-9, relTol=0.05),
                        "hFinal": dict(solver="PCG", preconditioner="DIC", tolerance=1e-9, relTol=0)},
            "SIMPLE": dict(nNonOrthogonalCorrectors=1), "PIMPLE": dict(nNonOrthogonalCorrectors=1),
            "relaxationFactors": {"equations": {"h": 0.9 if steady else 1.0}}})
        if r == "element_top":                  # options-B: the top heater, held at its own set point
            if spec.get("T_set_top_C") is None:
                raise SystemExit("the mesh has a top heater: the spec needs T_set_top_C")
            write(cr / "fvOptions", "dictionary", "fvOptions", {
                "heaterSetPoint": {"type": "fixedTemperatureConstraint", "selectionMode": "all", "mode": "uniform",
                                   "temperature": f"constant {spec['T_set_top_C'] + 273.15}"}})
        if r == "element":
            temp = (f"constant {T_set}" if not spec.get("ramp") else
                    "table ((0 %g) (%g %g) (1e6 %g))" % (spec["ramp"]["T0"], spec["ramp"]["t_end"], T_set, T_set))
            write(cr / "fvOptions", "dictionary", "fvOptions", {
                "heaterSetPoint": {"type": "fixedTemperatureConstraint", "selectionMode": "all", "mode": "uniform",
                                   "temperature": temp}})
    return dict(mdot=mdot, fits=fits, coil_h=coil_h)


# ------------------------------------------------------------------------------------------------ run
def splice_init(case: Path, src: Path):
    """Start from another converged case on the same mesh: copy its latest internal fields (T in every region; U,
    p_rgh and p in the gas) into this case's 0/ files, keeping this case's boundary conditions."""
    times = [d for d in src.iterdir() if d.is_dir() and re.fullmatch(r"[0-9.eE+-]+", d.name) and d.name != "0"]
    if not times:
        raise SystemExit(f"{src} has no reconstructed time")
    t = max(times, key=lambda d: float(d.name))
    n = 0
    for reg in (case / "0").iterdir():
        if not reg.is_dir():
            continue
        for fld in ("T", "U", "p_rgh", "p"):
            f_new, f_src = reg / fld, t / reg.name / fld
            if not (f_new.exists() and f_src.exists()):
                continue
            ts = f_src.read_text()
            i = ts.index("internalField")
            j = ts.index("boundaryField", i)
            block = ts[i:j].rstrip() + "\n"
            tn = f_new.read_text()
            a = tn.index("internalField")
            b = tn.index(";", a) + 1
            f_new.write_text(tn[:a] + block + tn[b:])
            n += 1
    return dict(init_from=src.name, time=t.name, fields=n)


def splice_map(case: Path, src: Path, fields=("T", "U", "p_rgh", "p")):
    """Start from a converged case on another mesh of the same geometry (the mesh study): every cell of this case
    takes the latest internal value of the source cell whose center is nearest, region by region (T in every region;
    U, p_rgh and p in the gas), keeping this case's boundary conditions. Cell centers come from writeCellCentres at
    time 0 (static meshes)."""
    from scipy.spatial import cKDTree
    from post import _parse_list
    times = [d for d in src.iterdir() if d.is_dir() and re.fullmatch(r"[0-9.eE+-]+", d.name) and d.name != "0"]
    if not times:
        raise SystemExit(f"{src} has no reconstructed time")
    t = max(times, key=lambda d: float(d.name))
    regs = sorted(d.name for d in (case / "0").iterdir() if d.is_dir() and (src / "0" / d.name).is_dir())
    for c in (case, src):
        need = [r for r in regs if not (c / "0" / r / "C").exists()]
        if need:
            loop = "; ".join(f"postProcess -func writeCellCentres -region {r} -time 0 > log.cc_{r} 2>&1" for r in need)
            docker(c, loop, "log.cc_loop", check=False)

    def centres(c: Path, r: str):
        txt = (c / "0" / r / "C").read_text()
        return _parse_list(txt, txt.index("internalField"), vec=True)

    n, cells = 0, {}
    for r in regs:
        Cn, Cs = centres(case, r), centres(src, r)
        k = cKDTree(Cs).query(Cn)[1]
        cells[r] = [len(Cn), len(Cs)]
        for fld in fields:
            f_new, f_src = case / "0" / r / fld, t / r / fld
            if not (f_new.exists() and f_src.exists()):
                continue
            ts = f_src.read_text()
            i = ts.index("internalField")
            if "nonuniform" not in ts[i: ts.index("\n", i)]:
                continue
            vec = fld == "U"
            v = _parse_list(ts, i, vec=vec)[k]
            if vec:
                body = "\n".join(f"({a:.6g} {b:.6g} {c_:.6g})" for a, b, c_ in v)
                block = f"internalField   nonuniform List<vector> \n{len(v)}\n(\n{body}\n)\n;"
            else:
                body = "\n".join(f"{a:.7g}" for a in v)
                block = f"internalField   nonuniform List<scalar> \n{len(v)}\n(\n{body}\n)\n;"
            tn = f_new.read_text()
            a = tn.index("internalField")
            b = tn.index(";", a) + 1
            f_new.write_text(tn[:a] + block + tn[b:])
            n += 1
    return dict(map_from=src.name, time=t.name, fields=n, cells=cells)


def run(spec: dict, fresh=False, mesh_from: str | None = None):
    case = RUNS / spec["name"]
    if fresh and case.exists():
        shutil.rmtree(case)
    case.mkdir(parents=True, exist_ok=True)
    # a rerun in an old case folder would restart from its last time ("startFrom latestTime"): clear the old
    # results and any old decomposition, keep the mesh
    for d in list(case.iterdir()):
        if d.is_dir() and (d.name.startswith("processor") or d.name == "postProcessing"
                           or (d.name.replace(".", "", 1).isdigit() and float(d.name) > 0)):
            shutil.rmtree(d)
    t0 = time.time()
    if not (case / "mesh_setup.json").exists():
        if mesh_from and (RUNS / mesh_from / "mesh_setup.json").exists():
            src = RUNS / mesh_from
            for r in (src / "constant").iterdir():
                if (r / "polyMesh").is_dir():
                    shutil.copytree(r / "polyMesh", case / "constant" / r.name / "polyMesh", dirs_exist_ok=True)
            shutil.copy(src / "mesh_setup.json", case / "mesh_setup.json")
        else:
            setup_mesh(case, spec["mesh"])
    minfo = json.loads((case / "mesh_setup.json").read_text())
    regions = minfo["regions"]
    w = write_case(case, spec, regions, minfo)
    if spec.get("init_from"):
        spec["_init"] = splice_init(case, RUNS / spec["init_from"])
    elif spec.get("map_from"):
        spec["_init"] = splice_map(case, RUNS / spec["map_from"], tuple(spec.get("map_fields", ("T", "U", "p_rgh", "p"))))
    (case / "spec.json").write_text(json.dumps(spec, indent=1))
    t_set = time.time()
    if NP > 1:
        docker(case, "decomposePar -allRegions -force", "log.decompose")
        app = "chtMultiRegionSimpleFoam" if spec.get("steady", True) else "chtMultiRegionFoam"
        rc = docker(case, f"mpirun --oversubscribe -np {NP} {app} -parallel", "log.solve", check=False)
        if spec.get("steady", True):
            # the last two writes (purgeWrite 2), so post.py can check that the solids' temperatures have settled
            wi = int(spec.get("writeInterval", 500))
            end = int(spec.get("iters", 3000))
            times = ",".join(str(x) for x in (end - wi, end) if x > 0)
            docker(case, f"reconstructPar -allRegions -time '{times}'", "log.reconstruct", check=False)
        else:
            docker(case, "reconstructPar -allRegions -latestTime", "log.reconstruct", check=False)
    else:
        app = "chtMultiRegionSimpleFoam" if spec.get("steady", True) else "chtMultiRegionFoam"
        rc = docker(case, app, "log.solve", check=False)
    t_run = time.time() - t_set
    return case, dict(setup_s=round(t_set - t0, 1), solve_s=round(t_run, 1), returncode=rc, **{"coil_h": w["coil_h"]})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", nargs="?", help="JSON file or inline JSON overriding SPEC")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--mesh-from", default=None, help="reuse the split mesh of another case")
    ap.add_argument("--setup-only", action="store_true")
    a = ap.parse_args()
    spec = dict(SPEC)
    if a.spec:
        spec.update(json.loads(Path(a.spec).read_text()) if Path(a.spec).exists() else json.loads(a.spec))
    if a.setup_only:
        case = RUNS / spec["name"]
        case.mkdir(parents=True, exist_ok=True)
        if not (case / "mesh_setup.json").exists():
            print(setup_mesh(case, spec["mesh"]))
        minfo = json.loads((case / "mesh_setup.json").read_text())
        print(write_case(case, spec, minfo["regions"], minfo)["coil_h"])
        sys.exit(0)
    case, info = run(spec, fresh=a.fresh, mesh_from=a.mesh_from)
    print(json.dumps(info))

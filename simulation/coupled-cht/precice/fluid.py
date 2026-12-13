#!/usr/bin/env python3
"""OpenFOAM side of the preCICE pair: the gas only, with buoyantSimpleFoam and the preCICE adapter.

The gas mesh is the gas region of a split multi-region case (cht/case.py), so its walls match the CalculiX solid
model's coupled faces (both meshes come from the same gmsh geometry). Every gas-to-solid patch becomes one coupling
interface: the adapter writes the CalculiX surface temperatures onto it (fixedValue) and sends back the gas's
conductive flux into the wall, -kappa dT/dn. No radiation here: the gas is transparent, and CalculiX carries the
radiation between the walls.

The gas is quasi-steady on the solids' time scale (it holds about 1.4 J/K against the heater stage's hundreds), so
each coupling window runs a fixed number of SIMPLE iterations from the previous window's flow instead of a
time-accurate gas transient.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cht"))
import props as P  # noqa: E402
from case import fmt, gas_thermo, read_boundary, set_patch_types, write  # noqa: E402


def make_fluid(run: Path, src_case: Path, spec: dict, window: float, n_sub: int, nproc: int = 3,
               write_every: float = 60.0):
    d = run / "fluid"
    if d.exists():
        shutil.rmtree(d)
    (d / "constant").mkdir(parents=True)
    shutil.copytree(src_case / "constant" / "gas" / "polyMesh", d / "constant" / "polyMesh",
                    ignore=shutil.ignore_patterns("sets"))
    bd = read_boundary(d / "constant" / "polyMesh")
    iface = [p for p in bd if p not in ("inlet", "outlet")]
    set_patch_types(d / "constant" / "polyMesh", {p: "wall" for p in iface})
    fits = P.gas_fits(spec["gas"], spec["P"])
    mdot = P.mass_flow(spec["gas"], spec["sccm"])
    c = d / "constant"
    write(c / "thermophysicalProperties", "dictionary", "thermophysicalProperties", gas_thermo(fits))
    write(c / "g", "uniformDimensionedVectorField", "g", "dimensions [0 1 -2 0 0 0 0];\nvalue (0 0 -9.81);\n")
    write(c / "hRef", "uniformDimensionedScalarField", "hRef", "dimensions [0 1 0 0 0 0 0];\nvalue 0;\n")
    write(c / "turbulenceProperties", "dictionary", "turbulenceProperties", dict(simulationType="laminar"))
    write(c / "radiationProperties", "dictionary", "radiationProperties", dict(radiation="off", radiationModel="none"))
    write(c / "fvOptions", "dictionary", "fvOptions", {
        "limitT": {"type": "limitTemperature", "active": "yes", "selectionMode": "all", "min": 285.0,
                   "max": 1440.0}})
    T0, Tin, p0 = spec.get("T_init", 295.15), spec["T_inlet"], spec["P"]
    fT, fU, fp, fprgh = {}, {}, {}, {}
    for pn in bd:
        if pn == "inlet":
            fU[pn] = dict(type="flowRateInletVelocity", massFlowRate=f"constant {mdot:.8g}", rhoInlet=0.5,
                          value="uniform (0 0 0)")
            fT[pn] = dict(type="fixedValue", value=f"uniform {Tin}")
            fprgh[pn] = dict(type="fixedFluxPressure", value=f"uniform {p0}")
        elif pn == "outlet":
            fU[pn] = dict(type="inletOutlet", inletValue="uniform (0 0 0)", value="uniform (0 0 0)")
            Tb = float(spec.get("T_backflow", 315.0))   # exhaust-line gas drawn back in (as cht/case.py)
            fT[pn] = dict(type="inletOutlet", inletValue=f"uniform {Tb}", value=f"uniform {Tb}")
            fprgh[pn] = dict(type="prghPressure", p=f"uniform {p0}", value=f"uniform {p0}")
        else:
            fU[pn] = dict(type="noSlip")
            fT[pn] = dict(type="fixedValue", value=f"uniform {T0}")
            fprgh[pn] = dict(type="fixedFluxPressure", value=f"uniform {p0}")
        fp[pn] = dict(type="calculated", value=f"uniform {p0}")
    z = d / "0"
    write(z / "U", "volVectorField", "U", "dimensions [0 1 -1 0 0 0 0];\ninternalField uniform (0 0 0);\n"
          "boundaryField\n{\n" + fmt(fU, 1) + "}\n")
    write(z / "T", "volScalarField", "T", f"dimensions [0 0 0 1 0 0 0];\ninternalField uniform {T0};\n"
          "boundaryField\n{\n" + fmt(fT, 1) + "}\n")
    for nm, dd in (("p", fp), ("p_rgh", fprgh)):
        write(z / nm, "volScalarField", nm, f"dimensions [1 -1 -2 0 0 0 0];\ninternalField uniform {p0};\n"
              "boundaryField\n{\n" + fmt(dd, 1) + "}\n")
    s = d / "system"
    dt = window / n_sub
    write(s / "controlDict", "dictionary", "controlDict", dict(
        application="buoyantSimpleFoam", startFrom="startTime", startTime=0, stopAt="endTime",
        endTime=spec["t_end"], deltaT=dt, writeControl="runTime", writeInterval=write_every, purgeWrite=0,
        writeFormat="ascii", writePrecision=8, writeCompression="off", timeFormat="general", timePrecision=8,
        runTimeModifiable="false",
        functions={
            "preCICE_Adapter": {"type": "preciceAdapterFunctionObject",
                                "libs": ['"libpreciceAdapterFunctionObject.so"']},
            "wallQ": dict(type="wallHeatFlux", libs=["fieldFunctionObjects"], writeControl="timeStep",
                          writeInterval=n_sub, writeFields="false"),
            "probesGas": dict(type="probes", libs=["sampling"], fields=["T", "U"],
                              probeLocations="((0 0 -0.0085) (0 0 0.02) (0 0 0.06) (-0.03 0 0))",
                              writeControl="timeStep", writeInterval=n_sub),
        }))
    write(s / "fvSchemes", "dictionary", "fvSchemes", {
        "ddtSchemes": {"default": "steadyState"},
        "gradSchemes": {"default": "Gauss linear", "grad(U)": "cellLimited Gauss linear 1",
                        "grad(h)": "cellLimited Gauss linear 1"},
        "divSchemes": {"default": "none", "div(phi,U)": "bounded Gauss linearUpwind grad(U)",
                       "div(phi,h)": "bounded Gauss linearUpwind grad(h)", "div(phi,K)": "bounded Gauss linear",
                       "div(phi,Ekp)": "bounded Gauss linear",
                       "div(((rho*nuEff)*dev2(T(grad(U)))))": "Gauss linear"},
        "laplacianSchemes": {"default": "Gauss linear limited corrected 0.33"},
        "interpolationSchemes": {"default": "linear"},
        "snGradSchemes": {"default": "limited corrected 0.33"}})
    write(s / "fvSolution", "dictionary", "fvSolution", {
        "solvers": {"rho.*": dict(solver="diagonal"),
                    "p_rgh": dict(solver="GAMG", smoother="GaussSeidel", tolerance=1e-7, relTol=0.01),
                    "(U|h)": dict(solver="PBiCGStab", preconditioner="DILU", tolerance=1e-8, relTol=0.1)},
        "SIMPLE": dict(momentumPredictor="yes", nNonOrthogonalCorrectors=0, rhoMin=0.1, rhoMax=1.4,
                       residualControl={}),
        "relaxationFactors": {"fields": {"rho": 1.0, "p_rgh": 0.3}, "equations": {"U": 0.3, "h": 0.5}}})
    write(s / "decomposeParDict", "dictionary", "decomposeParDict", dict(numberOfSubdomains=nproc, method="scotch"))
    write(s / "preciceDict", "dictionary", "preciceDict",
          'preciceConfig "../precice-config.xml";\nparticipant Fluid;\nmodules (CHT);\n'
          "interfaces\n{\n    Interface1\n    {\n        mesh Fluid-Mesh;\n        patches (%s);\n"
          "        locations faceCenters;\n        readData (Temperature);\n        writeData (Heat-Flux);\n"
          "    };\n};\n" % " ".join(iface))
    return dict(interface_patches=iface, mdot_kg_s=mdot, deltaT=dt, n_sub=n_sub)


PRECICE_XML = """<?xml version="1.0" encoding="UTF-8" ?>
<!-- coupled-cht (ping J): OpenFOAM gas (Fluid) and CalculiX solids (Solid), two-way, implicit, every window -->
<precice-configuration>
  <log>
    <sink filter="%Severity% > debug and %Rank% = 0" format="---[precice] %Severity% %Message%" enabled="true" />
  </log>
  <data:scalar name="Temperature" waveform-degree="0" />
  <data:scalar name="Heat-Flux" waveform-degree="0" />
  <mesh name="Fluid-Mesh" dimensions="3">
    <use-data name="Temperature" />
    <use-data name="Heat-Flux" />
  </mesh>
  <mesh name="Solid-Nodes" dimensions="3">
    <use-data name="Temperature" />
  </mesh>
  <mesh name="Solid-Faces" dimensions="3">
    <use-data name="Heat-Flux" />
  </mesh>
  <participant name="Fluid">
    <provide-mesh name="Fluid-Mesh" />
    <receive-mesh name="Solid-Nodes" from="Solid" />
    <read-data name="Temperature" mesh="Fluid-Mesh" />
    <write-data name="Heat-Flux" mesh="Fluid-Mesh" />
    <mapping:{map_T} direction="read" from="Solid-Nodes" to="Fluid-Mesh" constraint="consistent" />
  </participant>
  <participant name="Solid">
    <provide-mesh name="Solid-Nodes" />
    <provide-mesh name="Solid-Faces" />
    <receive-mesh name="Fluid-Mesh" from="Fluid" />
    <write-data name="Temperature" mesh="Solid-Nodes" />
    <read-data name="Heat-Flux" mesh="Solid-Faces" />
    <mapping:{map_q} direction="read" from="Fluid-Mesh" to="Solid-Faces" constraint="consistent" />
  </participant>
  <m2n:sockets acceptor="Fluid" connector="Solid" exchange-directory=".." network="lo" />
  <coupling-scheme:serial-implicit>
    <participants first="Solid" second="Fluid" />
    <time-window-size value="{window}" />
    <max-time value="{t_end}" />
    <max-iterations value="{max_it}" />
    <exchange data="Temperature" mesh="Solid-Nodes" from="Solid" to="Fluid" substeps="false" />
    <exchange data="Heat-Flux" mesh="Fluid-Mesh" from="Fluid" to="Solid" substeps="false" />
    <relative-convergence-measure limit="{tol_T}" data="Temperature" mesh="Solid-Nodes" />
    <relative-convergence-measure limit="{tol_q}" data="Heat-Flux" mesh="Fluid-Mesh" />
    <acceleration:IQN-ILS>
      <data name="Heat-Flux" mesh="Fluid-Mesh" />
      <initial-relaxation value="0.5" />
      <max-used-iterations value="40" />
      <time-windows-reused value="4" />
      <filter type="QR2" limit="1e-3" />
      <preconditioner type="residual-sum" />
    </acceleration:IQN-ILS>
  </coupling-scheme:serial-implicit>
</precice-configuration>
"""


def write_precice(run: Path, window: float, t_end: float, max_it=8, tol_T=2e-4, tol_q=2e-2,
                  map_T="nearest-neighbor", map_q="nearest-neighbor", explicit=False):
    xml = PRECICE_XML
    for k, v in dict(window=window, t_end=t_end, max_it=max_it, tol_T=tol_T, tol_q=tol_q, map_T=map_T,
                     map_q=map_q).items():
        xml = xml.replace("{" + k + "}", str(v))
    if explicit:      # fallback/benchmark: one exchange per window, no iterations
        a, b = xml.index("<coupling-scheme:serial-implicit>"), xml.index("</coupling-scheme:serial-implicit>")
        xml = (xml[:a] + "<coupling-scheme:serial-explicit>\n"
               f'    <participants first="Solid" second="Fluid" />\n    <time-window-size value="{window}" />\n'
               f'    <max-time value="{t_end}" />\n'
               '    <exchange data="Temperature" mesh="Solid-Nodes" from="Solid" to="Fluid" substeps="false" />\n'
               '    <exchange data="Heat-Flux" mesh="Fluid-Mesh" from="Fluid" to="Solid" substeps="false" />\n'
               "  </coupling-scheme:serial-explicit>" + xml[b + len("</coupling-scheme:serial-implicit>"):])
    (run / "precice-config.xml").write_text(xml)


def prerun(run: Path, iters: int = 400, nproc: int = 2):
    """Develop the cold flow before coupling: the same gas case without the adapter (walls at their initial
    temperature, gas entering at T_inlet), run for `iters` SIMPLE iterations, then copy the converged internal fields
    into 0/ so that every coupling window starts from a developed flow instead of a gas at rest."""
    import re
    from case import docker
    d = run / "fluid"
    cd = (d / "system" / "controlDict").read_text()
    pre = re.sub(r"\n\s*preCICE_Adapter\s*\{[^}]*\}", "", cd)
    pre = re.sub(r"endTime\s+[^;]+;", f"endTime {iters};", pre)
    pre = re.sub(r"deltaT\s+[^;]+;", "deltaT 1;", pre)
    pre = re.sub(r"writeInterval\s+[^;]+;", f"writeInterval {iters};", pre)
    (d / "system" / "controlDict.coupled").write_text(cd)
    (d / "system" / "controlDict").write_text(pre)
    if nproc > 1:
        cmd = (f"cd fluid && decomposePar -force > log.predecompose 2>&1 && mpirun --oversubscribe -np {nproc} "
               "buoyantSimpleFoam -parallel > log.prerun 2>&1; reconstructPar -latestTime > log.prereconstruct 2>&1; "
               "rm -rf processor*")
    else:
        cmd = "cd fluid && buoyantSimpleFoam > log.prerun 2>&1"
    rc = docker(run, cmd, "log.prerun_docker", check=False)
    src = d / str(iters)
    n = 0
    for fld in ("U", "p", "p_rgh", "T"):
        fs, fn = src / fld, d / "0" / fld
        if fs.exists():
            ts = fs.read_text()
            i, j = ts.index("internalField"), ts.index("boundaryField")
            tn = fn.read_text()
            a = tn.index("internalField")
            b = tn.index(";", a) + 1
            fn.write_text(tn[:a] + ts[i:j].rstrip() + "\n" + tn[b:])
            n += 1
    import shutil
    for t in d.iterdir():
        if t.is_dir() and re.fullmatch(r"[0-9.eE+-]+", t.name) and t.name != "0":
            shutil.rmtree(t)
    shutil.rmtree(d / "postProcessing", ignore_errors=True)
    (d / "system" / "controlDict").write_text(cd)
    log = (d / "log.prerun").read_text() if (d / "log.prerun").exists() else ""
    last = [ln for ln in log.splitlines() if "Solving for p_rgh" in ln][-1:] 
    return dict(returncode=rc, fields=n, iters=iters, last_p_rgh=last)

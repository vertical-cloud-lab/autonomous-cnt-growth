"""Preheat tube, conjugate heat transfer in OpenFOAM 14 (foamMultiRun: gas = fluid, quartz = solid), axisymmetric.

The gas path from the inlet cap (x = -782 mm) to the tube outlet in the cell (x = -32 mm), with the 2.25 mm fused
quartz wall as its own region, so axial conduction in the quartz and the gas, the wall's resistance, and the loss of
heat outside the furnace are all solved, not assumed. Geometry: ../geometry.py (from the growth CAD model).

Boundary conditions on the quartz outer surface, by zone (sources and brackets in ../README.md, section 4):
  furnace (cap, liner and heated zone, x = -638.6 to -308.6): the furnace wall profile (fixed temperature), shape
      from furnace_profile() (MTI: 200 mm heated, 60 mm within +-2 C at 600 C);
  air outside the furnace: natural convection h = 10 W/m2/K and radiation (emissivity 0.80) to a 25 C room;
  KF coupling (O-ring seal) and centering ring: contact with the coupling bore, h = 100 W/m2/K to 30 C metal;
  CF-to-KF40 adapter bore: conduction across the 4.45 mm gas annulus, h = 18 W/m2/K, and radiation (effective
      emissivity 0.34) to 30 C stainless;
  inside the cell arm: h = 10 W/m2/K and radiation (emissivity 0.80) to 40 C (water-cooled walls, warm gas).
Gas: laminar, steady, perfect gas with Cp, mu and k fitted to Cantera 3.2 (gri30, mixture-averaged) for the recipe;
frozen composition; no gravity (gravity is across the axis of this horizontal tube; tube3d.py checks buoyancy in 3D).

Usage: python tube_cht.py --case byuA --q 1200 --tset 750 [--mesh medium] [--work /tmp/cfd-runs/tube] [--g100 0.85]
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import time
from pathlib import Path

import cantera as ct
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "scripts"))
import foamcase as F  # noqa: E402
import geometry as G  # noqa: E402

WEDGE_DEG = 5.0
T_ROOM = 298.15
T_STD, P_STD, P_ATM = 273.15, 101325.0, 101325.0
COMPOSITIONS = {
    "byuA": {"H2": 500.0, "C2H4": 700.0},
    "byuB": {"H2": 193.0, "C2H4": 129.0},
    "infil": {"AR": 199.5, "C2H4": 189.9},
    "mit": {"H2": 302.0, "C2H4": 121.0, "AR": 175.0},
}
MESHES = {  # (axial cell size mm, gas radial cells, quartz radial cells)
    "coarse": (2.0, 10, 3),
    "medium": (1.0, 20, 5),
    "fine": (0.5, 40, 10),
}
QUARTZ = {"rho": 2200.0, "Cv": 1000.0, "kappa": 1.6}   # fused silica: k 1.4 (300 K) to 1.9 (1000 K); 1.6 used
EXT = {  # outer-surface condition per zone group: (h W/m2/K, Ta K, emissivity)
    "ext_inlet_air": (10.0, 298.15, 0.80),
    "ext_outlet_air": (10.0, 298.15, 0.80),
    "ext_coupling": (100.0, 303.15, 0.0),
    "ext_adapter": (18.0, 303.15, 0.34),
    "ext_cell": (10.0, 313.15, 0.80),
}
ZONE_PATCH = {"inlet_air": "ext_inlet_air", "furnace_cap_in": "ext_furnace", "furnace_liner_in": "ext_furnace",
              "furnace_heated": "ext_furnace", "furnace_liner_out": "ext_furnace", "furnace_cap_out": "ext_furnace",
              "outlet_air": "ext_outlet_air", "kf_coupling": "ext_coupling", "kf_gap": "ext_coupling",
              "cf_adapter": "ext_adapter", "cell_arm": "ext_cell"}


CHART = HERE.parent / "literature" / "mti_profile_digitized.csv"


def chart_g():
    """MTI's OTF-1200X-S chart (600 C curve, digitized in ../literature/), as the fraction of the rise above 25 C,
    averaged over +x and -x: |x| in mm (0 to 95) and g."""
    rows = [l.split(",") for l in CHART.read_text().splitlines()[1:] if l.strip()]
    pts = [(abs(float(r[0])), (float(r[1]) - 25.0) / (float(r[2]) - 25.0)) for r in rows if float(r[2]) == 600.0]
    xs = sorted({x for x, _ in pts})
    gs = [float(np.mean([g for x, g in pts if x == xx])) for xx in xs]
    gs = [g / max(gs) for g in gs]          # plateau = set point (the furnace controls on its own thermocouple)
    return np.array([0.0] + xs), np.array([gs[0]] + gs)


def furnace_profile(xi_mm, t_set: float, g100: float = 0.85, t_end: float = T_ROOM, shape: str = "chart",
                    g_cap: float = 0.5):
    """Quartz outer-wall temperature in the furnace against distance from the heated-zone center (K).

    'chart' (baseline): MTI's chart inside +-95 mm, scaled as a fraction of the rise; beyond it, a linear fall to
        g_cap of the rise at the end-cap face (+-165 mm), which no source gives (bracketed with 0.3 and 0.7);
    'gauss' (steeper bracket): flat over the 60 mm uniform zone MTI quotes, then exp(-((|xi|-30)/Ld)^2) with g100 of
        the rise left at +-100 mm."""
    a = np.abs(np.asarray(xi_mm, float))
    if shape == "gauss":
        ld = (G.HEATED_HALF - G.UNIFORM_HALF) / math.sqrt(-math.log(g100))
        g = np.where(a <= G.UNIFORM_HALF, 1.0, np.exp(-((a - G.UNIFORM_HALF) / ld) ** 2))
    else:
        xc, gc = chart_g()
        g = np.interp(a, xc, gc)
        beyond = a > xc[-1]
        g = np.where(beyond, gc[-1] + (g_cap - gc[-1]) * (a - xc[-1]) / (G.CAP_HALF - xc[-1]), g)
    return t_end + (t_set - t_end) * g


# ------------------------------------------------------------------ properties
def fit_properties(sccm: dict, deg: int = 6) -> dict:
    gas = ct.Solution("gri30.yaml", transport_model="mixture-averaged")
    tot = sum(sccm.values())
    X = {k: v / tot for k, v in sccm.items()}
    T = np.linspace(280.0, 1450.0, 118)
    cp, mu, k = [], [], []
    for t in T:
        gas.TPX = t, P_ATM, X
        cp.append(gas.cp_mass); mu.append(gas.viscosity); k.append(gas.thermal_conductivity)
    out = {"X": X, "W": gas.mean_molecular_weight}
    for name, y in (("Cp", cp), ("mu", mu), ("kappa", k)):
        y = np.array(y)
        c = np.polynomial.polynomial.polyfit(T, y, deg)
        err = np.max(np.abs(np.polynomial.polynomial.polyval(T, c) / y - 1))
        out[name] = list(c) + [0.0] * (8 - len(c))
        out[name + "_maxrelerr"] = float(err)
    gas.TPX = T_STD, P_STD, X
    out["rho_std"] = gas.density
    return out


# ------------------------------------------------------------------ mesh
def block_mesh(case: Path, mesh: str) -> list:
    dx, nrg, nrq = MESHES[mesh]
    a = math.radians(WEDGE_DEG / 2)
    ri, ro = G.TUBE_ID / 2e3, G.TUBE_OD / 2e3
    zones = G.zones()
    xs = [zones[0][1]] + [z[2] for z in zones]
    verts, idx = [], {}
    for k, x in enumerate(xs):
        xm = x * 1e-3
        for name, (y, z) in {"A": (0.0, 0.0), "Gp": (ri * math.cos(a), ri * math.sin(a)),
                             "Gm": (ri * math.cos(a), -ri * math.sin(a)), "Op": (ro * math.cos(a), ro * math.sin(a)),
                             "Om": (ro * math.cos(a), -ro * math.sin(a))}.items():
            idx[(name, k)] = len(verts)
            verts.append((xm, y, z))
    blocks, bnd = [], {"inlet": [], "outlet": [], "front": [], "back": [], "axis": [], "quartz_ends": []}
    for p in set(ZONE_PATCH.values()):
        bnd[p] = []
    for k, (zname, x0, x1) in enumerate(zones):
        nx = max(2, int(math.ceil((x1 - x0) / dx - 1e-9)))
        A0, A1 = idx[("A", k)], idx[("A", k + 1)]
        Gp0, Gp1, Gm0, Gm1 = idx[("Gp", k)], idx[("Gp", k + 1)], idx[("Gm", k)], idx[("Gm", k + 1)]
        Op0, Op1, Om0, Om1 = idx[("Op", k)], idx[("Op", k + 1)], idx[("Om", k)], idx[("Om", k + 1)]
        blocks.append(f"hex ({A0} {A1} {Gm1} {Gm0} {A0} {A1} {Gp1} {Gp0}) gas ({nx} {nrg} 1) simpleGrading (1 0.5 1)")
        blocks.append(f"hex ({Gm0} {Gm1} {Om1} {Om0} {Gp0} {Gp1} {Op1} {Op0}) quartz ({nx} {nrq} 1) simpleGrading (1 1 1)")
        bnd["front"] += [f"({A0} {A1} {Gp1} {Gp0})", f"({Gp0} {Gp1} {Op1} {Op0})"]
        bnd["back"] += [f"({A0} {Gm0} {Gm1} {A1})", f"({Gm0} {Om0} {Om1} {Gm1})"]
        bnd["axis"].append(f"({A0} {A1} {A1} {A0})")
        bnd[ZONE_PATCH[zname]].append(f"({Op0} {Op1} {Om1} {Om0})")
        if k == 0:
            bnd["inlet"].append(f"({A0} {Gp0} {Gm0} {A0})")
            bnd["quartz_ends"].append(f"({Gp0} {Op0} {Om0} {Gm0})")
        if k == len(zones) - 1:
            bnd["outlet"].append(f"({A1} {Gm1} {Gp1} {A1})")
            bnd["quartz_ends"].append(f"({Gm1} {Om1} {Op1} {Gp1})")
    types = {"inlet": "patch", "outlet": "patch", "front": "wedge", "back": "wedge", "axis": "empty",
             "quartz_ends": "wall"}
    body = "convertToMeters 1;\n\nvertices\n(\n" + "\n".join(f"    ({x:.9g} {y:.9g} {z:.9g})" for x, y, z in verts)
    body += "\n);\n\nblocks\n(\n" + "\n".join("    " + b for b in blocks) + "\n);\n\nboundary\n(\n"
    for name, faces in bnd.items():
        body += f"    {name}\n    {{\n        type {types.get(name, 'wall')};\n        faces\n        (\n"
        body += "".join(f"            {f}\n" for f in faces) + "        );\n    }\n"
    body += ");\n"
    F.write(case, "system/blockMeshDict", body)
    return zones


# ------------------------------------------------------------------ dictionaries
def write_dicts(case: Path, props: dict, n_iter: int, age: bool = True) -> None:
    F.write(case, "system/controlDict", f"""regionSolvers
{{
    gas     fluid;
    quartz  solid;
}}
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         {n_iter};
deltaT          1;
writeControl    timeStep;
writeInterval   {n_iter};
purgeWrite      1;
writeFormat     ascii;
writePrecision  10;
writeCompression off;
timeFormat      general;
timePrecision   6;
runTimeModifiable false;
functions
{{
{'''    age
    {
        type            age;
        libs            ("libsolverFunctionObjects.so");
        region          gas;
        diffusion       true;
        nCorrectors     5;
        tolerance       1e-8;
        executeControl  writeTime;
        writeControl    writeTime;
    }''' if age else ''}
    outletT
    {{
        type            surfaceFieldValue;
        libs            ("libfieldFunctionObjects.so");
        region          gas;
        select          patch;
        patch           outlet;
        operation       sum;
        weightField     phi;
        fields          (T);
        writeControl    timeStep;
        writeInterval   10;
        log             false;
        writeFields     false;
    }}
    massFlow
    {{
        type            surfaceFieldValue;
        libs            ("libfieldFunctionObjects.so");
        region          gas;
        select          patch;
        patch           outlet;
        operation       sum;
        fields          (phi);
        writeControl    timeStep;
        writeInterval   10;
        log             false;
        writeFields     false;
    }}
}}
""")
    F.write(case, "system/fvSolution", "PIMPLE\n{\n    nOuterCorrectors 1;\n}\n")
    cp = " ".join(f"{c:.12g}" for c in props["Cp"])
    mu = " ".join(f"{c:.12g}" for c in props["mu"])
    ka = " ".join(f"{c:.12g}" for c in props["kappa"])
    F.write(case, "constant/gas/physicalProperties", f"""thermoType
{{
    type            heRhoThermo;
    mixture         pureMixture;
    transport       polynomial;
    thermo          hPolynomial;
    equationOfState perfectGas;
    specie          specie;
    energy          sensibleEnthalpy;
}}
mixture
{{
    specie {{ molWeight {props['W']:.8g}; }}
    thermodynamics {{ Hf 0; Sf 0; CpCoeffs<8> ({cp}); }}
    transport {{ muCoeffs<8> ({mu}); kappaCoeffs<8> ({ka}); }}
}}
""")
    F.write(case, "constant/gas/momentumTransport", {"simulationType": "laminar"})
    F.write(case, "constant/gas/g", "dimensions      [acceleration];\nvalue           (0 0 0);\n",
            cls="uniformDimensionedVectorField")
    F.write(case, "constant/quartz/physicalProperties", f"""thermoType
{{
    type            heSolidThermo;
    mixture         pureMixture;
    transport       constIsoSolid;
    thermo          eConst;
    equationOfState rhoConst;
    specie          specie;
    energy          sensibleInternalEnergy;
}}
mixture
{{
    specie {{ molWeight 60.08; }}
    equationOfState {{ rho {QUARTZ['rho']}; }}
    transport {{ kappa {QUARTZ['kappa']}; }}
    thermodynamics {{ Hf 0; Cv {QUARTZ['Cv']}; }}
}}
""")
    F.write(case, "system/gas/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes
{
    default none;
    div(phi,U) bounded Gauss linearUpwind grad(U);
    div(phi,h) bounded Gauss linearUpwind grad(h);
    div(phi,K) bounded Gauss linear;
    div(phi,(p|rho)) bounded Gauss linear;
    div(phi,age) bounded Gauss linearUpwind grad(age);
    div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
    F.write(case, "system/gas/fvSolution", """solvers
{
    rho { solver diagonal; }
    p_rgh { solver GAMG; smoother DICGaussSeidel; tolerance 1e-9; relTol 0.05; maxIter 50; }
    "(U|h)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-11; relTol 0.05; }
    age { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0; }
}
PIMPLE
{
    momentumPredictor yes;
    nNonOrthogonalCorrectors 0;
    residualControl { p_rgh 1e-6; U 1e-8; h 1e-10; }
}
relaxationFactors
{
    fields { rho 1; p_rgh 0.5; }
    equations { U 0.6; h 0.8; }
}
""")
    F.write(case, "system/quartz/fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; }
divSchemes { default none; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
""")
    F.write(case, "system/quartz/fvSolution", """solvers
{
    "e.*" { solver GAMG; smoother symGaussSeidel; tolerance 1e-11; relTol 0.05; }
}
PIMPLE { nNonOrthogonalCorrectors 0; residualControl { e 1e-11; } }
relaxationFactors { equations { e 1; } }
""")


def write_fields(case: Path, props: dict, q_sccm: float, t_set: float, g100: float, shape: str,
                 g_cap: float = 0.5) -> dict:
    (case / "0" / "quartz").mkdir(parents=True, exist_ok=True)
    (case / "0" / "gas").mkdir(parents=True, exist_ok=True)
    F.run(case, "postProcess -func writeCellCentres -region quartz -time 0", log="Cq")
    F.run(case, "postProcess -func writeCellCentres -region gas -time 0", log="Cg")
    cf = F.read_patch_vector_centres(case / "0" / "quartz" / "C", "ext_furnace")
    tf = furnace_profile(cf[:, 0] * 1e3 - G.X_FURNACE_C, t_set, g100=g100, shape=shape, g_cap=g_cap)
    mdot = q_sccm * 1e-6 / 60.0 * props["rho_std"]
    mdot_w = mdot * WEDGE_DEG / 360.0
    w, e = {"type": "wedge"}, {"type": "empty"}
    gas_ext = {"front": w, "back": w, "axis": e}
    T0 = f"uniform {T_ROOM}"
    F.field(case, "0/gas/U", "volVectorField", "[velocity]", "uniform (0.05 0 0)", {
        "inlet": {"type": "flowRateInletVelocity", "massFlowRate": f"constant {mdot_w:.10g}", "profile": "laminarBL",
                  "value": "uniform (0 0 0)"},
        "outlet": {"type": "pressureInletOutletVelocity", "value": "uniform (0 0 0)"},
        "gas_to_quartz": {"type": "noSlip"}, **gas_ext})
    F.field(case, "0/gas/T", "volScalarField", "[temperature]", T0, {
        "inlet": {"type": "fixedValue", "value": T0},
        "outlet": {"type": "inletOutlet", "inletValue": T0, "value": T0},
        "gas_to_quartz": {"type": "coupledTemperature", "value": T0}, **gas_ext})
    for f in ("p", "p_rgh"):
        F.field(case, f"0/gas/{f}", "volScalarField", "[pressure]", f"uniform {P_ATM}", {
            "inlet": {"type": "calculated" if f == "p" else "fixedFluxPressure", "value": f"uniform {P_ATM}"},
            "outlet": {"type": "calculated" if f == "p" else "fixedValue", "value": f"uniform {P_ATM}"},
            "gas_to_quartz": {"type": "calculated" if f == "p" else "fixedFluxPressure", "value": f"uniform {P_ATM}"},
            **gas_ext})
    qb = {"front": w, "back": w, "quartz_to_gas": {"type": "coupledTemperature", "value": T0},
          "quartz_ends": {"type": "zeroGradient"},
          "ext_furnace": {"type": "fixedValue", "value": F.nonuniform_scalar(tf)}}
    for pn, (h, ta, eps) in EXT.items():
        qb[pn] = {"type": "externalTemperature", "h": f"uniform {h}", "Ta": f"constant {ta}", "emissivity": eps,
                  "value": T0}
    F.field(case, "0/quartz/T", "volScalarField", "[temperature]", T0, qb)
    return {"mdot_kg_s": mdot, "mdot_wedge_kg_s": mdot_w}


# ------------------------------------------------------------------ post-processing
def load_gas(case: Path):
    t = F.latest_time(case)
    C = F.read_internal_vector(case / "0" / "gas" / "C")
    T = F.read_internal_scalar(case / t / "gas" / "T")
    U = F.read_internal_vector(case / t / "gas" / "U")
    age = None
    if (case / t / "gas" / "age").exists():
        age = F.read_internal_scalar(case / t / "gas" / "age")
    p = F.read_internal_scalar(case / t / "gas" / "p")
    x = np.round(C[:, 0], 9); r = np.sqrt(C[:, 1] ** 2 + C[:, 2] ** 2)
    xs = np.unique(x); rs = np.unique(np.round(r, 9))
    ix = np.searchsorted(xs, x); ir = np.searchsorted(rs, np.round(r, 9))
    shp = (len(xs), len(rs))
    def grid(v):
        a = np.full(shp, np.nan); a[ix, ir] = v; return a
    # radial velocity: project (Uy, Uz) on the radial direction
    ur = (U[:, 1] * C[:, 1] + U[:, 2] * C[:, 2]) / np.maximum(r, 1e-30)
    out = {"x": xs, "r": rs, "T": grid(T), "ux": grid(U[:, 0]), "ur": grid(ur), "p": grid(p if np.ndim(p) else
                                                                                      np.full(len(T), p))}
    if age is not None:
        out["age"] = grid(age)
    tq = F.read_internal_scalar(case / t / "quartz" / "T")
    Cq = F.read_internal_vector(case / "0" / "quartz" / "C")
    xq = np.round(Cq[:, 0], 9); rq = np.sqrt(Cq[:, 1] ** 2 + Cq[:, 2] ** 2)
    xqs = np.unique(xq); rqs = np.unique(np.round(rq, 9))
    aq = np.full((len(xqs), len(rqs)), np.nan)
    aq[np.searchsorted(xqs, xq), np.searchsorted(rqs, np.round(rq, 9))] = tq
    out["xq"], out["rq"], out["Tq"] = xqs, rqs, aq
    out["time"] = t
    return out


def profiles(d: dict, props: dict, gas_W: float) -> dict:
    """Centerline, bulk (mixing-cup), wall and quartz-outer temperatures; centerline and mean velocity; mean age."""
    x, r, T, ux = d["x"], d["r"], d["T"], d["ux"]
    rho = P_ATM * gas_W * 1e-3 / (8.314462618 * T)
    # annular cell areas (per radian) from the radial cell centres: faces midway
    rf = np.r_[0.0, 0.5 * (r[1:] + r[:-1]), G.TUBE_ID / 2e3]
    dA = 0.5 * (rf[1:] ** 2 - rf[:-1] ** 2)
    cp = np.polynomial.polynomial.polyval(T, np.array(props["Cp"]))
    mflux = rho * ux * dA
    tb = np.sum(mflux * cp * T, axis=1) / np.sum(mflux * cp, axis=1)
    rhob = P_ATM * gas_W * 1e-3 / (8.314462618 * tb)
    um = np.sum(mflux, axis=1) / (rhob * np.sum(dA))
    out = {"x_mm": x * 1e3, "T_centerline_K": T[:, 0], "T_bulk_K": tb, "T_gas_wall_cell_K": T[:, -1],
           "u_centerline_m_s": ux[:, 0], "u_mean_m_s": um,
           "T_quartz_inner_K": d["Tq"][:, 0], "T_quartz_outer_K": d["Tq"][:, -1]}
    if "age" in d:
        out["age_bulk_s"] = np.sum(mflux * d["age"], axis=1) / np.sum(mflux, axis=1)
        out["age_centerline_s"] = d["age"][:, 0]
    out["t_bulk_s"] = np.r_[0.0, np.cumsum(np.diff(x) / (0.5 * (um[1:] + um[:-1])))]
    out["t_centerline_s"] = np.r_[0.0, np.cumsum(np.diff(x) / (0.5 * (ux[1:, 0] + ux[:-1, 0])))]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", default="byuA")
    ap.add_argument("--q", type=float, default=1200.0)
    ap.add_argument("--tset", type=float, default=750.0)
    ap.add_argument("--mesh", default="medium")
    ap.add_argument("--g100", type=float, default=0.85)
    ap.add_argument("--shape", default="chart")
    ap.add_argument("--gcap", type=float, default=0.5)
    ap.add_argument("--iters", type=int, default=6000)
    ap.add_argument("--work", default="/tmp/cfd-runs/tube")
    ap.add_argument("--tag", default="")
    ap.add_argument("--out", default=str(HERE / "out"))
    args = ap.parse_args()
    name = f"{args.case}-{args.q:g}sccm-{args.tset:g}C-{args.mesh}" + (f"-{args.tag}" if args.tag else "")
    case = Path(args.work) / name
    if case.exists():
        shutil.rmtree(case)
    case.mkdir(parents=True)
    props = fit_properties(COMPOSITIONS[args.case])
    t0 = time.time()
    block_mesh(case, args.mesh)
    write_dicts(case, props, args.iters)
    F.run(case, "blockMesh")
    F.run(case, "splitMeshRegions -cellZones all -overwrite", log="split")
    meta = write_fields(case, props, args.q, args.tset + 273.15, args.g100, args.shape, args.gcap)
    F.run(case, "foamMultiRun", log="foamMultiRun", timeout=5400)
    d = load_gas(case)
    pr = profiles(d, props, props["W"])
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(case / "fields.npz", **{k: v for k, v in d.items() if isinstance(v, np.ndarray)})
    keys = list(pr.keys())
    with open(out / f"profile_{name}.csv", "w") as f:
        f.write(",".join(keys) + "\n")
        for i in range(len(pr["x_mm"])):
            f.write(",".join(f"{pr[k][i]:.6g}" for k in keys) + "\n")
    log = (case / "log.foamMultiRun").read_text()
    import re as _re
    n_it = len(_re.findall(r"^\s*Time = ", log, flags=_re.M))
    rec = {"name": name, "case": args.case, "q_sccm": args.q, "t_set_C": args.tset, "mesh": args.mesh,
           "g100": args.g100, "shape": args.shape, "g_cap": args.gcap, "cells_gas": int(np.isfinite(d["T"]).sum()), "iterations": n_it,
           "wall_s": time.time() - t0, "props": {k: v for k, v in props.items() if k not in ("Cp", "mu", "kappa")},
           **meta, "T_bulk_outlet_K": float(pr["T_bulk_K"][-1]), "T_bulk_max_K": float(np.max(pr["T_bulk_K"]))}
    (out / f"run_{name}.json").write_text(json.dumps(rec, indent=1, default=float))
    print(json.dumps(rec, default=float)[:600])


if __name__ == "__main__":
    main()

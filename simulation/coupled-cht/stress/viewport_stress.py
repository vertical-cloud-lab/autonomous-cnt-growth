#!/usr/bin/env python3
"""Copied from simulation/thermal-fea/stress/viewport_stress.py (run 1 of the simulation wave, branch
claude/simulation-wave, commit f041611) for the coupled model. Changes, all marked "coupled-cht": the temperature
field comes from this folder's CalculiX solid model (precice/solid.py: the two-way run's solid.frd, or a field mapped
one way from the OpenFOAM CHT case by stress/oneway_map.py) instead of run 1's cell mesh; paths point here
(mesh/geometry.py is run 1's geometry, same frame; precice/ccx.py is run 1's ccx.py, unchanged); output goes to
out/stress/. Everything else (the VPZL-450 viewport models, materials, mapping, boundary conditions, checks) is
run 1's. Usage here:

    python stress/viewport_stress.py --frd <runs>/<run>/solid/solid.frd [--time 900] --mounts sleeve,free --levels "sleeve=1;free=1"
    python stress/viewport_stress.py --field out/stress/fields/<case>_oneway.npz --mesh <runs>/<run>/solid/all.msh ...

Run 1's original docstring follows.
Thermoelastic stress in the DN63CF zero-length viewport (Lesker VPZL-450: a Kodial (Corning 7056) disc sealed into
a Kovar sleeve that is welded into a 304L CF flange), from a temperature field of the cell's thermal model (run 1).
Answers: how large is the glass's peak tensile stress against a long-term allowable, and does the window need a shield?

Rerun from the repository root (system python3 with gmsh 4.14, numpy, scipy; CalculiX 2.21 `ccx` on PATH):

    python3 simulation/thermal-fea/stress/viewport_stress.py --field simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare_T.npz

A frame of a transient case (the NDTEMP block of the .frd nearest the given time, s; the last frame without --time):

    python3 simulation/thermal-fea/stress/viewport_stress.py --frd simulation/thermal-fea/out/cell/coarse/heatup_950_dt20.frd --time 600

Writes out/stress/<field>.json, the CalculiX jobs in out/stress/<field>/ (.inp, .frd and the nodal stresses as .npz are
gitignored; the large .dat is deleted after it is read) and regenerates out/stress/README-viewport.md from every JSON.

Mounts (how the glass is held), each a conformal gmsh/OCC model of quadratic tets (C3D10, straight-sided):
  annulus  the thermal model's simplified shape (cell/geometry.py): glass, a 1.0 mm Kovar annulus from the glass rim to
           the 70.127 mm bore at the glass's vacuum face, and the flange ring. Radially this annulus is a stiff plate, so
           the 304L flange's expansion (CTE about 3x the glass's) is pushed into the glass rim: an upper bound.
  sleeve   the real VPZL-450 Kovar profile from the library reconstruction (cad/library/kurt-j-lesker/VPZL-450/build.py,
           dimensions read from Lesker's own model): lip 0.508 mm over the glass's vacuum-side edge, bend, 0.49 mm neck,
           0.508 mm shoulder and a 1.067 mm sleeve hanging in the air-side bore, welded at its air-side end. Radially
           compliant, as the real part is designed to be. Modeling changes are listed in GEOMETRY_NOTES.
  free     the glass alone on a statically determinate support (3-2-1): the stress of its own temperature field only,
           which the analytic thin-disc checks describe.

Glass mesh: at least 4 elements through the 3.632 mm thickness at tens of thousands of nodes needs flat elements, so each
model is built and meshed with the glass's thickness band (and everything at those heights) stretched STRETCH times in y,
split at the glass's two face planes, and the nodes mapped back (a piecewise linear map in y; no element straddles a kink).
Elements through the thickness are measured on the final mesh as the glass thickness over each tet's own height (5th
percentile and median, in the bulk and in the rim band); level 1 is the coarse reference (p5 about 3.8).

Temperature: interpolated from the cell's coarse-mesh nodes of VP_GLASS (glass), VP_KOVAR (+ VP_FLANGE for the sleeve,
which lies in the thermal model's flange) and VP_FLANGE (flange, weld) with scipy's LinearNDInterpolator, one part at a
time; outside a part's hull (the coarse mesh's faceted surfaces) a radial linear extrapolation from points 0.3 and 0.6
mm toward the glass axis, then the nearest node. Stress-free at 295.15 K (*INITIAL CONDITIONS). Boundary conditions
(annulus, sleeve): the flange's mating face (y = C, seated on the cross's flange) fixed in y only; one face node on +x
fixed in x and z and the node opposite it (-x) fixed in z, which removes the in-plane rigid motion without stopping the
flange's radial expansion. Bolts clamp the flange, but the cross's flange next to it is at a similar temperature (both
304, 40-45 C here), so it is taken as free to expand radially (frictionless). Stresses: CalculiX's integration-point
values (*EL PRINT) extrapolated to the nodes element by element and averaged over each part separately (the .frd
averages across glass and Kovar at the seal); checked against the .frd at nodes inside the glass.

Sanity case: uniform 100 C on every part (stress-free in a free body; only the CTE mismatch of Kovar and glass against
304L may load the parts). The glass rim's and flange OD's radial expansion are compared with free expansion after a
least-squares fit removes the rigid motion the supports allow. The analytic checks use the mapped mid-plane and
thickness-mean radial profile.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

import gmsh
import numpy as np
import scipy
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent                # simulation/coupled-cht/stress
ROOT = HERE.parent                                     # simulation/coupled-cht
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "mesh"))                 # coupled-cht: run 1's geometry.py (same frame)
sys.path.insert(0, str(ROOT / "precice"))              # coupled-cht: run 1's ccx.py, unchanged
import ccx  # noqa: E402
import geometry as G  # noqa: E402

OUT = ROOT / "out" / "stress"
T_REF = 295.15            # K, stress-free (assembly) temperature = the thermal model's room (run.py T_ROOM)
T_SANITY = 373.15         # K, uniform 100 C sanity case
IN = 25.4
Y_VAC = G.C + G.VP_GLASS_Z0        # glass vacuum face (cell frame, mm)
Y_AIR = Y_VAC + G.VP_GLASS_T       # glass air face
Y_MID = 0.5 * (Y_VAC + Y_AIR)
R_G = G.VP_GLASS_R
STRETCH = 6.0             # meshing stretch of the glass's thickness band (elements 6x flatter there)

# --------------------------------------------------------------------------------------------------------- materials
# Linear elastic, isotropic, room-temperature moduli (the parts stay below 100 C here except in the sanity case).
# CTE: secant (mean) tables from their data reference temperature, re-referred to T_REF in secant_to_ref() so that
# CalculiX's *EXPANSION, ZERO=T_REF gives zero thermal strain at the initial temperature whatever its convention.
LIT = "simulation/thermal-fea/literature/properties.yaml"
MATERIALS = {
    "KODIAL": dict(
        E=64.0e9, nu=0.21, cte_const=5.15e-6,
        sources=dict(
            E=f"{LIT} kodial_glass youngs_modulus: 64 GPa, SCHOTT 8250 sheet (schott8250_ds); Corning 7056 gives 62.8-63.4",
            nu=f"{LIT} kodial_glass poisson_ratio: 0.21 (SCHOTT 8250 and Corning 7056 sheets)",
            cte=f"{LIT} kodial_glass cte_mean_corning7056: 5.15e-6/K mean 0-300 C (Kodial = 7056 per Lesker); "
                "SCHOTT 8250 gives 5.0e-6. Constant: the glass stays below 100 C",
            note="alpha*E = 0.330 MPa/K; the SCHOTT 8250 pair (5.0e-6, 64 GPa) gives 0.320 and Corning's own E 0.323, "
                 "so the glass's thermal stresses carry about -3 % of material spread")),
    "KOVAR": dict(
        E=137.9e9, nu=0.317, cte_ref=298.15,
        cte=[(373.15, 5.85e-6), (473.15, 5.20e-6), (573.15, 5.13e-6), (673.15, 5.06e-6), (773.15, 6.14e-6)],
        sources=dict(
            E=f"{LIT} kovar youngs_modulus: 137.9 GPa (carpenter_kovar_ds)",
            nu="0.317: not in properties.yaml and not in the Carpenter, Special Metals (NILO K) or Ulbrich sheets "
               "(checked 2026-12-11); distributor value 'Poissons Ratio 0.317' with E 138 and G 51.7 GPa (Alloys "
               "International Kovar sheet, https://alloysintl.com/?p=6562, seen in search results only; the page did "
               "not render for a plain fetch). Low confidence; G = E/2(1+nu) = 52.4 GPa agrees within 1.4 %. The glass "
               "stress is insensitive to it",
            cte=f"{LIT} kovar cte_mean_from_25C_carpenter (carpenter_kovar_ds, mean from 25 C, annealed); points to "
                "500 C, enough here (strongly nonlinear only above about 400 C)")),
    "SS304L": dict(
        E=193.0e9, nu=0.30, cte_ref=293.15,
        cte=[(373.15, 16.7e-6), (473.15, 17.2e-6), (573.15, 17.7e-6), (673.15, 18.1e-6), (773.15, 18.4e-6)],
        sources=dict(
            E=f"{LIT} ss304 E_clf2021: 193 GPa (clf2021ss304, Cleveland-Cliffs 304/304L bulletin)",
            nu="0.30: SCI P413 Design Manual for Structural Stainless Steel, 4th ed. (2017), p. 23: 'A value of 0,3 can "
               "be taken for Poisson's ratio' (sci2017designmanual; https://www.cedinox.es/export/sites/cedinox/"
               ".galleries/publicaciones-tecnicas/Design-manual-for-structural-stainless-steel-4ed-English.pdf)",
            cte=f"{LIT} ss304 cte_mean_sci2017 (Table 8.4, mean from 20 C), the file's recommended stress-model CTE")),
}
PART_MAT = {"GLASS": "KODIAL", "KOVAR": "KOVAR", "FLANGE": "SS304L", "WELD": "SS304L"}

# Window alternatives for the analytic free-disc check only (--analytic-only; no FE, since a sapphire viewport's
# brazed mount is not the Kodial seal modeled here). Ends of the sources' ranges, low and high alpha E.
ALT_WINDOWS = {
    "sapphire": dict(
        cases={"low": dict(E=335e9, nu=0.25, cte_const=5.0e-6), "high": dict(E=470e9, nu=0.25, cte_const=7.7e-6)},
        strength_MPa=dict(apparent_elastic_limit=300.0, flexural_3pt=690.0),
        sources=dict(
            E="335 GPa, Poisson 0.25: Crystran, Sapphire (Al2O3) data page (crystran_sapphire); 470 GPa, Poisson "
              "0.18-0.29: Kyocera single-crystal sapphire catalog p. 4 (kyocera_sapphire). Sapphire is anisotropic",
            cte="low: 5.0e-6/K perpendicular to the c axis (Crystran; 5.6e-6 parallel; it notes that makers disagree). "
                "high: 7.7e-6/K parallel to the c axis, mean 40-400 C (Kyocera; 7.0e-6 perpendicular), an upper bound "
                "for a window at 20-60 C",
            strength="apparent elastic limit 300 MPa (Crystran); flexural strength 690 MPa (Kyocera). No maker gives "
                     "a long-term design allowable")),
}

# long-term design tensile stress of annealed glass (the glass maker's guidance)
ALLOWABLE = dict(
    low_MPa=4.0, high_MPa=6.0,
    quote="one could use the established safe values of 4 - 6 MPa for glass and 10 MPa for glass ceramics anyway",
    source="SCHOTT TIE-33 'Bending strength of optical glass and ZERODUR' (2015), p. 6 (schott_tie33_2015 in "
           f"{LIT}: design_tensile_stress_allowable)",
    url="https://media.schott.com/api/public/content/6f39e2197d504f2d9281685c08bdc8e4",
    note="Generic long-term value for glass with an as-used surface, not specific to 7056; the SCHOTT technical-glasses "
         "brochure adds that permanent strength is about 1/2 to 1/3 of fast-test strength. Verdict: below 4 MPa within "
         "the allowable, 4-6 marginal, above 6 exceeds it.")


def secant_to_ref(points, t_data, t_new=T_REF):
    """Mean CTE table [(T, alpha)] referred to t_data -> referred to t_new. Below the first point the instantaneous CTE
    is taken equal to the first point's mean value (the tables start at 100 C)."""
    a1 = points[0][1]
    eps_new = a1 * (t_new - t_data)                 # strain at t_new, from t_data
    out = [(t_new, a1)]
    for T, a in points:
        out.append((T, (a * (T - t_data) - eps_new) / (T - t_new)))
    return out


# ---------------------------------------------------------------------------------------------------------- geometry
# VPZL-450 sleeve and bores, from cad/library/kurt-j-lesker/VPZL-450/build.py (reconstruction 11; inches as there).
# Part frame: z = 0 at the CF knife-edge face, -z toward the air side; cell frame (viewport on +y): y = C - z.
VP = dict(
    sleeve_ro=2.927 * IN / 2, sleeve_ri=2.843 * IN / 2,            # SLEEVE_OD, SLEEVE_ID (1.067 wall)
    neck_ro=2.7604 * IN / 2 - 0.013, neck_ri=2.7209 * IN / 2,      # NECK_OD (drawn 0.013 under), NECK_ID
    lip_t=0.020 * IN,                                               # LIP_T 0.508 (lip and shoulder)
    sleeve_z0=-(G.TF - 0.031 * IN),                                 # SLEEVE_Z0 -16.485: the sleeve's air-side end
    bend_r=(1.393, 1.376),                                          # BEND_R outer, inner
    bore_air=2.928 * IN / 2, z_step=-(G.TF - 0.4470 * IN),          # BORE_AIR 74.371, Z_STEP -5.918
    cb_r=3.0791 * IN / 2, cb_depth=0.071 * IN)                      # CB_AIR 78.209 x 1.803
BORE_AIR_MODEL = VP["sleeve_ro"] + 0.5
GEOMETRY_NOTES = {
    "annulus": [
        "cell/geometry.py exactly: glass r 31.7385 x 3.632 (vacuum face 4.801 mm behind the flange face), Kovar annulus "
        "r 31.7385-35.0635 x 1.0 at the glass's vacuum face, flange ring r 35.0635-56.769 x 17.272 (knife edge, "
        "recess, bolt holes and grooves left out, as in the thermal model)",
        "The annulus bonds the glass rim to the flange bore through a 1 mm x 3.3 mm Kovar plate: radially stiff, so "
        "the flange's expansion loads the glass; the real sleeve (mount 'sleeve') is compliant"],
    "sleeve": [
        "Glass and flange OD, thickness and vacuum bore as cell/geometry.py; Kovar profile and air-side bore, step and "
        "counterbore from cad/library/kurt-j-lesker/VPZL-450/build.py (part.yaml: read from Lesker's own model)",
        "Lip inner diameter 63.523 set to the glass's 63.477: the glass is bonded to the lip over the lip's 0.508 mm "
        "at the vacuum-side edge (the glass-to-metal seal; part.yaml leaves the seal fillet unmodeled)",
        "Lip top and shoulder underside snapped to geometry.py's glass faces (build.py's inch values differ by 0.4 um)",
        "Bend arcs (r 1.393 and 1.376) drawn as 4-segment polylines",
        f"Air-side bore widened from 74.371 to {2 * BORE_AIR_MODEL:.3f} mm (0.5 mm radial clearance around the sleeve "
        "instead of 12.5 um) so that the faceted surfaces cannot cross; no contact is modeled either way",
        "Weld (agent-proposed; its shape is not in part.yaml): a 304L ring under the sleeve's air-side end filling the "
        "counterbore from the sleeve's inner diameter to the counterbore wall, 0.787 mm thick, bonded to both",
        "Temperatures: the thermal model has the annulus, not the sleeve, so the sleeve takes the flange's and "
        "annulus's temperatures there (43-47 C); the real sleeve's longer path would run the glass rim warmer, "
        "i.e. a smaller center-to-rim difference than mapped (conservative for the rim hoop stress)"],
    "free": ["Glass alone (r 31.7385 x 3.632), 3-2-1 support at its mid-plane: the center (x, y, z), a node on +x at "
             "r = R/2 (y, z) and one on +z at r = R/2 (y); statically determinate, as validation V4"],
}

LEVELS = {   # element sizes in the stretched model (mm), x 0.8 per level: glass bulk, glass rim band, Kovar, flange far
    1: dict(h_glass=3.6, h_rim=1.8, h_kov=2.6, h_fl=14.0),
    2: dict(h_glass=2.88, h_rim=1.44, h_kov=2.08, h_fl=11.2),
    3: dict(h_glass=2.3, h_rim=1.15, h_kov=1.66, h_fl=9.0),
}


def ys(y, s=None):
    """Real y -> stretched y (identity below the glass, x s across it, shifted above)."""
    s = STRETCH if s is None else s
    if y <= Y_VAC:
        return y
    if y <= Y_AIR:
        return Y_VAC + s * (y - Y_VAC)
    return Y_VAC + s * (Y_AIR - Y_VAC) + (y - Y_AIR)


def ys_inv(yp, s=None):
    s = STRETCH if s is None else s
    yp = np.asarray(yp, float)
    top = Y_VAC + s * (Y_AIR - Y_VAC)
    return np.where(yp <= Y_VAC, yp, np.where(yp <= top, Y_VAC + (yp - Y_VAC) / s, yp - top + Y_AIR))


def _arc(c, R, a0, a1, n=4):
    return [(c[0] + R * math.cos(a), c[1] + R * math.sin(a)) for a in np.linspace(a0, a1, n + 1)]


def profiles(mount):
    """{part: [(r, y) polygon in the cell frame, revolved about the viewport axis]}; the glass is a cylinder."""
    if mount == "free":
        return {}
    if mount == "annulus":
        return {"KOVAR": [(R_G, Y_VAC), (G.VP_BORE, Y_VAC), (G.VP_BORE, Y_VAC + G.VP_KOVAR_T), (R_G, Y_VAC + G.VP_KOVAR_T)],
                "FLANGE": [(G.VP_BORE, G.C), (G.RF, G.C), (G.RF, G.C + G.TF), (G.VP_BORE, G.C + G.TF)]}
    # sleeve: build.py's sleeve() profile in (r, z), glass levels from geometry.py
    zg, zs = -G.VP_GLASS_Z0, -G.VP_GLASS_Z0 - G.VP_GLASS_T      # lip top (glass vacuum face), shoulder (air face)
    ro, ri, rw, rl, lt = VP["neck_ro"], VP["neck_ri"], VP["sleeve_ro"], VP["sleeve_ri"], VP["lip_t"]
    Ro, Ri = VP["bend_r"]
    co, ci = (ro - Ro, zg - Ro), (ri - Ri, zg - lt - Ri)
    kov = [(rl, VP["sleeve_z0"]), (rw, VP["sleeve_z0"]), (rw, zs + lt), (ro, zs + lt), (ro, co[1])]
    kov += _arc(co, Ro, 0.0, math.pi / 2)[1:]
    kov += [(R_G, zg), (R_G, zg - lt), (ci[0], zg - lt)]
    kov += _arc(ci, Ri, math.pi / 2, 0.0)[1:]
    kov += [(ri, zs), (rl, zs)]
    T = G.TF
    fl = [(G.VP_BORE, 0.0), (G.RF, 0.0), (G.RF, -T), (VP["cb_r"], -T), (VP["cb_r"], -T + VP["cb_depth"]),
          (BORE_AIR_MODEL, -T + VP["cb_depth"]), (BORE_AIR_MODEL, VP["z_step"]), (G.VP_BORE, VP["z_step"])]
    weld = [(rl, VP["sleeve_z0"]), (VP["cb_r"], VP["sleeve_z0"]), (VP["cb_r"], -T), (rl, -T)]
    cell = lambda pts: [(r, G.C - z) for r, z in pts]
    return {"KOVAR": cell(kov), "FLANGE": cell(fl), "WELD": cell(weld)}


def mesh_viewport(mount, level):
    """Build, fragment and mesh in the stretched frame; return nodes {id: xyz m}, elements {part: [(eid, conn)]}, info."""
    L = LEVELS[level]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    gmsh.logger.start()
    gmsh.model.add(f"vp_{mount}_{level}")
    occ = gmsh.model.occ
    try:
        def revolve(pts):
            p = [occ.addPoint(r, ys(y), 0.0) for r, y in pts]
            ln = [occ.addLine(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
            s = occ.addPlaneSurface([occ.addCurveLoop(ln)])
            return [t for d, t in occ.revolve([(2, s)], 0, 0, 0, 0, 1, 0, 2 * math.pi) if d == 3]
        parts = {"GLASS": [occ.addCylinder(0, ys(Y_VAC), 0, 0, ys(Y_AIR) - ys(Y_VAC), 0, R_G)]}
        for name, pts in profiles(mount).items():
            parts[name] = revolve(pts)
        # split everything at the glass's face planes (slab boxes), fragment for shared interfaces, drop the boxes
        big = G.RF + 5.0
        yl = [G.C - 5.0, ys(Y_VAC), ys(Y_AIR), ys(G.C + G.TF) + 5.0]
        boxes = [(3, occ.addBox(-big, yl[i], -big, 2 * big, yl[i + 1] - yl[i], 2 * big)) for i in range(3)]
        names, inputs = [], []
        for n, tags in parts.items():
            for t in tags:
                names.append(n)
                inputs.append((3, t))
        occ.synchronize()
        out, omap = occ.fragment(inputs, boxes)
        occ.synchronize()
        res, owned = {}, set()
        for n, frags in zip(names, omap[:len(inputs)]):
            for d, t in frags:
                if d == 3 and t not in owned:
                    res.setdefault(n, []).append(t)
                    owned.add(t)
        occ.remove([(3, t) for d, t in out if d == 3 and t not in owned], recursive=True)
        occ.synchronize()
        for n, tags in res.items():
            gmsh.model.addPhysicalGroup(3, tags, name=n)
        # size fields (stretched frame): one size per part, a graded band at the glass rim, grading away from the Kovar
        F = gmsh.model.mesh.field
        fl = []
        for n, h in (("GLASS", L["h_glass"]), ("KOVAR", L["h_kov"]), ("FLANGE", L["h_fl"]), ("WELD", 1.5 * L["h_kov"])):
            if n in res:
                f = F.add("Constant")
                F.setNumbers(f, "VolumesList", res[n])
                F.setNumber(f, "VIn", h)
                F.setNumber(f, "VOut", 1e3)
                F.setNumber(f, "IncludeBoundary", 1)
                fl.append(f)

        def band(surfs, smin, smax, dmin, dmax):
            fd = F.add("Distance")
            F.setNumbers(fd, "SurfacesList", surfs)
            ft = F.add("Threshold")
            for k, v in (("InField", fd), ("SizeMin", smin), ("SizeMax", smax), ("DistMin", dmin), ("DistMax", dmax),
                         ("StopAtDistMax", 1)):
                F.setNumber(ft, k, v)
            return ft
        rim = []
        for d, t in gmsh.model.getBoundary([(3, t) for t in res["GLASS"]], oriented=False, combined=False):
            bb = gmsh.model.getBoundingBox(2, abs(t))
            if abs(bb[3] - R_G) < 1e-3 and abs(bb[0] + R_G) < 1e-3 and abs(bb[4] - bb[1]) > 1e-6:
                rim.append(abs(t))
        fl.append(band(sorted(set(rim)), L["h_rim"], L["h_glass"], 0.5, 6.0))
        if "KOVAR" in res:
            kb = sorted({abs(t) for d, t in gmsh.model.getBoundary([(3, t) for t in res["KOVAR"]], oriented=False,
                                                                   combined=False)})
            fl.append(band(kb, L["h_kov"], L["h_fl"], 0.3, 1.2 * L["h_fl"]))
        fm = F.add("Min")
        F.setNumbers(fm, "FieldsList", fl)
        F.setAsBackgroundMesh(fm)
        for k, v in (("Mesh.MeshSizeExtendFromBoundary", 0), ("Mesh.MeshSizeFromPoints", 0),
                     ("Mesh.MeshSizeFromCurvature", 0), ("Mesh.Algorithm", 6), ("Mesh.Algorithm3D", 1),
                     ("Mesh.Optimize", 1)):
            gmsh.option.setNumber(k, v)
        t0 = time.time()
        gmsh.model.mesh.generate(3)
        gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)        # straight-sided C3D10 (midside nodes at midpoints)
        gmsh.model.mesh.setOrder(2)
        q = []
        for d, t in gmsh.model.getEntities(3):
            _, etags, _ = gmsh.model.mesh.getElements(3, t)
            q.append(gmsh.model.mesh.getElementQualities(etags[0], "minSICN"))
        q = np.concatenate(q)
        nodes_s, elems, _ = ccx.gmsh_tets(gmsh, scale=1.0)        # mm, stretched frame; C3D10 node order
        t_mesh = time.time() - t0
    except Exception as e:
        errs = [m for m in gmsh.logger.get() if "rror" in m][-3:]
        gmsh.finalize()
        raise RuntimeError(f"gmsh failed for {mount} level {level}: {e}; {errs}")
    gmsh.finalize()
    ids = np.array(sorted(nodes_s))
    xyz = np.array([nodes_s[n] for n in ids])
    xyz[:, 1] = ys_inv(xyz[:, 1])                                 # back to the real frame (affine within each slab)
    nodes_mm = dict(zip(ids.tolist(), xyz))
    info = dict(level=level, stretch=STRETCH, sizes_stretched_mm=L, nodes=len(ids),
                elements={k: len(v) for k, v in elems.items()}, mesh_seconds=round(t_mesh, 1),
                quality_minSICN_stretched=dict(min=round(float(q.min()), 3), p1=round(float(np.percentile(q, 1)), 3),
                                               median=round(float(np.median(q)), 3)))
    info["glass_through_thickness"] = through_thickness(nodes_mm, elems["GLASS"])
    info["max_edge_ratio_real"] = edge_ratio(nodes_mm, elems)
    return nodes_mm, elems, info


def through_thickness(nodes_mm, glass_elems):
    """Elements through the glass's 3.632 mm: the thickness over each tet's own height (y-extent of its corners), in
    the bulk (r < 28 mm) and in the rim band; the 5th percentile is the conservative count. Also the number of tets a
    vertical line crosses (about three per layer in a tet mesh, so not a layer count)."""
    C = np.array([[nodes_mm[n] for n in c[:4]] for _, c in glass_elems])
    hgt = C[:, :, 1].max(1) - C[:, :, 1].min(1)
    rc = np.hypot(C[:, :, 0].mean(1), C[:, :, 2].mean(1))
    n_el = G.VP_GLASS_T / np.maximum(hgt, 1e-9)

    def pct(m):
        return dict(p5=round(float(np.percentile(n_el[m], 5)), 2), median=round(float(np.median(n_el[m])), 2),
                    height_median_mm=round(float(np.median(hgt[m])), 3), height_p95_mm=round(float(np.percentile(hgt[m], 95)), 3))
    P = C[:, :, [0, 2]]
    rng = np.random.default_rng(7)
    cross = []
    for r in (0.0, 8.0, 16.0, 24.0, 28.0, 30.5, 31.4):
        for th in np.radians(np.arange(0, 360, 60) + 7.0):
            q = np.array([r * math.cos(th), r * math.sin(th)]) + rng.normal(0, 1e-4, 2)
            inside = np.zeros(len(P), bool)
            for i, j, k in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)):
                a, b, c = P[:, i], P[:, j], P[:, k]
                v0, v1, v2 = c - a, b - a, q - a
                d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
                d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
                den = d00 * d11 - d01 * d01
                ok = np.abs(den) > 1e-14
                den = np.where(ok, den, 1.0)
                u, v = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
                inside |= ok & (u >= -1e-12) & (v >= -1e-12) & (u + v <= 1 + 1e-12)
            cross.append(int(inside.sum()))
    bulk = pct(rc < 28.0)
    return dict(p5=bulk["p5"], median=bulk["median"], bulk_r_lt_28mm=bulk, rim_band_r_gt_28mm=pct(rc >= 28.0),
                tets_crossed_by_a_vertical_line=dict(min=int(min(cross)), max=int(max(cross))))


def edge_ratio(nodes_mm, elems):
    """Largest longest-to-shortest corner-edge ratio of any tet, per part (real frame)."""
    out = {}
    for part, lst in elems.items():
        C = np.array([[nodes_mm[n] for n in c[:4]] for _, c in lst])
        e = np.stack([np.linalg.norm(C[:, i] - C[:, j], axis=1) for i, j in ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))], 1)
        out[part] = round(float((e.max(1) / e.min(1)).max()), 1)
    return out


# -------------------------------------------------------------------------------------------------- cell temperature
class CellField:
    """The cell model's temperature, interpolated one part at a time (mm, K)."""

    def __init__(self, xyz_mm: dict, parts: dict, T: dict):
        # coupled-cht: nodes (mm) and part node lists from this folder's CalculiX solid mesh (all.msh)
        h = hashlib.sha256()
        for n in sorted(xyz_mm):
            h.update(np.round(np.asarray(xyz_mm[n]) * 1e-3, 9).tobytes())
        self.mesh_hash = h.hexdigest()[:12]
        self.xyz = xyz_mm
        self.part = {p: list(parts[p]) for p in ("VP_GLASS", "VP_KOVAR", "VP_FLANGE")}
        missing = [n for p in self.part.values() for n in p if n not in T]
        if missing:
            raise SystemExit(f"temperature field lacks {len(missing)} viewport nodes of the {level} mesh")
        self.T = T
        self._ip = {}
        self.counts = {}

    def interp(self, parts):
        key = tuple(parts)
        if key not in self._ip:
            ids = sorted({n for p in parts for n in self.part[p]})
            pts = np.array([self.xyz[n] for n in ids])
            val = np.array([self.T[n] for n in ids])
            self._ip[key] = (LinearNDInterpolator(pts, val), NearestNDInterpolator(pts, val))
        return self._ip[key]

    def __call__(self, parts, pts):
        """Temperatures (K) at points (mm) from the listed cell parts. Points outside their hull (the coarse mesh's
        faceted rim lies up to 0.14 mm inside the true cylinder) take a radial linear extrapolation from two points
        pulled 0.3 and 0.6 mm toward the glass axis (and 5 um inside the glass's faces); if those miss, the nearest
        node. Returns values and the count of each route."""
        lin, near = self.interp(parts)
        pts = np.atleast_2d(np.asarray(pts, float))
        v = lin(pts)
        miss = np.isnan(v)
        cnt = dict(linear=int((~miss).sum()), extrapolated=0, pulled=0, nearest=0)
        if miss.any():
            q0 = pts[miss]

            def pull(d):
                q = q0.copy()
                r = np.hypot(q[:, 0], q[:, 2])
                f = np.where(r > 1e-9, np.maximum(r - d, 0.0) / np.maximum(r, 1e-9), 1.0)
                q[:, 0] *= f
                q[:, 2] *= f
                if parts == ("VP_GLASS",):
                    q[:, 1] = np.clip(q[:, 1], Y_VAC + 0.005, Y_AIR - 0.005)
                return lin(q)
            v1, v2 = pull(0.3), pull(0.6)
            ext = ~np.isnan(v1) & ~np.isnan(v2)
            one = ~np.isnan(v1) & np.isnan(v2)
            out = np.where(ext, 2 * v1 - v2, v1)
            nn = np.isnan(out)
            out[nn] = near(q0[nn])
            v[miss] = out
            cnt.update(extrapolated=int(ext.sum()), pulled=int(one.sum()), nearest=int(nn.sum()))
        return v, cnt

    def own_glass(self):
        """The thermal model's own glass numbers (same definitions as cell/run.py post())."""
        gl = self.part["VP_GLASS"]
        P = np.array([self.xyz[n] for n in gl])
        T = np.array([self.T[n] for n in gl]) - 273.15

        def near(p):
            return float(T[np.argmin(np.linalg.norm(P - np.array(p), axis=1))])
        rim = np.hypot(P[:, 0], P[:, 2]) > R_G - 0.05
        return dict(max=round(float(T.max()), 2), min=round(float(T.min()), 2), center_vac=round(near((0, Y_VAC, 0)), 2),
                    center_air=round(near((0, Y_AIR, 0)), 2), rim=round(float(T[rim].mean()), 2),
                    dT_max_min=round(float(T.max() - T.min()), 2))


def map_temperatures(cf: CellField, nodes_mm, elems, mount):
    """Nodal temperatures (K) of the submodel: interface nodes take the first owner in GLASS, KOVAR, WELD, FLANGE."""
    src = {"GLASS": ("VP_GLASS",), "KOVAR": ("VP_KOVAR",) if mount == "annulus" else ("VP_KOVAR", "VP_FLANGE"),
           "WELD": ("VP_FLANGE",), "FLANGE": ("VP_FLANGE",)}
    T, routes = {}, {}
    for part in ("GLASS", "KOVAR", "WELD", "FLANGE"):
        if part not in elems:
            continue
        ids = sorted({n for _, c in elems[part] for n in c} - set(T))
        v, cnt = cf(src[part], np.array([nodes_mm[n] for n in ids]))
        T.update(zip(ids, v))
        routes[part] = cnt
    gl = sorted({n for _, c in elems["GLASS"] for n in c})
    P = np.array([nodes_mm[n] for n in gl])
    Tg = np.array([T[n] for n in gl]) - 273.15
    r = np.hypot(P[:, 0], P[:, 2])

    def near(p):
        return float(Tg[np.argmin(np.linalg.norm(P - np.array(p), axis=1))])
    stats = dict(glass=dict(max=round(float(Tg.max()), 2), min=round(float(Tg.min()), 2),
                            center_vac=round(near((0, Y_VAC, 0)), 2), center_air=round(near((0, Y_AIR, 0)), 2),
                            rim=round(float(Tg[r > R_G - 0.01].mean()), 2), dT_max_min=round(float(Tg.max() - Tg.min()), 2)),
                 routes=routes)
    for part in ("KOVAR", "FLANGE", "WELD"):
        if part in elems:
            v = np.array([T[n] for n in {n for _, c in elems[part] for n in c}]) - 273.15
            stats[part.lower()] = dict(max=round(float(v.max()), 2), min=round(float(v.min()), 2))
    return T, stats


# ------------------------------------------------------------------------------------------------------- CalculiX
A_EXT = np.linalg.inv(np.full((4, 4), 0.1381966011250105) + np.eye(4) * (0.5854101966249685 - 0.1381966011250105))
EDGES = ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))      # C3D10 midside nodes 5-10


def nearest_node(ids, xyz, p):
    return int(ids[np.argmin(np.linalg.norm(xyz - np.asarray(p), axis=1))])


def write_job(job: Path, nodes_mm, elems, T, mount):
    """CalculiX input (SI: m, Pa): materials, sections, 295.15 K stress-free state, supports, *STATIC with *TEMPERATURE."""
    nodes_m = {n: v * 1e-3 for n, v in nodes_mm.items()}
    mesh = job.with_name(job.stem + "_mesh.inp")
    ccx.write_mesh(mesh, nodes_m, elems)
    bc = {}
    with open(job, "w") as fh:
        fh.write(f"*INCLUDE, INPUT={mesh.name}\n")
        for name in sorted(MATERIALS):
            m = MATERIALS[name]
            fh.write(f"*MATERIAL, NAME={name}\n*ELASTIC\n{m['E']:.6e}, {m['nu']}\n*EXPANSION, ZERO={T_REF}\n")
            if "cte_const" in m:
                fh.write(f"{m['cte_const']:.6e}\n")
            else:
                for Tk, a in secant_to_ref(m["cte"], m["cte_ref"]):
                    fh.write(f"{a:.6e}, {Tk}\n")
        for part in elems:
            fh.write(f"*SOLID SECTION, ELSET=E_{part}, MATERIAL={PART_MAT[part]}\n")
        fh.write(f"*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, {T_REF}\n")
        if mount == "free":
            gl = sorted({n for _, c in elems["GLASS"] for n in c})
            xyz = np.array([nodes_mm[n] for n in gl])
            ids = np.array(gl)
            p0 = nearest_node(ids, xyz, (0, Y_MID, 0))
            p1 = nearest_node(ids, xyz, (R_G / 2, Y_MID, 0))
            p2 = nearest_node(ids, xyz, (0, Y_MID, R_G / 2))
            fh.write(f"*BOUNDARY\n{p0}, 1, 3\n{p1}, 2, 3\n{p2}, 2, 2\n")
            bc = dict(kind="3-2-1 at the glass mid-plane", nodes={"center_xyz": p0, "plus_x_yz": p1, "plus_z_y": p2})
        else:
            fl = sorted({n for _, c in elems["FLANGE"] for n in c})
            face = [n for n in fl if abs(nodes_mm[n][1] - G.C) < 1e-6]
            ids = np.array(face)
            xyz = np.array([nodes_mm[n] for n in face])
            r_a = 0.5 * (G.VP_BORE + G.RF)
            na = nearest_node(ids, xyz, (r_a, G.C, 0))
            nb = nearest_node(ids, xyz, (-r_a, G.C, 0))
            ccx.write_nset(fh, "NFACE", face)
            fh.write(f"*BOUNDARY\nNFACE, 2, 2\n{na}, 1, 1\n{na}, 3, 3\n{nb}, 3, 3\n")
            bc = dict(kind="mating face y = C fixed in y; node A (+x) in x and z; node B (-x) in z (tangential)",
                      face_nodes=len(face), node_A=na, node_A_mm=[round(float(c), 3) for c in nodes_mm[na]],
                      node_B=nb, node_B_mm=[round(float(c), 3) for c in nodes_mm[nb]])
        fh.write("*STEP\n*STATIC\n*TEMPERATURE\n")
        for n in sorted(T):
            fh.write(f"{n}, {T[n]:.5f}\n")
        fh.write("*NODE FILE\nU\n*EL FILE\nS\n")
        for part in elems:
            fh.write(f"*EL PRINT, ELSET=E_{part}\nS\n")
        fh.write("*END STEP\n")
    return bc


def read_ip_stress(dat: Path):
    """{eid: 4 x 6 array (xx yy zz xy xz yz, Pa)} from *EL PRINT S blocks of the .dat."""
    ip = {}
    on = False
    with open(dat, errors="replace") as fh:
        for line in fh:
            if "stresses (elem, integ.pnt.,sxx,syy,szz,sxy,sxz,syz)" in line:
                on = True
                continue
            if not on:
                continue
            p = line.split()
            if len(p) == 8:
                ip.setdefault(int(p[0]), []).append([float(x) for x in p[2:]])
            elif p and not p[0].lstrip("-").isdigit():
                on = False
    return {e: np.array(v) for e, v in ip.items()}


def nodal_by_part(elems, ip):
    """Extrapolate each element's 4 integration-point stresses to its nodes (CalculiX's C3D10 rule: linear to the
    corners, midside = mean of its corners) and average per part. {part: {node: 6-vector Pa (xx yy zz xy xz yz)}}"""
    out = {}
    for part, lst in elems.items():
        acc, cnt = {}, {}
        for eid, c in lst:
            Sc = A_EXT @ ip[eid]
            vals = list(Sc) + [(Sc[i] + Sc[j]) / 2 for i, j in EDGES]
            for n, v in zip(c, vals):
                if n in acc:
                    acc[n] += v
                    cnt[n] += 1
                else:
                    acc[n] = v.copy()
                    cnt[n] = 1
        out[part] = {n: acc[n] / cnt[n] for n in acc}
    return out


def tensors(S):
    """N x 6 (xx yy zz xy xz yz) -> N x 3 x 3."""
    t = np.empty((len(S), 3, 3))
    t[:, 0, 0], t[:, 1, 1], t[:, 2, 2] = S[:, 0], S[:, 1], S[:, 2]
    t[:, 0, 1] = t[:, 1, 0] = S[:, 3]
    t[:, 0, 2] = t[:, 2, 0] = S[:, 4]
    t[:, 1, 2] = t[:, 2, 1] = S[:, 5]
    return t


def von_mises(S):
    xx, yy, zz, xy, xz, yz = S.T
    return np.sqrt(0.5 * ((xx - yy) ** 2 + (yy - zz) ** 2 + (zz - xx) ** 2) + 3 * (xy ** 2 + xz ** 2 + yz ** 2))


def run_case(work: Path, name, nodes_mm, elems, T, mount):
    job = work / f"{name}.inp"
    bc = write_job(job, nodes_mm, elems, T, mount)
    info = ccx.run_ccx(job, threads=1, timeout=3600)
    for k, v in info.items():                              # repository-relative paths in the JSON
        if isinstance(v, str) and Path(v).is_absolute() and Path(v).resolve().is_relative_to(REPO):
            info[k] = str(Path(v).resolve().relative_to(REPO))
    ip = read_ip_stress(job.with_suffix(".dat"))
    nod = nodal_by_part(elems, ip)
    # check against CalculiX's own nodal stresses at nodes whose elements are all glass
    frd = ccx.read_frd(job.with_suffix(".frd"), fields=("STRESS", "DISP"))
    S_frd = frd["STRESS"][-1][1]
    shared = set()
    for part, lst in elems.items():
        if part != "GLASS":
            shared |= {n for _, c in lst for n in c}
    inner = [n for n in nod["GLASS"] if n not in shared]
    d = [np.max(np.abs(nod["GLASS"][n] - np.array(S_frd[n])[[0, 1, 2, 3, 5, 4]])) for n in inner]
    smax = max(float(np.max(np.abs(np.array(S_frd[n])))) for n in inner)
    info["check_vs_frd_glass_interior"] = dict(nodes=len(inner), max_abs_diff_MPa=round(float(max(d)) / 1e6, 5),
                                               max_abs_stress_MPa=round(smax / 1e6, 3))
    U = {n: np.array(v[:3]) * 1e3 for n, v in frd["DISP"][-1][1].items()}           # mm
    np.savez_compressed(work / f"{name}_S.npz", **{f"{p}_ids": np.array(sorted(v)) for p, v in nod.items()},
                        **{f"{p}_S": np.array([v[n] for n in sorted(v)]) for p, v in nod.items()})
    job.with_suffix(".dat").unlink()                       # large; the .npz keeps the per-part nodal stresses
    return nod, U, bc, info


# -------------------------------------------------------------------------------------------------- post-processing
def glass_report(nodes_mm, elems, nod, kov_nodes, T):
    """Glass stresses (MPa): peak first principal and where, centers, rim; components in the viewport's cylindrical frame
    (r, theta about the y axis, y)."""
    ids = np.array(sorted(nod["GLASS"]))
    S = np.array([nod["GLASS"][n] for n in ids]) / 1e6
    P = np.array([nodes_mm[n] for n in ids])
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, z)
    th = np.degrees(np.arctan2(z, x))
    t = tensors(S)
    ev = np.linalg.eigvalsh(t)
    s1 = ev[:, 2]
    c, s = np.where(r > 1e-9, x / np.maximum(r, 1e-9), 1.0), np.where(r > 1e-9, z / np.maximum(r, 1e-9), 0.0)
    er = np.stack([c, np.zeros_like(c), s], 1)
    et = np.stack([-s, np.zeros_like(c), c], 1)
    srr = np.einsum("ni,nij,nj->n", er, t, er)
    stt = np.einsum("ni,nij,nj->n", et, t, et)
    syy = t[:, 1, 1]
    vac, air = np.abs(y - Y_VAC) < 1e-6, np.abs(y - Y_AIR) < 1e-6
    rim = r > R_G - 0.03                # midside nodes on the rim's chords lie up to 0.013 mm inside
    seal = np.isin(ids, list(kov_nodes))
    seal_xyz = P[seal]

    def where(i):
        face = []
        if vac[i]:
            face.append("vacuum face")
        if air[i]:
            face.append("air face")
        if rim[i]:
            face.append("rim")
        region = "center" if r[i] < 0.2 * R_G else ("rim region" if r[i] > 0.85 * R_G else "mid-radius")
        return dict(value_MPa=round(float(s1[i]), 3), r_mm=round(float(r[i]), 3), y_mm=round(float(y[i]), 3),
                    depth_from_vacuum_face_mm=round(float(y[i] - Y_VAC), 3), theta_deg=round(float(th[i]), 1),
                    surface=", ".join(face) or "interior", region=region, on_seal=bool(seal[i]),
                    hoop_MPa=round(float(stt[i]), 3), radial_MPa=round(float(srr[i]), 3), axial_MPa=round(float(syy[i]), 3),
                    temperature_C=round(float(T[int(ids[i])] - 273.15), 2))
    i1 = int(np.argmax(s1))
    out = dict(peak_first_principal=where(i1))
    if seal.any():
        dseal, _ = cKDTree(seal_xyz).query(P)
        away = dseal > 0.5
        out["peak_first_principal_0p5mm_from_seal"] = where(int(np.flatnonzero(away)[np.argmax(s1[away])]))
        out["seal_nodes"] = int(seal.sum())
    out["min_third_principal_MPa"] = round(float(ev[:, 0].min()), 3)

    def center(mask):
        m = mask & (r < 1.5)
        if not m.any():
            m = mask & (r <= np.sort(r[mask])[min(3, mask.sum() - 1)])
        tm = t[m].mean(0)
        e = np.linalg.eigvalsh(tm)
        return dict(nodes=int(m.sum()), in_plane_xx_MPa=round(float(tm[0, 0]), 3), in_plane_zz_MPa=round(float(tm[2, 2]), 3),
                    axial_MPa=round(float(tm[1, 1]), 3), first_principal_MPa=round(float(e[2]), 3))
    out["center_vacuum_face"] = center(vac)
    out["center_air_face"] = center(air)
    out["center_mid_plane"] = center(np.abs(y - Y_MID) < 0.35)

    def rimband(mask, label):
        m = rim & mask
        return dict(where=label, nodes=int(m.sum()), hoop_mean_MPa=round(float(stt[m].mean()), 3),
                    hoop_max_MPa=round(float(stt[m].max()), 3), radial_mean_MPa=round(float(srr[m].mean()), 3),
                    axial_mean_MPa=round(float(syy[m].mean()), 3), first_principal_max_MPa=round(float(s1[m].max()), 3))
    out["rim"] = [rimband(vac, "vacuum-face edge"), rimband(np.abs(y - Y_MID) < 0.35, "mid-thickness"),
                  rimband(air, "air-face edge"), rimband(np.ones_like(rim), "whole rim surface")]
    # area-weighted mean hoop stress over the rim's cylindrical surface (the thickness-mean membrane hoop at the rim,
    # averaged around it): faces of glass tets with three corners on r = R; a 6-node triangle integrates with weight
    # A/3 on each midside node and 0 on the corners
    pos = {int(n): i for i, n in enumerate(ids)}
    mids = {1: (4, 5, 6), 2: (7, 8, 4), 3: (8, 9, 5), 4: (9, 7, 6)}
    num = den = 0.0
    for _, c in elems["GLASS"]:
        for f, cn in ccx.TET_FACES.items():
            cor = [c[k] for k in cn]
            pc = np.array([nodes_mm[n] for n in cor])
            if np.all(np.hypot(pc[:, 0], pc[:, 2]) > R_G - 1e-4):
                area = 0.5 * np.linalg.norm(np.cross(pc[1] - pc[0], pc[2] - pc[0]))
                num += area * np.mean([stt[pos[c[k]]] for k in mids[f]])
                den += area
    out["rim_hoop_thickness_mean_MPa"] = round(float(num / den), 3)
    out["rim_surface_area_mm2"] = dict(fe=round(den, 1), exact=round(2 * math.pi * R_G * G.VP_GLASS_T, 1))
    return out


def part_vm(nodes_mm, nod, part):
    if part not in nod:
        return None
    ids = np.array(sorted(nod[part]))
    S = np.array([nod[part][n] for n in ids]) / 1e6
    vm = von_mises(S)
    i = int(np.argmax(vm))
    p = nodes_mm[int(ids[i])]
    return dict(max_von_mises_MPa=round(float(vm[i]), 2), r_mm=round(float(math.hypot(p[0], p[2])), 3),
                y_from_flange_face_mm=round(float(p[1] - G.C), 3),
                max_first_principal_MPa=round(float(np.linalg.eigvalsh(tensors(S))[:, 2].max()), 2))


def analytic_checks(cf: CellField, T_level=None, m=None):
    """Free thin disc (plane stress) with the mapped radial profile, and the fully restrained plate's bending stress."""
    m = m or MATERIALS["KODIAL"]
    aE = m["cte_const"] * m["E"] / 1e6          # MPa/K
    r = np.linspace(0.0, R_G, 161)
    th = np.linspace(0, 2 * math.pi, 72, endpoint=False)
    prof = {}
    for lab, yy in (("vac", Y_VAC), ("mid", Y_MID), ("air", Y_AIR)):
        pts = np.array([(rr * math.cos(a), yy, rr * math.sin(a)) for rr in r for a in th])
        v, _ = cf(("VP_GLASS",), pts)
        prof[lab] = v.reshape(len(r), len(th)).mean(1)
    prof["thickness_mean"] = (prof["vac"] + 4 * prof["mid"] + prof["air"]) / 6      # Simpson through the thickness

    def disc(Tr):
        Tm = 2.0 / R_G ** 2 * np.trapezoid(Tr * r, r)
        return dict(T_center_C=round(float(Tr[0] - 273.15), 2), T_rim_C=round(float(Tr[-1] - 273.15), 2),
                    T_area_mean_C=round(float(Tm - 273.15), 2),
                    hoop_rim_MPa=round(float(aE * (Tm - Tr[-1])), 3),
                    radial_hoop_center_MPa=round(float(aE * (Tm - Tr[0]) / 2), 3))
    dz0 = float(prof["vac"][0] - prof["air"][0])
    dzR = float(prof["vac"][-1] - prof["air"][-1])
    bend = lambda dT: round(aE * dT / (2 * (1 - m["nu"])), 3)
    return dict(alpha_E_MPa_per_K=round(aE, 4),
                free_disc_mid_plane=disc(prof["mid"]), free_disc_thickness_mean=disc(prof["thickness_mean"]),
                restrained_plate_bending=dict(dT_vac_minus_air_center_K=round(dz0, 2), dT_vac_minus_air_rim_K=round(dzR, 2),
                                              sigma_center_MPa=bend(dz0), sigma_rim_MPa=bend(dzR),
                                              note="alpha E dT_z / (2 (1 - nu)), each face of a plate held flat; a free "
                                                   "plate bends to the linear part of T(z) with no stress"),
                formulas=dict(hoop_rim="sigma_theta(b) = alpha E (T_mean - T(b)), T_mean area-weighted (free thin disc, "
                                       "plane stress; Timoshenko and Goodier sec. 152, as validation V4)",
                              center="sigma_r(0) = sigma_theta(0) = alpha E (T_mean - T(0)) / 2"),
                profile_C={k: [round(float(v - 273.15), 2) for v in prof[k][::20]] for k in prof},
                profile_r_mm=[round(float(v), 2) for v in r[::20]])


# ------------------------------------------------------------------------------------------------------------ driver
def load_field(a):
    """coupled-cht: temperatures {node: K} on this folder's CalculiX solid mesh, its nodes and parts, and a
    description: a frame of the two-way run's solid.frd, or a one-way mapped field (.npz with ids and T)."""
    sys.path.insert(0, str(ROOT / "precice"))
    from post_coupled import read_mesh  # noqa: E402
    if a.field:
        p = Path(a.field)
        z = np.load(p)
        T = dict(zip(z["ids"].astype(int).tolist(), z["T"].astype(float)))
        name = p.stem
        mesh = Path(a.mesh)
        meta = dict(kind="one-way mapped field (npz)", path=_rel(p), case=name, source=str(z["source"]) if "source" in z.files else "")
    else:
        p = Path(a.frd)
        frames = ccx.read_frd(p)["NDTEMP"]
        times = [t for t, _ in frames]
        i = len(frames) - 1 if a.time is None else int(np.argmin([abs((t or 0) - a.time) for t in times]))
        t, vals = frames[i]
        T = {n: v[0] for n, v in vals.items()}
        run = p.parent.parent.name
        name = f"{run}_t{t:g}s"
        mesh = Path(a.mesh) if a.mesh else p.with_name("all.msh")
        meta = dict(kind="two-way frd frame", path=_rel(p), case=run, time_s=t, requested_time_s=a.time,
                    frames_in_file=len(frames))
    xyz, parts = read_mesh(mesh)
    meta["level"] = "coupled-cht solid"
    meta["mesh"] = _rel(mesh)
    return T, name, meta, xyz, parts


def _rel(p: Path) -> str:
    p = Path(p).resolve()
    return str(p.relative_to(REPO)) if p.is_relative_to(REPO) else "<runs>/" + "/".join(p.parts[-3:])


def versions():
    v = dict(python=platform.python_version(), gmsh=gmsh.__version__, numpy=np.__version__, scipy=scipy.__version__)
    try:
        txt = subprocess.run(["ccx", "-v"], capture_output=True, text=True, timeout=30).stdout
        v["calculix"] = " ".join(txt.split()) + " (apt calculix-ccx)"
    except Exception as e:                       # noqa: BLE001
        v["calculix"] = f"unknown ({e})"
    return v


def summarize_level(nod, nodes_mm, elems, info_mesh, info_ccx, mapping, bc, U, g):
    return dict(mesh=info_mesh, mapped_temperature_C=mapping, supports=bc, ccx=info_ccx, glass=g,
                kovar=part_vm(nodes_mm, nod, "KOVAR"), flange=part_vm(nodes_mm, nod, "FLANGE"),
                weld=part_vm(nodes_mm, nod, "WELD"),
                max_displacement_mm=round(float(max(np.linalg.norm(u) for u in U.values())), 5))


def headline(res):
    """Finest-level glass numbers per mount, the verdict against the allowable, and the factor by which the glass's
    temperature differences would have to shrink (stress is linear in them) to reach 4 and 6 MPa."""
    out = {}
    for mount, m in res["mounts"].items():
        r = m["levels"][-1]
        g = r["glass"]
        pk = g["peak_first_principal"]
        aw = g.get("peak_first_principal_0p5mm_from_seal")
        ref = m["refinement"][-1]
        out[mount] = dict(level=r["mesh"]["level"], nodes=r["mesh"]["nodes"], peak_s1_MPa=pk["value_MPa"],
                          where=f"r {pk['r_mm']:.2f} mm, {pk['depth_from_vacuum_face_mm']:.2f} mm from the vacuum face "
                                f"({pk['surface']}, {pk['region']}{', on the seal' if pk['on_seal'] else ''})",
                          peak_s1_0p5mm_from_seal_MPa=aw and aw["value_MPa"],
                          rim_hoop_thickness_mean_MPa=g["rim_hoop_thickness_mean_MPa"],
                          center_vacuum_face_MPa=g["center_vacuum_face"]["in_plane_xx_MPa"],
                          center_air_face_MPa=g["center_air_face"]["in_plane_xx_MPa"],
                          kovar_max_von_mises_MPa=r["kovar"] and r["kovar"]["max_von_mises_MPa"],
                          flange_max_von_mises_MPa=r["flange"] and r["flange"]["max_von_mises_MPa"],
                          refinement_change_pct=ref.get("change_of_peak_vs_previous_pct"),
                          refinement_change_away_from_seal_pct=ref.get("change_away_from_seal_vs_previous_pct"),
                          verdict=verdict(pk["value_MPa"]),
                          temperature_difference_factor_for_4_6_MPa=[round(ALLOWABLE["low_MPa"] / pk["value_MPa"], 2),
                                                                     round(ALLOWABLE["high_MPa"] / pk["value_MPa"], 2)])
        an = res["analytic"]
        hoop_an = an["free_disc_thickness_mean"]["hoop_rim_MPa"]
        ctr_an = an["free_disc_thickness_mean"]["radial_hoop_center_MPa"]
        rb = {b["where"]: b for b in g["rim"]}
        cm = g["center_mid_plane"]
        out[mount]["fe_vs_analytic"] = dict(
            rim_hoop_thickness_mean=dict(fe=g["rim_hoop_thickness_mean_MPa"], free_thin_disc=hoop_an,
                                         ratio=round(g["rim_hoop_thickness_mean_MPa"] / hoop_an, 3)),
            center_mid_plane_in_plane=dict(fe=round(0.5 * (cm["in_plane_xx_MPa"] + cm["in_plane_zz_MPa"]), 3),
                                           free_thin_disc=ctr_an),
            bending_center=dict(fe_half_difference_vac_minus_air=round(0.5 * (g["center_vacuum_face"]["in_plane_xx_MPa"]
                                                                          - g["center_air_face"]["in_plane_xx_MPa"]), 3),
                                restrained_plate=-an["restrained_plate_bending"]["sigma_center_MPa"]),
            bending_rim_hoop=dict(fe_half_difference_vac_minus_air=round(0.5 * (rb["vacuum-face edge"]["hoop_mean_MPa"]
                                                                            - rb["air-face edge"]["hoop_mean_MPa"]), 3),
                                  restrained_plate=-an["restrained_plate_bending"]["sigma_rim_MPa"]),
            note="restrained_plate is the vacuum face's stress if the plate were held flat (a hotter face goes into "
                 "compression); the free FE half-difference shows how much of it the bending plate keeps")
    return out


def verdict(v):
    if v < ALLOWABLE["low_MPa"]:
        return "within the allowable"
    if v <= ALLOWABLE["high_MPa"]:
        return "marginal (inside the 4-6 MPa band)"
    return "exceeds the allowable"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--field", help="coupled-cht: a one-way mapped field (npz: ids, T in K) on --mesh")
    ap.add_argument("--mesh", help="coupled-cht: the CalculiX solid mesh (all.msh) the field's node ids refer to")
    src.add_argument("--frd", help="transient result .frd of the cell model (NDTEMP blocks)")
    ap.add_argument("--time", type=float, help="with --frd: frame nearest this time (s); default the last frame")
    ap.add_argument("--level", help="cell mesh level of the field (default: the field's folder name, else coarse)")
    ap.add_argument("--mounts", default="sleeve,annulus,free", help="comma-separated: sleeve, annulus, free")
    ap.add_argument("--levels", default="sleeve=1,2;annulus=1,2;free=1,2,3",
                    help="submodel mesh levels per mount (level 3 of the sleeve and annulus, 100k+ nodes, is left out "
                         "to stay small next to the thermal runs)")
    ap.add_argument("--no-sanity", action="store_true", help="skip the uniform 100 C case")
    ap.add_argument("--heat-shield", action="store_true", help="the field is from a --heat-shield cell case")
    ap.add_argument("--kovar-nu", type=float, help="sensitivity: Kovar's Poisson ratio (default 0.317, low confidence)")
    ap.add_argument("--tag", default="", help="suffix for the output name (sensitivity runs)")
    ap.add_argument("--analytic-only", choices=sorted(ALT_WINDOWS), help="free-disc check of another window material "
                    "on this field (no FE); writes out/stress/analytic/<field>_<material>.json")
    a = ap.parse_args()
    t_start = time.time()
    T, name, meta, xyz_mm, parts = load_field(a)
    if a.kovar_nu is not None:
        MATERIALS["KOVAR"]["nu"] = a.kovar_nu
        meta["kovar_nu_override"] = a.kovar_nu
    name += a.tag
    cf = CellField(xyz_mm, parts, T)          # coupled-cht
    meta["mesh_hash"] = cf.mesh_hash
    if meta.get("expected_mesh_hash") and meta["expected_mesh_hash"] != cf.mesh_hash:
        raise SystemExit(f"mesh hash {cf.mesh_hash} differs from the case's {meta['expected_mesh_hash']}")
    if a.analytic_only:
        alt = ALT_WINDOWS[a.analytic_only]
        res = dict(field=meta, material=a.analytic_only, thermal_model_window_C=cf.own_glass(),
                   command="python3 " + " ".join([str(Path(sys.argv[0]).resolve().relative_to(REPO))] + sys.argv[1:]),
                   note="free thin disc and restrained-plate bending only (the formulas of the Kodial runs); the "
                        "Kodial sleeve FE put its peak at 1.24-1.32 times the free disc's rim hoop (seal corner)",
                   cases={k: analytic_checks(cf, m=v) for k, v in alt["cases"].items()},
                   strength_MPa=alt["strength_MPa"], sources=alt["sources"])
        worst = max(max(c["free_disc_thickness_mean"]["hoop_rim_MPa"], c["free_disc_mid_plane"]["hoop_rim_MPa"])
                    for c in res["cases"].values())
        res["worst_rim_hoop_MPa"] = worst
        res["fraction_of_lower_strength"] = round(worst / min(alt["strength_MPa"].values()), 4)
        (OUT / "analytic").mkdir(parents=True, exist_ok=True)
        out = OUT / "analytic" / f"{name}_{a.analytic_only}.json"
        out.write_text(json.dumps(res, indent=1, default=float) + "\n")
        print(json.dumps({k: res[k] for k in ("thermal_model_window_C", "worst_rim_hoop_MPa", "fraction_of_lower_strength")}))
        print(f"wrote {out.relative_to(REPO)}")
        return
    work = OUT / name
    work.mkdir(parents=True, exist_ok=True)
    print(f"[{time.strftime('%H:%M:%S')}] field {name}: cell mesh {meta['level']} {cf.mesh_hash}, glass "
          f"{cf.own_glass()}", flush=True)
    res = dict(field=meta, command="python3 " + " ".join([str(Path(sys.argv[0]).resolve().relative_to(REPO))] + sys.argv[1:]),
               question="peak tensile stress in the VPZL-450 glass from the cell's temperature field, against a "
                        "long-term allowable: does the window need shielding?",
               thermal_model_glass_C=cf.own_glass(), analytic=analytic_checks(cf),
               materials={k: dict(E_GPa=v["E"] / 1e9, nu=v["nu"],
                                  cte_per_K=v.get("cte_const") or [(Tk, round(x, 9)) for Tk, x in secant_to_ref(v["cte"], v["cte_ref"])],
                                  cte_reference_K=T_REF, sources=v["sources"]) for k, v in MATERIALS.items()},
               allowable=ALLOWABLE, stress_free_K=T_REF, stretch=STRETCH, mesh_level_sizes_stretched_mm=LEVELS, geometry_notes={},
               assumptions=[
                   "Linear elastic, isotropic, small strain; stress-free at 295.15 K: the glass-to-metal seal's residual "
                   "stress from its manufacture (sealed near the 7056 set point, 477 C) is not included",
                   "Flange mating face held flat (u_y = 0) and frictionless; radial expansion free (the cross's flange "
                   "next to it is 304 at a similar temperature); bolts, knife edge and gasket left out",
                   "No pressure load: 1 atm process gas on both sides of the window (a vacuum pump-down would add a "
                   "plate bending stress of its own)",
                   "Perfect bonds at the seal and the weld; no contact between the sleeve and the flange bore",
                   f"Temperatures from the cell's {meta['level']} thermal mesh"
                   + (" (1 element through the glass, 6 mm in-plane)" if meta["level"] == "coarse" else "")],
               mounts={})
    mounts = [m for m in a.mounts.split(",") if m]
    if not mounts or any(m not in GEOMETRY_NOTES for m in mounts):
        raise SystemExit(f"--mounts takes {', '.join(GEOMETRY_NOTES)}")
    lvmap = {k.strip(): [int(x) for x in v.split(",") if x] for k, v in (kv.split("=") for kv in a.levels.split(";") if kv)}
    for mount in mounts:
        lv = lvmap.get(mount, [1])
        rows = []
        res["geometry_notes"][mount] = GEOMETRY_NOTES[mount]
        for level in lv:
            t0 = time.time()
            nodes_mm, elems, minfo = mesh_viewport(mount, level)
            Tn, mapping = map_temperatures(cf, nodes_mm, elems, mount)
            nod, U, bc, cinfo = run_case(work, f"{mount}_L{level}", nodes_mm, elems, Tn, mount)
            kov = {n for p in ("KOVAR",) if p in elems for _, c in elems[p] for n in c}
            g = glass_report(nodes_mm, elems, nod, kov, Tn)
            row = summarize_level(nod, nodes_mm, elems, minfo, cinfo, mapping, bc, U, g)
            row["seconds"] = round(time.time() - t0, 1)
            rows.append(row)
            pk = g["peak_first_principal"]
            print(f"[{time.strftime('%H:%M:%S')}] {mount} L{level}: {minfo['nodes']} nodes, through-thickness "
                  f"p5 {minfo['glass_through_thickness']['p5']} median {minfo['glass_through_thickness']['median']} | glass peak s1 "
                  f"{pk['value_MPa']} MPa at r {pk['r_mm']} depth {pk['depth_from_vacuum_face_mm']} ({pk['surface']}) | "
                  f"rim hoop {g['rim_hoop_thickness_mean_MPa']} | Kovar vM {row['kovar'] and row['kovar']['max_von_mises_MPa']} "
                  f"| flange vM {row['flange'] and row['flange']['max_von_mises_MPa']} | ccx {cinfo['seconds']} s | "
                  f"frd check {cinfo['check_vs_frd_glass_interior']['max_abs_diff_MPa']} MPa", flush=True)
        ref = [r["glass"]["peak_first_principal"]["value_MPa"] for r in rows]
        refine = [dict(level=r["mesh"]["level"], nodes=r["mesh"]["nodes"],
                       glass_elements=r["mesh"]["elements"]["GLASS"],
                       through_thickness_p5_median=[r["mesh"]["glass_through_thickness"]["p5"],
                                                     r["mesh"]["glass_through_thickness"]["median"]],
                       glass_peak_s1_MPa=r["glass"]["peak_first_principal"]["value_MPa"],
                       glass_peak_s1_away_from_seal_MPa=r["glass"].get("peak_first_principal_0p5mm_from_seal", {}).get("value_MPa"),
                       rim_hoop_mean_MPa=r["glass"]["rim_hoop_thickness_mean_MPa"],
                       center_vac_in_plane_MPa=r["glass"]["center_vacuum_face"]["in_plane_xx_MPa"],
                       center_air_in_plane_MPa=r["glass"]["center_air_face"]["in_plane_xx_MPa"],
                       kovar_vm_MPa=r["kovar"] and r["kovar"]["max_von_mises_MPa"],
                       flange_vm_MPa=r["flange"] and r["flange"]["max_von_mises_MPa"], ccx_s=r["ccx"]["seconds"])
                  for r in rows]
        for i in range(1, len(refine)):
            refine[i]["change_of_peak_vs_previous_pct"] = round(100 * (ref[i] / ref[i - 1] - 1), 2)
            a0 = refine[i - 1]["glass_peak_s1_away_from_seal_MPa"]
            a1 = refine[i]["glass_peak_s1_away_from_seal_MPa"]
            if a0 and a1:
                refine[i]["change_away_from_seal_vs_previous_pct"] = round(100 * (a1 / a0 - 1), 2)
        best = rows[-1]["glass"]["peak_first_principal"]["value_MPa"]
        res["mounts"][mount] = dict(levels=rows, refinement=refine,
                                    allowable_check=dict(peak_s1_finest_MPa=best,
                                                         ratio_to_4MPa=round(best / ALLOWABLE["low_MPa"], 2),
                                                         ratio_to_6MPa=round(best / ALLOWABLE["high_MPa"], 2),
                                                         verdict=verdict(best)))
        (OUT / f"{name}.json").write_text(json.dumps(res, indent=1, default=float) + "\n")       # keep partial results
    res["headline"] = headline(res)
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    if not a.no_sanity:
        res["sanity_uniform_100C"] = {}
        for mount in mounts:
            nodes_mm, elems, minfo = mesh_viewport(mount, 1)
            Tn = {n: T_SANITY for n in nodes_mm}
            nod, U, bc, cinfo = run_case(work, f"{mount}_L1_uniform100C", nodes_mm, elems, Tn, mount)
            kov = {n for p in ("KOVAR",) if p in elems for _, c in elems[p] for n in c}
            g = glass_report(nodes_mm, elems, nod, kov, Tn)
            gid = np.array(sorted(nod["GLASS"]))
            P = np.array([nodes_mm[n] for n in gid])
            S = np.array([nod["GLASS"][n] for n in gid]) / 1e6
            vm = von_mises(S)
            far = np.hypot(P[:, 0], P[:, 2]) < R_G - 2.0
            row = dict(nodes=minfo["nodes"], glass_max_von_mises_MPa=round(float(vm.max()), 4),
                       glass_max_von_mises_2mm_inside_rim_MPa=round(float(vm[far].max()), 4),
                       glass_peak_first_principal=g["peak_first_principal"],
                       glass_center_vacuum_face_s1_MPa=g["center_vacuum_face"]["first_principal_MPa"],
                       kovar=part_vm(nodes_mm, nod, "KOVAR"), flange=part_vm(nodes_mm, nod, "FLANGE"),
                       weld=part_vm(nodes_mm, nod, "WELD"), check_vs_frd=cinfo["check_vs_frd_glass_interior"])
            # free-expansion check: radial expansion of the glass's outer rim and of the flange OD, as e*R from a
            # least-squares fit u_x = tx + e x + w z, u_z = tz + e z - w x over the rim nodes. The fit removes the
            # rigid translation that node A's x support imposes (about 0.06 mm at 100 C); a plain mean of u_r would
            # carry part of it, since the rim nodes are not evenly spread around the circle.
            def ur(ids):
                Q = np.array([nodes_mm[n] for n in ids])
                u = np.array([U[n] for n in ids])
                A = np.zeros((2 * len(ids), 4))
                A[0::2, 0], A[0::2, 2], A[0::2, 3] = 1.0, Q[:, 0], Q[:, 2]
                A[1::2, 1], A[1::2, 2], A[1::2, 3] = 1.0, Q[:, 2], -Q[:, 0]
                b = np.empty(2 * len(ids))
                b[0::2], b[1::2] = u[:, 0], u[:, 2]
                e = np.linalg.lstsq(A, b, rcond=None)[0][2]
                return float(e * np.hypot(Q[:, 0], Q[:, 2]).mean())
            m304, mg = MATERIALS["SS304L"], MATERIALS["KODIAL"]
            a304 = dict((Tk, x) for Tk, x in secant_to_ref(m304["cte"], m304["cte_ref"]))[T_SANITY]
            rimn = [n for n in gid if math.hypot(nodes_mm[n][0], nodes_mm[n][2]) > R_G - 1e-4]     # corner nodes
            row["glass_rim_radial_expansion_mm"] = dict(fe=round(ur(rimn), 5),
                                                        free=round(mg["cte_const"] * (T_SANITY - T_REF) * R_G, 5))
            if "FLANGE" in elems:
                od = [n for n in {n for _, c in elems["FLANGE"] for n in c} if math.hypot(nodes_mm[n][0], nodes_mm[n][2]) > G.RF - 1e-4]
                row["flange_od_radial_expansion_mm"] = dict(fe=round(ur(od), 5), free=round(a304 * (T_SANITY - T_REF) * G.RF, 5))
            res["sanity_uniform_100C"][mount] = row
            print(f"[{time.strftime('%H:%M:%S')}] sanity {mount}: glass vM max {row['glass_max_von_mises_MPa']} "
                  f"(2 mm inside the rim {row['glass_max_von_mises_2mm_inside_rim_MPa']}) MPa, peak s1 "
                  f"{g['peak_first_principal']['value_MPa']} | Kovar {row['kovar']} | flange {row['flange']} | "
                  f"rim exp {row['glass_rim_radial_expansion_mm']} | OD exp {row.get('flange_od_radial_expansion_mm')}",
                  flush=True)
    res["versions"] = versions()
    res["run_seconds"] = round(time.time() - t_start, 1)
    res["date"] = time.strftime("%Y-%m-%d")
    (OUT / f"{name}.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    write_readme()
    print(f"[{time.strftime('%H:%M:%S')}] wrote {OUT / (name + '.json')} ({res['run_seconds']} s)", flush=True)


def write_readme():
    """out/stress/README-viewport.md from every JSON in out/stress."""
    runs = []
    for p in sorted(OUT.glob("*.json")):
        try:
            d = json.loads(p.read_text())
        except json.JSONDecodeError:
            continue
        if "mounts" in d and "headline" in d:
            runs.append((p, d))
    lines = ["# Viewport thermal stress (VPZL-450 glass)", "",
             "Generated by [`stress/viewport_stress.py`](../../stress/viewport_stress.py); rerun it rather than editing "
             "this file. Method and assumptions are in the script's docstring and in each JSON. Mounts: `sleeve` is the "
             "real VPZL-450 Kovar sleeve (library reconstruction), `annulus` the thermal model's simplified 1 mm Kovar "
             "plate (radially stiff, so it pushes the 304L flange's expansion into the glass: an upper bound), `free` "
             "the glass alone (its own temperature field only).", "", "## Command lines", ""]
    lines += [f"- `{p.name}`: `{d['command']}`" for p, d in runs]
    lines += ["", "From the repository root; system python3 (gmsh 4.14, numpy, scipy), CalculiX 2.21 (`ccx`, one thread). "
              "Each run writes `<field>.json` and its CalculiX jobs in `<field>/`.", "", "## Results", "",
              f"Allowable: {ALLOWABLE['low_MPa']:g}-{ALLOWABLE['high_MPa']:g} MPa long-term tensile ({ALLOWABLE['source']}).",
              "", "| field | mount | level | nodes | glass elements through the thickness (p5 / median) | glass peak "
              "first principal (MPa), where | peak 0.5 mm or more from the seal (MPa) | rim hoop, area mean (MPa) | "
              "center in-plane, vacuum / air face (MPa) | Kovar / flange max von Mises (MPa) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for p, d in runs:
        for mount, m in d["mounts"].items():
            for r in m["levels"]:
                g = r["glass"]
                pk = g["peak_first_principal"]
                aw = g.get("peak_first_principal_0p5mm_from_seal")
                tt = r["mesh"]["glass_through_thickness"]
                awv = f"{aw['value_MPa']:.2f}" if aw else "-"
                kv = r["kovar"]["max_von_mises_MPa"] if r["kovar"] else "-"
                fv = r["flange"]["max_von_mises_MPa"] if r["flange"] else "-"
                lines.append(f"| {p.stem} | {mount} | {r['mesh']['level']} | {r['mesh']['nodes']} | {tt['p5']:.1f} / "
                             f"{tt['median']:.1f} | {pk['value_MPa']:.2f}: r {pk['r_mm']:.2f} mm, "
                             f"{pk['depth_from_vacuum_face_mm']:.2f} mm from the vacuum face ({pk['surface']}"
                             f"{', seal' if pk['on_seal'] else ''}) | {awv} | "
                             f"{g['rim_hoop_thickness_mean_MPa']:.2f} | {g['center_vacuum_face']['in_plane_xx_MPa']:.2f} / "
                             f"{g['center_air_face']['in_plane_xx_MPa']:.2f} | {kv} / {fv} |")
    lines += ["", "## Checks and verdicts", ""]
    for p, d in runs:
        an, tg = d["analytic"], d["thermal_model_glass_C"]
        mount0 = "sleeve" if "sleeve" in d["mounts"] else next(iter(d["mounts"]))
        r0 = d["mounts"][mount0]["levels"][-1]
        mg = r0["mapped_temperature_C"]["glass"]
        fd, rp = an["free_disc_thickness_mean"], an["restrained_plate_bending"]
        lines.append(f"- {p.stem}: glass {tg['center_vac']} / {tg['center_air']} C at the vacuum / air center and "
                     f"{tg['rim']} C at the rim in the thermal model ({mg['center_vac']} / {mg['center_air']} / {mg['rim']} C "
                     f"mapped onto the {mount0} level {r0['mesh']['level']} mesh). Free thin disc on the thickness-mean "
                     f"profile: rim hoop {fd['hoop_rim_MPa']} MPa, center {fd['radial_hoop_center_MPa']} MPa. Plate held "
                     f"flat, vacuum face: {-rp['sigma_center_MPa']:+.2f} MPa at the center (vacuum minus air "
                     f"{rp['dT_vac_minus_air_center_K']:+} K) and {-rp['sigma_rim_MPa']:+.2f} MPa at the rim "
                     f"({rp['dT_vac_minus_air_rim_K']:+} K).")
        for k, h in d["headline"].items():
            fe = h["fe_vs_analytic"]
            away = h["refinement_change_away_from_seal_pct"]
            lines.append(f"- {p.stem}, {k} (level {h['level']}): peak {h['peak_s1_MPa']} MPa at {h['where']}; "
                         f"{h['verdict']}. "
                         + (f"Change on refinement {h['refinement_change_pct']} %"
                            f"{f' ({away} % 0.5 mm or more from the seal)' if away is not None else ''}"
                            if h['refinement_change_pct'] is not None else "One level only (refinement in the base case)")
                         + f". FE against the "
                         f"analytic checks: rim hoop {fe['rim_hoop_thickness_mean']['fe']} vs "
                         f"{fe['rim_hoop_thickness_mean']['free_thin_disc']} MPa, mid-plane center "
                         f"{fe['center_mid_plane_in_plane']['fe']} vs {fe['center_mid_plane_in_plane']['free_thin_disc']} "
                         f"MPa, center bending (half the vacuum minus air face stress) "
                         f"{fe['bending_center']['fe_half_difference_vac_minus_air']} vs "
                         f"{fe['bending_center']['restrained_plate']} MPa held flat (0 if free to bend).")
        if d.get("sanity_uniform_100C"):
            parts = []
            for k, v in d["sanity_uniform_100C"].items():
                rx = v["glass_rim_radial_expansion_mm"]
                parts.append(f"{k}: glass von Mises max {v['glass_max_von_mises_MPa']:.2f} MPa "
                             f"({v['glass_max_von_mises_2mm_inside_rim_MPa']:.2f} MPa more than 2 mm inside the rim), "
                             f"glass rim moves out {rx['fe']} mm against {rx['free']} mm free")
            lines.append(f"- {p.stem}, sanity (uniform 100 C; a free glass disc should show no stress): "
                         + "; ".join(parts) + ".")
    (OUT / "README-viewport.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()

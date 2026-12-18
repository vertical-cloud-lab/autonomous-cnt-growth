#!/usr/bin/env python3
"""Zou, van Duin and Sorescu 2012 (Top. Catal. 55, 391) report these numbers for their own Fe/C/H
ReaxFF set, the parent of Islam et al. 2016 (run 8). This script computes the same quantities with
a given parameter set so they can be compared (values from the OSTI accepted manuscript 1081572):

  bcc minus fcc energy        ReaxFF 3.17 kcal/mol (DFT 3.64), p. 393
  bcc lattice constant        ReaxFF 2.84 A (DFT 2.83-2.86, expt 2.86), p. 393
  surface energies (100), (110)  ReaxFF 14.5 and 9.96 kcal/mol (DFT 14.38 and 9.78), p. 394
  Fe3C heat of formation      ReaxFF 5.94 kcal/mol (QM 4.14, expt 4.37), p. 394; also checked at
                              the measured cell (a, b, c = 5.08, 6.73, 4.52 A)
  H2 dissociation on Fe(100), from above the bridge between two fourfold hollows into the two
  hollows: ReaxFF barrier 4.06 and reaction energy -16.99 kcal/mol (DFT 3.87 and about -15), p. 395.
  Here: H-H distance restrained (fix restrain, 2000 kcal/mol/A^2) and scanned, everything else
  relaxed (bottom two Fe layers fixed).

    python published_tests.py --ffield PATH --label NAME --a0 A --out out/NAME_zou2012_tests.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.build import bcc100, bulk
from ase.spacegroup import crystal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lmp_reax import run  # noqa: E402
from screen_ffields import ffield_elements  # noqa: E402

KCAL = 23.0605478  # kcal/mol per eV


def cementite(a, b, c):
    # Pnma Fe3C (Wood et al. 2004 positions): Fe 4c, Fe 8d, C 4c
    return crystal(["Fe", "Fe", "C"], basis=[(0.0367, 0.25, 0.8402), (0.1816, 0.0666, 0.3374), (0.8774, 0.25, 0.4429)],
                   spacegroup=62, cellpar=[a, b, c, 90, 90, 90])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ffield", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--a0", type=float, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ff = str(Path(a.ffield).resolve())
    els = [e for e in ("C", "H", "Fe") if e in ffield_elements(ff)]
    E = lambda at, **kw: run(at, ff, els, **kw)  # noqa: E731
    res = {"label": a.label, "ffield": ff}

    def save():
        Path(a.out).write_text(json.dumps(res, indent=1, default=float) + "\n")

    a0 = a.a0
    bcc = bulk("Fe", "bcc", a=a0, cubic=True).repeat((3, 3, 3))
    eb = E(bcc, relax="iso")["E"] / len(bcc)
    fcc = bulk("Fe", "fcc", a=3.62, cubic=True).repeat((3, 3, 3))
    ef = E(fcc, relax="iso")["E"] / len(fcc)
    res["fcc_minus_bcc_kcal_per_mol"] = (ef - eb) * KCAL
    # surface energies per surface atom (slab energy minus bulk, over the surface atoms of both faces)
    from ase.build import bcc110
    for nm, slab in (("100", bcc100("Fe", size=(2, 2, 8), a=a0, vacuum=10.0, orthogonal=True)),
                     ("110", bcc110("Fe", size=(2, 2, 8), a=a0, vacuum=10.0, orthogonal=True))):
        es = E(slab, relax="pos")["E"]
        nsurf = 2 * (len(slab) // 8)
        area = np.linalg.norm(np.cross(slab.cell[0], slab.cell[1]))
        res[f"surface_{nm}_kcal_per_mol_per_surface_atom"] = (es - len(slab) * eb) / nsurf * KCAL
        res[f"surface_{nm}_J_m2"] = (es - len(slab) * eb) / (2 * area) * 16.0217663
    res["surface_ratio_100_over_110_per_atom"] = (res["surface_100_kcal_per_mol_per_surface_atom"]
                                                 / res["surface_110_kcal_per_mol_per_surface_atom"])
    save()
    # graphite reference
    g = crystal(["C", "C"], basis=[(0, 0, 0.25), (1 / 3, 2 / 3, 0.25)], spacegroup=194,
                cellpar=[2.464, 2.464, 6.711, 90, 90, 120]).repeat((4, 4, 2))
    egr = E(g, relax="aniso")["E"] / len(g)
    for tag, cell, mode in (("relaxed", (5.08, 6.73, 4.52), "aniso"), ("measured_cell", (5.08, 6.73, 4.52), "pos")):
        cm = cementite(*cell).repeat((1, 1, 2))
        r = E(cm, relax=mode, return_atoms=True)
        nfe = cm.get_chemical_symbols().count("Fe")
        nc = cm.get_chemical_symbols().count("C")
        dh = (r["E"] - nfe * eb - nc * egr) / nc  # per formula unit Fe3C
        res[f"Fe3C_dHf_{tag}_kcal_per_mol_fu"] = dh * KCAL
        res[f"Fe3C_dHf_{tag}_eV_per_atom"] = dh / 4
        res[f"Fe3C_cell_{tag}_A"] = [r["box"][0], r["box"][1], r["box"][2] / 2]
    save()
    # H2 dissociation on Fe(100)
    slab = bcc100("Fe", size=(4, 4, 6), a=a0, vacuum=10.0, orthogonal=True)
    zl = np.unique(np.round(slab.positions[:, 2], 3))
    fixz = zl[1] + 0.1
    ztop = zl[-1]
    es = E(slab, relax="pos", fix_below=fixz)["E"]
    h2 = Atoms("H2", positions=[[0, 0, 0], [0.74, 0, 0]], cell=[30, 30, 30], pbc=True)
    h2.center()
    eh2 = E(h2, relax="pos")["E"]
    # surface atom positions in the top layer
    top = slab.positions[np.isclose(slab.positions[:, 2], ztop, atol=0.01)]
    x0, y0 = top[:, 0].min(), top[:, 1].min()
    xb, yb = x0 + a0, y0 + 0.5 * a0  # bridge between (x0+a0, y0) and (x0+a0, y0+a0)
    scan = []
    for d in [0.75, 0.9, 1.05, 1.2, 1.35, 1.5, 1.7, 1.9, 2.1, 2.3, 2.5, 2.7, a0]:
        at = slab.copy()
        at += Atoms("H2", positions=[[xb - d / 2, yb, ztop + 1.2], [xb + d / 2, yb, ztop + 1.2]])
        n = len(at)
        extra = [f"fix hh all restrain bond {n - 1} {n} 2000.0 2000.0 {d:.4f}", "fix_modify hh energy yes"]
        r = E(at, relax="pos", fix_below=fixz, extra=extra, return_atoms=True)
        # energy without the restraint: rerun a single point at the relaxed geometry
        at2 = at.copy()
        at2.positions = r["x"]
        e_pair = E(at2, relax="none")["E"]
        hx = r["x"][-2:]
        scan.append({"d_HH_A": d, "E_vs_slab_plus_gas_H2_kcal": (e_pair - es - eh2) * KCAL,
                     "H_height_A": float(hx[:, 2].mean() - ztop)})
        print(a.label, "H2 scan", d, round(scan[-1]["E_vs_slab_plus_gas_H2_kcal"], 2), flush=True)
    res["H2_Fe100_scan"] = scan
    # final state relaxed without restraint
    at = slab.copy()
    at += Atoms("H2", positions=[[x0 + 0.5 * a0, y0 + 0.5 * a0, ztop + 0.6], [x0 + 1.5 * a0, y0 + 0.5 * a0, ztop + 0.6]])
    efin = E(at, relax="pos", fix_below=fixz)["E"]
    res["H2_Fe100_reaction_energy_kcal"] = (efin - es - eh2) * KCAL
    ev = [s["E_vs_slab_plus_gas_H2_kcal"] for s in scan]
    i = int(np.argmax(ev))
    res["H2_Fe100_barrier_vs_first_point_kcal"] = ev[i] - ev[0]
    res["H2_Fe100_barrier_vs_gas_kcal"] = max(ev)
    res["H2_Fe100_saddle_dHH_A"] = scan[i]["d_HH_A"]
    save()
    print(json.dumps({k: v for k, v in res.items() if not isinstance(v, list)}, indent=1, default=float))


if __name__ == "__main__":
    main()

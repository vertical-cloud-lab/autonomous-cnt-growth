#!/usr/bin/env python3
"""Screen candidate Fe/C/H ReaxFF parameter sets on the properties that matter for ethylene
decomposition and carbon dissolution on an Fe catalyst (run 8 of the simulation wave).

Every test is a static LAMMPS calculation (QEq at every step, tolerance 1e-8; conjugate-gradient
relaxation to a force tolerance of 1e-6 kcal/mol/A). Reference values and their sources are in
../literature/reference_values.csv; this script only computes the force-field numbers.

    python screen_ffields.py --ffield PATH --label NAME --out out/NAME.json

Tests (skipped when the parameter set lacks an element):
  atoms, molecules (H2, CH4, C2H2, C2H4, C2H6) and gas-phase reaction energies;
  graphite and diamond; bcc and fcc Fe (lattice constant, cohesive energy, bulk modulus,
  vacancy); C at the octahedral and tetrahedral sites of bcc Fe (solution energy, migration
  barrier); H at the tetrahedral site; cementite Fe3C (formation energy, lattice);
  C on Fe(100) and Fe(110); H and C2H4 on Fe(110).
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.build import add_adsorbate, bcc100, bcc110, bulk, molecule
from ase.spacegroup import crystal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lmp_reax import run  # noqa: E402

BOX = 40.0  # A, box for isolated atoms and molecules


def ffield_elements(path: str) -> list[str]:
    L = open(path).read().splitlines()
    ngen = int(L[1].split()[0])
    i = 2 + ngen
    nat = int(L[i].split()[0])
    j = i + 4
    els = []
    for _ in range(nat):
        els.append(L[j].split()[0])
        j += 4
    return els


def boxed(at: Atoms) -> Atoms:
    at = at.copy()
    at.set_cell([BOX, BOX, BOX])
    at.center()
    at.pbc = True
    return at


def bm_fit(v, e):
    """Birch-Murnaghan fit; returns V0 (A^3), E0 (eV), B0 (GPa). Falls back to a cubic in V if
    the fit fails (a minimum outside the scanned range is then flagged by NaN)."""
    from ase.eos import EquationOfState
    try:
        eos = EquationOfState(v, e, eos="birchmurnaghan")
        v0, e0, b = eos.fit()
        return v0, e0, b * 160.21766208
    except Exception:  # noqa: BLE001
        p = np.polyfit(v, e, 3)
        dp = np.polyder(p)
        roots = [r.real for r in np.roots(dp) if abs(r.imag) < 1e-12 and min(v) <= r.real <= max(v)]
        if not roots:
            i = int(np.argmin(e))
            return float(v[i]), float(e[i]), float("nan")
        v0 = min(roots, key=lambda r: np.polyval(p, r))
        return v0, float(np.polyval(p, v0)), float(v0 * np.polyval(np.polyder(dp), v0) * 160.21766208)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ffield", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    ff = str(Path(a.ffield).resolve())
    have = ffield_elements(ff)
    els = [e for e in ("C", "H", "Fe") if e in have]
    R: dict = {"label": a.label, "ffield": Path(ff).name, "elements_in_file": have, "results": {}, "notes": []}
    res = R["results"]

    def E(at, **kw):
        return run(at, ff, els, **kw)

    # ---- isolated atoms
    eat = {}
    for s in els:
        eat[s] = E(boxed(Atoms(s, positions=[[0, 0, 0]])))["E"]
    res["E_atom_eV"] = eat

    # ---- molecules and reaction energies (expt: NIST 298 K enthalpies)
    mol = {}
    if "C" in els and "H" in els:
        for name in ("H2", "CH4", "C2H2", "C2H4", "C2H6"):
            r = E(boxed(molecule(name)), relax="pos", return_atoms=True)
            mol[name] = r["E"]
            if name == "C2H4":
                x = r["x"]
                res["C2H4_CC_bond_A"] = float(np.linalg.norm(x[0] - x[1]))
            if name == "H2":
                res["H2_bond_A"] = float(np.linalg.norm(r["x"][0] - r["x"][1]))
        res["E_mol_eV"] = mol
        res["rxn_C2H4_to_C2H2_H2_eV"] = mol["C2H2"] + mol["H2"] - mol["C2H4"]
        res["rxn_C2H4_H2_to_C2H6_eV"] = mol["C2H6"] - mol["C2H4"] - mol["H2"]
        res["rxn_2CH4_to_C2H4_2H2_eV"] = mol["C2H4"] + 2 * mol["H2"] - 2 * mol["CH4"]
        res["De_H2_eV"] = 2 * eat["H"] - mol["H2"]
        res["atomization_C2H4_eV"] = 2 * eat["C"] + 4 * eat["H"] - mol["C2H4"]
    elif "H" in els:
        r = E(boxed(molecule("H2")), relax="pos", return_atoms=True)
        mol["H2"] = r["E"]
        res["H2_bond_A"] = float(np.linalg.norm(r["x"][0] - r["x"][1]))

    # ---- carbon solids
    if "C" in els:
        g = crystal(["C", "C"], basis=[(0, 0, 0.25), (1 / 3, 2 / 3, 0.25)], spacegroup=194,
                    cellpar=[2.464, 2.464, 6.711, 90, 90, 120]).repeat((4, 4, 2))
        r = E(g, relax="aniso", return_atoms=True)
        e_gr = r["E"] / len(g)
        res["graphite_E_per_atom_eV"] = e_gr
        res["graphite_cohesive_eV"] = eat["C"] - e_gr
        res["graphite_c_A"] = r["box"][2] / 2
        res["graphite_a_A"] = r["box"][0] / 4
        d = bulk("C", "diamond", a=3.567, cubic=True).repeat((3, 3, 3))
        r = E(d, relax="iso", return_atoms=True)
        res["diamond_minus_graphite_eV"] = r["E"] / len(d) - e_gr
        res["diamond_a_A"] = r["box"][0] / 3
        # graphene sheet (vacuum 20 A) at the relaxed graphite a
        gs = crystal(["C"], basis=[(1 / 3, 2 / 3, 0)], spacegroup=191,
                     cellpar=[res["graphite_a_A"], res["graphite_a_A"], 20, 90, 90, 120]).repeat((4, 4, 1))
        r = E(gs, relax="pos")
        res["graphene_minus_graphite_eV"] = r["E"] / len(gs) - e_gr

    # ---- iron
    if "Fe" in els:
        vs, es = [], []
        for s in np.linspace(0.96, 1.04, 9):
            at = bulk("Fe", "bcc", a=2.866 * s, cubic=True).repeat((4, 4, 4))
            r = E(at)
            vs.append(at.get_volume() / len(at))
            es.append(r["E"] / len(at))
        v0, e0, b0 = bm_fit(vs, es)
        a0 = (2 * v0) ** (1 / 3)
        res["bcc_a0_A"], res["bcc_E0_eV"], res["bcc_B_GPa"] = a0, e0, b0
        res["bcc_Ecoh_eV"] = eat["Fe"] - e0
        vs, es = [], []
        for s in np.linspace(0.96, 1.04, 9):
            at = bulk("Fe", "fcc", a=3.60 * s, cubic=True).repeat((3, 3, 3))
            r = E(at)
            vs.append(at.get_volume() / len(at))
            es.append(r["E"] / len(at))
        v0f, e0f, b0f = bm_fit(vs, es)
        res["fcc_a0_A"] = (4 * v0f) ** (1 / 3)
        res["fcc_minus_bcc_eV"] = e0f - e0
        # vacancy (relaxed positions at fixed a0)
        perf = bulk("Fe", "bcc", a=a0, cubic=True).repeat((4, 4, 4))
        ep = E(perf, relax="pos")["E"]
        vac = perf.copy()
        del vac[0]
        ev = E(vac, relax="pos")["E"]
        res["vacancy_formation_eV"] = ev - ep * (len(perf) - 1) / len(perf)
        res["E_Fe128_eV"] = ep

        if "C" in els:
            # C at octahedral (a/2, a/2, 0) and tetrahedral (a/2, a/4, 0) sites of a 4x4x4 cell
            for site, frac in (("oct", (0.5, 0.5, 0.0)), ("tet", (0.5, 0.25, 0.0))):
                at = perf.copy()
                at.append("C")
                at.positions[-1] = (np.array(frac) + np.array([1, 1, 1])) * a0  # interior cell
                r = E(at, relax="pos", fixed_ids=[len(at)] if site == "tet" else None)
                res[f"C_{site}_Esol_vs_graphite_eV"] = r["E"] - ep - res["graphite_E_per_atom_eV"]
            res["C_bcc_migration_T_minus_O_eV"] = res["C_tet_Esol_vs_graphite_eV"] - res["C_oct_Esol_vs_graphite_eV"]
            # cementite Fe3C, Pnma (Fasiska and Jeffrey 1965 positions), relaxed
            cem = crystal(["Fe", "Fe", "C"],
                          basis=[(0.036, 0.25, 0.852), (0.186, 0.063, 0.328), (0.890, 0.25, 0.450)],
                          spacegroup=62, cellpar=[5.09, 6.74, 4.52, 90, 90, 90])
            nfe = cem.get_chemical_symbols().count("Fe")
            nc = cem.get_chemical_symbols().count("C")
            cem = cem.repeat((2, 2, 2))
            r = E(cem, relax="aniso", return_atoms=True)
            res["Fe3C_formula_check"] = f"Fe{nfe}C{nc} per cell"
            res["Fe3C_dHf_eV_per_atom"] = (r["E"] - 8 * nfe * e0 - 8 * nc * res["graphite_E_per_atom_eV"]) / len(cem)
            res["Fe3C_abc_A"] = [x / 2 for x in r["box"]]

        if "H" in els:
            at = perf.copy()
            at.append("H")
            at.positions[-1] = (np.array([0.5, 0.25, 0.0]) + 1) * a0
            r = E(at, relax="pos")
            res["H_tet_Esol_vs_halfH2_eV"] = r["E"] - ep - 0.5 * mol["H2"]

        # surfaces: Fe(100) and Fe(110), 6 layers, bottom 2 fixed
        s100 = bcc100("Fe", size=(3, 3, 6), a=a0, vacuum=10.0, orthogonal=True)
        s110 = bcc110("Fe", size=(3, 4, 6), a=a0, vacuum=10.0, orthogonal=True)
        for nm, slab in (("100", s100), ("110", s110)):
            z = slab.positions[:, 2]
            zl = np.unique(np.round(z, 3))
            fixz = zl[1] + 0.1
            rs = E(slab, relax="pos", fix_below=fixz)
            res[f"Fe{nm}_slab_E_eV"] = rs["E"]
            area = np.linalg.norm(np.cross(slab.cell[0], slab.cell[1]))
            res[f"Fe{nm}_surface_energy_J_m2"] = (rs["E"] - len(slab) * e0) / (2 * area) * 16.0218
            if "C" in els:
                at = slab.copy()
                add_adsorbate(at, "C", 0.8, "hollow")
                r = E(at, relax="pos", fix_below=fixz)
                res[f"C_ads_Fe{nm}_hollow_vs_atom_eV"] = r["E"] - rs["E"] - eat["C"]
                res[f"C_ads_Fe{nm}_hollow_vs_graphite_eV"] = r["E"] - rs["E"] - res["graphite_E_per_atom_eV"]
            if "H" in els and nm == "110":
                at = slab.copy()
                add_adsorbate(at, "H", 1.0, "hollow")
                r = E(at, relax="pos", fix_below=fixz)
                res["H_ads_Fe110_vs_halfH2_eV"] = r["E"] - rs["E"] - 0.5 * mol["H2"]
            if "C" in els and "H" in els:
                # C2H4: several starting sites, heights and in-plane rotations; keep the lowest
                best = None
                sites = ("longbridge", "hollow") if nm == "110" else ("bridge", "hollow")
                for site in sites:
                    for h in (1.8,):
                        for rot in (0, 90):
                            m = molecule("C2H4")
                            m.rotate(rot, "z")
                            at = slab.copy()
                            add_adsorbate(at, m, h, site)
                            r = E(at, relax="pos", fix_below=fixz, return_atoms=True)
                            ead = r["E"] - rs["E"] - mol["C2H4"]
                            x = r["x"][len(slab):]
                            L = np.array(r["box"])
                            dcc = x[0] - x[1]
                            dcc -= L * np.round(dcc / L)
                            # bonded topology check: both C keep two H within 1.3 A (min image)
                            nh = []
                            for ic in (0, 1):
                                d = x[2:] - x[ic]
                                d -= L * np.round(d / L)
                                nh.append(int(np.sum(np.linalg.norm(d, axis=1) < 1.35)))
                            rec = {"site": site, "h0": h, "rot": rot, "E_ads_eV": ead,
                                   "CC_A": float(np.linalg.norm(dcc)), "H_per_C": nh}
                            res.setdefault(f"C2H4_ads_Fe{nm}_trials", []).append(rec)
                            intact = nh == [2, 2] and np.linalg.norm(dcc) < 1.7
                            if intact and (best is None or ead < best["E_ads_eV"]):
                                best = rec
                res[f"C2H4_ads_Fe{nm}_best"] = best
    R["wall_s"] = round(time.time() - t0, 1)
    R["python"] = platform.python_version()
    import lammps as _l
    R["lammps"] = _l.__version__ if hasattr(_l, "__version__") else "?"
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(R, indent=1, default=float) + "\n")
    print(json.dumps(R["results"], indent=1, default=float)[:4000])
    print("wall", R["wall_s"], "s")


if __name__ == "__main__":
    main()

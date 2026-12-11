"""Static benchmark of one potential on the Fe-C-H quantities that CNT nucleation and growth hinge on.

    ~/mlenv/<env>/bin/python -I bench_static.py --model mace-mpa-0-m [--tests all|t1,t2]

Every quantity is computed the same way for every potential (same structures, same relaxation
settings), so the table compares potentials, not set-ups. Reference states: carbon is referred to
graphene relaxed with the same potential (PBE puts graphite within a few meV/atom of graphene,
since PBE has almost no interlayer binding), hydrogen to an isolated H2 molecule, iron to bcc Fe.
The DFT and experimental values the results are compared against are in
../literature/reference_values.csv; compare.py makes the error table.

Results go to out/static/<model>.json (one key per quantity, eV unless stated).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.build import bcc100, bcc110, bulk, graphene, molecule, nanotube
from ase.constraints import FixAtoms, FixedPlane
from ase.eos import EquationOfState
from ase.filters import FrechetCellFilter
from ase.optimize import BFGS, FIRE
from ase.spacegroup import crystal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from calculators import MODELS, get_calc  # noqa: E402

FMAX = 0.02  # eV/A, every relaxation
R = {}       # results
CALC = None


def relax(atoms, fmax=FMAX, steps=400, cell=False, mask=None, opt=BFGS):
    atoms.calc = CALC
    obj = FrechetCellFilter(atoms, mask=mask) if cell else atoms
    o = opt(obj, logfile=None)
    conv = o.run(fmax=fmax, steps=steps)
    return float(atoms.get_potential_energy()), bool(conv)


def energy(atoms):
    atoms.calc = CALC
    return float(atoms.get_potential_energy())


# ---------- reference phases ----------

def t_fe_bulk():
    """bcc Fe lattice constant and bulk modulus (EOS), fcc-bcc energy difference."""
    a_s = np.linspace(2.74, 2.94, 11)
    vols, ens = [], []
    for a in a_s:
        at = bulk("Fe", "bcc", a=a, cubic=True)
        vols.append(at.get_volume() / 2); ens.append(energy(at) / 2)
    eos = EquationOfState(vols, ens, eos="birchmurnaghan")
    v0, e0, B = eos.fit()
    a0 = (2 * v0) ** (1 / 3)
    R["fe_bcc_a"] = a0
    R["fe_bcc_B_GPa"] = B * 160.21766208  # eV/A^3 -> GPa
    R["e_fe_bcc"] = e0
    fcc = bulk("Fe", "fcc", a=3.60, cubic=True)
    efcc, _ = relax(fcc, cell=True)
    R["fe_fcc_a"] = float(np.cbrt(fcc.get_volume() / 4) * np.cbrt(4))
    R["dE_fcc_bcc"] = efcc / 4 - e0


def t_carbon_refs():
    """Graphene (the carbon reference), diamond, and C60 relative to graphene."""
    g = graphene(formula="C2", a=2.46, size=(1, 1, 1), vacuum=8.0)
    g.pbc = True
    eg, _ = relax(g, cell=True, mask=[1, 1, 0, 0, 0, 1])
    R["e_graphene"] = eg / 2
    R["graphene_a"] = float(np.linalg.norm(g.cell[0]))
    d = bulk("C", "diamond", a=3.57, cubic=True)
    ed, _ = relax(d, cell=True)
    R["dE_diamond_graphene"] = ed / 8 - R["e_graphene"]
    c60 = molecule("C60"); c60.center(vacuum=7.0); c60.pbc = True
    e60, _ = relax(c60)
    R["dE_C60_graphene"] = e60 / 60 - R["e_graphene"]


def t_h2():
    h2 = molecule("H2"); h2.center(vacuum=7.0); h2.pbc = True
    e, _ = relax(h2)
    R["e_h2"] = e
    R["h2_bond"] = float(h2.get_distance(0, 1))
    c2h4 = molecule("C2H4"); c2h4.center(vacuum=7.0); c2h4.pbc = True
    R["e_c2h4"], _ = relax(c2h4)
    c2h2 = molecule("C2H2"); c2h2.center(vacuum=7.0); c2h2.pbc = True
    R["e_c2h2"], _ = relax(c2h2)
    ch4 = molecule("CH4"); ch4.center(vacuum=7.0); ch4.pbc = True
    R["e_ch4"], _ = relax(ch4)
    # gas-phase reaction energies (DFT-PBE and experiment are well known; sanity check of H)
    R["dE_c2h4_to_c2h2_h2"] = R["e_c2h2"] + R["e_h2"] - R["e_c2h4"]


def cementite():
    # Fe3C, Pnma (No. 62), a = 5.0896, b = 6.7443, c = 4.5248 A; Wyckoff positions after
    # Wood et al., J. Appl. Cryst. 37, 2004 (room temperature neutron data).
    return crystal(["Fe", "Fe", "C"],
                   basis=[(0.0367, 0.25, 0.8402), (0.1816, 0.0666, 0.3374), (0.8774, 0.25, 0.4439)],
                   spacegroup=62, cellpar=[5.0896, 6.7443, 4.5248, 90, 90, 90])


def t_fe3c():
    """Cementite: relaxed cell and formation energy from bcc Fe and graphene."""
    at = cementite()
    assert len(at) == 16 and at.get_chemical_symbols().count("C") == 4, "cementite build"
    e, conv = relax(at, cell=True, steps=600)
    a, b, c = at.cell.lengths()
    R["fe3c_abc"] = [float(a), float(b), float(c)]
    R["fe3c_conv"] = conv
    R["dE_f_fe3c_per_fu"] = (e - 12 * R["e_fe_bcc"] - 4 * R["e_graphene"]) / 4
    R["e_fe3c_cell"] = e
    # carbon vacancy in a 2x1x2 supercell (64 atoms), relaxed at fixed cell
    sc = at * (2, 1, 2)
    e_sc = energy(sc)
    ci = [i for i, s in enumerate(sc.get_chemical_symbols()) if s == "C"][0]
    del sc[ci]
    ev, _ = relax(sc)
    R["E_vac_C_fe3c"] = ev + R["e_graphene"] - e_sc


def fe_supercell(n=3):
    return bulk("Fe", "bcc", a=R["fe_bcc_a"], cubic=True) * (n, n, n)


def t_c_in_bcc():
    """C solution energy at the octahedral site of bcc Fe (54 Fe, fixed cell), the tetrahedral
    site with C held on it (its saddle by symmetry), and the migration barrier between them."""
    a = R["fe_bcc_a"]
    host = fe_supercell(3)
    e_host = energy(host)
    R["e_fe54"] = e_host
    oct_pos = np.array([1.5, 1.5, 1.0]) * a
    tet_pos = np.array([1.5, 1.25, 1.0]) * a
    s_oct = host.copy(); s_oct += Atoms("C", positions=[oct_pos])
    e_oct, c1 = relax(s_oct)
    s_tet = host.copy(); s_tet += Atoms("C", positions=[tet_pos])
    s_tet.set_constraint(FixAtoms(indices=[len(s_tet) - 1]))
    e_tet, c2 = relax(s_tet)
    R["E_sol_C_oct_bcc"] = e_oct - e_host - R["e_graphene"]
    R["E_tet_minus_oct_bcc"] = e_tet - e_oct
    R["c_in_bcc_conv"] = [c1, c2]
    R["_c_oct_struct"] = s_oct  # used by NEB below (not saved)


def t_c_neb_bcc():
    """NEB of C between neighboring octahedral sites in bcc Fe (54 Fe), climbing image, 5 images."""
    from ase.mep import NEB
    a = R["fe_bcc_a"]
    ini = R.pop("_c_oct_struct")
    fin = fe_supercell(3); fin += Atoms("C", positions=[np.array([1.5, 1.0, 1.0]) * a])
    relax(fin)
    images = [ini] + [ini.copy() for _ in range(5)] + [fin]
    for im in images:
        im.calc = get_calc_cached()
    neb = NEB(images, climb=True, allow_shared_calculator=True)
    neb.interpolate(mic=True)
    FIRE(neb, logfile=None).run(fmax=0.05, steps=250)
    es = [float(im.get_potential_energy()) for im in images]
    R["E_mig_C_bcc_neb"] = max(es) - es[0]
    R["neb_C_bcc_profile"] = [e - es[0] for e in es]


def get_calc_cached():
    return CALC


def t_c_in_fcc():
    """C at the octahedral site of fcc Fe (2x2x2 conventional, 32 Fe, the model's relaxed fcc)."""
    afcc = R.get("fe_fcc_a", 3.52)
    host = bulk("Fe", "fcc", a=afcc, cubic=True) * (2, 2, 2)
    e_host = energy(host)
    s = host.copy(); s += Atoms("C", positions=[np.array([0.5, 0.5, 0.5]) * afcc])
    e, _ = relax(s)
    R["E_sol_C_oct_fcc"] = e - e_host - R["e_graphene"]


def slab110(n=(3, 4, 4)):
    # 48 Fe, 4 layers, 8.5 x 8.0 A (x along [001], y along [1-10]); bottom two layers fixed
    s = bcc110("Fe", size=n, a=R["fe_bcc_a"], vacuum=8.0, orthogonal=True)
    s.pbc = True
    s.info = {}  # ASE's adsorbate_info holds arrays, which MACE's state check can't compare
    z = s.positions[:, 2]
    s.set_constraint(FixAtoms(mask=z < z.min() + 2.5))
    return s


def slab100(n=(3, 3, 4)):
    # 36 Fe, 4 layers, 8.5 x 8.5 A; bottom two layers fixed
    s = bcc100("Fe", size=n, a=R["fe_bcc_a"], vacuum=8.0)
    s.pbc = True
    s.info = {}
    z = s.positions[:, 2]
    s.set_constraint(FixAtoms(mask=z < z.min() + 2.0))
    return s


def t_surfaces():
    """Surface energies of Fe(110), Fe(100) (unrelaxed bottom, relaxed top, averaged two sides)."""
    for name, mk in (("110", slab110), ("100", slab100)):
        s = mk()
        e_unrel = energy(s.copy())
        e_rel, _ = relax(s)
        n = len(s)
        area = np.linalg.norm(np.cross(s.cell[0], s.cell[1]))
        # unrelaxed both sides: gamma_u; relaxation lowers only the top side
        g_u = (e_unrel - n * R["e_fe_bcc"]) / (2 * area)
        g = g_u + (e_rel - e_unrel) / area
        R[f"gamma_fe{name}_Jm2"] = g * 16.0217663
        R[f"_slab{name}"] = (s, e_rel)


def top_atom(s):
    """The top-layer atom nearest the middle of the cell (sites are offsets from it)."""
    z = s.positions[:, 2]
    top = np.where(z > z.max() - 0.3)[0]
    mid = (s.cell[0, :2] + s.cell[1, :2]) / 2
    return s.positions[top[np.argmin(np.linalg.norm(s.positions[top, :2] - mid, axis=1))]]


def flat(mol):
    """ASE's C2H4 and C2H2 have C-C along z (C2H4 in the y-z plane): lay them flat, C-C along x."""
    m = molecule(mol)
    m.rotate(90, "y")
    return m


def ads_energy(slab_key, ads: Atoms, xy_offset, height, e_ref_gas):
    s0, e_slab = R[slab_key]
    s = s0.copy()
    p0 = top_atom(s)
    a = ads.copy()
    com = a.get_center_of_mass() if len(a) > 1 else a.positions[0]
    a.translate(np.array([p0[0] + xy_offset[0], p0[1] + xy_offset[1], p0[2] + height]) - com)
    s += a
    s.set_constraint(s0.constraints)
    e, conv = relax(s, steps=600)
    return e - e_slab - e_ref_gas, s, conv


def t_adsorption():
    """C, H, C2H4 and C2H2 on Fe(110); C on and under Fe(100). Each started at the listed sites and
    relaxed; the lowest energy is kept. Fe(110) sites (x along [001], y along [1-10]):
    long bridge (a/2, 0), quasi-threefold (a/2, a*sqrt(2)/8), short bridge (a/4, a*sqrt(2)/4)."""
    a = R["fe_bcc_a"]
    eg, eh = R["e_graphene"], R.get("e_h2", np.nan) / 2
    LB, TF, SB = (a / 2, 0.0), (a / 2, a * np.sqrt(2) / 8), (a / 4, a * np.sqrt(2) / 4)
    hollow100 = (a / 2, a / 2)
    e, s, _ = ads_energy("_slab100", Atoms("C"), hollow100, 0.4, eg)
    R["E_ads_C_fe100_hollow_vs_graphene"] = e
    t_c_sub100()
    res = {}
    for nm, off in (("LB", LB), ("3F", TF)):
        res[nm] = ads_energy("_slab110", Atoms("C"), off, 0.9, eg)[0]
    R["E_ads_C_fe110_sites_vs_graphene"] = res
    R["E_ads_C_fe110_vs_graphene"] = min(res.values())
    if R["model"] == "deepcnt-22":  # no hydrogen in DeepCNT-22
        return
    R["E_ads_H_fe110_vs_halfH2"] = ads_energy("_slab110", Atoms("H"), TF, 1.0, eh)[0]
    if R.get("_atoms_only"):
        return
    for mol, key in (("C2H4", "c2h4"), ("C2H2", "c2h2")):
        best = None
        for off in (SB, LB):
            e, st, _ = ads_energy("_slab110", flat(mol), off, 1.9, R[f"e_{key}"])
            if best is None or e < best[0]:
                best = (e, st)
        R[f"E_ads_{key}_fe110"] = best[0]
        R[f"_ads_{key}_struct"] = best[1]


def t_adsorption_atoms():
    """t_adsorption without C2H4 and C2H2 on Fe(110) (not scored; the slowest part for slow potentials)."""
    R["_atoms_only"] = True
    try:
        t_adsorption()
    finally:
        R.pop("_atoms_only", None)


def t_c_sub100():
    """C at the first subsurface octahedral site of Fe(100). In bcc(100) the second-layer Fe sits right
    under the surface hollow, so the subsurface octahedral site is under a bridge site (a/2, 0), one
    interlayer spacing (a/2) below the top layer (Jiang and Carter, Surf. Sci. 583, 60 (2005))."""
    a = R["fe_bcc_a"]
    e2, s2, _ = ads_energy("_slab100", Atoms("C"), (a / 2, 0.0), -a / 2, R["e_graphene"])
    R["E_C_fe100_subsurface_vs_graphene"] = e2
    zs = s2.positions[:-1, 2].max()
    R["C_fe100_subsurface_depth_A"] = float(zs - s2.positions[-1, 2])


def t_h_in_bcc():
    a = R["fe_bcc_a"]
    host = fe_supercell(3)
    e_host = R.get("e_fe54") or energy(host)
    s = host.copy(); s += Atoms("H", positions=[np.array([1.5, 1.25, 1.0]) * a])
    e, _ = relax(s)
    R["E_sol_H_tet_bcc_vs_halfH2"] = e - e_host - R["e_h2"] / 2


def t_nanotubes():
    """Strain energy of single-wall tubes relative to graphene, and graphene edge energies."""
    out = {}
    for n, m in ((5, 5), (6, 6), (8, 8), (10, 10), (12, 12), (9, 0), (10, 0), (14, 0), (17, 0)):
        t = nanotube(n, m, length=2 if m else 4, bond=1.42, vacuum=7.0)
        t.pbc = True
        e, _ = relax(t, cell=True, mask=[0, 0, 1, 0, 0, 0], steps=400)
        pos = t.positions[:, :2] - t.positions[:, :2].mean(axis=0)
        d = 2 * np.mean(np.linalg.norm(pos, axis=1))
        out[f"{n},{m}"] = {"d_A": float(d), "dE_per_atom": e / len(t) - R["e_graphene"]}
    R["cnt_strain"] = out
    ds = np.array([v["d_A"] for v in out.values()])
    es = np.array([v["dE_per_atom"] for v in out.values()])
    R["cnt_strain_C_eVA2"] = float(np.sum(es / ds ** 2) / np.sum(1 / ds ** 4))  # E = C/d^2, least squares
    # graphene ribbon edges (unpassivated, not reconstructed), energy per edge length
    from ase.build import graphene_nanoribbon
    for kind, n in (("zigzag", 6), ("armchair", 6)):
        g = graphene_nanoribbon(n, 2, type=kind, saturated=False, C_C=R["graphene_a"] / np.sqrt(3), vacuum=8.0)
        g.pbc = True
        L = float(g.cell[2, 2])
        e, _ = relax(g, steps=600)
        R[f"edge_{kind}_eV_per_A"] = (e - len(g) * R["e_graphene"]) / (2 * L)


TESTS = {
    "fe_bulk": t_fe_bulk,
    "carbon_refs": t_carbon_refs,
    "h2": t_h2,
    "fe3c": t_fe3c,
    "c_in_bcc": t_c_in_bcc,
    "c_neb_bcc": t_c_neb_bcc,
    "c_in_fcc": t_c_in_fcc,
    "h_in_bcc": t_h_in_bcc,
    "surfaces": t_surfaces,
    "adsorption": t_adsorption,
    "adsorption_atoms": t_adsorption_atoms,
    "nanotubes": t_nanotubes,
    "c_sub100": t_c_sub100,
}
NEEDS_H = {"h2", "h_in_bcc"}


def main():
    global CALC
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--tests", default="all")
    a = ap.parse_args()
    tests = list(TESTS) if a.tests == "all" else a.tests.split(",")
    out = HERE / "out" / "static"; out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    CALC = get_calc(a.model)
    prev = out / f"{a.model}.json"
    if prev.exists() and a.tests != "all":  # a partial rerun updates the earlier results
        R.update(json.loads(prev.read_text()))
    R["model"] = a.model; R["desc"] = MODELS[a.model][2]
    R.setdefault("timing_s", {}); R.setdefault("errors", {})
    for t in tests:
        R["errors"].pop(t, None)
    for t in tests:
        if a.model == "deepcnt-22" and t in NEEDS_H:
            continue
        ts = time.time()
        try:
            TESTS[t]()
        except Exception as ex:
            R["errors"][t] = f"{type(ex).__name__}: {str(ex)[:300]}"
            traceback.print_exc()
        R["timing_s"][t] = round(time.time() - ts, 1)
        print(f"[{a.model}] {t} done in {R['timing_s'][t]} s", flush=True)
        save = {k: v for k, v in R.items() if not k.startswith("_")}
        (out / f"{a.model}.json").write_text(json.dumps(save, indent=1, default=float))
    print(f"[{a.model}] all done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()

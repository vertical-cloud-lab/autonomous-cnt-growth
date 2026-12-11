"""Minimal LAMMPS/ReaxFF energy and relaxation helper for the force-field screening (run 8).

Structures come from ASE; every data file declares three atom types in a fixed order (C, H, Fe, or
whatever --elements gives), so one pair_coeff line serves every structure. Energies are returned in
eV (LAMMPS units real: kcal/mol). QEq charges are equilibrated at every step (tolerance 1e-8 for
statics).
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

import numpy as np
from lammps import lammps

KCAL2EV = 0.0433641043  # 1 kcal/mol in eV
MASS = {"C": 12.011, "H": 1.008, "Fe": 55.845, "O": 15.999, "Ni": 58.693}


def write_data(atoms, path: Path, elements: list[str]) -> None:
    cell = atoms.get_cell()
    if not np.allclose(cell, np.diag(np.diag(cell))):
        # triclinic: LAMMPS needs a lower-triangular cell
        from ase.calculators.lammps import Prism
        p = Prism(cell)
        xhi, yhi, zhi, xy, xz, yz = p.get_lammps_prism()
        pos = p.vector_to_lammps(atoms.get_positions(), wrap=True)
        tri = True
    else:
        xhi, yhi, zhi = np.diag(cell)
        xy = xz = yz = 0.0
        pos = atoms.get_positions()
        tri = False
    with open(path, "w") as f:
        f.write("ase structure for reaxff screening\n\n")
        f.write(f"{len(atoms)} atoms\n{len(elements)} atom types\n\n")
        f.write(f"0 {xhi:.10f} xlo xhi\n0 {yhi:.10f} ylo yhi\n0 {zhi:.10f} zlo zhi\n")
        if tri:
            f.write(f"{xy:.10f} {xz:.10f} {yz:.10f} xy xz yz\n")
        f.write("\nMasses\n\n")
        for i, e in enumerate(elements, 1):
            f.write(f"{i} {MASS[e]}\n")
        f.write("\nAtoms # charge\n\n")
        for i, (s, r) in enumerate(zip(atoms.get_chemical_symbols(), pos), 1):
            f.write(f"{i} {elements.index(s) + 1} 0.0 {r[0]:.10f} {r[1]:.10f} {r[2]:.10f}\n")


def run(atoms, ffield: str, elements: list[str], relax: str = "none", fix_below: float | None = None,
        qeq_tol: float = 1e-8, steps: int = 20000, extra: list[str] | None = None, return_atoms=False,
        fixed_ids: list[int] | None = None):
    """Energy (eV) of `atoms`, optionally relaxed.

    relax: 'none' (single point), 'pos' (positions at fixed cell), 'iso' (positions and isotropic
    cell), 'aniso' (positions and the three cell lengths). fix_below: atoms with z below this (A) are
    held fixed (slab bottoms). fixed_ids: 1-based atom ids held fixed (e.g. a C atom on a saddle).
    """
    tmp = Path(tempfile.mkdtemp(prefix="reaxbench_"))
    data = tmp / "data"
    write_data(atoms, data, elements)
    lmp = lammps(cmdargs=["-screen", "none", "-log", str(tmp / "log.lammps"), "-nocite"])
    pbc = "p p p"
    cmds = [
        "units real", "atom_style charge", "atom_modify map array", f"boundary {pbc}", f"read_data {data}",
        "pair_style reaxff NULL checkqeq yes safezone 3.0 mincap 400 minhbonds 150", f"pair_coeff * * {ffield} {' '.join(elements)}",
        f"fix qeq all qeq/reaxff 1 0.0 10.0 {qeq_tol} reaxff", "neighbor 2.0 bin",
        "neigh_modify every 1 delay 0 check yes", "thermo_style custom step pe press vol",
    ]
    for c in cmds:
        lmp.command(c)
    if extra:
        for c in extra:
            lmp.command(c)
    groups = []
    if fix_below is not None:
        lmp.command(f"region low block INF INF INF INF INF {fix_below} units box")
        lmp.command("group low region low")
        groups.append("low")
    if fixed_ids:
        lmp.command(f"group pinned id {' '.join(str(i) for i in fixed_ids)}")
        groups.append("pinned")
    if groups:
        lmp.command(f"group frozen union {' '.join(groups)}" if len(groups) > 1 else f"group frozen union {groups[0]}")
        lmp.command("fix freeze frozen setforce 0.0 0.0 0.0")
    if relax == "none":
        lmp.command("run 0")
    else:
        if relax in ("iso", "aniso"):
            lmp.command(f"fix br all box/relax {relax} 0.0 vmax 0.002")
        lmp.command("min_style cg")
        lmp.command(f"minimize 0.0 1.0e-6 {steps} {10 * steps}")
        if relax in ("iso", "aniso"):
            lmp.command("unfix br")
            lmp.command(f"minimize 0.0 1.0e-6 {steps} {10 * steps}")
    e = lmp.get_thermo("pe") * KCAL2EV
    vol = lmp.get_thermo("vol")
    out = {"E": e, "vol": vol, "n": len(atoms)}
    if return_atoms:
        boxlo, boxhi, xy, yz, xz, _pbc, _flag = lmp.extract_box()
        x = np.array(lmp.numpy.extract_atom("x"))[: len(atoms)].copy()
        ids = np.array(lmp.numpy.extract_atom("id"))[: len(atoms)].copy()
        order = np.argsort(ids)
        out["x"] = x[order]
        out["box"] = (np.array(boxhi) - np.array(boxlo)).tolist()
        q = np.array(lmp.numpy.extract_atom("q"))[: len(atoms)].copy()
        out["q"] = q[order]
    lmp.close()
    for p in tmp.iterdir():
        p.unlink()
    tmp.rmdir()
    return out

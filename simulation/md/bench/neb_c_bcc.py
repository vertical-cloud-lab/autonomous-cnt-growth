#!/usr/bin/env python3
"""Climbing-image NEB for C hopping in bcc Fe with a ReaxFF set (run 8).

With the Islam et al. 2016 C/H/Fe set the octahedral site is not a minimum: C relaxes about 0.29 A
off center toward one of the four far Fe neighbors (migration_path.py). The hop to the next
octahedral site through the tetrahedral site therefore joins two off-center minima related by the
S4 operation of the tetrahedral site: near (1/2,1/2,0)a displaced (-d,-d,0) and near (1/2,0,0)a
displaced (0,+d,+d). Both ends are relaxed first; the Fe lattice is re-centered so that no image
slides rigidly. ASE NEB (climbing image, FIRE, fmax 0.02 eV/A) with LAMMPS through LAMMPSlib.

Status (run 8, 2026-12-11): on the runner it did not converge in 1500 FIRE steps. The images left the
path (one C ended outside the cell, energies of tens of eV), so the output was kept as
out/islam2016_neb_not_converged.json and gives no barrier. drag_c_bcc.py replaces it. Likely next
steps if it is retried: fewer images, a plain NEB before climbing, a smaller FIRE maxstep, and a
check of the image energies every few steps.

    python neb_c_bcc.py --ffield PATH --a0 A --out out/NAME_neb.json [--n 4] [--images 9]
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
from ase.build import bulk
from ase.calculators.lammpslib import LAMMPSlib
from ase.constraints import FixAtoms
from ase.mep import NEB
from ase.optimize import BFGS, FIRE


def calc(ff, tol):
    return LAMMPSlib(lmpcmds=["pair_style reaxff NULL checkqeq yes safezone 3.0 mincap 400 minhbonds 150",
                              f"pair_coeff * * {ff} C H Fe", f"fix qeq all qeq/reaxff 1 0.0 10.0 {tol} reaxff"],
                     atom_types={"C": 1, "H": 2, "Fe": 3}, atom_type_masses={"C": 12.011, "H": 1.008, "Fe": 55.845},
                     lammps_header=["units real", "atom_style charge", "atom_modify map array sort 0 0"],
                     log_file=None, keep_alive=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ffield", required=True)
    ap.add_argument("--a0", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--images", type=int, default=9)
    ap.add_argument("--d", type=float, default=0.29)
    a = ap.parse_args()
    t0 = time.time()
    ff = str(Path(a.ffield).resolve())
    perf = bulk("Fe", "bcc", a=a.a0, cubic=True).repeat((a.n, a.n, a.n))
    c0 = (a.n // 2) * a.a0
    ends = []
    # pin the Fe atom farthest from the path so the lattice cannot slide
    mid = np.array([0.5, 0.25, 0.0]) * a.a0 + c0
    L = a.n * a.a0
    dd = perf.positions - mid
    dd -= L * np.round(dd / L)
    far = int(np.argmax(np.linalg.norm(dd, axis=1)))
    for site, disp in ((np.array([0.5, 0.5, 0.0]), np.array([-a.d, -a.d, 0.0])),
                       (np.array([0.5, 0.0, 0.0]), np.array([0.0, a.d, a.d]))):
        at = perf.copy()
        at.append("C")
        at.positions[-1] = site * a.a0 + c0 + disp
        at.set_constraint(FixAtoms(indices=[far]))
        at.calc = calc(ff, 1e-8)
        BFGS(at, logfile=None).run(fmax=0.005, steps=2000)
        ends.append(at)
    e_ends = [float(x.get_potential_energy()) for x in ends]
    images = [ends[0]]
    for _ in range(a.images - 2):
        im = ends[0].copy()
        im.set_constraint(FixAtoms(indices=[far]))
        im.calc = calc(ff, 1e-8)
        images.append(im)
    images.append(ends[1])
    neb = NEB(images, climb=True, method="improvedtangent", allow_shared_calculator=False)
    neb.interpolate(mic=True)
    opt = FIRE(neb, logfile=None)
    conv = opt.run(fmax=0.02, steps=1500)
    E = np.array([float(im.get_potential_energy()) for im in images])
    pos = [im.positions[-1].copy() for im in images]
    res = {"ffield": ff, "a0": a.a0, "cell": f"{a.n}x{a.n}x{a.n}", "images": a.images, "converged": bool(conv),
           "E_rel_eV": (E - E[0]).tolist(), "end_energy_difference_eV": e_ends[1] - e_ends[0],
           "barrier_eV": float(E.max() - E[0]), "saddle_image": int(np.argmax(E)),
           "C_positions_A": [p.tolist() for p in pos], "wall_s": round(time.time() - t0, 1)}
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    print("barrier", round(res["barrier_eV"], 3), "converged", conv, "E", np.round(E - E[0], 3))


if __name__ == "__main__":
    main()

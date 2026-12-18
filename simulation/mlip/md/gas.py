"""An Fe particle in C2H4 and H2 at growth temperatures: what happens in the first picoseconds.

    ~/mlenv/<env>/bin/python -I gas.py --model mattersim-1m --T 1073 --n-c2h4 12 --n-h2 8 --ps 10

Fe38 (or Fe55, --nfe) in a 20 A periodic box with ethylene and hydrogen placed at random at least
3.5 A from the particle and 3 A from each other (about 400 to 600 bar: MD needs collisions in
picoseconds, not microseconds). Hydrogen carries mass 2 (deuterium) so a 0.75 fs step stays stable;
that slows hydrogen's motion by sqrt(2) but leaves energies and barriers unchanged. Langevin MD.

Every 100 fs it counts: C2H4 intact in the gas, adsorbed carbon-containing species, C-H bonds left,
H2 left, H on the particle, carbon atoms that lost all hydrogen, carbon dissolved (>= 4 Fe), C-C
bonds. Writes out/gas_<model>_T<T>.json (every 0.5 ps) and an .extxyz frame every --frame-ps (default 0.5 ps).
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.build import molecule
from ase.io import write
from ase.neighborlist import neighbor_list

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "bench"))
from calculators import get_calc  # noqa: E402
from md_tools import A_FCC, dump_json, langevin  # noqa: E402


def fe_cluster(n):
    g = np.arange(-3, 4)
    basis = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]])
    pts = np.array([(np.array([i, j, k]) + b) * A_FCC for i in g for j in g for k in g for b in basis])
    c = np.array([0.25, 0.25, 0.25]) * A_FCC if n == 38 else np.zeros(3)
    d = np.linalg.norm(pts - c, axis=1)
    return pts[np.argsort(d, kind="stable")[:n]]


def build(nfe, n_c2h4, n_h2, box, seed):
    rng = np.random.default_rng(seed)
    fe = fe_cluster(nfe)
    at = Atoms(f"Fe{nfe}", positions=fe + box / 2)
    at.set_cell([box] * 3); at.pbc = True
    rfe = np.linalg.norm(fe, axis=1).max()
    centers = []
    for kind, cnt in (("C2H4", n_c2h4), ("H2", n_h2)):
        for _ in range(cnt):
            for _t in range(10000):
                c = rng.uniform(0, box, 3)
                dc = c - box / 2
                if np.linalg.norm(dc) < rfe + 3.5:
                    continue
                if centers:
                    dd = np.array(centers) - c
                    dd -= box * np.round(dd / box)
                    if np.min(np.linalg.norm(dd, axis=1)) < 3.0 + (1.0 if kind == "C2H4" else 0.5):
                        continue
                break
            else:
                raise SystemExit("could not place molecules; enlarge the box")
            centers.append(c)
            m = molecule(kind)
            m.rotate(rng.uniform(0, 360), rng.normal(size=3))
            m.translate(c - m.get_center_of_mass())
            at += m
    at.wrap()
    masses = at.get_masses(); masses[np.array(at.get_chemical_symbols()) == "H"] = 2.014
    at.set_masses(masses)
    return at


def census(at):
    sym = np.array(at.get_chemical_symbols())
    i, j, d = neighbor_list("ijd", at, {("C", "H"): 1.25, ("H", "C"): 1.25, ("C", "C"): 1.75, ("H", "H"): 0.95,
                                         ("C", "Fe"): 2.3, ("Fe", "C"): 2.3, ("H", "Fe"): 2.0, ("Fe", "H"): 2.0})
    ic = np.where(sym == "C")[0]; ih = np.where(sym == "H")[0]
    nH = np.zeros(len(at), int); nC = np.zeros(len(at), int); nFe = np.zeros(len(at), int); nHH = np.zeros(len(at), int)
    for a, b in zip(i, j):
        sa, sb = sym[a], sym[b]
        if sa == "C" and sb == "H": nH[a] += 1
        if sa == "C" and sb == "C": nC[a] += 1
        if sa in "CH" and sb == "Fe": nFe[a] += 1
        if sa == "H" and sb == "H": nHH[a] += 1
    hc = np.zeros(len(at), int)
    for a, b in zip(i, j):
        if sym[a] == "H" and sym[b] == "C":
            hc[a] += 1
    return {"CH_bonds": int(nH[ic].sum()),
            "CC_bonds": int(nC[ic].sum() // 2),
            "C_on_Fe": int(np.sum(nFe[ic] >= 1)),
            "C_bare": int(np.sum(nH[ic] == 0)),
            "C_dissolved": int(np.sum((nFe[ic] >= 4) & (nH[ic] == 0))),
            "H2_left": int(np.sum(nHH[ih] >= 1) // 2),
            "H_on_Fe": int(np.sum((nFe[ih] >= 1) & (hc[ih] == 0))),
            "C2H4_intact_gas": int(np.sum((nH[ic] == 2) & (nC[ic] == 1) & (nFe[ic] == 0)) // 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--T", type=float, default=1073)
    ap.add_argument("--nfe", type=int, default=38)
    ap.add_argument("--n-c2h4", type=int, default=12)
    ap.add_argument("--n-h2", type=int, default=8)
    ap.add_argument("--box", type=float, default=20.0)
    ap.add_argument("--ps", type=float, default=10.0)
    ap.add_argument("--dt", type=float, default=0.75)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--frame-ps", type=float, default=0.5,
                    help="extxyz frame interval, a multiple of the 0.1 ps census (ORC's J2 keeps 0.1 ps)")
    a = ap.parse_args()
    out = HERE / "out"; out.mkdir(exist_ok=True)
    tag = f"gas_{a.model}_T{a.T:.0f}_s{a.seed}"
    frame_every = max(1, int(round(a.frame_ps * 10)))
    at = build(a.nfe, a.n_c2h4, a.n_h2, a.box, a.seed)
    calc = get_calc(a.model)
    dyn = langevin(at, calc, a.T, a.dt, seed=a.seed + 3)
    res = {"model": a.model, "T_K": a.T, "nFe": a.nfe, "n_c2h4": a.n_c2h4, "n_h2": a.n_h2, "box_A": a.box,
           "dt_fs": a.dt, "H_mass": 2.014, "t_ps": [0.0], "census": [census(at)], "s_per_step": None}
    every = int(round(100 / a.dt)); nblocks = int(a.ps * 10)
    t0 = time.time()
    for b in range(nblocks):
        tb = time.time()
        dyn.run(every)
        res["t_ps"].append((b + 1) / 10); res["census"].append(census(at))
        res["s_per_step"] = (time.time() - t0) / ((b + 1) * every)
        res["s_per_step_last_block"] = (time.time() - tb) / every  # without the first block's start-up (GPU)
        if (b + 1) % frame_every == 0:
            write(out / f"{tag}.extxyz", at, append=True)
        if (b + 1) % 5 == 0:
            dump_json(out / f"{tag}.json", res)
            print(f"{tag} t={(b+1)/10:.1f} ps {res['census'][-1]} {res['s_per_step']:.3f} s/step", flush=True)
    dump_json(out / f"{tag}.json", res)


if __name__ == "__main__":
    main()

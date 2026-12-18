"""Set-up uncertainty of the static benchmark: how much do the key numbers move with cell size, slab
thickness, relaxation threshold and float precision? Run for one or two potentials; the spread is the
numerical uncertainty quoted next to the error table.

    ~/mlenv/<env>/bin/python -I convergence.py --model mattersim-1m

Checks (same definitions as bench_static.py):
  C solution energy and tetrahedral-octahedral difference in bcc Fe: 3x3x3 (54 Fe) vs 4x4x4 (128 Fe);
  C on Fe(100) hollow vs graphene: 4-layer vs 6-layer slab;
  relaxation threshold fmax 0.02 vs 0.005 eV/A for the 54-atom C solution energy.
Writes out/convergence/<model>.json.
"""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.build import bcc100, bulk
from ase.constraints import FixAtoms

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_static as bs  # noqa: E402
from calculators import get_calc  # noqa: E402


def c_in_bcc(n, fmax):
    a = bs.R["fe_bcc_a"]
    host = bulk("Fe", "bcc", a=a, cubic=True) * (n, n, n)
    e_host = bs.energy(host)
    c = n // 2
    s_oct = host.copy(); s_oct += Atoms("C", positions=[np.array([c + 0.5, c + 0.5, c]) * a])
    e_oct, _ = bs.relax(s_oct, fmax=fmax, steps=800)
    s_tet = host.copy(); s_tet += Atoms("C", positions=[np.array([c + 0.5, c + 0.25, c]) * a])
    s_tet.set_constraint(FixAtoms(indices=[len(s_tet) - 1]))
    e_tet, _ = bs.relax(s_tet, fmax=fmax, steps=800)
    return e_oct - e_host - bs.R["e_graphene"], e_tet - e_oct


def c_on_100(layers):
    a = bs.R["fe_bcc_a"]
    s = bcc100("Fe", size=(3, 3, layers), a=a, vacuum=8.0); s.pbc = True; s.info = {}
    z = s.positions[:, 2]
    s.set_constraint(FixAtoms(mask=z < z.min() + (layers / 2 - 0.5) * a / 2 + 0.1))  # bottom half fixed
    e_slab, _ = bs.relax(s)
    p0 = bs.top_atom(s)
    t = s.copy(); t += Atoms("C", positions=[[p0[0] + a / 2, p0[1] + a / 2, p0[2] + 0.4]])
    t.set_constraint(s.constraints)
    e, _ = bs.relax(t)
    return e - e_slab - bs.R["e_graphene"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    a = ap.parse_args()
    bs.CALC = get_calc(a.model)
    bs.R["model"] = a.model
    d = json.loads((HERE / "out" / "static" / f"{a.model}.json").read_text())
    bs.R["fe_bcc_a"] = d["fe_bcc_a"]; bs.R["e_graphene"] = d["e_graphene"]
    res = {"model": a.model, "dtype": os.environ.get("MACE_DTYPE", "model default")}
    res["n3_fmax0.02"] = c_in_bcc(3, 0.02)
    res["n3_fmax0.005"] = c_in_bcc(3, 0.005)
    res["n4_fmax0.02"] = c_in_bcc(4, 0.02)
    res["c100_4layers"] = c_on_100(4)
    res["c100_6layers"] = c_on_100(6)
    out = HERE / "out" / "convergence"; out.mkdir(parents=True, exist_ok=True)
    (out / f"{a.model}.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, default=float))


if __name__ == "__main__":
    main()

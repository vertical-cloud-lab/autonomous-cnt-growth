#!/usr/bin/env python3
"""Write a LAMMPS data file of an Fe55 particle with n dissolved carbon atoms (md_tools.fe55_c), atom
types 1 = Fe, 2 = C, in a cubic box, for in.csupply.lmp (DeepCNT-22 type map: Fe C).

    python make_data.py --nc 0 --box 40 --out data.fe55
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "md"))
from ase.io import write  # noqa: E402
from md_tools import fe55_c  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--nc", type=int, default=0)
ap.add_argument("--box", type=float, default=40.0)
ap.add_argument("--out", default="data.fe55")
a = ap.parse_args()
at = fe55_c(a.nc, box=a.box)
write(a.out, at, format="lammps-data", specorder=["Fe", "C"], masses=True, atom_style="atomic")
com = at.positions.mean(axis=0)
print(f"wrote {a.out}: {len(at)} atoms, box {a.box} A, particle center {com.round(3).tolist()}")

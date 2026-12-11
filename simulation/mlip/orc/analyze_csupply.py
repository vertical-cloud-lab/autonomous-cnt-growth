#!/usr/bin/env python3
"""Classify the carbon in every frame of a carbon-supply trajectory (LAMMPS dump, types 1 = Fe, 2 = C)
with md_tools.carbon_state, and write a summary JSON: per frame, how many C atoms are dissolved, on the
surface, C-C bonded, in networks of 5 or more, the largest carbon cluster, and the fraction of Fe surface
atoms covered by networked carbon (1 = encapsulated).

    python analyze_csupply.py traj.lammpstrj --T 1100 --k 2 --out summary.json
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from ase.io import iread

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "md"))
from md_tools import carbon_state  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("traj")
ap.add_argument("--T", type=float, required=True)
ap.add_argument("--k", type=float, required=True, help="feed rate, per ns")
ap.add_argument("--dt-fs", type=float, default=2.0)
ap.add_argument("--out", default="summary.json")
a = ap.parse_args()
by_step = {}
for i, at in enumerate(iread(a.traj, format="lammps-dump-text", index=":")):
    sym = np.where(at.get_atomic_numbers() == 1, "Fe", "C")  # dump types 1, 2 read as H, He
    at.set_chemical_symbols(list(sym))
    st = carbon_state(at)
    st["step"] = int(at.info.get("timestep", i))
    st["t_ns"] = st["step"] * a.dt_fs * 1e-6
    by_step[st["step"]] = st  # a resumed run rewrites the frames after its restart point: keep the later copy
frames = [by_step[k] for k in sorted(by_step)]
Path(a.out).write_text(json.dumps({"T_K": a.T, "k_per_ns": a.k, "frames": frames}, indent=0))
last = frames[-1]
print(f"T={a.T} k={a.k}/ns frames={len(frames)} last: {last}")

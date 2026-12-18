#!/usr/bin/env python3
"""Steady 3D references for the transients: PR 89's run3d.py (unchanged physics: options/c_case.py's
chtMultiRegionSimpleFoam on the coarse mesh) at this folder's points, with its outputs in out/steady3d/ instead of
sweep-c/out/3d/. Each gives the steady state a transient must end at, and the gas field a coupled run starts from.

    CHT_NP=3 python options/transient-c/steady3d.py doe/steady3d.csv --only 0
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sweep-c"))
import run3d as R  # noqa: E402

R.OUT3 = HERE / "out" / "steady3d"
R.C.HERE = HERE            # design paths are relative to this folder

if __name__ == "__main__":
    R.main()

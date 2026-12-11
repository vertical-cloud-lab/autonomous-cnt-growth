#!/usr/bin/env python3
"""Download every model of one family into its cache on an ORC login node (compute nodes have no internet), and
check that each loads and gives an energy for a 2-atom bcc Fe cell on the CPU.

    conda activate mlip-orb; python -I prefetch_models.py --family orb      (orc_mlip.sh setup runs it per family)

Model names and loaders are ../bench/calculators.py's. DeepCNT-22 comes from fetch_models.sh (DEEPCNT_PB).
"""
import argparse
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bench"))
os.environ.setdefault("DEVICE", "cpu")
# The check runs on the CPU, so hide every GPU: ORC's login nodes have their own GPU in Prohibited compute mode, and
# TensorFlow (DeePMD, GRACE) and ORB's torch.compile open a CUDA context even for a CPU energy, which failed 5 of 15
# models in the first ORC session (2026-12-11; results/README.md).
os.environ["CUDA_VISIBLE_DEVICES"] = ""
from ase.build import bulk  # noqa: E402
from calculators import MODELS, get_calc  # noqa: E402

GATED = {"uma-s-1p1-omat", "uma-s-1p1-oc20"}  # Hugging Face sign-in; not used on ORC

ap = argparse.ArgumentParser()
ap.add_argument("--family", required=True)
a = ap.parse_args()
names = [m for m, v in MODELS.items() if v[0] == a.family and m not in GATED]
bad = 0
for m in names:
    t0 = time.time()
    try:
        at = bulk("Fe", "bcc", a=2.83, cubic=True)
        at.calc = get_calc(m)
        e = at.get_potential_energy() / len(at)
        print(f"{m}: loaded, {e:.4f} eV/atom on bcc Fe ({time.time() - t0:.0f} s)", flush=True)
    except Exception as ex:  # report and go on: one family's model failing must not hide the others
        bad += 1
        print(f"{m}: FAILED {type(ex).__name__}: {str(ex)[:200]}", flush=True)
sys.exit(1 if bad else 0)

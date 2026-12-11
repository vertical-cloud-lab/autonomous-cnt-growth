#!/usr/bin/env python3
"""Same structures, same potential, two machines: does a potential give the runner's energies on the GPU?

    python -I energy_check.py --model mace-mpa-0-m --write-ref    # on the runner: add its energies to ref_energies.json
    python -I energy_check.py --model mace-mpa-0-m --check out.json  # on ORC (DEVICE=cuda): compare, write out.json

Three fixed structures in ref_structures.extxyz (written by --make-structures on the runner, run 11 resume,
2026-12-11): Fe54 bcc with one octahedral C (bulk Fe-C), Fe55 with 20 C (the carbon-supply particle), and
Fe55 with 8 C2H4 and 6 H2 (the gas runs; skipped for DeepCNT-22, which has no H). Pass criterion: energy per
atom within 1e-3 eV/atom and the largest force-component difference within 0.05 eV/A (float32 on both
machines; GPU kernels change the last digits, not more). A model that fails is not used on ORC until the
difference is understood.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bench")); sys.path.insert(0, str(HERE.parent / "md"))
STRUCT = HERE / "ref_structures.extxyz"
REF = HERE / "ref_energies.json"
TOL_E, TOL_F = 1e-3, 0.05


def make_structures():
    from ase import Atoms
    from ase.build import bulk
    from ase.io import write
    from gas import build
    from md_tools import fe55_c
    a = 2.832
    fe = bulk("Fe", "bcc", a=a, cubic=True) * (3, 3, 3)
    fe += Atoms("C", positions=[np.array([1.5, 1.5, 1.0]) * a])
    fe.info["name"] = "fe54_c_oct"
    p = fe55_c(20, box=24.0, seed=3)
    p.rattle(0.05, seed=4)
    p.info["name"] = "fe55_c20"
    g = build(55, 8, 6, 20.0, 5)
    g.info["name"] = "fe55_c2h4x8_h2x6"
    write(STRUCT, [fe, p, g])
    print(f"wrote {STRUCT.name}: {[s.info['name'] for s in (fe, p, g)]}")


def evaluate(model):
    from ase.io import read
    from calculators import get_calc
    calc = get_calc(model)
    out = {}
    for at in read(STRUCT, ":"):
        name = at.info["name"]
        if model == "deepcnt-22" and "H" in at.get_chemical_symbols():
            continue
        at.calc = calc
        out[name] = {"e_per_atom": float(at.get_potential_energy()) / len(at),
                     "forces": np.asarray(at.get_forces()).round(5).tolist()}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model")
    ap.add_argument("--make-structures", action="store_true")
    ap.add_argument("--write-ref", action="store_true")
    ap.add_argument("--check", metavar="OUT_JSON")
    a = ap.parse_args()
    if a.make_structures:
        make_structures()
        return
    res = evaluate(a.model)
    if a.write_ref:
        ref = json.loads(REF.read_text()) if REF.exists() else {}
        ref[a.model] = res
        # one model per line, so adding a model is a one-line diff
        REF.write_text("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in sorted(ref.items())) + "\n}\n")
        print(a.model, {k: round(v["e_per_atom"], 6) for k, v in res.items()})
        return
    ref = json.loads(REF.read_text())[a.model]
    rows, ok = {}, True
    for name, v in res.items():
        de = v["e_per_atom"] - ref[name]["e_per_atom"]
        df = float(np.max(np.abs(np.array(v["forces"]) - np.array(ref[name]["forces"]))))
        passed = abs(de) <= TOL_E and df <= TOL_F
        ok &= passed
        rows[name] = {"dE_per_atom_eV": de, "max_dF_eV_A": df, "pass": passed}
    Path(a.check).write_text(json.dumps({"model": a.model, "pass": ok, "structures": rows}, indent=1))
    print(a.model, "PASS" if ok else "FAIL", {k: (f"{r['dE_per_atom_eV']:.1e}", f"{r['max_dF_eV_A']:.1e}") for k, r in rows.items()})


if __name__ == "__main__":
    main()

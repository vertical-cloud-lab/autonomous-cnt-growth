"""Energy and force errors of one potential on DFT-labeled Fe-C configurations from CNT growth.

The test set of DeepCNT-22 (Hedman et al., Nat. Commun. 15, 4076 (2024); Zenodo 10.5281/zenodo.10215578,
CC BY-SA 4.0) holds 2,297 configurations sampled from CNT growth on Fe13 to Fe55 clusters (Fe-C,
Fe-only and C-only), labeled with VASP, spin-polarized optB86b-vdW (their INCAR: GGA = MK,
PARAM1 = 0.1234, PARAM2 = 1.0, AGGAC = 0, LUSE_VDW), 600 eV cutoff. The foundation potentials were
trained on PBE or PBE+U, so:

- forces are compared directly (the functional difference adds a little to the error, which is stated
  as a caveat, not removed);
- energies are compared after fitting one reference energy per element (Fe, C) by least squares, which
  removes the constant offsets between codes, pseudopotentials and functionals. The error reported is
  the RMSE per atom of what is left.

A fixed, stratified random subset (seed 0) is used for every potential:
    python -I bench_dataset.py --model mattersim-1m [--n 300]
Writes out/dataset/<model>.json (summary and per-structure values).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from ase.db import connect

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from calculators import MODELS, get_calc  # noqa: E402

DB = Path.home() / "data/deepcnt22/x/test.db"


def subset(n, seed=0):
    db = connect(DB)
    rows = list(db.select())
    groups = {"FeC": [], "Fe": [], "C": []}
    for r in rows:
        s = r.symbols
        has_fe, has_c = "Fe" in s, "C" in s
        groups["FeC" if (has_fe and has_c) else ("Fe" if has_fe else "C")].append(r.id)
    rng = np.random.default_rng(seed)
    want = {"FeC": int(n * 0.7), "Fe": int(n * 0.15), "C": n - int(n * 0.7) - int(n * 0.15)}
    ids = []
    for g, k in want.items():
        ids += [(g, int(i)) for i in rng.choice(groups[g], size=min(k, len(groups[g])), replace=False)]
    return db, ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--stride", type=int, default=1,
                    help="every stride-th structure of the subset (2 for the slowest potentials; compare.py "
                         "then compares every potential on the structures they share)")
    a = ap.parse_args()
    out = HERE / "out" / "dataset"; out.mkdir(parents=True, exist_ok=True)
    db, ids = subset(a.n)
    ids = ids[::a.stride]
    calc = get_calc(a.model)
    recs = []
    t0 = time.time()
    for g, i in ids:
        row = db.get(id=i)
        at = row.toatoms()
        e_ref = float(np.ravel(row.data["energy"])[0]); f_ref = np.asarray(row.data["forces"]).reshape(-1, 3)
        at.calc = calc
        e = float(at.get_potential_energy()); f = np.asarray(at.get_forces())
        sym = np.array(at.get_chemical_symbols())
        df = f - f_ref
        recs.append({"id": i, "group": g, "n": len(at), "nFe": int((sym == "Fe").sum()), "nC": int((sym == "C").sum()),
                     "e_ref": e_ref, "e": e,
                     "f_sq_Fe": float((df[sym == "Fe"] ** 2).sum()), "f_sq_C": float((df[sym == "C"] ** 2).sum()),
                     "f_abs": float(np.abs(df).sum()), "f_ref_rms": float(np.sqrt((f_ref ** 2).mean()))})
    dt = time.time() - t0
    nfe = np.array([r["nFe"] for r in recs]); nc = np.array([r["nC"] for r in recs])
    n = np.array([r["n"] for r in recs])
    de = np.array([r["e_ref"] - r["e"] for r in recs])
    A = np.vstack([nfe, nc]).T
    mu, *_ = np.linalg.lstsq(A, de, rcond=None)
    resid = (de - A @ mu) / n
    ncomp = 3 * n.sum()
    f_rmse = float(np.sqrt(sum(r["f_sq_Fe"] + r["f_sq_C"] for r in recs) / ncomp))
    f_rmse_fe = float(np.sqrt(sum(r["f_sq_Fe"] for r in recs) / (3 * nfe.sum())))
    f_rmse_c = float(np.sqrt(sum(r["f_sq_C"] for r in recs) / (3 * nc.sum())))
    f_mae = float(sum(r["f_abs"] for r in recs) / ncomp)
    # bootstrap over structures for the uncertainty of the RMSEs
    rng = np.random.default_rng(1)
    bs_f, bs_e = [], []
    fsq = np.array([r["f_sq_Fe"] + r["f_sq_C"] for r in recs])
    for _ in range(500):
        k = rng.integers(0, len(recs), len(recs))
        bs_f.append(np.sqrt(fsq[k].sum() / (3 * n[k].sum())))
        mu_b, *_ = np.linalg.lstsq(A[k], de[k], rcond=None)
        bs_e.append(np.sqrt(np.mean(((de[k] - A[k] @ mu_b) / n[k]) ** 2)))
    by_group = {}
    for g in ("FeC", "Fe", "C"):
        m = np.array([r["group"] == g for r in recs])
        by_group[g] = {"n_struct": int(m.sum()),
                       "e_rmse_meV_atom": float(np.sqrt(np.mean(resid[m] ** 2)) * 1000),
                       "f_rmse": float(np.sqrt(fsq[m].sum() / (3 * n[m].sum())))}
    summ = {"model": a.model, "desc": MODELS[a.model][2], "n_struct": len(recs), "n_atoms": int(n.sum()), "stride": a.stride,
            "e_rmse_meV_atom": float(np.sqrt(np.mean(resid ** 2)) * 1000),
            "e_rmse_meV_atom_bs_sd": float(np.std(bs_e) * 1000),
            "f_rmse_eV_A": f_rmse, "f_rmse_bs_sd": float(np.std(bs_f)), "f_mae_eV_A": f_mae,
            "f_rmse_Fe": f_rmse_fe, "f_rmse_C": f_rmse_c,
            "ref_force_rms": float(np.sqrt(np.mean([r["f_ref_rms"] ** 2 for r in recs]))),
            "mu_fit_eV": {"Fe": float(mu[0]), "C": float(mu[1])}, "by_group": by_group,
            "seconds": round(dt, 1), "s_per_atom_eval": dt / n.sum()}
    (out / f"{a.model}.json").write_text(json.dumps({"summary": summ, "records": recs}, indent=0))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()

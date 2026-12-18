"""Adsorption and the first decomposition barriers of acetylene and ethylene on Fe(100) (NEB).

    ~/mlenv/<env>/bin/python -I bench_neb.py --model mattersim-1m [--reactions c2h2_cc,c2h2_ch,c2h4_ch]

Fe(100) because that is where the DFT references are (../literature/reference_values.csv: C2H2 -> 2 CH
1.25 eV from two studies; first C-H scission of C2H2 0.38 or 0.96 eV; adsorption C2H2 -2.83 eV,
C2H4 -0.83 eV, PW91 with zero-point energy). The 36-atom Fe(100) slab of bench_static.py (3 x 3,
four layers, bottom two fixed) at the potential's own lattice constant; the same starting geometries
for every potential:
  c2h2_cc  C2H2* -> CH* + CH*   (C-C scission)
  c2h2_ch  C2H2* -> C2H* + H*   (first C-H scission)
  c2h4_ch  C2H4* -> C2H3* + H*  (first C-H scission)
  c2h4_ads, c2h2_ads   adsorption only (the initial state, no NEB): the cheap way to get both
                       adsorption energies for every potential
  c2h2_ccd C2H2* -> CH* + CH* as a constrained C-C drag instead of an NEB: d(C-C) is stepped from its
           relaxed value to 3.0 A (0.1 A steps, one CH unit pulled along the bond, the other left where it is) and every
           other coordinate is relaxed at each point (FixDistance below, FIRE to 0.05 eV/A). The barrier
           is the highest point. This is how Lee et al. 2002 (PRB 66, 081403) got their 1.25 eV, and
           it does not depend on guessing the final state: with three images on a busy runner the
           NEB let the CH fragment drift 5.5 A and gave no clean maximum (GRACE-2L-OAM, 2026-12-11).
           The drag snaps from the intact branch to the broken one between two points (GRACE-2L-OMAT
           dropped 0.46 eV between 1.79 and 1.89 A), so the interval after the highest point is
           re-scanned in 0.02 A steps until the snap: "Ea" is the highest point of both scans, an upper
           bound on the saddle along this coordinate. A climbing-image NEB started from the drag's frames
           (--neb-refine) is not used: on GRACE-2L-OMAT its images slid back to the two end states, left
           d(C-C) from 1.39 to 2.77 A unsampled and reported 0.03 eV (2026-12-11).
Results are merged into an existing out/neb/<model>.json, so reactions can be added in later passes.
The initial state is the molecule laid flat with its center over a fourfold hollow, C-C along [100],
then relaxed; its energy against the clean slab and the gas molecule is the adsorption energy. The
final state moves the leaving H (or one CH) to the nearest free hollow 2.5 to 3.2 A away and relaxes.
Five intermediate images, IDPP interpolation, climbing image, FIRE to 0.1 eV/A (at most 250 steps):
on the runner the barrier is good to about 0.05 eV, enough to rank potentials against a 0.1 to 0.3 eV
DFT spread. Writes out/neb/<model>.json.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.build import molecule
from ase.constraints import FixAtoms, FixConstraint
from ase.mep import NEB
from ase.optimize import BFGS, FIRE

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_static as bs  # noqa: E402
from calculators import MODELS, get_calc  # noqa: E402


def setup(model):
    bs.CALC = get_calc(model)
    bs.R["model"] = model
    prev = HERE / "out" / "static" / f"{model}.json"
    if prev.exists():
        d = json.loads(prev.read_text())
        bs.R["fe_bcc_a"] = d["fe_bcc_a"]
    else:
        bs.t_fe_bulk()


def relax(at, fmax=0.05, steps=400):
    at.calc = bs.CALC
    BFGS(at, logfile=None).run(fmax=fmax, steps=steps)
    return float(at.get_potential_energy())


def initial(mol):
    a = bs.R["fe_bcc_a"]
    s = bs.slab100()
    p0 = bs.top_atom(s)
    m = bs.flat(mol)
    m.translate(np.array([p0[0] + a / 2, p0[1] + a / 2, p0[2] + 1.4]) - m.get_center_of_mass())
    n_slab = len(s)
    s += m  # the slab's FixAtoms constraint carries over
    return s, n_slab


def hollow_sites(s):
    """Fourfold hollow sites of the Fe(100) top layer, as points."""
    a = bs.R["fe_bcc_a"]
    z = s.positions[:, 2]
    top = s.positions[(z > z.max() - 0.3)]
    return np.array([[p[0] + a / 2, p[1] + a / 2, p[2]] for p in top])


def final_from(ini, n_slab, move_idx, ref_idx):
    """Move atoms move_idx (an H, or a CH pair) to the free 3F site ~2.7 A from atom ref_idx."""
    fin = ini.copy()
    zs = ini.positions[:n_slab, 2].max()
    sites = hollow_sites(ini[:n_slab])
    ref = ini.positions[ref_idx]
    keep = [i for i in range(n_slab, len(ini)) if i not in move_idx]
    cand = []
    for st in sites:
        dxy = st[:2] - ref[:2]
        dxy -= np.round(dxy / ini.cell.lengths()[:2]) * ini.cell.lengths()[:2]
        d = np.linalg.norm(dxy)
        dk = ini.positions[keep, :2] - st[:2]
        dk -= np.round(dk / ini.cell.lengths()[:2]) * ini.cell.lengths()[:2]
        dmin = np.min(np.linalg.norm(dk, axis=1))
        cand.append((abs(d - 2.8) + (5 if dmin < 1.4 else 0), st))
    st = min(cand, key=lambda c: c[0])[1]
    shift = np.array([st[0], st[1], zs + 0.8]) - ini.positions[move_idx[0]]
    for i in move_idx:
        fin.positions[i] += shift
    return fin


def run_neb(ini, fin, nimg=5, steps=250):
    images = [ini] + [ini.copy() for _ in range(nimg)] + [fin]
    for im in images:
        im.calc = bs.CALC
    neb = NEB(images, climb=True, allow_shared_calculator=True, method="improvedtangent")
    try:
        neb.interpolate(method="idpp", mic=True)
    except Exception:
        neb.interpolate(mic=True)
    conv = FIRE(neb, logfile=None).run(fmax=0.1, steps=steps)
    es = np.array([float(im.get_potential_energy()) for im in images])
    return es - es[0], bool(conv)


class FixDistance(FixConstraint):
    """d(i, j) held at d: positions corrected along the bond, and the relative force along it removed (the two
    atoms have the same mass here, C and C). Not ASE's FixBondLength: its iteration wants a 1e-13 tolerance that
    float32 forces (ORB) never reach, and it stopped with "Did not converge" (2026-12-11)."""

    def __init__(self, i, j, d):
        self.i, self.j, self.d = int(i), int(j), float(d)

    def get_removed_dof(self, atoms):
        return 1

    def adjust_positions(self, atoms, new):
        v = new[self.j] - new[self.i]
        r = np.linalg.norm(v)
        corr = 0.5 * (r - self.d) * v / r
        new[self.i] += corr
        new[self.j] -= corr

    def adjust_forces(self, atoms, forces):
        v = atoms.positions[self.j] - atoms.positions[self.i]
        u = v / np.linalg.norm(v)
        fi, fj = float(np.dot(forces[self.i], u)), float(np.dot(forces[self.j], u))
        mean = 0.5 * (fi + fj)
        forces[self.i] -= (fi - mean) * u
        forces[self.j] -= (fj - mean) * u

    def todict(self):
        return {"name": "FixDistance", "kwargs": {"i": self.i, "j": self.j, "d": self.d}}


def drag(ini, n_slab, i, j, d_end=3.0, dd=0.1, fmax=0.05, steps=300, fine_dd=0.02):
    """Constrained bond-length scan of atoms i, j (each moved with the H atoms bonded to it)."""
    at = ini.copy()
    base = list(ini.constraints)
    sym = at.get_chemical_symbols()
    def frag(c):
        return [c] + [k for k in range(n_slab, len(at)) if sym[k] == "H" and at.get_distance(k, c) < 1.3]
    fi, fj = frag(i), frag(j)
    d0 = at.get_distance(i, j)
    targets = np.arange(d0, d_end + 1e-6, dd)
    ds, es, conv, frames = [], [], [], []
    for d in targets:
        v = at.positions[j] - at.positions[i]
        v /= np.linalg.norm(v)
        step = d - at.get_distance(i, j)
        at.positions[fj] += v * step   # one CH pulled toward the next hollow, the other left in place: a symmetric
                                       # pull left both CH on bridge sites with nothing to break the symmetry
        at.set_constraint(base + [FixDistance(i, j, d)])
        at.calc = bs.CALC
        ok = FIRE(at, logfile=None).run(fmax=fmax, steps=steps)
        ds.append(float(at.get_distance(i, j)))
        es.append(float(at.get_potential_energy()))
        conv.append(bool(ok))
        fr = at.copy(); fr.set_constraint(base); frames.append(fr)
    e0 = es[0]
    es = np.array(es) - e0
    # the drag snaps from the intact branch to the broken one between two points; the highest point is a step
    # before the snap, and 0.1 A of a 3 to 4 eV/A slope is 0.3 eV, so re-scan that interval in 0.02 A steps
    k = int(np.argmax(es))
    fine = []
    if 0 < k < len(es) - 1:
        at = frames[k].copy()
        for d in np.arange(ds[k] + fine_dd, ds[k + 1] - 1e-6, fine_dd):
            v = at.positions[j] - at.positions[i]
            v /= np.linalg.norm(v)
            at.positions[fj] += v * (d - at.get_distance(i, j))
            at.set_constraint(base + [FixDistance(i, j, d)])
            at.calc = bs.CALC
            FIRE(at, logfile=None).run(fmax=fmax, steps=steps)
            e = float(at.get_potential_energy()) - e0
            fine.append((float(at.get_distance(i, j)), e))
            if e < (fine[-2][1] if len(fine) > 1 else es[k]) - 0.1:   # snapped
                break
    # let the end point go: does it stay apart (a real 2 CH* state) or recombine?
    end = frames[-1].copy(); end.set_constraint(base); end.calc = bs.CALC
    FIRE(end, logfile=None).run(fmax=fmax, steps=steps)
    d_free = float(end.get_distance(i, j))
    e_free = float(end.get_potential_energy())
    return np.array(ds), es, conv, d_free, e_free, frames, fine


def neb_from_path(frames, nimg=7, steps=200):
    """Climbing-image NEB started from a drag's relaxed frames (no interpolation): the saddle between drag points,
    where a drag can jump from one valley to another."""
    idx = np.unique(np.round(np.linspace(0, len(frames) - 1, nimg + 2)).astype(int))
    images = [frames[k].copy() for k in idx]
    for im in images:
        im.calc = bs.CALC
    neb = NEB(images, climb=True, allow_shared_calculator=True, method="improvedtangent")
    conv = FIRE(neb, logfile=None).run(fmax=0.1, steps=steps)
    es = np.array([float(im.get_potential_energy()) for im in images])
    return es - es[0], bool(conv)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--reactions", default="c2h2_cc,c2h2_ch,c2h4_ch")
    ap.add_argument("--nimg", type=int, default=5, help="intermediate images (3 on a busy runner)")
    ap.add_argument("--steps", type=int, default=250)
    ap.add_argument("--neb-refine", action="store_true", help="c2h2_ccd: also a climbing-image NEB from the drag frames")
    a = ap.parse_args()
    out = HERE / "out" / "neb"; out.mkdir(parents=True, exist_ok=True)
    setup(a.model)
    res = {"model": a.model, "desc": MODELS[a.model][2], "reactions": {}}
    prev = out / f"{a.model}.json"
    if prev.exists():  # add to the earlier passes
        res = json.loads(prev.read_text())
        res.setdefault("reactions", {})
    for rx in a.reactions.split(","):
        t0 = time.time()
        try:
            mol = "C2H4" if rx.startswith("c2h4") else "C2H2"
            ini, n_slab = initial(mol)
            e_ini = relax(ini)
            slab = ini[:n_slab].copy(); slab.set_constraint(ini.constraints)
            e_slab = relax(slab)
            g = molecule(mol); g.center(vacuum=7.0); g.pbc = True
            e_gas = relax(g)
            e_ads = e_ini - e_slab - e_gas
            if rx.endswith("_ads"):
                res["reactions"][rx] = {"E_ads_initial": float(e_ads), "seconds": round(time.time() - t0, 1)}
                print(a.model, rx, res["reactions"][rx], flush=True)
                (out / f"{a.model}.json").write_text(json.dumps(res, indent=1))
                continue
            sym = ini.get_chemical_symbols()
            ic = [i for i in range(n_slab, len(ini)) if sym[i] == "C"]
            ih = [i for i in range(n_slab, len(ini)) if sym[i] == "H"]
            if rx == "c2h2_ccd":
                ds, prof, convs, d_free, e_free, frames, fine = drag(ini, n_slab, ic[0], ic[1])
                k = int(np.argmax(prof))
                neb_part = {"Ea_coarse": float(prof[k]), "fine": [[round(x, 3), round(y, 4)] for x, y in fine]}
                if fine and max(y for _, y in fine) > prof[k]:
                    kf = int(np.argmax([y for _, y in fine]))
                    neb_part["Ea_fine"], neb_part["d_TS_fine_A"] = fine[kf][1], fine[kf][0]
                if a.neb_refine:  # off by default: it collapsed on GRACE-2L-OMAT (see the docstring)
                    try:
                        nprof, nconv = neb_from_path(frames, steps=a.steps)
                        neb_part.update({"Ea_neb_from_drag": float(nprof.max()), "neb_profile": [round(float(x), 4) for x in nprof],
                                         "neb_converged": nconv})
                    except Exception as ex:
                        neb_part["neb_error"] = f"{type(ex).__name__}: {str(ex)[:200]}"
                res["reactions"][rx] = {"E_ads_initial": float(e_ads), "Ea": float(max(prof[k], neb_part.get("Ea_fine", -9))),
                                        "d_TS_A": float(neb_part.get("d_TS_fine_A", ds[k])),
                                        "max_at_end": bool(k == len(prof) - 1), "dE_end_constrained": float(prof[-1]),
                                        "dE_end_released": float(e_free - e_ini), "d_CC_end_released_A": d_free,
                                        "d_CC_A": [round(x, 3) for x in ds], "profile": [round(float(x), 4) for x in prof],
                                        "points_converged": int(sum(convs)), "points": len(convs), "method": "drag",
                                        **neb_part, "seconds": round(time.time() - t0, 1)}
                print(a.model, rx, {k2: v for k2, v in res["reactions"][rx].items() if k2 not in ("d_CC_A", "profile", "neb_profile")}, flush=True)
                (out / f"{a.model}.json").write_text(json.dumps(res, indent=1))
                continue
            if rx.endswith("_ch"):
                # the H bonded to the first C, leaving away from the other C
                hs = [h for h in ih if ini.get_distance(h, ic[0]) < 1.3]
                h = max(hs, key=lambda k: ini.get_distance(k, ic[1]))
                fin = final_from(ini, n_slab, [h], ic[0])
            else:
                # C-C scission: move the second CH unit
                h2 = [h for h in ih if ini.get_distance(h, ic[1]) < 1.3]
                fin = final_from(ini, n_slab, [ic[1]] + h2, ic[0])
            e_fin = relax(fin)
            # did the final state stay dissociated?
            if rx.endswith("_ch"):
                d_end = fin.get_distance(h, ic[0])
            else:
                d_end = fin.get_distance(ic[0], ic[1])
            prof, conv = run_neb(ini, fin, a.nimg, a.steps)
            res["reactions"][rx] = {"E_ads_initial": float(e_ads), "Ea": float(prof.max()), "dE": float(prof[-1]), "profile": prof.tolist(),
                                    "converged": conv, "final_separation_A": float(d_end), "nimg": a.nimg, "steps": a.steps,
                                    "seconds": round(time.time() - t0, 1)}
        except Exception as ex:
            res["reactions"][rx] = {"error": f"{type(ex).__name__}: {str(ex)[:300]}"}
        print(a.model, rx, res["reactions"][rx], flush=True)
        (out / f"{a.model}.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

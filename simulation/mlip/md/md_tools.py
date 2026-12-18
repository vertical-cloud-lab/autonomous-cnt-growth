"""Shared builders and analysis for run 11's MD on the runner (ASE molecular dynamics).

Particles: Fe55 cut from fcc Fe (a = 3.60 A) around one atom (shells 1 + 12 + 6 + 24 + 12 = 55), the
size DeepCNT-22 was trained on; carbon goes on the fcc octahedral sites nearest the center (the
austenite-like start that Fe-C particles at growth temperatures resemble). Everything is periodic in a
cubic box with vacuum, so every potential sees the same thing.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np
from ase import Atoms, units
from ase.build import molecule
from ase.io import write
from ase.md.langevin import Langevin
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary, ZeroRotation
from ase.neighborlist import neighbor_list

A_FCC = 3.60


def fe55_c(n_c=0, box=22.0, seed=0):
    """Fe55 (fcc-cut, centered on an atom) with n_c carbon atoms on the innermost octahedral sites."""
    rng = np.random.default_rng(seed)
    g = np.arange(-3, 4)
    basis = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]])
    pts = np.array([(np.array([i, j, k]) + b) * A_FCC for i in g for j in g for k in g for b in basis])
    d = np.linalg.norm(pts, axis=1)
    fe = pts[np.argsort(d, kind="stable")[:55]]
    octs = np.array([(np.array([i, j, k]) + b) * A_FCC for i in g for j in g for k in g
                     for b in ([0.5, 0, 0], [0, 0.5, 0], [0, 0, 0.5], [0.5, 0.5, 0.5])])
    do = np.linalg.norm(octs, axis=1)
    order = np.argsort(do, kind="stable")
    octs, do = octs[order], do[order]
    inner = octs[do < 0.9 * np.linalg.norm(fe, axis=1).max()]
    # innermost 6 first, then a random pick of the next shells
    first = inner[:6]
    rest = inner[6:]
    pick = list(first[: min(n_c, 6)])
    if n_c > 6:
        idx = rng.choice(len(rest), size=n_c - 6, replace=False)
        pick += list(rest[idx])
    pos = np.vstack([fe] + ([np.array(pick)] if n_c else []))
    at = Atoms("Fe55" + (f"C{n_c}" if n_c else ""), positions=pos)
    at.set_cell([box] * 3)
    at.center()
    at.pbc = True
    return at


def lindemann(traj_pos):
    """Lindemann index of a set of atoms over a trajectory window (frames x atoms x 3, unwrapped)."""
    f, n, _ = traj_pos.shape
    iu = np.triu_indices(n, 1)
    r = np.linalg.norm(traj_pos[:, :, None, :] - traj_pos[:, None, :, :], axis=-1)[:, iu[0], iu[1]]
    m, s = r.mean(axis=0), r.std(axis=0)
    return float(np.mean(s / m))


def carbon_state(at, r_fec=2.3, r_cc=1.75):
    """Classify carbon: dissolved (>= 4 Fe neighbors), surface (1 to 3 Fe), networked (>= 1 C neighbor,
    in a C cluster of >= 5 atoms), and Fe surface coverage by networked carbon."""
    sym = np.array(at.get_chemical_symbols())
    ic = np.where(sym == "C")[0]
    ife = np.where(sym == "Fe")[0]
    if len(ic) == 0:
        return {"nC": 0}
    i, j = neighbor_list("ij", at, {("C", "Fe"): r_fec, ("Fe", "C"): r_fec, ("C", "C"): r_cc, ("Fe", "Fe"): 3.0})
    nfe = np.zeros(len(at), int); ncc = np.zeros(len(at), int)
    for a, b in zip(i, j):
        if sym[a] == "C" and sym[b] == "Fe":
            nfe[a] += 1
        elif sym[a] == "C" and sym[b] == "C":
            ncc[a] += 1
    # carbon clusters (C-C graph components)
    parent = {c: c for c in ic}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in zip(i, j):
        if sym[a] == "C" and sym[b] == "C":
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
    roots = [find(c) for c in ic]
    sizes = {r: roots.count(r) for r in set(roots)}
    big = {c for c, r in zip(ic, roots) if sizes[r] >= 5}
    # Fe surface atoms: Fe with fewer than 10 Fe neighbors within 3.0 A
    nfefe = np.zeros(len(at), int)
    for a, b in zip(i, j):
        if sym[a] == "Fe" and sym[b] == "Fe":
            nfefe[a] += 1
    fe_surf = [f for f in ife if nfefe[f] < 10]
    covered = set()
    for a, b in zip(i, j):
        if sym[a] == "Fe" and sym[b] == "C" and b in big:
            covered.add(a)
    cov = len([f for f in fe_surf if f in covered]) / max(1, len(fe_surf))
    return {"nC": int(len(ic)),
            "dissolved": int(np.sum((nfe[ic] >= 4) & (ncc[ic] == 0))),
            "surface_mono": int(np.sum((nfe[ic] >= 1) & (nfe[ic] < 4) & (ncc[ic] == 0))),
            "in_CC_bonds": int(np.sum(ncc[ic] >= 1)),
            "networked_ge5": int(len(big)),
            "largest_C_cluster": int(max(sizes.values())),
            "fe_surface_atoms": int(len(fe_surf)),
            "fe_surface_coverage_by_network": float(cov)}


def langevin(at, calc, T, dt_fs, friction_per_fs=0.01, seed=1):
    at.calc = calc
    MaxwellBoltzmannDistribution(at, temperature_K=T, rng=np.random.default_rng(seed))
    Stationary(at); ZeroRotation(at)
    return Langevin(at, timestep=dt_fs * units.fs, temperature_K=T, friction=friction_per_fs / units.fs,
                    rng=np.random.default_rng(seed + 1))


def langevin_keep(at, T, dt_fs, friction_per_fs=0.01, seed=1):
    """A new Langevin integrator for the same Atoms, keeping the current velocities (needed after
    atoms are added, since ASE's integrators cache per-atom arrays)."""
    return Langevin(at, timestep=dt_fs * units.fs, temperature_K=T, friction=friction_per_fs / units.fs,
                    rng=np.random.default_rng(seed))


def dump_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, default=float))

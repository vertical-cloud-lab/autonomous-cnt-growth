"""Shared helpers for run 9's mesoscale CNT models (LAMMPS pair_style mesocnt, MESONT package).

Units are LAMMPS `metal`: A, eV, ps, g/mol. Every CNT is a (10,10) tube: the only chirality whose
mesocnt table LAMMPS distributes (C_10_10.mesocnt). Constants below are the ones LAMMPS's presets
and the cntpot table generator use, so analytic checks compare like with like:

- bond_style mesocnt, preset C: K = 0.5 (86.64 + 100.56 R) / l  [eV/A^2]  -> EA = 86.64 + 100.56 R [eV/A]
- angle_style mesocnt, preset C: K_H = 0.5 k / l with k = 63.80 R^2.93 [eV A]  -> EI = k
  buckling (kink) angle per node: atan(l / 275 A); post-buckling slope K_B = 0.7 k / 275 A
  (LAMMPS src/MESONT/bond_mesocnt.cpp and angle_mesocnt.cpp, stable 30 Sep 2026; after Zhigilei,
  Wei and Srivastava, PRB 71, 165417 (2005) and Volkov and Zhigilei, ACS Nano 4, 6187 (2010))
- pair_style mesocnt: surface-integrated LJ, eps = 2.84 meV, sigma = 3.40 A, surface density
  0.381 A^-2, cubic switch from 2.16 sigma to 3 sigma (cntpot constants.cpp and utility.cpp,
  github.com/phankl/cntpot)
"""
from __future__ import annotations

import math
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np

A_CC = 1.421                     # A, C-C bond length used by LAMMPS's presets and cntpot
N_CHIRAL = (10, 10)
R_CNT = math.sqrt(3.0 * (N_CHIRAL[0] ** 2 + N_CHIRAL[0] * N_CHIRAL[1] + N_CHIRAL[1] ** 2)) * A_CC / (2 * math.pi)
EI = 63.80 * R_CNT ** 2.93       # eV A (bending stiffness, angle preset)
EA = 86.64 + 100.56 * R_CNT      # eV/A (axial stiffness, bond preset)
R_KINK = 275.0                   # A, critical radius of curvature for kinking in the angle preset
LJ_EPS, LJ_SIG, N_SIGMA = 2.84e-3, 3.40, 0.381
ATOMS_PER_A = 4 * N_CHIRAL[0] / (math.sqrt(3.0) * A_CC)   # 40 atoms per 2.461 A for (n,n)
M_PER_A = ATOMS_PER_A * 12.011  # g/mol per A of tube
EV_A3_TO_MPA = 160217.66208     # 1 eV/A^3 = 160.2 GPa
KB_EV = 8.617333262e-5

LMP = os.environ.get("LMP", "/home/runner/lmp9/bin/lmp")
POT = os.environ.get("MESOCNT_POT", "/home/runner/pot9/C_10_10.mesocnt")
MPIRUN = os.environ.get("MPIRUN", "mpirun")


def node_mass(seg: float) -> float:
    return seg * M_PER_A


def lmp_version() -> str:
    out = subprocess.run([LMP, "-h"], capture_output=True, text=True).stdout
    m = re.search(r"Large-scale Atomic/Molecular Massively Parallel Simulator - (.+)", out)
    return m.group(1).strip() if m else "unknown"


def run_lammps(infile: str, workdir: Path, np_: int = 1, variables: dict | None = None,
               log: str = "log.lammps", timeout: float = 36000) -> tuple[str, float]:
    """Run LAMMPS in workdir; return (log text, wall seconds). Raises on error."""
    workdir.mkdir(parents=True, exist_ok=True)
    cmd = []
    if np_ > 1:  # on a Slurm cluster: MPIRUN=srun MPIRUN_ARGS="" (srun takes the task count from Slurm)
        cmd += [MPIRUN] + os.environ.get("MPIRUN_ARGS", "--use-hwthread-cpus -np {np}").format(np=np_).split()
    cmd += [LMP, "-in", infile, "-log", log, "-screen", "none"]
    for k, v in (variables or {}).items():
        cmd += ["-var", k, str(v)]
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="1")
    p = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout, env=env)
    wall = time.time() - t0
    text = (workdir / log).read_text() if (workdir / log).exists() else ""
    if p.returncode != 0 or "ERROR" in text:
        tail = "\n".join((text or p.stdout + p.stderr).splitlines()[-25:])
        raise RuntimeError(f"LAMMPS failed in {workdir} (rc {p.returncode}):\n{tail}")
    return text, wall


def write_data(path: Path, chains: list[np.ndarray], types: list[np.ndarray], box: tuple,
               seg: float, title: str = "mesocnt chains", ntypes: int = 4) -> dict:
    """Write an atom_style angle data file. chains[i] is an (n,3) array of node positions of tube i
    (consecutive ids, molecule id i+1); types[i] the atom type of each node."""
    atoms, bonds, angles = [], [], []
    aid = 0
    for mol, (xyz, ty) in enumerate(zip(chains, types), start=1):
        ids = []
        for p, t in zip(xyz, ty):
            aid += 1
            atoms.append((aid, mol, int(t), p[0], p[1], p[2]))
            ids.append(aid)
        for k in range(len(ids) - 1):
            bonds.append((len(bonds) + 1, 1, ids[k], ids[k + 1]))
        for k in range(len(ids) - 2):
            angles.append((len(angles) + 1, 1, ids[k], ids[k + 1], ids[k + 2]))
    (xlo, xhi), (ylo, yhi), (zlo, zhi) = box
    m = node_mass(seg)
    with open(path, "w") as f:
        f.write(f"{title}\n\n{len(atoms)} atoms\n{len(bonds)} bonds\n{len(angles)} angles\n")
        f.write(f"{ntypes} atom types\n1 bond types\n1 angle types\n\n")
        f.write(f"{xlo} {xhi} xlo xhi\n{ylo} {yhi} ylo yhi\n{zlo} {zhi} zlo zhi\n\nMasses\n\n")
        for t in range(1, ntypes + 1):
            f.write(f"{t} {m:.4f}\n")
        f.write("\nAtoms # angle\n\n")
        for r in atoms:
            f.write(f"{r[0]} {r[1]} {r[2]} {r[3]:.5f} {r[4]:.5f} {r[5]:.5f}\n")
        f.write("\nBonds\n\n")
        for r in bonds:
            f.write(f"{r[0]} {r[1]} {r[2]} {r[3]}\n")
        f.write("\nAngles\n\n")
        for r in angles:
            f.write(f"{r[0]} {r[1]} {r[2]} {r[3]} {r[4]}\n")
    return {"atoms": len(atoms), "bonds": len(bonds), "angles": len(angles)}


def resample_equal_arc(z: np.ndarray, x: np.ndarray, y: np.ndarray, seg: float, n_seg: int) -> np.ndarray:
    """Nodes at equal arc length seg along a dense centerline (bonds start at their rest length)."""
    arc = np.concatenate([[0.0], np.cumsum(np.sqrt(np.diff(z) ** 2 + np.diff(x) ** 2 + np.diff(y) ** 2))])
    s = np.arange(n_seg + 1) * seg
    if s[-1] > arc[-1]:
        raise ValueError("centerline too short for the requested length")
    return np.column_stack([np.interp(s, arc, x), np.interp(s, arc, y), np.interp(s, arc, z)])


def lj_switched(r: np.ndarray) -> np.ndarray:
    """cntpot's pair potential: LJ times a cubic switch from 2.16 sigma to 3 sigma (eV)."""
    r = np.asarray(r, float)
    rc0, rc = 2.16 * LJ_SIG, 3.0 * LJ_SIG
    tau = np.clip((r - rc0) / (rc - rc0), 0.0, 1.0)
    sw = 1.0 - tau * tau * (3.0 - 2.0 * tau)
    lj6 = (LJ_SIG / r) ** 6
    return np.where(r < rc, 4.0 * LJ_EPS * (lj6 * lj6 - lj6) * sw, 0.0)


def parse_thermo(text: str) -> list[dict]:
    """All thermo blocks of a LAMMPS log as a list of row dicts."""
    rows, header = [], None
    for line in text.splitlines():
        s = line.split()
        if s and s[0] == "Step":
            header = s
            continue
        if header and s and len(s) == len(header):
            try:
                rows.append(dict(zip(header, map(float, s))))
            except ValueError:
                header = None
        elif header and (line.startswith("Loop time") or not s):
            header = None
    return rows


def performance(text: str) -> dict:
    m = re.findall(r"Loop time of ([0-9.eE+-]+) on (\d+) procs for (\d+) steps with (\d+) atoms", text)
    return {"loops": [(float(a), int(b), int(c), int(d)) for a, b, c, d in m]}

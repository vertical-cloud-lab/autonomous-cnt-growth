#!/usr/bin/env python3
"""Write a LAMMPS data file: an Fe nanoparticle in ethylene and hydrogen, for ReaxFF.

The particle is cut from bcc iron (a = 2.866 A) as a sphere of --radius A, centered in a cubic
periodic box of --box A; ethylene and H2 molecules are placed at random, at least --gap A from the
particle and 3 A from each other. Charges start at zero (QEq sets them). Atom types: 1 C, 2 H, 3 Fe
(the order of the pair_coeff line in in.reaxff).

    python build_system.py --radius 5.5 --box 36 --n-c2h4 60 --n-h2 30 --seed 1 --out data.fe_c2h4
"""
import argparse
import math

import numpy as np

MASS = {1: 12.011, 2: 1.008, 3: 55.845}


def ethylene(rng):
    # planar C2H4: C=C 1.33 A, C-H 1.09 A, H-C-H 117 deg; random orientation
    half = 0.665
    a = math.radians(117.0) / 2
    atoms = [(1, (-half, 0, 0)), (1, (half, 0, 0))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            atoms.append((2, (sx * (half + 1.09 * math.cos(a)), sy * 1.09 * math.sin(a), 0.0)))
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    w, x, y, z = q
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    return [(t, R @ np.array(p)) for t, p in atoms]


def hydrogen(rng):
    d = rng.normal(size=3)
    d /= np.linalg.norm(d)
    return [(2, 0.37 * d), (2, -0.37 * d)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--radius", type=float, default=5.5)
    ap.add_argument("--box", type=float, default=36.0)
    ap.add_argument("--n-c2h4", type=int, default=60)
    ap.add_argument("--n-h2", type=int, default=30)
    ap.add_argument("--gap", type=float, default=4.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default="data.fe_c2h4")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    L, c = a.box, a.box / 2
    lat = 2.866
    n = int(a.radius / lat) + 2
    fe = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for k in range(-n, n + 1):
                for b in ((0, 0, 0), (0.5, 0.5, 0.5)):
                    p = lat * (np.array([i, j, k]) + b)
                    if np.linalg.norm(p) <= a.radius:
                        fe.append(p + c)
    atoms = [(3, p, 0) for p in fe]
    placed = []
    mol = 0
    for kind, count in (("c2h4", a.n_c2h4), ("h2", a.n_h2)):
        for _ in range(count):
            for _try in range(5000):
                center = rng.uniform(1.5, L - 1.5, 3)
                if np.linalg.norm(center - c) < a.radius + a.gap:
                    continue
                if placed and np.min(np.linalg.norm(np.array(placed) - center, axis=1)) < 3.0 + 1.5:
                    continue
                break
            else:
                raise SystemExit(f"could not place molecule {kind}; enlarge --box")
            placed.append(center)
            mol += 1
            for t, p in (ethylene(rng) if kind == "c2h4" else hydrogen(rng)):
                atoms.append((t, center + p, mol))
    with open(a.out, "w") as f:
        f.write(f"Fe{len(fe)} particle + {a.n_c2h4} C2H4 + {a.n_h2} H2 (build_system.py, seed {a.seed})\n\n")
        f.write(f"{len(atoms)} atoms\n3 atom types\n\n")
        f.write(f"0 {L} xlo xhi\n0 {L} ylo yhi\n0 {L} zlo zhi\n\nMasses\n\n")
        for t in (1, 2, 3):
            f.write(f"{t} {MASS[t]}\n")
        f.write("\nAtoms # charge\n\n")
        for i, (t, p, _m) in enumerate(atoms, 1):
            f.write(f"{i} {t} 0.0 {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n")
    print(f"wrote {a.out}: {len(fe)} Fe, {a.n_c2h4} C2H4, {a.n_h2} H2, {len(atoms)} atoms, box {L} A")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Write a LAMMPS data file: an Fe nanoparticle in ethylene and hydrogen, for ReaxFF (run 8).

The particle is cut from bcc iron (lattice --lat, default 2.850 A, the relaxed value of the Islam
et al. 2016 C/H/Fe ReaxFF set) as a sphere of --radius A, centered in a cubic periodic box of --box
A. Ethylene and H2 molecules are placed at random, with their centers at least --gap A beyond the
particle's outer atoms and 4.5 A from each other, each in a random orientation. Charges start at
zero (QEq sets them). Atom types: 1 C, 2 H, 3 Fe (the order of the pair_coeff line in in.reaxff).

    python build_system.py --radius 6.0 --box 34 --n-c2h4 28 --n-h2 20 --seed 1 --out data.fe_c2h4

The gas density is far above the instrument's (about 200 bar of C2H4 at 1073 K in the default box,
against about 0.5 atm), the usual way reactive MD reaches surface chemistry in picoseconds; see
simulation/md/README.md for what that does and does not change.
"""
import argparse
import json
import math

import numpy as np

MASS = {1: 12.011, 2: 1.008, 3: 55.845}


def rotation(rng):
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def ethylene(rng):
    # planar C2H4: C=C 1.33 A, C-H 1.09 A, H-C-H 117 deg; random orientation
    half = 0.665
    a = math.radians(117.0) / 2
    atoms = [(1, (-half, 0, 0)), (1, (half, 0, 0))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            atoms.append((2, (sx * (half + 1.09 * math.cos(a)), sy * 1.09 * math.sin(a), 0.0)))
    R = rotation(rng)
    return [(t, R @ np.array(p)) for t, p in atoms]


def hydrogen(rng):
    d = rng.normal(size=3)
    d /= np.linalg.norm(d)
    return [(2, 0.37 * d), (2, -0.37 * d)]


def particle(radius, lat):
    n = int(radius / lat) + 2
    fe = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for k in range(-n, n + 1):
                for b in ((0, 0, 0), (0.5, 0.5, 0.5)):
                    p = lat * (np.array([i, j, k]) + b)
                    if np.linalg.norm(p) <= radius:
                        fe.append(p)
    return np.array(fe)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--radius", type=float, default=6.0)
    ap.add_argument("--lat", type=float, default=2.850)
    ap.add_argument("--box", type=float, default=34.0)
    ap.add_argument("--n-c2h4", type=int, default=28)
    ap.add_argument("--n-h2", type=int, default=20)
    ap.add_argument("--gap", type=float, default=5.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--c-adatoms", type=int, default=0,
                    help="bare C atoms placed just outside the particle (the state after full dehydrogenation)")
    ap.add_argument("--adatom-gap", type=float, default=1.0, help="adatom distance beyond the outermost Fe (A)")
    ap.add_argument("--out", default="data.fe_c2h4")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    L, c = a.box, a.box / 2
    fe = particle(a.radius, a.lat) + c
    rmax = float(np.max(np.linalg.norm(fe - c, axis=1)))
    atoms = [(3, p) for p in fe]
    placed = []
    for kind, count in (("c2h4", a.n_c2h4), ("h2", a.n_h2)):
        for _ in range(count):
            for _try in range(20000):
                center = rng.uniform(0.0, L, 3)
                d = center - c
                if np.linalg.norm(d) < rmax + a.gap:
                    continue
                if placed:
                    dd = np.array(placed) - center
                    dd -= L * np.round(dd / L)  # periodic images
                    if np.min(np.linalg.norm(dd, axis=1)) < 4.5:
                        continue
                break
            else:
                raise SystemExit(f"could not place molecule {kind}; enlarge --box")
            placed.append(center)
            for t, p in (ethylene(rng) if kind == "c2h4" else hydrogen(rng)):
                atoms.append((t, (center + p) % L))
    ads = []
    for _ in range(a.c_adatoms):
        for _try in range(20000):
            u = rng.normal(size=3)
            u /= np.linalg.norm(u)
            p = c + (rmax + a.adatom_gap) * u
            if np.min(np.linalg.norm(fe - p, axis=1)) < 1.6:
                continue
            if ads and np.min(np.linalg.norm(np.array(ads) - p, axis=1)) < 2.8:
                continue
            break
        else:
            raise SystemExit("could not place a C adatom; use fewer")
        ads.append(p)
        atoms.append((1, p % L))
    vol_m3 = (L * 1e-10) ** 3 - 4 / 3 * math.pi * (rmax * 1e-10) ** 3
    kB = 1.380649e-23
    info = {"n_fe": len(fe), "n_c2h4": a.n_c2h4, "n_h2": a.n_h2, "n_c_adatoms": a.c_adatoms, "n_atoms": len(atoms), "box_A": L,
            "particle_rmax_A": round(rmax, 3), "lat_A": a.lat, "seed": a.seed,
            "p_c2h4_bar_at_1073K": round(a.n_c2h4 * kB * 1073 / vol_m3 / 1e5, 1),
            "p_h2_bar_at_1073K": round(a.n_h2 * kB * 1073 / vol_m3 / 1e5, 1)}
    with open(a.out, "w") as f:
        f.write(f"Fe{len(fe)} particle + {a.n_c2h4} C2H4 + {a.n_h2} H2 + {a.c_adatoms} C adatoms "
                f"(build_system.py, seed {a.seed})\n\n")
        f.write(f"{len(atoms)} atoms\n3 atom types\n\n")
        f.write(f"0 {L} xlo xhi\n0 {L} ylo yhi\n0 {L} zlo zhi\n\nMasses\n\n")
        for t in (1, 2, 3):
            f.write(f"{t} {MASS[t]}\n")
        f.write("\nAtoms # charge\n\n")
        for i, (t, p) in enumerate(atoms, 1):
            f.write(f"{i} {t} 0.0 {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n")
    with open(a.out + ".json", "w") as f:
        json.dump(info, f, indent=1)
    print(f"wrote {a.out}: " + ", ".join(f"{k} {v}" for k, v in info.items()))


if __name__ == "__main__":
    main()

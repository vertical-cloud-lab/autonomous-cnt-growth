#!/usr/bin/env python3
"""Write a LAMMPS data file for a mesoscale vertically aligned CNT forest (pair_style mesocnt).

Each (10,10) CNT is a chain of nodes --seg A apart (a bond per segment, an angle per pair of
segments), rooted on a square grid of pitch --pitch A on the substrate (z = 0) and rising --height A.
Waviness: each tube's x and y follow a sum of two sines with random phase, amplitude --amp A and
wavelengths between --wl-min and --wl-max A, so neighbors touch and bundle as in real forests. The
bottom node of each tube is type 2 (held fixed: anchored to the substrate); the others are type 1.
Molecule id = tube id (pair_style mesocnt's default neighbor mode uses it to tell chains apart).

Units: metal (A, eV, ps, g/mol). Node mass = carbon atoms per segment x 12.011, with a (10,10) tube
carrying 40 atoms per 2.46 A of length.

    python build_forest.py --nx 4 --ny 4 --pitch 300 --height 2000 --seed 1 --out data.forest
"""
import argparse
import math

import numpy as np


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nx", type=int, default=4)
    ap.add_argument("--ny", type=int, default=4)
    ap.add_argument("--pitch", type=float, default=300.0, help="tube spacing, A (300 A = 1.1e11 tubes/cm2)")
    ap.add_argument("--height", type=float, default=2000.0, help="tube length, A")
    ap.add_argument("--seg", type=float, default=20.0, help="segment length, A (must match bond/angle coeffs)")
    ap.add_argument("--amp", type=float, default=40.0)
    ap.add_argument("--wl-min", type=float, default=600.0)
    ap.add_argument("--wl-max", type=float, default=2000.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default="data.forest")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    m_node = a.seg / 2.46 * 40 * 12.011
    n_seg = int(round(a.height / a.seg))
    Lx, Ly = a.nx * a.pitch, a.ny * a.pitch
    atoms, bonds, angles = [], [], []
    aid = 0
    for i in range(a.nx):
        for j in range(a.ny):
            mol = i * a.ny + j + 1
            x0, y0 = (i + 0.5) * a.pitch, (j + 0.5) * a.pitch
            wl = rng.uniform(a.wl_min, a.wl_max, (2, 2))
            ph = rng.uniform(0, 2 * math.pi, (2, 2))
            ids = []
            # dense centerline, then nodes at equal arc length (bonds start at their rest length)
            zz = np.linspace(0.0, a.height * 1.2, 20000)
            dx = sum(a.amp / 2 * (np.sin(2 * np.pi * zz / wl[0, q] + ph[0, q]) - math.sin(ph[0, q])) for q in range(2))
            dy = sum(a.amp / 2 * (np.sin(2 * np.pi * zz / wl[1, q] + ph[1, q]) - math.sin(ph[1, q])) for q in range(2))
            arc = np.concatenate([[0.0], np.cumsum(np.sqrt(np.diff(zz) ** 2 + np.diff(dx) ** 2 + np.diff(dy) ** 2))])
            for k in range(n_seg + 1):
                sk = k * a.seg
                aid += 1
                atoms.append((aid, mol, 2 if k == 0 else 1, x0 + float(np.interp(sk, arc, dx)),
                              y0 + float(np.interp(sk, arc, dy)), float(np.interp(sk, arc, zz)) + 1.0))
                ids.append(aid)
            for k in range(n_seg):
                bonds.append((len(bonds) + 1, 1, ids[k], ids[k + 1]))
            for k in range(n_seg - 1):
                angles.append((len(angles) + 1, 1, ids[k], ids[k + 1], ids[k + 2]))
    zmax = a.height * 1.6
    with open(a.out, "w") as f:
        f.write(f"mesoscale CNT forest {a.nx}x{a.ny} tubes, pitch {a.pitch} A, height {a.height} A (build_forest.py, seed {a.seed})\n\n")
        f.write(f"{len(atoms)} atoms\n{len(bonds)} bonds\n{len(angles)} angles\n2 atom types\n1 bond types\n1 angle types\n\n")
        f.write(f"0 {Lx} xlo xhi\n0 {Ly} ylo yhi\n-50 {zmax} zlo zhi\n\nMasses\n\n1 {m_node:.3f}\n2 {m_node:.3f}\n\n")
        f.write("Atoms # angle\n\n")
        for r in atoms:
            f.write(f"{r[0]} {r[1]} {r[2]} {r[3]:.3f} {r[4]:.3f} {r[5]:.3f}\n")
        f.write("\nBonds\n\n")
        for r in bonds:
            f.write(f"{r[0]} {r[1]} {r[2]} {r[3]}\n")
        f.write("\nAngles\n\n")
        for r in angles:
            f.write(f"{r[0]} {r[1]} {r[2]} {r[3]} {r[4]}\n")
    dens = 1.0 / (a.pitch * 1e-8) ** 2
    print(f"wrote {a.out}: {a.nx * a.ny} tubes, {len(atoms)} nodes, {len(bonds)} bonds, {len(angles)} angles; "
          f"areal density {dens:.2e} tubes/cm2; box {Lx:.0f} x {Ly:.0f} A")


if __name__ == "__main__":
    main()

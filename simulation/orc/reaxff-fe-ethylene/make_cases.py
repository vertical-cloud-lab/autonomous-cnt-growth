#!/usr/bin/env python3
"""Write cases.csv, the task list for job.slurm (one line per SLURM array task), run 8.

Round 1 on BYU's supercomputer extends the runner's matrix (simulation/md/runner/run_matrix.py)
to 1 ns per run, more temperatures and replicas, larger particles and a carbon-supply grid:
  P1  temperature: 973 to 1173 K in 50 K steps, 8 seeds, Fe65 in 28 C2H4 + 20 H2 (34 A box)
  P2  particle size at 1023 K (BYU's 750 C): radius 7.5 and 9.5 A, gas scaled to the same density
  P3  carbon supply and hydrogen at 1023 K: C2H4 x0.5 and x2, H2 x0 and x3, 4 seeds each
  P4  carbon dissolution from the surface: 20 bare C adatoms on Fe65 (no gas, 30 A box), 973 to
      1173 K in 50 K steps, 4 seeds (the runner's set D; the state after full dehydrogenation,
      which P1 reaches only slowly)
Cores: one per task below 600 atoms; 4 MPI ranks above.

    python make_cases.py > cases.csv
"""
import math

BASE = dict(radius=6.0, box=34.0, n_c2h4=28, n_h2=20)


def scaled(radius):
    """Same gas number density as the base case, and molecules in proportion to the particle's
    surface (radius squared), so that depletion of the gas per surface site matches too."""
    v0 = 34.0 ** 3 - 4 / 3 * math.pi * 6.0 ** 3
    box = round(2 * (v0 * (radius / 6.0) ** 2 + 4 / 3 * math.pi * radius ** 3) ** (1 / 3)) / 2
    f = (box ** 3 - 4 / 3 * math.pi * radius ** 3) / v0
    return dict(radius=radius, box=box, n_c2h4=round(28 * f), n_h2=round(20 * f))


rows = []
for T in (973, 1023, 1073, 1123, 1173):
    for s in range(1, 9):
        rows.append(("P1", f"P1_T{T}_s{s}", T, s, BASE, 1.0))
for r in (7.5, 9.5):
    g = scaled(r)
    for s in range(1, 5):
        rows.append(("P2", f"P2_R{r}_T1023_s{s}", 1023, s, g, 1.0))
for name, g in (("C2H4x0.5", {**BASE, "n_c2h4": 14}), ("C2H4x2", {**BASE, "n_c2h4": 56, "box": 38.0}),
                ("H2x0", {**BASE, "n_h2": 0}), ("H2x3", {**BASE, "n_h2": 60})):
    for s in range(1, 5):
        rows.append(("P3", f"P3_{name}_T1023_s{s}", 1023, s, g, 1.0))

for T in (973, 1023, 1073, 1123, 1173):
    for s in range(1, 5):
        rows.append(("P4", f"P4_Cads20_T{T}_s{s}", T, s, {**BASE, "box": 30.0, "n_c2h4": 0, "n_h2": 0, "n_c_ads": 20}, 1.0))

print("task,set,tag,T_K,seed,radius_A,box_A,n_c2h4,n_h2,ns,ranks,n_c_ads")
for i, (st, tag, T, s, g, ns) in enumerate(rows):
    n_fe = round(4 / 3 * math.pi * g["radius"] ** 3 / (2.85 ** 3 / 2))  # rough
    atoms = n_fe + 6 * g["n_c2h4"] + 2 * g["n_h2"] + g.get("n_c_ads", 0)
    ranks = 1 if atoms < 600 else 4
    print(f"{i},{st},{tag},{T},{s},{g['radius']},{g['box']},{g['n_c2h4']},{g['n_h2']},{ns},{ranks},{g.get('n_c_ads', 0)}")

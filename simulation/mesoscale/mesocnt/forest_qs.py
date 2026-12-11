#!/usr/bin/env python3
"""Quasi-static flat-punch compression of a mesoscale forest: displacement steps with FIRE relaxation.

The damped-dynamics protocol of forest.py is rate-dominated at runner speeds (damping_test.py: the peak
stress falls from 1.67 to 0.22 MPa between 10 ps damping at the sweep's rate and 600 ps damping at a
quarter of it). Here the punch plane moves in steps of --dstrain and, at each step, FIRE relaxes the
forest until the largest force component on any node is below --ftol (min_modify norm max). FIRE uses
forces and velocities only, so the small inconsistency between pair_style mesocnt's forces and energy
(which stalls CG line searches) does not stop it; every step's stopping criterion and final force are
recorded, and a step that ends on the iteration cap is flagged. Same forest and relaxation as
forest.py (build(), Langevin at T with 1 ps damping for --relax-ps).

    python forest_qs.py --nx 4 --ny 4 --pitch 200 --height 2000 --amp 40 --seed 1 \
        --work /tmp/run9/qs/p200 --out ../out/forest/quasistatic/p200_a40_s1_4x4.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forest as F  # noqa: E402
import mesolib as ml  # noqa: E402

INPUT = """# run-9 mesoscale forest: relax, then quasi-static flat-punch steps with FIRE
units           metal
atom_style      angle
boundary        p p f
read_data       data.forest
bond_style      mesocnt
bond_coeff      1 C 10 10 {seg}
angle_style     mesocnt
angle_coeff     1 buckling C 10 10 {seg}
pair_style      mesocnt {neigh}
pair_coeff      * * {pot} 2 3
special_bonds   lj/coul 1.0 1.0 1.0
neighbor        {skin} bin
neigh_modify    every 1 delay 0 check yes one 20000 page 400000
comm_modify     cutoff {commcut}
group           root type 2 4
group           mobile subtract all root
fix             anchor root setforce 0.0 0.0 0.0
run             0 post no
compute         bk all property/atom i_buckled
compute         nbk all reduce sum c_bk
thermo_style    custom step temp pe fnorm fmax c_nbk
thermo          1000
timestep        {dt}

velocity        mobile create {T} {seed} dist gaussian
fix             nve mobile nve/limit 0.5
fix             bath mobile langevin {T} {T} 1.0 {seed}
run             2000
unfix           nve
fix             nve mobile nve
run             {nrelax}
unfix           bath
unfix           nve
min_style       fire
min_modify      norm max
minimize        0.0 {ftol} {maxiter} {maxeval}
write_dump      all custom relaxed.lammpstrj id mol type x y z modify sort id
variable        H0 equal bound(mobile,zmax)
variable        Hc equal ${{H0}}
print           "H0 ${{Hc}}" file h0.txt screen no
variable        z0 equal ${{Hc}}+2.0
variable        dz equal ${{Hc}}*{dstrain}
variable        zp equal v_z0
fix             punch mobile indent {kind} plane z v_zp hi
fix_modify      punch energy yes
variable        k loop {nstep}
label           loadloop
variable        zp equal v_z0-${{k}}*v_dz
minimize        0.0 {ftol} {maxiter} {maxeval}
print           "load ${{k}} $(v_zp:%.6f) $(f_punch[3]:%.8g) $(fmax:%.4g) $(c_nbk)" append qs.txt screen no
write_dump      all custom frame_load_${{k}}.lammpstrj id mol type x y z modify sort id
next            k
jump            SELF loadloop
variable        u loop {nstep}
label           unloadloop
variable        zp equal v_z0-({nstep}-${{u}})*v_dz
minimize        0.0 {ftol} {maxiter} {maxeval}
print           "unload ${{u}} $(v_zp:%.6f) $(f_punch[3]:%.8g) $(fmax:%.4g) $(c_nbk)" append qs.txt screen no
next            u
jump            SELF unloadloop
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nx", type=int, default=4)
    ap.add_argument("--ny", type=int, default=4)
    ap.add_argument("--pitch", type=float, default=200.0)
    ap.add_argument("--height", type=float, default=2000.0)
    ap.add_argument("--seg", type=float, default=20.0)
    ap.add_argument("--amp", type=float, default=40.0)
    ap.add_argument("--wl-min", type=float, default=1000.0)
    ap.add_argument("--wl-max", type=float, default=3000.0)
    ap.add_argument("--jitter", type=float, default=0.15)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--T", type=float, default=10.0)
    ap.add_argument("--dt", type=float, default=0.010)
    ap.add_argument("--relax-ps", type=float, default=300.0)
    ap.add_argument("--max-strain", type=float, default=0.05)
    ap.add_argument("--dstrain", type=float, default=0.0025)
    ap.add_argument("--ftol", type=float, default=1e-4, help="largest force component, eV/A")
    ap.add_argument("--maxiter", type=int, default=30000)
    ap.add_argument("--np", type=int, default=1)
    ap.add_argument("--lmp", default=None)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    (work / "qs.txt").unlink(missing_ok=True)
    info, chains = F.build(a.nx, a.ny, a.pitch, a.height, a.seg, a.amp, a.wl_min, a.wl_max, a.jitter, a.seed,
                           work / "data.forest")
    nstep = int(round(a.max_strain / a.dstrain))
    inp = INPUT.format(seg=a.seg, neigh=max(60.0, 3 * a.seg), pot=ml.POT, skin=max(10.0, a.seg / 2),
                       commcut=max(80.0, 4 * a.seg), dt=a.dt, T=a.T, seed=a.seed,
                       nrelax=int(round(a.relax_ps / a.dt)), ftol=a.ftol, maxiter=a.maxiter, maxeval=2 * a.maxiter,
                       dstrain=a.dstrain, nstep=nstep, kind=10.0)
    (work / "in.qs").write_text(inp)
    old = ml.LMP
    if a.lmp:
        ml.LMP = a.lmp
    text, wall = ml.run_lammps("in.qs", work, np_=a.np, timeout=6 * 3600)
    ml.LMP = old
    H0 = float((work / "h0.txt").read_text().split()[1])
    area = info["Lx_A"] * info["Ly_A"]
    z0 = H0 + 2.0
    rows = [l.split() for l in (work / "qs.txt").read_text().splitlines() if l.strip()]
    crit = re.findall(r"Stopping criterion = (.+)", text)
    iters = [int(x) for x in re.findall(r"Iterations, force evaluations = (\d+)", text)]
    # first minimize is the unloaded relaxation; then one per step
    out = {"load": {"strain": [], "stress_MPa": [], "fmax": [], "kinked": [], "criterion": [], "iterations": []},
           "unload": {"strain": [], "stress_MPa": [], "fmax": [], "kinked": [], "criterion": [], "iterations": []}}
    for j, r in enumerate(rows):
        leg = r[0]
        out[leg]["strain"].append((z0 - float(r[2])) / H0)
        out[leg]["stress_MPa"].append(abs(float(r[3])) / area * ml.EV_A3_TO_MPA)
        out[leg]["fmax"].append(float(r[4]))
        out[leg]["kinked"].append(float(r[5]))
        out[leg]["criterion"].append(crit[j + 1] if j + 1 < len(crit) else None)
        out[leg]["iterations"].append(iters[j + 1] if j + 1 < len(iters) else None)
    s = np.array(out["load"]["stress_MPa"])
    e = np.array(out["load"]["strain"])
    capped = sum(1 for c in out["load"]["criterion"] + out["unload"]["criterion"] if c and "max iterations" in c)
    res = {"inputs": vars(a), "build": info, "H0_A": H0, "area_A2": area, "n_tubes": a.nx * a.ny,
           "areal_density_per_cm2": a.nx * a.ny / (area * 1e-16),
           "relax_criterion": crit[0] if crit else None, "relax_iterations": iters[0] if iters else None,
           **out, "peak_stress_MPa": float(s.max()) if len(s) else None,
           "peak_strain": float(e[int(np.argmax(s))]) if len(s) else None,
           "steps_on_iteration_cap": capped, "euler_free_tube_stress_MPa":
               np.pi ** 2 * ml.EI / (4 * a.height ** 2) * a.nx * a.ny / area * ml.EV_A3_TO_MPA,
           "wall_s": round(time.time() - t0, 1), "lammps": ml.lmp_version()}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1, default=float))
    print(f"{Path(a.out).name}: peak {res['peak_stress_MPa']:.4g} MPa at {res['peak_strain']:.4f}; "
          f"Euler (free tubes) {res['euler_free_tube_stress_MPa']:.3g} MPa; steps on the cap {capped}; "
          f"wall {res['wall_s']:.0f} s")


if __name__ == "__main__":
    main()

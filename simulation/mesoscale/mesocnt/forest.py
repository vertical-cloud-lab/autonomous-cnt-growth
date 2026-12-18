#!/usr/bin/env python3
"""Mesoscale CNT forest: build, relax, and compress quasi-statically with a flat punch (LAMMPS mesocnt).

Model (run 9; replaces the input in simulation/orc/mesocnt-forest/, see ../HANDOFF.md):
- (10,10) tubes of length H, rooted on a jittered square grid of pitch p (areal density 1/p^2), each
  a chain of nodes `seg` A apart. Root clamped: the first two nodes are held (types 2 and 4).
  CNT ends are their own atom types, as pair_style mesocnt requires: 2 = root end, 3 = top end;
  1 = interior, 4 = second (held) node. pair_coeff lists the end types: `* * file 2 3`.
- Waviness: per axis, two sines of amplitude amp/2 with random wavelength in [wl_min, wl_max] and
  random phase (the ORC builder's shape). Shapes whose curvature exceeds 1/275 A (the kink radius of
  angle_style mesocnt) or that come closer than 2R + 2.5 A to a neighbor are redrawn.
- Relaxation: Langevin dynamics at T (damping 1 ps) for --relax-ps: van der Waals bundling forms.
- Compression: a frictionless flat plane (fix indent, K = 10 eV/A^3) moves down at constant speed to
  --max-strain and back up (one load-unload cycle), with Langevin damping --damp-ps at T. The plane
  force is averaged in bins of --bin-strain. Quasi-static is checked, not assumed: run the same forest
  at half and double the rate (--rate-factor). Energy minimization was tried first and fails:
  pair_style mesocnt's approximate-chain forces are not the exact gradient of its energy, so CG line
  searches stop with residual forces of 0.3 to 4 eV/A (run-9 README).

    python forest.py --nx 6 --ny 6 --pitch 100 --height 4000 --amp 20 --seed 1 --work /tmp/run9/f1 \
        --out ../out/forest/p100_a20_s1.json
"""
from __future__ import annotations

import argparse
import json
import re
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesolib as ml  # noqa: E402

D_MIN = 2 * ml.R_CNT + 2.5  # A, closest allowed approach of two tube axes when building


def centerline(rng, H, seg, amp, wl_min, wl_max):
    wl = rng.uniform(wl_min, wl_max, (2, 2))
    ph = rng.uniform(0, 2 * math.pi, (2, 2))
    zz = np.linspace(0.0, H * 1.25, int(H * 1.25 / 2) + 2)
    dx = sum(amp / 2 * (np.sin(2 * np.pi * zz / wl[0, q] + ph[0, q]) - math.sin(ph[0, q])) for q in range(2))
    dy = sum(amp / 2 * (np.sin(2 * np.pi * zz / wl[1, q] + ph[1, q]) - math.sin(ph[1, q])) for q in range(2))
    return ml.resample_equal_arc(zz, dx, dy, seg, int(round(H / seg)))


def max_curv(xyz):
    t = np.diff(xyz, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    ang = np.arccos(np.clip((t[1:] * t[:-1]).sum(axis=1), -1, 1))
    return float(ang.max() / np.linalg.norm(np.diff(xyz, axis=0), axis=1).mean())


def build(nx, ny, pitch, H, seg, amp, wl_min, wl_max, jitter, seed, path: Path, max_tries=400):
    rng = np.random.default_rng(seed)
    Lx, Ly = nx * pitch, ny * pitch
    chains, types, roots = [], [], []
    redraws = 0
    for i in range(nx):
        for j in range(ny):
            for attempt in range(max_tries):
                x0 = (i + 0.5) * pitch + rng.uniform(-jitter, jitter) * pitch
                y0 = (j + 0.5) * pitch + rng.uniform(-jitter, jitter) * pitch
                c = centerline(rng, H, seg, amp, wl_min, wl_max)
                if amp > 0 and max_curv(c) > 0.9 / ml.R_KINK:
                    redraws += 1
                    continue
                xyz = c + np.array([x0, y0, 1.0])
                ok = True
                for other in chains:
                    d = xyz[:, :2] - other[:, :2]
                    d[:, 0] -= Lx * np.round(d[:, 0] / Lx)
                    d[:, 1] -= Ly * np.round(d[:, 1] / Ly)
                    if np.min(np.hypot(d[:, 0], d[:, 1])) < D_MIN:
                        ok = False
                        break
                if ok:
                    break
                redraws += 1
            else:
                raise RuntimeError(f"could not place tube {i},{j} without overlap; lower amp or raise pitch")
            ty = np.ones(len(xyz), int)
            ty[0], ty[1], ty[-1] = 2, 4, 3
            chains.append(xyz)
            types.append(ty)
            roots.append((x0, y0))
    zmax = max(c[:, 2].max() for c in chains)
    box = ((0.0, Lx), (0.0, Ly), (-50.0, zmax * 1.15 + 200.0))
    info = ml.write_data(path, chains, types, box, seg, title=f"run-9 forest {nx}x{ny} p{pitch} a{amp} s{seed}")
    tort = float(np.mean([np.sum(np.linalg.norm(np.diff(c, axis=0), axis=1)) / (c[-1, 2] - c[0, 2]) for c in chains]))
    info.update({"redraws": redraws, "tortuosity_mean": tort, "Lx_A": Lx, "Ly_A": Ly, "zmax_A": float(zmax)})
    return info, chains


def castigliano_forest(chains, seg):
    """Non-interacting reference: each tube a clamped curved beam under a vertical tip load."""
    cs = []
    for xyz in chains:
        p = xyz[1:]
        tip = p[-1]
        mid = 0.5 * (p[1:] + p[:-1])
        ds = np.linalg.norm(np.diff(p, axis=0), axis=1)
        arm2 = (tip[0] - mid[:, 0]) ** 2 + (tip[1] - mid[:, 1]) ** 2
        cos2 = (np.diff(p[:, 2]) / ds) ** 2
        cs.append((arm2 * ds).sum() / ml.EI + (cos2 * ds).sum() / ml.EA)
    return np.array(cs)


INPUT = """# run-9 mesoscale forest: relax, then one flat-punch load-unload cycle (damped dynamics)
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
compute         ke1 mobile ke
thermo_style    custom step temp pe ebond eangle evdwl etotal c_nbk
thermo          {thermo}
timestep        {dt}

# 1. relaxation: van der Waals bundling at T
velocity        mobile create {T} {seed} dist gaussian
fix             nve mobile nve/limit 0.5
fix             bath mobile langevin {T} {T} {relax_damp} {seed}
run             2000
unfix           nve
fix             nve mobile nve
run             {nrelax}
write_dump      all custom relaxed.lammpstrj id mol type x y z modify sort id
variable        H0 equal bound(mobile,zmax)
variable        Hc equal ${{H0}}
print           "H0 ${{Hc}}" file h0.txt screen no
{nve_check}
# 2. loading: plane from H0 + 2 A down at constant speed to max strain
unfix           bath
fix             bath mobile langevin {T} {T} {damp} {seed2}
variable        z0 equal ${{Hc}}+2.0
variable        v equal ${{Hc}}*{max_strain}/{nload}
variable        zp equal v_z0-v_v*elapsed
fix             punch mobile indent {kind} plane z v_zp hi
variable        fz equal f_punch[3]
fix             avg all ave/time 1 {nbin} {nbin} v_zp v_fz c_nbk file load.txt
dump            d all custom {ndump} load.lammpstrj id mol type x y z
dump_modify     d sort id
run             {nload}
undump          d
unfix           avg
unfix           punch

{unload}"""

UNLOAD = """# 3. unloading: back up at the same speed
variable        z1 equal v_z0-v_v*{nload}
variable        zu equal v_z1+v_v*elapsed
fix             punch mobile indent {kind} plane z v_zu hi
variable        fu equal f_punch[3]
fix             avg all ave/time 1 {nbin} {nbin} v_zu v_fu c_nbk file unload.txt
run             {nload}
"""

NVE_CHECK = """unfix           bath
fix             nvechk all ave/time 100 1 100 c_thermo_pe c_ke1 file nve.txt
run             {nnve}
unfix           nvechk
fix             bath mobile langevin {T} {T} {relax_damp} {seed}
"""


def read_avetime(path: Path) -> np.ndarray:
    rows = [l.split() for l in path.read_text().splitlines() if l.strip() and not l.startswith("#")]
    return np.array(rows, float)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nx", type=int, default=6)
    ap.add_argument("--ny", type=int, default=6)
    ap.add_argument("--pitch", type=float, default=200.0)
    ap.add_argument("--height", type=float, default=3000.0)
    ap.add_argument("--seg", type=float, default=20.0)
    ap.add_argument("--amp", type=float, default=30.0)
    ap.add_argument("--wl-min", type=float, default=800.0)
    ap.add_argument("--wl-max", type=float, default=2400.0)
    ap.add_argument("--jitter", type=float, default=0.2, help="root position jitter, fraction of pitch")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--T", type=float, default=300.0)
    ap.add_argument("--dt", type=float, default=0.010, help="ps")
    ap.add_argument("--relax-ps", type=float, default=300.0)
    ap.add_argument("--max-strain", type=float, default=0.20)
    ap.add_argument("--load-ns", type=float, default=8.0, help="loading time to max strain at rate factor 1")
    ap.add_argument("--rate-factor", type=float, default=1.0, help="2 = twice as fast")
    ap.add_argument("--damp-ps", type=float, default=10.0, help="Langevin damping time during loading")
    ap.add_argument("--relax-damp-ps", type=float, default=1.0,
                    help="Langevin damping time during relaxation (near-critical: about 0.6 ns for 200 nm tubes)")
    ap.add_argument("--bin-strain", type=float, default=0.0025)
    ap.add_argument("--nve-ps", type=float, default=0.0, help="NVE energy-drift check after relaxation")
    ap.add_argument("--dumps", type=int, default=20, help="frames during loading")
    ap.add_argument("--no-unload", action="store_true", help="load only (rate tests); no recovery or loss numbers")
    ap.add_argument("--np", type=int, default=1)
    ap.add_argument("--lmp", default=None)
    ap.add_argument("--dry-run", action="store_true", help="write data.forest and in.forest, don't run")
    ap.add_argument("--analyze-only", action="store_true",
                    help="reduce an existing (possibly interrupted) work directory without running LAMMPS")
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    work, out = Path(a.work), Path(a.out)
    work.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    info, chains = build(a.nx, a.ny, a.pitch, a.height, a.seg, a.amp, a.wl_min, a.wl_max, a.jitter, a.seed,
                         work / "data.forest")
    nload = int(round(a.load_ns * 1000.0 / a.rate_factor / a.dt))
    nbin = max(1, int(round(nload * a.bin_strain / a.max_strain)))
    nnve = int(round(a.nve_ps / a.dt))
    nve = NVE_CHECK.format(nnve=nnve, T=a.T, seed=a.seed, relax_damp=a.relax_damp_ps) if nnve > 0 else ""
    inp = INPUT.format(seg=a.seg, neigh=max(60.0, 3 * a.seg), pot=ml.POT, skin=max(10.0, a.seg / 2),
                       commcut=max(80.0, 4 * a.seg), thermo=max(1000, nload // 20), dt=a.dt, T=a.T,
                       seed=a.seed, seed2=a.seed + 1000, nrelax=int(round(a.relax_ps / a.dt)), damp=a.damp_ps,
                       relax_damp=a.relax_damp_ps,
                       nve_check=nve, max_strain=a.max_strain, nload=nload, kind=10.0, nbin=nbin,
                       ndump=max(1, nload // a.dumps),
                       unload="" if a.no_unload else UNLOAD.format(nload=nload, kind=10.0, nbin=nbin))
    (work / "in.forest").write_text(inp)
    if a.dry_run:
        print(f"wrote {work / 'data.forest'} ({info['atoms']} nodes) and {work / 'in.forest'}; nload {nload}")
        return
    if a.analyze_only:
        text = (work / "log.lammps").read_text() if (work / "log.lammps").exists() else ""
        m = re.search(r"Total wall time: (\d+):(\d+):(\d+)", text)  # only a run that finished writes it
        wall = float(int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3])) if m else float("nan")
    else:
        old = ml.LMP
        if a.lmp:
            ml.LMP = a.lmp
        text, wall = ml.run_lammps("in.forest", work, np_=a.np)
        ml.LMP = old
    H0 = float((work / "h0.txt").read_text().split()[1])
    area = info["Lx_A"] * info["Ly_A"]
    ld = read_avetime(work / "load.txt")
    ul = read_avetime(work / "unload.txt") if (work / "unload.txt").exists() else np.zeros((0, 4))
    if ul.size == 0:
        ul = np.zeros((0, 4))
    # ave/time writes on multiples of its period, so a complete run can have one bin fewer than expected.
    # partial: loading stopped early; unload_partial: unloading stopped early (a run cut off for time)
    partial = bool(len(ld) < nload // nbin - 1)
    unload_partial = None if a.no_unload else bool(len(ul) < nload // nbin - 1)
    z0 = H0 + 2.0

    def curve(arr):
        strain = (z0 - arr[:, 1]) / H0
        stress = np.abs(arr[:, 2]) / area * ml.EV_A3_TO_MPA
        return strain, stress, arr[:, 3]
    e_l, s_l, k_l = curve(ld)
    e_u, s_u, k_u = curve(ul)
    on = np.argmax(s_l > 0.02 * s_l.max()) if s_l.max() > 0 else 0
    e_c = float(e_l[on])  # contact strain (first bin above 2 % of the peak)

    def slope(e, s, lo, hi):
        m = (e >= lo) & (e <= hi)
        return float(np.polyfit(e[m], s[m], 1)[0]) if m.sum() >= 3 else float("nan")
    tans = [(lo, slope(e_l, s_l, lo, lo + 0.02)) for lo in np.arange(e_c, min(e_c + 0.06, a.max_strain - 0.02), 0.0025)]
    E_max_tan = max((t for _, t in tans if np.isfinite(t)), default=float("nan"))
    smax = float(s_l.max())
    # first 2 % of unloading (needs the whole window); recovery holds for a cut-off unload once the stress is gone
    unl = slope(e_u, s_u, e_u.max() - 0.02, e_u.max()) if len(e_u) and np.ptp(e_u) >= 0.019 else float("nan")
    rec = e_u[np.argmax(s_u < 0.02 * smax)] if (s_u < 0.02 * smax).any() else float("nan")
    w_load = float(np.trapezoid(s_l, e_l))
    w_unload = float(np.trapezoid(s_u[::-1], e_u[::-1])) if len(e_u) and not unload_partial else float("nan")
    cs = castigliano_forest(chains, a.seg)
    n_tubes = a.nx * a.ny
    E_ref = (n_tubes / area) * np.mean(1.0 / cs) * a.height * ml.EV_A3_TO_MPA
    rho = (ml.M_PER_A * 1.66053906660e-24) * (n_tubes * a.height) / (area * H0 * 1e-24)
    thermo = ml.parse_thermo(text)
    nve_drift = None
    if nnve > 0 and (work / "nve.txt").exists():
        nv = read_avetime(work / "nve.txt")
        etot = nv[:, 1] + nv[:, 2]
        span_ns = (nv[-1, 0] - nv[0, 0]) * a.dt / 1000.0
        nve_drift = {"etot_first_eV": float(etot[0]), "etot_last_eV": float(etot[-1]),
                     "drift_eV_per_ns": float((etot[-1] - etot[0]) / span_ns) if span_ns > 0 else None,
                     "drift_rel_ke_per_ns": float((etot[-1] - etot[0]) / span_ns / max(abs(nv[:, 2].mean()), 1e-12)),
                     "ke_mean_eV": float(nv[:, 2].mean()), "span_ns": span_ns}
    res = {
        "inputs": vars(a), "build": info, "H0_A": H0, "area_A2": area, "n_tubes": n_tubes,
        "partial": partial, "unload_partial": unload_partial, "load_bins": len(ld), "unload_bins": len(ul), "bins_expected": nload // nbin,
        "areal_density_per_cm2": n_tubes / (area * 1e-16), "mass_density_g_cm3": rho,
        "strain_rate_per_s": a.max_strain / (nload * a.dt * 1e-12),
        "load": {"strain": e_l.round(5).tolist(), "stress_MPa": s_l.round(5).tolist(), "kinked": k_l.round(1).tolist()},
        "unload": {"strain": e_u.round(5).tolist(), "stress_MPa": s_u.round(5).tolist(), "kinked": k_u.round(1).tolist()},
        "contact_strain": e_c, "E_max_tangent_MPa": E_max_tan, "tangents": tans,
        "E_unload_MPa": unl, "peak_stress_MPa": smax,
        "stress_at_5pct_MPa": float(np.interp(0.05, e_l, s_l)), "stress_at_10pct_MPa": float(np.interp(0.10, e_l, s_l)),
        "strain_at_zero_stress_on_unloading": float(rec), "recovery_fraction": float(1 - rec / a.max_strain) if np.isfinite(rec) else None,
        "work_load_MJ_m3": w_load, "work_unload_MJ_m3": w_unload,
        "loss_coefficient": (w_load - w_unload) / w_load if w_load > 0 and np.isfinite(w_unload) else None,
        "E_noninteracting_castigliano_MPa": float(E_ref), "nve_check": nve_drift,
        "relax_last_thermo": thermo[0] if thermo else None,
        "wall_s": round(time.time() - t0, 1), "lammps_wall_s": round(wall, 1), "lammps": ml.lmp_version(),
        "node_steps_per_s": (info["atoms"] * (nload * (1 if a.no_unload else 2) + int(round(a.relax_ps / a.dt)) + nnve) / wall)
        if wall == wall else None,
    }
    out.write_text(json.dumps(res, indent=1, default=float))
    print(f"{out.name}: H0 {H0:.0f} A, rho {rho:.4f} g/cm3, n {res['areal_density_per_cm2']:.2e}/cm2, "
          f"E_tan {E_max_tan:.3g} MPa, E_unl {unl:.3g}, E_ref {E_ref:.3g} MPa, peak {smax:.3g} MPa, "
          f"recov {res['recovery_fraction']}, wall {res['wall_s']:.0f} s, {res['node_steps_per_s']} node-steps/s, partial {partial}, "
          f"unload partial {unload_partial}")


if __name__ == "__main__":
    main()

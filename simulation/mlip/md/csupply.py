"""Carbon supply against carbon uptake on an Fe55 particle: when does carbon encapsulate it?

    ~/mlenv/deepmd/bin/python -I csupply.py --model deepcnt-22 --T 1100 --interval-ps 4 --total-ps 160

In the spirit of Hedman et al. (2024), carbon is fed to the particle at a fixed rate instead of
simulating the precursor chemistry: every --interval-ps a C atom appears 1.9 A outside a random Fe
surface atom (where a decomposed C2H4 would leave it). The feed rate k = 1/interval is the knob: it
stands for the carbon supply (precursor flux times sticking and decomposition), and diffusion into
the particle and C-C bonding on its surface compete for each atom. Langevin MD, 2 fs (no hydrogen).

Per frame (every 1 ps) it records how the carbon is distributed (md_tools.carbon_state): dissolved,
surface monomers, C-C bonded, in networks of 5 or more, and the fraction of Fe surface atoms touched
by networked carbon (rising to 1 means encapsulation). Writes out/csupply_<model>_T<T>_k<k>.json and
an .extxyz with a frame every 4 ps.

Thermostat (resume run, 2026-12-11): --thermostat nhc (default) is a Nose-Hoover chain (3 links,
100 fs damping) with linear and angular momentum zeroed every chunk, the same as the ORC input
(../orc/in.csupply.lmp: fix nvt, Tdamp 0.1 ps, fix momentum) and Hedman et al. 2024. The first run used
--thermostat langevin (friction 0.01 per fs, a 0.1 ps velocity memory), which slows diffusion; its
partial runs are kept but not pooled with the NHC runs. The analysis grid (--chunk-ps) is shortened to
the feed interval when carbon arrives faster than once per ps, so every scheduled atom is added.

The rates reachable in hundreds of picoseconds (k = 0.1 to 1 per ps) are 10^5 to 10^7 times the
experimental carbon flux per particle, so read trends (how the partition shifts with k and T), not
absolute times. The production version on GPUs (../orc/) runs k down to 0.5 per ns, Hedman's rate.
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.io import write

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "bench"))
from calculators import get_calc  # noqa: E402
from md_tools import carbon_state, dump_json, fe55_c, langevin, langevin_keep  # noqa: E402
from ase import units
from ase.md.nose_hoover_chain import NoseHooverChainNVT
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary, ZeroRotation


def nhc(at, T, dt_fs, tdamp_fs=100.0):
    return NoseHooverChainNVT(at, timestep=dt_fs * units.fs, temperature_K=T, tdamp=tdamp_fs * units.fs, tchain=3)


def add_carbon(at, rng, T):
    sym = np.array(at.get_chemical_symbols())
    fe = np.where(sym == "Fe")[0]
    com = at.positions[fe].mean(axis=0)
    r = np.linalg.norm(at.positions[fe] - com, axis=1)
    surf = fe[r > np.percentile(r, 60)]
    for _ in range(200):
        f = rng.choice(surf)
        u = at.positions[f] - com; u /= np.linalg.norm(u)
        u = u + 0.3 * rng.normal(size=3); u /= np.linalg.norm(u)
        p = at.positions[f] + 1.9 * u
        d = np.linalg.norm(at.positions - p, axis=1)
        if d.min() > 1.55:
            v = rng.normal(scale=np.sqrt(units.kB * T / 12.011), size=3)  # thermal velocity, ASE units
            at += Atoms("C", positions=[p], momenta=[12.011 * v])
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--T", type=float, default=1100)
    ap.add_argument("--interval-ps", type=float, default=4.0)
    ap.add_argument("--total-ps", type=float, default=160)
    ap.add_argument("--nc0", type=int, default=0, help="carbon dissolved at the start")
    ap.add_argument("--dt", type=float, default=2.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--chunk-ps", type=float, default=1.0, help="analysis grid; carbon is added on this grid")
    ap.add_argument("--frame-ps", type=float, default=4.0, help="extxyz frame interval (0.1 for a movie)")
    ap.add_argument("--tag", default="", help="suffix for the output names")
    ap.add_argument("--thermostat", choices=["nhc", "langevin"], default="nhc")
    ap.add_argument("--nadd", type=int, default=0, help="carbon atoms to add (sets --total-ps = nadd / k)")
    ap.add_argument("--equil-ps", type=float, default=2.0, help="equilibration before the first carbon")
    a = ap.parse_args()
    if a.nadd:
        a.total_ps = a.nadd * a.interval_ps
    a.chunk_ps = min(a.chunk_ps, a.interval_ps)
    out = HERE / "out"; out.mkdir(exist_ok=True)
    k = 1 / a.interval_ps
    tag = f"csupply_{a.model}_T{a.T:.0f}_k{k:.3g}_s{a.seed}{a.tag}"
    rng = np.random.default_rng(a.seed)
    at = fe55_c(a.nc0, box=24.0)
    calc = get_calc(a.model)
    if a.thermostat == "langevin":
        dyn = langevin(at, calc, a.T, a.dt, seed=a.seed + 10)
    else:
        at.calc = calc
        MaxwellBoltzmannDistribution(at, temperature_K=a.T, rng=np.random.default_rng(a.seed + 10))
        Stationary(at); ZeroRotation(at)
        dyn = nhc(at, a.T, a.dt)
    dyn.run(int(round(a.equil_ps * 1000 / a.dt)))  # 2 ps by default
    res = {"model": a.model, "T_K": a.T, "k_per_ps": k, "dt_fs": a.dt, "seed": a.seed, "thermostat": a.thermostat,
           "chunk_ps": a.chunk_ps, "t_ps": [], "state": [], "T_inst_K": [], "s_per_step": None}
    steps_chunk = int(round(a.chunk_ps * 1000 / a.dt)); next_add = 0.0
    frame_every = max(1, int(round(a.frame_ps / a.chunk_ps))); json_every = max(1, int(round(4.0 / a.chunk_ps)))
    t0 = time.time(); n = 0
    for i in range(int(round(a.total_ps / a.chunk_ps))):
        t = i * a.chunk_ps
        if t >= next_add - 1e-9:
            add_carbon(at, rng, a.T)
            at.calc = calc
            if a.thermostat == "langevin":
                dyn = langevin_keep(at, a.T, a.dt, seed=a.seed + 100 + i)
            else:  # a new chain for the new atom count; keep the velocities, drop drift and spin
                Stationary(at); ZeroRotation(at)
                dyn = nhc(at, a.T, a.dt)
            next_add += a.interval_ps
        elif a.thermostat == "nhc":
            Stationary(at); ZeroRotation(at)
        dyn.run(steps_chunk); n += steps_chunk
        st = carbon_state(at)
        res["t_ps"].append(round(t + a.chunk_ps, 4)); res["state"].append(st)
        res["T_inst_K"].append(round(float(at.get_temperature()), 1))
        res["s_per_step"] = (time.time() - t0) / n
        if (i + 1) % frame_every == 0:
            write(out / f"{tag}.extxyz", at, append=True)
        if (i + 1) % json_every == 0:
            dump_json(out / f"{tag}.json", res)
            print(f"{tag} t={t + a.chunk_ps:.1f} ps {st} {res['s_per_step']:.3f} s/step", flush=True)
    dump_json(out / f"{tag}.json", res)
    write(out / f"{tag}_final.extxyz", at)


if __name__ == "__main__":
    main()

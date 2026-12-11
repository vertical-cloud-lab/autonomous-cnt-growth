"""Heat an Fe55 particle with 0 to 20 at% dissolved carbon and find where it melts.

    ~/mlenv/<env>/bin/python -I melt.py --model deepcnt-22 --nc 0 --tmin 600 --tmax 1800 --dT 100 --ps 3

Stepwise heating (Langevin, 1.5 fs): at each temperature, 1 ps to settle and `--ps` - 1 ps of
sampling. Two signals: the Lindemann index of the Fe atoms (rises past about 0.1 to 0.15 on melting)
and the mean potential energy per atom (the caloric curve; melting is its jump). T_melt is reported
as the midpoint of the largest jump in the Lindemann index between consecutive temperatures, with
the step (dT) as its resolution. Writes out/melt_<model>_C<nc>.json and an .extxyz of the last
frame at each temperature.
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
from ase.io import write

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "bench"))
from calculators import get_calc  # noqa: E402
from md_tools import carbon_state, dump_json, fe55_c, langevin, lindemann  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--nc", type=int, default=0)
    ap.add_argument("--tmin", type=float, default=600)
    ap.add_argument("--tmax", type=float, default=1800)
    ap.add_argument("--dT", type=float, default=100)
    ap.add_argument("--ps", type=float, default=3.0)
    ap.add_argument("--dt", type=float, default=1.5)
    ap.add_argument("--settle-ps", type=float, default=1.0, help="settling time at each temperature")
    ap.add_argument("--relax-steps", type=int, default=300, help="FIRE steps before heating")
    ap.add_argument("--frame-ps", type=float, default=0.0,
                    help="also write a frame every this many ps while sampling (0: only the last frame per T)")
    a = ap.parse_args()
    out = HERE / "out"; out.mkdir(exist_ok=True)
    tag = f"melt_{a.model}_C{a.nc}"
    at = fe55_c(a.nc)
    calc = get_calc(a.model)
    from ase.optimize import FIRE
    at.calc = calc
    FIRE(at, logfile=None).run(fmax=0.05, steps=a.relax_steps)
    ife = [i for i, s in enumerate(at.get_chemical_symbols()) if s == "Fe"]
    res = {"model": a.model, "nC": a.nc, "dt_fs": a.dt, "ps_per_T": a.ps, "T": [], "lindemann_Fe": [],
           "pe_per_atom": [], "pe_sd": [], "carbon": [], "s_per_step": None}
    nsteps = int(round(a.ps * 1000 / a.dt)); nsettle = int(round(a.settle_ps * 1000 / a.dt))
    if nsteps - nsettle < 20:
        ap.error("--ps must leave at least 20 steps after the settle at each temperature")
    frame_every = max(1, int(round(a.frame_ps * 1000 / a.dt / 10))) if a.frame_ps > 0 else 0  # in 10-step blocks
    res["frame_ps"] = a.frame_ps
    t0 = time.time(); steps = 0
    first = True
    for T in np.arange(a.tmin, a.tmax + 1e-6, a.dT):
        if first:
            dyn = langevin(at, calc, T, a.dt); first = False
        else:
            dyn.set_temperature(temperature_K=T)
        dyn.run(nsettle)
        pos, pes = [], []
        for k in range((nsteps - nsettle) // 10):
            dyn.run(10)
            pos.append(at.get_positions()[ife].copy()); pes.append(at.get_potential_energy() / len(at))
            if frame_every and (k + 1) % frame_every == 0:
                write(out / f"{tag}_frames.extxyz", at, append=True)
        steps += nsteps
        res["T"].append(float(T)); res["lindemann_Fe"].append(lindemann(np.array(pos)))
        res["pe_per_atom"].append(float(np.mean(pes))); res["pe_sd"].append(float(np.std(pes)))
        res["carbon"].append(carbon_state(at) if a.nc else {})
        res["s_per_step"] = (time.time() - t0) / steps
        write(out / f"{tag}.extxyz", at, append=True)
        print(f"{a.model} C{a.nc} T={T:.0f} K  lindemann={res['lindemann_Fe'][-1]:.3f}  pe={res['pe_per_atom'][-1]:.4f}  "
              f"{res['s_per_step']:.3f} s/step", flush=True)
        dump_json(out / f"{tag}.json", res)
    L = np.array(res["lindemann_Fe"]); T = np.array(res["T"])
    j = int(np.argmax(np.diff(L)))
    res["T_melt_lindemann_jump"] = float((T[j] + T[j + 1]) / 2)
    cross = np.where(L > 0.1)[0]
    res["T_first_lindemann_gt_0.1"] = float(T[cross[0]]) if len(cross) else None
    dpe = np.diff(np.array(res["pe_per_atom"]))
    res["T_melt_caloric_jump"] = float((T[int(np.argmax(dpe))] + T[int(np.argmax(dpe)) + 1]) / 2)
    dump_json(out / f"{tag}.json", res)
    print("T_melt", res["T_melt_lindemann_jump"], res["T_first_lindemann_gt_0.1"], res["T_melt_caloric_jump"])


if __name__ == "__main__":
    main()

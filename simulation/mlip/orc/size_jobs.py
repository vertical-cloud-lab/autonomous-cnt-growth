#!/usr/bin/env python3
"""GPU-hours for run 11's ORC jobs on the L40S nodes, and J1's progress per run. Standard library only.

    python3 size_jobs.py [THROUGHPUT_JSON] [--pick MODEL]   the table (orc_mlip.sh size); without J0's
                                                            throughput.json it uses the assumptions below
    python3 size_jobs.py --progress J1_DIR                  each J1 run's step, carbon added and state (status)

Steps per task:
  J1  a run adds NADD carbon atoms, one every EVERY = 5e5/k steps of 2 fs, so 80 x 5e5/k steps: 4e6 at
      k = 10 per ns, 2e7 at 2 per ns, 8e7 at 0.5 per ns (j1_runs.csv). The particle grows from 55 to 135
      atoms; J0 times 55 to 75, so its speed is scaled by the mean atom count (linear in atoms: conservative
      on a GPU, where a 100-atom DeePMD step is mostly launch overhead).
  J2  PS ps at 0.75 fs (default 500 ps: 6.7e5 steps), 275 atoms, 6 tasks.
  J3  25 temperatures x 10 ps at 1.5 fs = 1.67e5 steps, 55 to 66 atoms, 3 tasks per potential.
Assumptions before J0 (replaced by J0's numbers when throughput.json is given):
  DeepCNT-22 in LAMMPS on an L40S: 400 steps/s for one 65-atom run (2.5 ms per step), and 4 runs per card
  at 1.3 times the time per step each; foundation potentials on the 275-atom J2 system: 7,000 atom-steps/s
  (0.039 s per step; SevenNet-MF-ompa about 10 times slower on the runner's CPU); DeepCNT-22 through ASE
  (J3): 25 steps/s.
"""
import argparse
import csv
import glob
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
J0_ATOMS = 65            # J0's LAMMPS test: Fe55 + 0 to 20 C, mean about 65
ASSUME = {"lmp_1": 400.0, "pack": 4, "pack_slowdown": 1.3, "gas_s_per_step": 275 / 7000.0, "melt_dp_steps_s": 25.0}
# L40S atom-steps/s by family before J0 (../literature/survey.md, section 4): GRACE-1L 1.5e4 (2L taken as 1e4),
# ORB v3 8e3, MatterSim and MACE 6e3 to 8e3, SevenNet-MF-ompa and -omni below 1e3, CHGNet and SevenNet-0 a few 1e3
FAMILY_ATOM_STEPS = (("grace", 1.0e4), ("orb", 8e3), ("mattersim", 7e3), ("mace", 7e3), ("7net-mf", 1e3),
                     ("7net-omni", 1e3), ("7net-0", 4e3), ("chgnet", 3e3))


def assumed_gas_s_per_step(pick):
    for prefix, rate in FAMILY_ATOM_STEPS:
        if (pick or "").startswith(prefix):
            return 275 / rate
    return ASSUME["gas_s_per_step"]


def j1_rows():
    with open(os.environ.get("J1_RUNS") or HERE / "j1_runs.csv") as f:
        return list(csv.DictReader(f))


def j1_steps(r):
    every = int(round(5e5 / float(r["k_per_ns"])))
    return every * int(r["nadd"]), every


def table(tp, pick, ps, hours_limit=24.0):
    lmp = (tp or {}).get("lammps_deepcnt22", {})
    src = "J0" if lmp else "assumed"
    if lmp:
        p1 = sum(lmp["1"]["steps_per_s_each"]) / len(lmp["1"]["steps_per_s_each"]) if "1" in lmp else None
        # the packing that gives the most steps per GPU-second
        best = max(lmp, key=lambda P: lmp[P]["steps_per_s_total"])
        pack = int(best)
        each = lmp[best]["steps_per_s_total"] / pack
    else:
        p1 = ASSUME["lmp_1"]; pack = ASSUME["pack"]; each = p1 / ASSUME["pack_slowdown"]
    rows = []
    total = 0.0
    for s in ("j1a", "j1b", "j1c"):
        runs = [r for r in j1_rows() if r["set"] == s]
        if not runs:
            continue
        nmean = 55 + int(runs[0]["nadd"]) / 2
        rate = each * J0_ATOMS / nmean            # steps/s per run while packed, at the mean size
        run_h = max(j1_steps(r)[0] for r in runs) / rate / 3600
        tasks = -(-len(runs) // pack)
        # a task holds its GPU until its longest run ends (runs in a set have the same length)
        gpu_h = sum(max(j1_steps(r)[0] for r in runs[i * pack:(i + 1) * pack]) / rate / 3600 for i in range(tasks))
        total += gpu_h
        rows.append((s, f"{len(runs)} runs, {pack} per GPU", tasks, f"{max(j1_steps(r)[0] for r in runs):.1e}",
                     f"{1 / rate * 1e3:.1f} ms", f"{run_h:.1f} h" + (f" ({-(-run_h // hours_limit):.0f} x {hours_limit:.0f} h)" if run_h > hours_limit else ""),
                     f"{gpu_h:.0f}"))
    gas = (tp or {}).get("gas_models", {})
    g = gas.get(pick or "", {})
    s_gas = g.get("s_per_step_last_block") or g.get("s_per_step") or assumed_gas_s_per_step(pick)
    src_g = "J0" if g else "assumed"
    n2 = int(round(ps * 1000 / 0.75))
    h2 = n2 * s_gas / 3600
    total += 6 * h2
    rows.append(("j2", f"6 tasks, {pick or 'PICK'}", 6, f"{n2:.1e}", f"{s_gas * 1e3:.0f} ms", f"{h2:.1f} h", f"{6 * h2:.0f}"))
    n3 = int(25 * 10 * 1000 / 1.5)
    h3_dp = n3 / ASSUME["melt_dp_steps_s"] / 3600
    # 55 to 66 atoms against J2's 275: on a GPU a small system is launch-bound, so at most 2 times faster per step
    h3_fm = n3 * s_gas * 0.5 / 3600 if g else n3 * assumed_gas_s_per_step(pick) / 3600
    total += 3 * (h3_dp + h3_fm)
    rows.append(("j3", "3 DeepCNT-22 + 3 pick", 6, f"{n3:.1e}", "-", f"{h3_dp:.1f} / {h3_fm:.1f} h", f"{3 * (h3_dp + h3_fm):.0f}"))
    # J1x: csupply.py through ASE with each cross-check potential (XPICK, comma-separated), 3e4 + 3e5 steps at each
    # of two temperatures, about 100 atoms: at most 2 times faster per step than the same potential on J2's 275
    # atoms (J0's measured J2-size speed when there is one, else the assumption)
    for xp in os.environ.get("XPICK", "orb-v3-c-inf-mpa,grace-2l-omat").split(","):
        gx = gas.get(xp, {})
        s_x = (gx.get("s_per_step_last_block") or gx.get("s_per_step") or assumed_gas_s_per_step(xp)) * 0.5
        hx = 2 * (3e4 + 3e5) * s_x / 3600
        total += hx
        rows.append(("j1x", f"4 tasks, {xp}", 4, "3e4 / 3e5", f"{s_x * 1e3:.0f} ms",
                     f"{3e4 * s_x / 3600:.1f} / {3e5 * s_x / 3600:.1f} h", f"{hx:.0f}"))
    out = [f"speeds: J1 {src} ({p1:.0f} steps/s for one run; {each:.0f} each with {pack} per GPU), "
           f"J2 {src_g}, J3 assumed", "",
           "| job | what | array tasks | steps per run | time per step | hours per run | GPU-hours |",
           "|---|---|---|---|---|---|---|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    out.append(f"| total | | | | | | {total:.0f} |")
    return "\n".join(out), {"pack": pack, "total_gpu_hours": round(total, 1), "rows": rows, "source_j1": src,
                            "source_j2": src_g}


def last_thermo(path):
    """Last thermo line of a LAMMPS log: step time temp pe etotal v_nC cpu."""
    last = None
    num = re.compile(r"^\s*\d+\s+[-+0-9.eE]+\s+[-+0-9.eE]+\s+[-+0-9.eE]+\s+[-+0-9.eE]+\s+[-+0-9.eE]+")
    with open(path, errors="replace") as f:
        for line in f:
            if num.match(line):
                last = line.split()
    return last


def progress(d):
    want = {f"T{r['T_K']}_k{r['k_per_ns']}_s{r['seed']}": (r["set"], j1_steps(r)[0], int(r["nadd"])) for r in j1_rows()}
    print("| run | set | state | step | of | ns | C added |")
    print("|---|---|---|---|---|---|---|")
    for name, (s, nsteps, nadd) in sorted(want.items(), key=lambda kv: (kv[1][0], kv[0])):
        run = Path(d) / name
        if not run.exists():
            print(f"| {name} | {s} | not started | 0 | {nsteps:.1e} | 0 | 0 |")
            continue
        logs = sorted(glob.glob(str(run / "log.lammps.*")))
        th = last_thermo(logs[-1]) if logs else None
        step = int(th[0]) if th else 0
        nc = int(float(th[5])) if th else 0
        prov = run / "PROVENANCE.json"
        pst = json.loads(prov.read_text()).get("state") if prov.exists() else None
        state = "done" if (run / "final.data").exists() else (f"{pst} (last job)" if pst else
                                                               ("running" if th else "no log yet"))
        print(f"| {name} | {s} | {state} | {step} | {nsteps:.1e} | {step * 0.002 / 1000:.2f} | {nc} of {nadd} |")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("throughput", nargs="?")
    ap.add_argument("--pick", default=os.environ.get("PICK"))
    ap.add_argument("--ps", type=float, default=float(os.environ.get("PS", 500)))
    ap.add_argument("--progress", help="a campaign's j1 directory")
    ap.add_argument("--runs", help="the J1 runs table (default j1_runs.csv, or J1_RUNS)")
    ap.add_argument("--json", help="also write the sizing here")
    a = ap.parse_args()
    if a.runs:
        os.environ["J1_RUNS"] = a.runs
    if a.progress:
        progress(a.progress)
        return
    tp = json.loads(Path(a.throughput).read_text()) if a.throughput and Path(a.throughput).exists() else None
    text, d = table(tp, a.pick, a.ps)
    print(text)
    if a.json:
        Path(a.json).write_text(json.dumps(d, indent=1))


if __name__ == "__main__":
    main()

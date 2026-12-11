#!/usr/bin/env python3
"""Runner-scale ReaxFF production for run 8: an Fe particle in C2H4/H2, a queue of LAMMPS runs on
N worker cores (one core each, OMP_NUM_THREADS=1).

Every case uses ../../orc/reaxff-fe-ethylene/build_system.py and in.reaxff (the same files the
supercomputer jobs use) with the Islam et al. 2016 C/H/Fe force field. Each run writes its own
directory under --work; out/<case>/ in this folder gets the small outputs (log, species, the data
file's json, the final structure). Trajectories stay on the runner (gitignored).

    python run_matrix.py --lmp LMP --py PY --ffield PATH --work /tmp/md_runs --workers 4 [--only SET]

--only takes sets or tags; the queue runs them in the order given ("C,A,B" runs set C first).
--ps overrides the production length of every queued case (run 8 ran the first wave at 100 ps and
the rest at 60 ps, and compares every run on the common 0 to 60 ps window).
--wait-pids lists processes (an earlier queue's LAMMPS runs) that hold a core each: a new case
starts only when a core is free. A done.json marked "placeholder" does not count as done.
"""
import argparse
import json
import shutil
import subprocess
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORC = HERE.parent.parent / "orc" / "reaxff-fe-ethylene"

# (set, tag, T K, seed, radius A, box A, n C2H4, n H2, production ps)
BASE = dict(radius=6.0, box=34.0, n_c2h4=28, n_h2=20, ps=100.0)


def cases():
    out = []
    # A: temperature series, 4 seeds (the instrument's 700, 800 and 900 C; BYU grows at 750 C)
    for seed in (1, 2, 3, 4):
        for T in (973, 1073, 1173):
            out.append(dict(set="A", tag=f"A_T{T}_s{seed}", T=T, seed=seed, **BASE))
    # B: carbon supply and hydrogen at 1073 K: no H2, and three times the H2
    for seed in (1, 2):
        out.append(dict(set="B", tag=f"B_noH2_T1073_s{seed}", T=1073, seed=seed, **{**BASE, "n_h2": 0}))
        out.append(dict(set="B", tag=f"B_H2x3_T1073_s{seed}", T=1073, seed=seed, **{**BASE, "n_h2": 60}))
    # C: particle size at 1073 K (radius 7.5 A, gas scaled to the same density in a 40 A box)
    for seed in (1, 2):
        out.append(dict(set="C", tag=f"C_R7.5_T1073_s{seed}", T=1073, seed=seed,
                        **{**BASE, "radius": 7.5, "box": 40.0, "n_c2h4": 46, "n_h2": 33}))
    # D: carbon dissolution from the surface: 20 bare C adatoms on Fe65 (no gas, 30 A box), the state
    # after full dehydrogenation, which set A does not reach in 100 ps
    for seed in (1, 2, 3):
        for T in (973, 1073, 1173):
            out.append(dict(set="D", tag=f"D_Cads20_T{T}_s{seed}", T=T, seed=seed,
                            **{**BASE, "box": 30.0, "n_c2h4": 0, "n_h2": 0, "c_adatoms": 20, "ps": 40.0}))
    return out


def run_case(c, a):
    w = Path(a.work) / c["tag"]
    w.mkdir(parents=True, exist_ok=True)
    o = HERE / "out" / c["tag"]
    o.mkdir(parents=True, exist_ok=True)
    d = o / "done.json"
    if d.exists() and not json.loads(d.read_text()).get("placeholder"):
        return c["tag"], "skipped (done)"
    if a.ps > 0:
        c = {**c, "ps": a.ps}
    subprocess.run([a.py, str(ORC / "build_system.py"), "--radius", str(c["radius"]), "--box", str(c["box"]),
                    "--n-c2h4", str(c["n_c2h4"]), "--n-h2", str(c["n_h2"]), "--seed", str(c["seed"]),
                    "--c-adatoms", str(c.get("c_adatoms", 0)),
                    "--out", "data.fe_c2h4"], cwd=w, check=True, capture_output=True)
    nsteps = int(round(c["ps"] * 1000 / a.dt))
    t0 = time.time()
    p = subprocess.run([a.lmp, "-in", str(ORC / "in.reaxff"), "-var", "FFIELD", a.ffield, "-var", "T", str(c["T"]),
                        "-var", "SEED", str(4928459 + 1000 * c["seed"] + c["T"]), "-var", "DT", str(a.dt),
                        "-var", "NEQ", str(int(round(5000 / a.dt))), "-var", "NSTEPS", str(nsteps),
                        "-var", "DUMPEVERY", str(int(round(250 / a.dt))), "-var", "SPECEVERY", str(int(round(50 / a.dt))),
                        "-log", "log.lammps", "-screen", "none"], cwd=w,
                       env={"OMP_NUM_THREADS": "1", "PATH": "/usr/bin:/bin"})
    wall = time.time() - t0
    for f in ("log.lammps", "species.out", "data.fe_c2h4.json", "data.final"):
        if (w / f).exists():
            shutil.copy(w / f, o / f)
    rec = {**c, "dt_fs": a.dt, "returncode": p.returncode, "wall_s": round(wall, 1), "workdir": str(w)}
    (o / ("done.json" if p.returncode == 0 else "failed.json")).write_text(json.dumps(rec, indent=1) + "\n")
    return c["tag"], f"rc {p.returncode}, {wall / 60:.1f} min"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lmp", required=True)
    ap.add_argument("--py", default=sys.executable)
    ap.add_argument("--ffield", required=True)
    ap.add_argument("--work", default="/tmp/md_runs")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--dt", type=float, default=0.25)
    ap.add_argument("--only", default="", help="comma-separated sets (A,B,C) or tags, run in this order")
    ap.add_argument("--ps", type=float, default=0.0, help="production ps for every case (0: the case's own)")
    ap.add_argument("--wait-pids", default="", help="comma-separated PIDs that each hold a core until they exit")
    a = ap.parse_args()
    a.ffield = str(Path(a.ffield).resolve())
    todo = cases()
    if a.only:
        keys = a.only.split(",")
        rank = lambda c: min(keys.index(k) for k in (c["set"], c["tag"]) if k in keys)
        todo = sorted([c for c in todo if c["set"] in keys or c["tag"] in keys], key=rank)
    slots = threading.Semaphore(a.workers)
    pids = [int(x) for x in a.wait_pids.split(",") if x]
    for _ in pids:
        slots.acquire()

    def watch(pid):
        while os.path.exists(f"/proc/{pid}"):
            time.sleep(15)
        print(time.strftime("%H:%M:%S"), f"pid {pid} exited, core free", flush=True)
        slots.release()

    for pid in pids:
        threading.Thread(target=watch, args=(pid,), daemon=True).start()

    def one(c):
        with slots:
            return run_case(c, a)

    print(f"{len(todo)} cases on {a.workers} workers: " + " ".join(c["tag"] for c in todo), flush=True)
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        for tag, msg in ex.map(one, todo):
            print(time.strftime("%H:%M:%S"), tag, msg, flush=True)


if __name__ == "__main__":
    main()

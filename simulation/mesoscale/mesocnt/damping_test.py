#!/usr/bin/env python3
"""Is the forest loading quasi-static? Damping and rate test on one 4 x 4 forest (run 9).

The sweep (sweep.py) loads with Langevin damping 10 ps. A 200 nm (10,10) tube's lowest bending mode has
omega0 = 1.875^2 (EI / (m L^4))^(1/2) = 8.2e8 rad/s (period 7.7 ns), so 10 ps damping is heavily
overdamped and that mode relaxes in 1 / (omega0^2 tau_d), about 150 ns, against 6 ns of loading. Near
critical damping, tau_d = 1 / (2 omega0) = 0.6 ns, it relaxes in about 1 / omega0 = 1.2 ns. Same forest,
same strain rate as the sweep with 10 ps and 600 ps damping, then 600 ps at a quarter of the rate. Then
a 100 nm forest (relaxes 4 times faster) at critical damping (150 ps), loaded to 2 % in 1, 4 and 16 ns,
and 64 ns as a check on the extrapolation from the first three.

    python damping_test.py --lmp /home/runner/lmp9/bin/lmp_patched     # about 30 min on 3 cores
"""
import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = ["--nx", "4", "--ny", "4", "--pitch", "200", "--height", "2000", "--amp", "40", "--wl-min", "1000",
        "--wl-max", "3000", "--jitter", "0.15", "--seed", "1", "--T", "10", "--relax-ps", "300",
        "--max-strain", "0.05", "--bin-strain", "0.001", "--dumps", "10"]
CASES = {"damp10_rate1": ["--damp-ps", "10", "--load-ns", "2.0"],      # the sweep's strain rate, 2.5e7 /s
         "damp600_rate1": ["--damp-ps", "600", "--load-ns", "2.0"],
         "damp600_rate0.25": ["--damp-ps", "600", "--load-ns", "8.0"]}
# 100 nm forests relax four times faster (omega0 ~ 1/L^2; critical damping 150 ps): a rate series to 2 % strain
H100 = ["--height", "1000", "--max-strain", "0.02", "--damp-ps", "150"]
CASES.update({"h1000_damp150_t1": H100 + ["--load-ns", "1.0"], "h1000_damp150_t4": H100 + ["--load-ns", "4.0"],
              "h1000_damp150_t16": H100 + ["--load-ns", "16.0"]})
# a fourth point tests the three-point extrapolation (run with --only h1000_damp150_t64; about 40 min of
# loading on one free core; the unloading can be stopped and the run finished with forest.py --analyze-only)
CASES["h1000_damp150_t64"] = H100 + ["--load-ns", "64.0"]
# 200 nm at near-critical damping, two more fourfold slowdowns (0.31 and 0.078 m/s), load to 2 % only: tests
# the L^2 scaling (200 nm should need about 4 times the 100 nm loading time) and gives a 200 nm extrapolation
CASES["damp600_v0.31_2pct"] = ["--damp-ps", "600", "--max-strain", "0.02", "--load-ns", "12.8", "--no-unload"]
CASES["damp600_v0.078_2pct"] = ["--damp-ps", "600", "--max-strain", "0.02", "--load-ns", "51.2", "--no-unload"]
# second seeds of two slow cases: the seed-to-seed spread of the 1 to 2 % mean in a 16-tube forest, against
# which the L^2 test's miss is judged (seed overrides BASE's; analyze_forest.py keeps seed 2 out of the fits)
CASES["h1000_damp150_t16_s2"] = H100 + ["--load-ns", "16.0", "--seed", "2"]
CASES["damp600_v0.31_2pct_s2"] = CASES["damp600_v0.31_2pct"] + ["--seed", "2"]
CASES["damp600_v0.078_2pct_s2"] = CASES["damp600_v0.078_2pct"] + ["--seed", "2", "--np", "2"]  # 2 MPI ranks


def run(name, lmp, out):
    args = [sys.executable, str(HERE / "forest.py"), *BASE, *CASES[name], "--work", f"/tmp/run9/damping/{name}",
            "--out", str(out / f"{name}.json")] + (["--lmp", lmp] if lmp else [])
    r = subprocess.run(args, capture_output=True, text=True)
    (out / f"{name}.log").write_text(r.stdout + r.stderr)
    return name, r.returncode, r.stdout.strip().splitlines()[-1:] if r.stdout else r.stderr[-300:]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lmp", default=None)
    ap.add_argument("--out", default=str(HERE.parent / "out" / "forest" / "damping"))
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    if a.only:
        for k in list(CASES):
            if k not in a.only:
                CASES.pop(k)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(len(CASES)) as ex:
        for res in ex.map(lambda n: run(n, a.lmp, out), CASES):
            print(*res, flush=True)

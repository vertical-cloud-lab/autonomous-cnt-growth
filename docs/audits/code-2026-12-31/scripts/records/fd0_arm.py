"""One stand-in row from day 0 (run_fix's --declog - path), written to a /tmp folder.
usage: python fd0_arm.py WHICH SEED YEARS OUTDIR   (WHICH: plain | default | <run_fix VARIANTS key>)"""
import os, sys, json, time
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["MKL_NUM_THREADS"] = "1"
os.environ.pop("CAMPAIGN_DECISION_LOG", None)
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
sys.path.insert(0, REPO + "/twin/report"); sys.path.insert(0, REPO + "/twin/report/stall")
import standin as S
from run_fix import VARIANTS, SCRATCH
which, seed, years, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
t = time.time()
if which == "plain":          # how standin._one made ORC's committed auto rows (stall=None, no tag)
    S.run_arm("auto", seed, years, out, anim_seeds=set())
elif which == "default":      # run_fix.one for SCRATCH "default": stall={}, tag="default"
    S.run_arm(SCRATCH["default"], seed, years, out, anim_seeds=set(), stall={}, tag="default")
else:                         # run_fix.one with --declog - : the fix on from day 0
    S.run_arm("auto", seed, years, out, anim_seeds=set(), stall=VARIANTS[which], tag=which)
print(which, seed, years, f"{time.time() - t:.1f} s", flush=True)

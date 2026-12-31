"""Is a branched stand-in row (run_fix.py with --declog: the first K BO decisions taken from the logged campaign) the
uninterrupted row on the same CPU? mode log: the unchanged arm with CAMPAIGN_DECISION_LOG on (the log to branch from);
mode branch: base branched at decision K from that log (as run_fix.one does, with until_k=K).
usage: python branch_demo.py log|branch SEED YEARS OUTDIR [K]"""
import os, sys, time
mode, seed, years, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["MKL_NUM_THREADS"] = "1"
here = os.path.dirname(os.path.abspath(__file__))
if mode == "log":
    os.environ["CAMPAIGN_DECISION_LOG"] = os.path.join(here, "declog")
else:
    os.environ.pop("CAMPAIGN_DECISION_LOG", None)
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
sys.path.insert(0, REPO + "/twin/report"); sys.path.insert(0, REPO + "/twin/report/stall")
import standin as S
from run_fix import VARIANTS
t = time.time()
if mode == "log":
    S.run_arm("auto", seed, years, out, anim_seeds=set())
else:
    K = int(sys.argv[5])
    S.run_arm("auto", seed, years, out, anim_seeds=set(), stall=VARIANTS["base"], tag="base",
              replay=dict(dir=os.path.join(here, "declog", f"standin_auto_y{years:g}_s{seed}"), until_k=K))
print(mode, f"{time.time() - t:.1f} s", flush=True)

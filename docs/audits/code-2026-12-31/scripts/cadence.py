"""Audit experiment: does the decision cadence explain part of the cell-versus-one-factor-at-a-time result?

In twin/report/standin.py the optimizer decides on engine.schedule (7 runs a decision to 560 runs, 16 to 2,000, 112 to
11,708, then 224), while the one-factor-at-a-time arm in the same cell decides after every 10-run sweep (line 559-561).
This runs the stand-in cell for a year, from day 0, with the optimizer's batch capped at 16 runs (a day's runs) after
2,000 runs, beside the same arm on the unmodified schedule, on this runner.  Nothing is written into the repo.

    python cadence.py <variant> <seed>      variant in ctl, cap16, fix, fix_cap16
"""
import json, os, sys, time, warnings
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("MKL_NUM_THREADS", "1")
warnings.filterwarnings("ignore")
REPO = os.environ.get("AUDIT_REPO") or str(__import__("pathlib").Path(__file__).resolve().parents[4])
sys.path.insert(0, os.path.join(REPO, "twin", "report")); sys.path.insert(0, os.path.join(REPO, "twin", "report", "stall"))
from pathlib import Path
import standin as S
import run_fix as RF
import botorch.fit as BF
E = S.E
variant, seed = sys.argv[1], int(sys.argv[2])
years = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
out = Path(os.environ.get("AUDIT_SCRATCH", "/tmp/audit-code-2026-12-31")) / "cadence_rows"

fits = dict(ok=0, raised=0, msgs=[])
_orig = BF.fit_gpytorch_mll
def _spy(mll, **kw):
    try:
        r = _orig(mll, **kw); fits["ok"] += 1; return r
    except Exception as e:
        fits["raised"] += 1; fits["msgs"].append(type(e).__name__ + ": " + str(e)[:100]); raise
BF.fit_gpytorch_mll = _spy

if variant.endswith("cap16"):
    E.schedule = lambda n_runs: (7, 1) if n_runs < 560 else (16, 1)
if variant.endswith("cap10"):
    E.schedule = lambda n_runs: (7, 1) if n_runs < 560 else (10, 1)
stall = dict(RF.VARIANTS["s30_sweep_rp"]) if variant.startswith("fix") else {}
t = time.time()
row = S.run_arm("auto", seed, years, out, anim_seeds=set(), stall=stall, tag=variant)
extra = dict(variant=variant, seed=seed, wall_s=round(time.time() - t, 1), fits=fits, n_decisions=row["n_decisions"],
             n_runs=row["n_runs"], rec_final=row["best_curve"][-1], hits=row["hits"],
             best_tested_final=(row.get("best_tested_curve") or [[None, None]])[-1])
(out / f"{variant}_s{seed}_extra.json").write_text(json.dumps(extra))
print(json.dumps(extra))

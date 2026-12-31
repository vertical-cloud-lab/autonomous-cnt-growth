"""run_fix.one() skips any file that already has the row's name: a truncated row (a kill during standin.run_arm's
non-atomic write_text) or a row made by other code is never redone, and summarize.load() then fails on it."""
import json, subprocess, sys
from pathlib import Path
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
sys.path.insert(0, REPO + "/twin/report/stall"); sys.path.insert(0, REPO + "/twin/report")
import run_fix as RF
out = Path(__file__).resolve().parent / "rows"
p = out / "s30_sweep_rp_y10_s3.json"
p.write_text('{"arm": "auto", "seed": 3, "best_curve": [[60.1, 0.12], [61.0')      # cut mid-write
print("run_fix.one ->", RF.one(("s30_sweep_rp", 3, 10.0, str(out), "-")))
r = subprocess.run([sys.executable, f"{REPO}/twin/report/stall/summarize.py", "--rows", str(out), "--seeds", "3"],
                   capture_output=True, text=True)
print("summarize exit", r.returncode, "|", (r.stderr.strip().splitlines() or [""])[-1][:120])

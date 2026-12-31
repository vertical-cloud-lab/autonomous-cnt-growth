"""STALL_PLAN.md's summarize command on rows named as the plan's tasks write them (fake values): with the default
--base base, no arm has a paired change, because the plan makes `default`, not `base`. Also: a second --rows folder
silently replaces the first folder's rows of the same arm and seed, whatever their horizon or how they were made."""
import json, subprocess, sys
from pathlib import Path
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
here = Path(__file__).resolve().parent
plan = json.load(open(f"{REPO}/twin/out/bench/plans/stall-standin.json"))
rows = here / "rows_orc"; rows.mkdir(exist_ok=True)
for t in plan["tasks"]:
    v, s, y = t["variant"], t["seed"], t["years"]
    hd = y * 365.25
    frac = 0.80 + 0.01 * (hash(v) % 7) + 0.001 * s
    row = dict(horizon_days=hd, best_curve=[[d, frac] for d in (100.0, 365.25, 730.5, 1826.25, 3652.5) if d <= hd],
               hits={}, quality=[], stall={}, replay=None)
    (rows / f"{v}_y{y:g}_s{s}.json").write_text(json.dumps(row))
out = here / "out" / "plan.json"
cmd = [sys.executable, f"{REPO}/twin/report/stall/summarize.py", "--rows", str(rows), "--seeds", "0-15", "--days",
       "365.25,730.5,1826.25,3652.5", "--orc", "--out", str(out)]
subprocess.run(cmd, check=True, capture_output=True)
res = json.load(open(out))
for day, tab in res.items():
    print(day, "arms:", len(tab), "with paired_vs_base:", sum("paired_vs_base" in e for e in tab.values()),
          "| arms with n seeds:", sorted({e["n"] for e in tab.values()}))
print("plan arm names:", sorted({t["variant"] for t in plan["tasks"]}))
# the same with --base default
subprocess.run(cmd[:-2] + ["--base", "default", "--out", str(out)], check=True, capture_output=True)
res = json.load(open(out))
print("--base default, day 365.25: paired_vs_base on", sum("paired_vs_base" in e for e in res["365.25"].values()),
      "arms")
# two folders: a 1-year row of `base` in folder B replaces folder A's 10-year row of the same seed
A, B = here / "A", here / "B"; A.mkdir(exist_ok=True); B.mkdir(exist_ok=True)
(A / "base_y10_s0.json").write_text(json.dumps(dict(horizon_days=3652.5, best_curve=[[3000.0, 0.9]], hits={},
                                                    quality=[], replay=None)))
(B / "base_y1_s0.json").write_text(json.dumps(dict(horizon_days=365.25, best_curve=[[300.0, 0.5]], hits={},
                                                   quality=[], replay=dict(dir="standin_auto_y1_s0", until_k=40))))
r = subprocess.run([sys.executable, f"{REPO}/twin/report/stall/summarize.py", "--rows", str(A), str(B), "--seeds",
                    "0", "--days", "365.25,3652.5", "--out", str(here / "out" / "ab.json")], capture_output=True,
                   text=True, check=True)
ab = json.load(open(here / "out" / "ab.json"))
print("folders A (10 y, from day 0) then B (1 y, replayed): day 3652.5 has base?", "base" in ab["3652.5"],
      "| day 365.25 base rec:", ab["365.25"].get("base", {}).get("rec"))

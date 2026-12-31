"""DONE.json is written before the row exists: a row whose scoring fails (or is killed) after the facility's last
call leaves DONE.json and no row, and twin_orc.py's chain gate and verdict then call the row done.

Run under the pin with TWIN_CKPT_DIR and TWIN_BENCH_OUT pointed at /tmp. The scorer is replaced by one that raises,
standing in for an exception or a kill between Journal.finish() and the row's append (bench._sim_twin)."""
import json, os, sys
from pathlib import Path
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
sys.path.insert(0, REPO); sys.path.insert(0, REPO + "/twin/orc")
from twin import bench as B
import twin_orc as TO

def boom(*a, **k):
    raise RuntimeError("simulated failure (or kill) while scoring, after Journal.finish()")
B._score_twin = boom
c = B.cfg("twin", "proposed+sobol", 1, 104.0 / 365.25)       # test_checkpoint.py's cheap row
rid = B.run_id(c)
r = B._safe(c)                                              # what each pool worker returns to _run
dest = B.RUNS / f"{B.experiment_of(rid)}.jsonl"
if "error" in r:                                            # _run's handling of a failed row
    B._append(dest.with_name(dest.name.replace(".jsonl", ".errors.jsonl")), r)
ck = Path(os.environ["TWIN_CKPT_DIR"]) / rid
print("row returned:", sorted(r)[:4], "| error tail:", r.get("error", "").strip().splitlines()[-1][:90])
print("DONE.json exists:", (ck / "DONE.json").exists(), json.loads((ck / "DONE.json").read_text()))
print("rows files:", sorted(p.name for p in B.RUNS.glob("*.jsonl")))
print("run id in done_ids(rows):", rid in TO.done_ids(B.RUNS))
pr = {rid: TO.row_progress(ck)}
print("twin_orc.row_progress:", pr[rid])
print("twin_orc.chain_verdict:", TO.chain_verdict({rid: dict(n_calls=0)}, pr, elapsed_s=100.0, rc=1, ledger=[],
                                                  min_s=5400.0))

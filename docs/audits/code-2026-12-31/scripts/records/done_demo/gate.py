"""twin_orc.py chain-gate for a plan job whose only row has DONE.json but no row (done_before_row.py's state):
the gate ends the chain, so neither the successor nor a manual `orc.sh submit` remakes the row."""
import json, shutil, sys
from pathlib import Path
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
sys.path.insert(0, REPO + "/twin/orc")
import twin_orc as TO
here = Path(__file__).resolve().parent
rid = "twin_proposed+sobol_s1_104d"
d = here / "fakeplan"; shutil.rmtree(d, ignore_errors=True)
(d / "jobs/job-0/twin/out/bench/runs").mkdir(parents=True)
(d / "plan.json").write_text(json.dumps(dict(name="fake", jobs=[dict(job=0, runs=[rid])], code_tree="x")))
shutil.copytree(here / "ckpt" / rid, d / "ckpt" / rid)
shutil.copy(here / "bench_out/runs/adhoc.errors.jsonl", d / "jobs/job-0/twin/out/bench/runs/")
print("todo (what orc.sh submit would resubmit):", end=" "); TO.cmd_todo(d, "")
print("chain-gate:", TO.cmd_chain_gate(d, 0))

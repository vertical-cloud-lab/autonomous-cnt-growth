"""End to end on the merged children (run from the merged tree): child 1's facility on child 2's truth with child 4's
daily-plan policy, the bench's row (scoring included), and child 3's econ pricing the facility's year.

python /tmp/twinjobs/e2e.py OUT.json   (cwd and PYTHONPATH: the merged tree)"""
import json
import subprocess
import sys
import time

from twin import repro as R

R.apply()

from twin import bench as B  # noqa: E402
from twin import campaign as TC  # noqa: E402
from twin import econ as E  # noqa: E402
from twin import policies as P  # noqa: E402
from twin.seeding import SeedRecord, master_seed  # noqa: E402
from twin.truth import Truth  # noqa: E402

out = dict(tree=subprocess.run(["git", "log", "-1", "--format=%h %s"], capture_output=True, text=True).stdout.strip(),
           code=R.code(), cpu=R.cpu_model(), steps={})


def step(name, fn):
    t0, c0 = time.time(), time.process_time()
    try:
        v = fn()
        out["steps"][name] = dict(ok=True, cpu_s=round(time.process_time() - c0, 1), **v)
    except Exception as e:  # keep going: the report lists what failed
        import traceback
        out["steps"][name] = dict(ok=False, error=repr(e)[:300], tb=traceback.format_exc()[-1200:])
    print(name, json.dumps(out["steps"][name])[:300], flush=True)


def facility_and_econ(case, pol_name, years, window=None):
    seed = master_seed(0)
    sr = SeedRecord(seed, arm=f"{case}+{pol_name}")
    pol = P.make(pol_name, seed=0, seed_record=sr, **(window or {}))
    s, f = TC.run_one(case=case, policy=pol, seed=seed, years=years, truth=Truth(seed=seed), score=True,
                      record_events=True)
    w = s["windows"].get("1y") or {}
    res = dict(ready_day=s["ready_day"], results=len(f.history), window_1y=dict(
        results=w.get("results"), forests_grown=w.get("forests_grown"), forests_tested=w.get("forests_tested")))
    if "1y" in s["windows"]:
        L = E.from_facility(s, "1y", events=getattr(f, "events", None))
        r3 = lambda v: [round(x) for x in v] if isinstance(v, (list, tuple)) else v
        res["econ_1y"] = dict(totals_usd={k: r3(v) for k, v in L.totals().items()}, total_usd=r3(L.total()),
                              per_tested_usd={k: r3(v) for k, v in L.per_tested().items()}, lines=len(L.lines),
                              tested=L.tested, gra_fte=round(L.gra_fte(), 3))
    return res


step("proposed+sobol 1y: facility, truth, policy, econ", lambda: facility_and_econ("proposed", "sobol", 1.0))
step("conventional+conventional 1y: facility, truth, econ",
     lambda: facility_and_econ("conventional", "conventional", 1.0))
step("proposed+sparse_qnipv-w24 1y: facility, truth, daily plan, econ",
     lambda: facility_and_econ("proposed", "sparse_qnipv", 1.0, dict(window_h=24.0, plan_runs=B.PLAN_RUNS)))


def bench_row():
    r = B.simulate(B.cfg("twin", "proposed+qnipv-w24", 0, 110 / 365.25))
    return dict(run_id=r["run_id"], n_fits=r["timing"].get("n_fits"), row_sha256=R.row_hash(json.loads(json.dumps(r))),
                engine_module=r.get("engine_module"))


step("bench row proposed+qnipv-w24 110 d (exact GP, daily plan, scored)", bench_row)
json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
print("ok" if all(v["ok"] for v in out["steps"].values()) else "FAILED", flush=True)

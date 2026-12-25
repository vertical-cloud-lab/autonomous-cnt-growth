"""Each fix alone in child 1's facility, where the pending fix acts (issue 72, 2026-12-25).

    TWIN_PIN=portable PYTHONHASHSEED=0 python twin/out/checks/acqopt/facility_modes.py OUTDIR WINDOW_DAYS JOB [JOB ...]

Each JOB is ``ARM:SEED`` (for example ``proposed+qnipv~old-w24:3``). A job runs one bench row (``twin.bench``'s
``simulate``, the ``twin`` engine) from day 0 to the seed's ready day plus WINDOW_DAYS, so every seed gets the same
number of operating days whatever its ready day (triangular 60 to 100). The mode tag on the arm picks the code path
(twin/policies.py ``MODE_TAGS``): no tag is both fixes, ``~list`` the pending fix alone (the old candidate list),
``~recipe`` the search fix alone (the old pending matching), ``~old`` both faults, as on main at ade0b72.

The row is scored at its horizon the way the bench scores its report years (``bench._score_twin``: an exact GP on
every landed stripe, its error on 512 held-out recipes against the noise-free truth, 90 % coverage, and the true
height of its recommendation). Every call the facility makes to the policy is logged as in facility_probe.py (day,
results, decided or served from the plan, CPU seconds, the pending set the policy conditioned on, the facility's
open requests). With TWIN_DECISION_LOG_BASE set, each mode's searched decisions are logged under BASE/<mode>
(twin/acqopt.py ``DecisionLog``). Writes OUTDIR/<run id>.row.json, .calls.jsonl and one line in OUTDIR/summary.jsonl; skips a job whose
row is already there, or that another process has claimed (``<run id>.claim``, removed when the row is
written). Each process runs its jobs in order; the analysis pairs rows by seed.
"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from twin import bench as B  # noqa: E402  (applies the pin before numpy and torch load)
from twin import repro as R  # noqa: E402

assert R.hash_pinned(), "run with PYTHONHASHSEED=0"
from twin import policies as P  # noqa: E402
from twin.facility import Streams  # noqa: E402
from twin.seeding import master_seed  # noqa: E402

OUTDIR, WINDOW = Path(sys.argv[1]), float(sys.argv[2])
JOBS = [(j.rsplit(":", 1)[0], int(j.rsplit(":", 1)[1])) for j in sys.argv[3:]]
OUTDIR.mkdir(parents=True, exist_ok=True)


def ready_day(seed: int) -> float:
    """The facility's ready day for bench seed ``seed`` (twin/facility.py: triangular 60, 80, 100 days on the
    readiness stream of master_seed(seed))."""
    return float(Streams(master_seed(seed))["readiness"].triangular(60.0, 80.0, 100.0))


def rss_mb():
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024.0
    return float("nan")


STATE = dict(calls=None, quality=None, t0=time.time())
PEND = {}
_inflight = P.Policy.inflight


def counted(self):
    out = _inflight(self)
    PEND["n"] = int(len(out))
    return out


P.Policy.inflight = counted
_timed = B._timed


def timed_pol(pol, tlog):
    pol = _timed(pol, tlog)
    inner = pol.propose

    def propose(history, budget, rng=None):
        PEND.clear()
        k0 = getattr(pol, "k", None)
        c0 = time.process_time()
        out = inner(history, budget, rng)
        c1 = time.process_time()
        decided = getattr(pol, "k", None) != k0
        if decided or c1 - c0 > 1.0:
            log = getattr(pol, "pending_log", None) or {}
            rec = dict(day=round(float(budget.get("t_now_h", 0.0)) / 24.0, 4), n_results=len(history),
                       n_asked=int(budget.get("n", 0)), decided=decided, cpu_s=round(c1 - c0, 3),
                       cpu_total=round(c1, 2), rss_mb=round(rss_mb(), 1),
                       n_open_lab=len(budget.get("open_requests") or []), n_pending=PEND.get("n"),
                       pending_log=dict(log))
            STATE["calls"].write(json.dumps(rec) + "\n")
            STATE["calls"].flush()
        return out
    pol.propose = propose
    return pol


B._timed = timed_pol
_score = B._score_twin


def score_at_horizon(history, truth, years, seed, hmax, fit_seeds):
    """bench._score_twin at the row's horizon (its report years are 1, 2, 5 and 10)."""
    keep = B.REPORT_YEARS
    B.REPORT_YEARS = (years,)
    try:
        q = _score(history, truth, years, seed, hmax, fit_seeds)
    finally:
        B.REPORT_YEARS = keep
    STATE["quality"] = next(iter(q.values()), None)
    return {}


B._score_twin = score_at_horizon

for arm, seed in JOBS:
    rd = ready_day(seed)
    days = round(rd + WINDOW, 3)
    c = B.cfg("twin", arm, seed, days / 365.25)
    rid = B.run_id(c)
    out = OUTDIR / f"{rid}.row.json"
    if out.exists():
        print(f"{time.strftime('%H:%M:%S')} skip {rid}", flush=True)
        continue
    try:                                               # one process a job when several share a job list
        fd = os.open(OUTDIR / f"{rid}.claim", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, f"{os.getpid()}\n".encode())
        os.close(fd)
    except FileExistsError:
        print(f"{time.strftime('%H:%M:%S')} claimed elsewhere {rid}", flush=True)
        continue
    mode = arm.split("~", 1)[1].split("-w")[0] if "~" in arm else "both"
    if os.environ.get("TWIN_DECISION_LOG_BASE"):      # one log folder per mode: the policy's log tag has no mode tag
        os.environ["TWIN_DECISION_LOG"] = str(Path(os.environ["TWIN_DECISION_LOG_BASE"]) / mode)
    STATE["calls"] = open(OUTDIR / f"{rid}.calls.jsonl", "w")
    STATE["quality"] = None
    c0, t0 = time.process_time(), time.time()
    row = json.loads(json.dumps(B.simulate(c)))
    cpu = time.process_time() - c0
    STATE["calls"].close()
    calls = [json.loads(x) for x in open(OUTDIR / f"{rid}.calls.jsonl")]
    dec = [x for x in calls if x["decided"]]
    q = STATE["quality"] or {}
    cnt = (row.get("result") or {}).get("counts") or {}
    best = row.get("best_curve") or []
    line = dict(run_id=rid, arm=arm, seed=seed, ready_day=round(rd, 3), window_days=WINDOW, horizon_days=days,
                mode=mode, quality=q,
                best_tested_frac=best[-1][1] if best else None, counts=cnt,
                decisions=len(dec), pending_mean=round(sum(x["n_pending"] or 0 for x in dec) / max(len(dec), 1), 1),
                pending_max=max([x["n_pending"] or 0 for x in dec] or [0]),
                pending_last=(dec[-1]["n_pending"] if dec else None), open_lab_last=(dec[-1]["n_open_lab"] if dec else None),
                pending_log=(calls[-1]["pending_log"] if calls else {}), cpu_s=round(cpu, 1), wall_s=round(time.time() - t0, 1),
                maxrss_mb=row["timing"].get("maxrss_mb"), row_sha256=row["row_sha256"], code=row["code"]["code_tree"],
                dirty=row["code"]["dirty"], cpu=R.cpu_model(), made_utc=row["made_utc"])
    row["quality_at_horizon"] = q
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(row))
    tmp.replace(out)
    with open(OUTDIR / "summary.jsonl", "a") as fh:
        fh.write(json.dumps(line) + "\n")
    (OUTDIR / f"{rid}.claim").unlink(missing_ok=True)
    print(f"{time.strftime('%H:%M:%S')} done {rid} cpu {cpu:.0f}s pending_mean {line['pending_mean']} "
          f"rmse {q.get('rmse_logH')} rec {q.get('rec_frac')}", flush=True)

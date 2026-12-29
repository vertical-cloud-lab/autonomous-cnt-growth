#!/usr/bin/env python3
"""Per-coupon catalyst films against pre-made cleanroom lots, on the twin's closed loop (issue 84).

The question: if an evaporator in the cell makes each coupon's catalyst on demand ("per-coupon": Fe and Al2O3
thickness free, like the other eight recipe inputs), how much better does the closed loop do than when it can only
pick from pre-made cleanroom lots ("lots": the twin's ten default films, ``twin.facility.DEFAULT_LOTS``, Fe 0.5, 1,
2, 3 and 4.5 nm on Al2O3 10 or 30 nm)? Four arms, the same seeds in each (paired: seed s plays hidden landscape
s mod 16 of child 2's truth):

    qlognei_percoupon   twin/policy_loop.py's qLogNEI arm exactly (int budget: every film free)
    qlognei_lots        the same policy, each ``propose`` given the cleanroom budget dict below: candidates take a
                        lot's film, the acquisition search pins the film to each start's lot (twin/acqopt.py), and
                        every request is snapped to the nearest lot (``Policy.snap``), as the facility does
    random_percoupon    a uniform random recipe each run
    random_lots         the same, snapped to the nearest lot by ``propose``

    budget = dict(n=B, coupon_route="cleanroom",
                  catalyst_lots=[dict(Fe=fe, AlOx=al, n_hotel=1) for fe, al in DEFAULT_LOTS])

The loop is ``twin.policy_loop.run``'s, copied with one change (the budget passed to ``propose``): lab ``truth2``
(``TwinTruthLab``: child 2's truth, the per-coupon film scatter Fe 4 % and Al2O3 5 % log, 1.3 % faults, the same in
every arm), the common recommender (``recommend_common``) and the held-out model error (``test_set``,
``model_error``). Each finished campaign appends one JSON row to ``out/rows.jsonl`` (under a file lock, so partial
grids survive), with the regret curve, every run's nominal film, the recommended stripe's film, timing, versions,
the numerical pin (``twin.repro``) and the commit.

Commands that made ``out/`` (2026-12-29, the runner, 3 worker processes, one thread each):

    PYTHONHASHSEED=0 python design/substrate/catalyst-module/twin-lots/run_lots.py --check
    PYTHONHASHSEED=0 python design/substrate/catalyst-module/twin-lots/run_lots.py \
        --arms qlognei_percoupon,qlognei_lots,random_percoupon,random_lots --seeds 0-11 --runs 140 --workers 3
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import sys
import time
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
from twin import repro  # noqa: E402

repro.apply()             # the twin's portable numerical pin; must come before numpy, scipy and torch

import numpy as np  # noqa: E402
import torch  # noqa: E402

import twin.policy_loop as PL  # noqa: E402
from twin import policies as P  # noqa: E402
from twin import surrogates as S  # noqa: E402
from twin.facility import DEFAULT_LOTS  # noqa: E402

torch.set_num_threads(1)
OUT = HERE / "out"
ARMS = {"qlognei_percoupon": ("qlognei", False), "qlognei_lots": ("qlognei", True),
        "random_percoupon": ("random", False), "random_lots": ("random", True)}


def lots_budget(n):
    """The cleanroom route's budget: n runs, Fe and Al2O3 from the ten default lots, one coupon of each in the hotel
    (never runs out: the stock is not what is studied here)."""
    return dict(n=int(n), coupon_route="cleanroom",
                catalyst_lots=[dict(Fe=float(fe), AlOx=float(al), n_hotel=1) for fe, al in DEFAULT_LOTS])


def run_film(hist, u_stripe):
    """The run whose nominal stripes include the stripe design ``u_stripe``: (index in hist, stripe 0-2, its run's
    nominal Fe and Al2O3)."""
    for i, h in enumerate(hist):
        r = h["rec"]
        if r is None:
            continue
        Us = S.to_unit(np.asarray(r["x_stripes"], float))
        d = np.abs(Us - u_stripe[None]).max(1)
        j = int(np.argmin(d))
        if d[j] < 1e-9:
            x = np.asarray(r["x_run"], float)
            return i, j, float(x[S.I_FE]), float(x[S.I_AL])
    return None, None, None, None


def run(arm, seed, n_runs=140, batch=7, lab="truth2", recommend_every=1, log=None):
    """One closed-loop campaign of ``arm``: ``twin.policy_loop.run``'s loop with the lots budget on the lots arms."""
    policy, lots = ARMS[arm]
    t0, c0 = time.time(), time.process_time()
    np.random.seed(seed)
    torch.manual_seed(seed)
    L = PL.LABS[lab](seed)
    Hmax = L.true_max()
    pol = P.make(policy, seed, fast=False)
    b = pol.weekly_budget() if pol.cadence == "weekly" else batch
    hist, films = [], []
    ev = S.Data(insitu=False)
    Ut, yt, forest = PL.test_set(L)
    curve, decisions = [], []
    t_pol = 0.0
    k = 0
    while len(hist) < n_runs:
        B = min(b, n_runs - len(hist))
        ta = time.time()
        props = pol.propose(hist, lots_budget(B) if lots else B)       # the one change from policy_loop.run
        t_pol += time.time() - ta
        if not props:
            break
        X = np.array([S.from_unit(p["u"][None])[0] for p in props])
        recs = L.run(X, indent=np.array([p["indent"] for p in props]))
        for p, r, x in zip(props, recs, X):
            hist.append(dict(u=p["u"], rec=r, decision=p["decision"], policy=p["policy"],
                             **({"req_id": p["req_id"]} if "req_id" in p else {})))
            films.append([k, float(x[S.I_FE]), float(x[S.I_AL]), r is not None])
        ev.sync(hist)
        decisions.append(dict(k=k, n=len(props), fidelity=[p["fidelity"] for p in props], why=props[0]["why"][:120]))
        if k % recommend_every == 0 or len(hist) >= n_runs:
            u_rec, gp = PL.recommend_common(ev, seed, k)
            u_obs, _ = ev.best_observed()
            h_rec = float(L.truth_height(u_rec[None])[0]) if u_rec is not None else 0.0
            h_obs = float(L.truth_height(u_obs[None])[0]) if u_obs is not None else 0.0
            x_rec = S.from_unit(u_rec[None])[0] if u_rec is not None else None
            i_run, j_str, fe_run, al_run = run_film(hist, u_rec) if u_rec is not None else (None,) * 4
            curve.append(dict(n_runs=len(hist), n_indent=ev.n_indent, cell_min=round(ev.cell_min, 1),
                              rec_frac=h_rec / Hmax, obs_frac=h_obs / Hmax, **PL.model_error(gp, Ut, yt, forest),
                              rec_x=None if x_rec is None else [float(v) for v in x_rec],
                              rec_run=i_run, rec_stripe=j_str, rec_run_Fe=fe_run, rec_run_AlOx=al_run))
            if log:
                print(f"{arm} s{seed} k{k} runs {len(hist)} rec {h_rec / Hmax:.3f} obs {h_obs / Hmax:.3f} "
                      f"{time.time() - t0:.0f}s", file=log, flush=True)
        k += 1
    import botorch
    ss = getattr(pol, "search_stats", [])
    return dict(
        arm=arm, policy=policy, route="cleanroom lots" if lots else "per-coupon (evaporator)", seed=seed,
        truth_seed=getattr(L, "truth_seed", None), lab=lab, n_runs=len(hist), batch=batch, fast=False,
        H_max_um=Hmax, lots=[list(map(float, l)) for l in DEFAULT_LOTS] if lots else None,
        curve=curve, films=films, films_cols=["decision", "Fe_nm", "AlOx_nm", "landed"], decisions=decisions,
        describe=pol.describe(), pending_log=getattr(pol, "pending_log", None),
        search=dict(picks=len(ss), optimized=int(sum(1 for s in ss if s[4])),
                    cpu_s=float(sum(s[7] for s in ss))) if ss else None,
        seeds=dict(policy="np default_rng([seed, crc32(name)]); torch per fit/acq: derive_seed(seed, crc32(name), "
                          "decision, purpose) under fork_rng", lab_noise=seed, truth_seed=getattr(L, "truth_seed", None),
                   recommender="derive_seed(seed, 777, decision)", global_numpy=seed, global_torch=seed,
                   seed_log_head=pol.seed_log[:12], seed_log_len=len(pol.seed_log)),
        timing=dict(total_s=time.time() - t0, cpu_s=time.process_time() - c0, policy_s=t_pol),
        versions=dict(python=sys.version.split()[0], numpy=np.__version__, torch=torch.__version__,
                      botorch=botorch.__version__, threads=torch.get_num_threads()),
        pin=dict(pin=repro.STATE["pin"], late=repro.STATE["late"], hash_pinned=repro.hash_pinned(),
                 torch_cpu=torch.backends.cpu.get_cpu_capability(), cpu=repro.cpu_model()),
        code=dict(PL.code_version(), driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]),
        truth_files=getattr(L, "files", lambda: {})(),
        cost_source=P.COST_SOURCE,
    )


def _json(o):
    return o.tolist() if hasattr(o, "tolist") else bool(o) if isinstance(o, np.bool_) else str(o)


def append_row(path, row):
    """Append one JSON line under an exclusive lock (several workers write the same file)."""
    line = json.dumps(row, default=_json) + "\n"
    with open(path, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(line)
        f.flush()
        os.fsync(f.fileno())
        fcntl.flock(f, fcntl.LOCK_UN)


def done(path):
    out = set()
    if Path(path).exists():
        for line in Path(path).read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out.add((r["arm"], int(r["seed"]), int(r["n_runs"])))
    return out


def _one(args):
    arm, seed, n, batch, lab, rows, logdir = args
    import warnings
    warnings.filterwarnings("ignore")
    t0 = time.time()
    with open(Path(logdir) / f"{arm}_s{seed}.log", "a") as lg:
        r = run(arm, seed, n, batch=batch, lab=lab, log=lg)
    append_row(rows, r)
    return arm, seed, time.time() - t0, r["timing"]["cpu_s"], r["curve"][-1]["rec_frac"]


def check_films(rows):
    """In the lots arms every grown recipe's Fe and Al2O3 must be a lot's; in the per-coupon arms they must not."""
    lots = np.array(DEFAULT_LOTS, float)
    out = {}
    for r in rows:
        F = np.array([[f[1], f[2]] for f in r["films"]], float)
        on_lot = np.array([np.any(np.all(np.isclose(f[None], lots, rtol=1e-9, atol=0), axis=1)) for f in F])
        out[f"{r['arm']}_s{r['seed']}"] = dict(
            runs=int(len(F)), on_a_lot=int(on_lot.sum()), distinct_films=int(len({(round(a, 9), round(b, 9))
                                                                                    for a, b in F})),
            Fe_range=[float(F[:, 0].min()), float(F[:, 0].max())], AlOx_range=[float(F[:, 1].min()),
                                                                                  float(F[:, 1].max())],
            ok=bool(on_lot.all()) if r["arm"].endswith("_lots") else bool(not on_lot.any()))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--seeds", default="0-11")
    ap.add_argument("--runs", type=int, default=140)
    ap.add_argument("--batch", type=int, default=7)
    ap.add_argument("--lab", default="truth2")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--logdir", default="/tmp/twin_lots_logs")
    ap.add_argument("--check", action="store_true",
                    help="the pre-grid check: 14 runs of each arm on seed 0, films checked, out/check_films.json")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    Path(a.logdir).mkdir(parents=True, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor, as_completed
    if a.check:
        rows_path = Path(a.logdir) / "check_rows.jsonl"
        rows_path.unlink(missing_ok=True)
        tasks = [(arm, 0, 14, a.batch, a.lab, str(rows_path), a.logdir) for arm in ARMS]
    else:
        rows_path = out / "rows.jsonl"
        have = done(rows_path)
        arms = a.arms.split(",")
        seeds = PL.parse_range(a.seeds)
        qa = [x for x in arms if ARMS[x][0] != "random"]
        ra = [x for x in arms if ARMS[x][0] == "random"]
        # the costly qLogNEI arms first, interleaved by seed; then the random arms
        order = [(x, s) for s in seeds for x in qa] + [(x, s) for s in seeds for x in ra]
        tasks = [(x, s, a.runs, a.batch, a.lab, str(rows_path), a.logdir) for x, s in order
                 if (x, s, a.runs) not in have]
        print(f"{time.strftime('%H:%M:%S')} {len(tasks)} campaigns to run ({len(order) - len(tasks)} already in "
              f"{rows_path.name})", flush=True)
    with ProcessPoolExecutor(a.workers, max_tasks_per_child=1) as ex:
        futs = {ex.submit(_one, t): t for t in tasks}
        for f in as_completed(futs):
            try:
                arm, seed, dt, cpu, rf = f.result()
                print(f"{time.strftime('%H:%M:%S')} done {arm} s{seed} {dt:.0f}s wall {cpu:.0f}s cpu rec_frac {rf:.3f}",
                      flush=True)
            except Exception as e:
                print(f"{time.strftime('%H:%M:%S')} FAILED {futs[f][:2]} {e!r}", flush=True)
    if a.check:
        rows = [json.loads(l) for l in rows_path.read_text().splitlines() if l.strip()]
        chk = check_films(rows)
        res = dict(note="Pre-grid check (14 runs, seed 0): lots arms grow only lot films; per-coupon arms none.",
                   all_ok=all(v["ok"] for v in chk.values()), arms=chk,
                   lots=[list(map(float, l)) for l in DEFAULT_LOTS],
                   wall_s={r["arm"]: round(r["timing"]["total_s"], 1) for r in rows})
        (out / "check_films.json").write_text(json.dumps(res, indent=1))
        print(json.dumps(res, indent=1))

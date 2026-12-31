#!/usr/bin/env python3
"""Replay recommendation rules on the full data logs of stand-in rows, without new runs (issue 72, 2026-12-31).

    python twin/report/rec/replay.py --logs <STANDIN_FULL_LOG folder> --out twin/report/out_rec/replay.json \
        --workers 4 [--slow-every 28]

A row run with ``STANDIN_FULL_LOG`` set (twin/report/recrules.py ``FullLog``) keeps every reading and, at every
decision, the sparse GP's mean, feature variance and leftover variance at every tested stripe. Each rule below reads
only what the campaign could see by that decision (the readings in hand and the model's view); the noise-free height
of the recipe it recommends is looked up afterward to score it. Fast rules are replayed at every decision; the rules
that fit new models (an exact GP around each leader, the old local recommendation, the sparse GP with inducing points
at the leaders) every ``--slow-every`` days and on the report's days.

Rules (``recrules.recommend`` for the online ones):
    mean          the campaign's rule: the tested stripe with the highest sparse-GP mean (the logged pick)
    lcb1, lcb2    the highest sparse-GP mean minus 1 or 2 predictive sd
    corr          the highest mean with each recipe's leftover conditioned on its own final readings
    corr_lcb1/2   the same minus 1 or 2 corrected sd (noise variance: the GP's, or the pooled repeats' if larger)
    corr_min2/3   the highest corrected mean among recipes read at least 2 or 3 times
    meas_max      the highest single final reading (what a person reading the camera would pick)
    loc8          an exact GP (BoTorch SingleTaskGP, its own hyperparameters) on the 200 readings nearest each of the
                  8 leaders (by corrected mean + 1 sd); the leader with the highest local posterior mean minus 1 sd
    lrec          the stall study's local recommendation (standin.LocalRecommend, k=32, n=300), every decision it is
                  replayed at
    sp_lead       the sparse GP rebuilt with the last refit's hyperparameters and inducing points, 64 of the fill
                  points moved onto the 64 leaders (by corrected mean + 1 sd), all readings added; its highest mean
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))

import numpy as np  # noqa: E402

DAYS = (182.625, 365.25)
LATE = (273.9375, 365.25)        # the last quarter of the year: how often the recommendation still changes
FAST = ["mean", "lcb1", "lcb2", "corr", "corr_lcb1", "corr_lcb2", "corr_min2", "corr_min3", "meas_max",
        "corrP", "corrP_lcb1", "corrP_lcb2"]
SLOW = ["loc8", "lrec", "sp_lead"]


def load(path):
    z = np.load(path, allow_pickle=False)
    d = {k: z[k] for k in z.files}
    d["meta"] = json.loads(str(d["meta"]))
    n_log = d["d_n_log"] if "d_n_log" in d else d["d_n_end"]       # a capped log keeps a subset per decision
    d["off"] = np.concatenate([[0], np.cumsum(n_log)])
    return d


def post_at(d, k):
    """(mu, vw, lam) at every stripe tested by decision k; in a capped log (STANDIN_FULL_LOG_TOP) the stripes it did
    not keep get a mean of -1e9 and no variance (never picked; finite, so the corrected mean stays finite)."""
    a, b = d["off"][k], d["off"][k + 1]
    mu, vw, lam = d["mu"][a:b].astype(float), d["vw"][a:b].astype(float), d["lam"][a:b].astype(float)
    if "post_idx" not in d:
        return mu, vw, lam
    n = int(d["d_n_end"][k])
    idx = d["post_idx"][a:b]
    M, V, L = np.full(n, -1e9), np.zeros(n), np.zeros(n)
    M[idx], V[idx], L[idx] = mu, vw, lam
    return M, V, L


def fast_rules(d, k):
    """{rule: stripe index} at decision k from the logged posterior."""
    import recrules as RR
    n = int(d["d_n_end"][k])
    mu, vw, lam = post_at(d, k)
    Ue, yend = d["Uend"][:n], d["yend"][:n]
    inv, counts, first = RR.groups(Ue)
    out = {"mean": int(d["d_j_def"][k])}
    sd = np.sqrt(vw + lam)
    out["lcb1"] = int(np.argmax(mu - sd))
    out["lcb2"] = int(np.argmax(mu - 2 * sd))
    s2m = float(d["d_gp_noise"][k])
    s2p, _ = RR.pooled_sig2(yend, inv, counts, s2m)
    for tag, s2 in (("corr", s2m), ("corrP", s2p)):
        mean, var, _ = RR.corrected(mu, vw, lam, yend, inv, counts, first, s2)
        out[tag] = int(first[int(np.argmax(mean))])
        out[tag + "_lcb1"] = int(first[int(np.argmax(mean - np.sqrt(var)))])
        out[tag + "_lcb2"] = int(first[int(np.argmax(mean - 2 * np.sqrt(var)))])
        if tag == "corr":
            for m in (2, 3):
                ok = counts >= m
                out[f"corr_min{m}"] = (int(first[np.flatnonzero(ok)[np.argmax(mean[ok])]]) if ok.any()
                                       else out["corr_lcb1"])
    out["meas_max"] = int(np.argmax(yend))
    return out, dict(sig2_model=s2m, sig2_pool=s2p, n_groups=int(len(counts)), max_rep=int(counts.max()))


def leaders(d, k, n_lead):
    import recrules as RR
    n = int(d["d_n_end"][k])
    mu, vw, lam = post_at(d, k)
    Ue, yend = d["Uend"][:n], d["yend"][:n]
    inv, counts, first = RR.groups(Ue)
    s2 = float(d["d_gp_noise"][k])
    mean, var, _ = RR.corrected(mu, vw, lam, yend, inv, counts, first, s2)
    top = np.argsort(-(mean + np.sqrt(var)), kind="stable")[:n_lead]
    return first[top], counts[top]


def rule_loc(d, k, n_lead=8, n_near=200, seed=0):
    """An exact GP on the readings nearest each leader; the leader with the highest local mean - 1 sd."""
    import torch
    import gpytorch
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from gpytorch.mlls import ExactMarginalLogLikelihood
    import warnings
    lead, _ = leaders(d, k, n_lead)
    n_obs = int(d["d_n_obs"][k])
    U, y = d["UH"][:n_obs], d["yH"][:n_obs]
    Ue = d["Uend"]
    best, bj, info = -np.inf, int(d["d_j_def"][k]), []
    for j in lead:
        dist = np.abs(U - Ue[j][None]).max(1)
        idx = np.argsort(dist, kind="stable")[:n_near]
        with torch.random.fork_rng():
            torch.manual_seed(seed + int(j))
            X = torch.as_tensor(U[idx], dtype=torch.float64)
            Y = torch.as_tensor(y[idx], dtype=torch.float64)[:, None]
            gp = SingleTaskGP(X, Y)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try:
                    fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
                except Exception:
                    pass
            gp.eval()
            with torch.no_grad(), gpytorch.settings.fast_pred_var():
                p = gp.posterior(torch.as_tensor(Ue[j][None], dtype=torch.float64))
                m, v = float(p.mean.squeeze()), float(p.variance.squeeze())
        sc = m - np.sqrt(max(v, 0.0))
        info.append((int(j), round(m, 4), round(float(np.sqrt(max(v, 0))), 4)))
        if sc > best:
            best, bj = sc, int(j)
    return bj, info


def rule_lrec(d, k, seed, last=None):
    """standin.LocalRecommend's pick (k=32, n=300) from the logged sparse-GP mean and the readings in hand; ``last``:
    the previous pick, kept among the candidates (``keep_last``, the sticky version)."""
    import torch
    import gpytorch
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from gpytorch.mlls import ExactMarginalLogLikelihood
    import warnings
    n = int(d["d_n_end"][k])
    n_obs = int(d["d_n_obs"][k])
    mu, _, _ = post_at(d, k)
    Ue = d["Uend"][:n]
    U, y = d["UH"][:n_obs], d["yH"][:n_obs]
    kk, nn = 32, 300
    top_mu = np.argsort(-mu, kind="stable")[:kk]
    top_y = np.argsort(-y, kind="stable")[:kk]
    near = [int(np.argmin(np.abs(Ue - U[i][None]).max(1))) for i in top_y]
    cand = np.unique(np.concatenate([top_mu, near] + ([[last]] if last is not None and last < n else [])))
    C_ = Ue[cand]
    dd = np.min(np.abs(U[:, None, :] - C_[None, :, :]).max(2), axis=1)
    idx = np.argsort(dd, kind="stable")[:nn]
    with torch.random.fork_rng():
        torch.manual_seed(seed)
        X = torch.as_tensor(U[idx], dtype=torch.float64)
        Y = torch.as_tensor(y[idx], dtype=torch.float64)[:, None]
        gp = SingleTaskGP(X, Y)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
            except Exception:
                pass
        gp.eval()
        with torch.no_grad(), gpytorch.settings.fast_pred_var():
            m = gp.posterior(torch.as_tensor(C_, dtype=torch.float64)).mean.squeeze(-1).numpy()
        ls = gp.covar_module.lengthscale.detach().reshape(-1).numpy() if hasattr(gp.covar_module, "lengthscale") \
            else gp.covar_module.base_kernel.lengthscale.detach().reshape(-1).numpy()
    j = int(cand[int(np.argmax(m))])
    # where the readings it fits come from: the share within 0.05 (unit cube, every input) of its pick and of the
    # best recipe tested so far
    jb = int(np.argmax(d["htrue"][:n]))
    near_pick = float(np.mean(np.abs(U[idx] - Ue[j][None]).max(1) < 0.05))
    near_best = float(np.mean(np.abs(U[idx] - Ue[jb][None]).max(1) < 0.05))
    same_b = lambda J: bool(np.any(np.all(np.abs(Ue[np.asarray(J, int)] - Ue[jb][None]) < 1e-9, axis=1)))  # noqa: E731
    inb = np.flatnonzero(np.all(np.abs(C_ - Ue[jb][None]) < 1e-9, axis=1))
    return j, dict(n_cand=int(len(cand)), best_in_cand=bool(len(inb)), best_in_top_mu=same_b(top_mu),
                   best_in_top_y=same_b(near),
                   m_best_minus_pick=round(float(m[inb].max() - m.max()), 4) if len(inb) else None,
                   near_pick=round(near_pick, 3), near_best=round(near_best, 3),
                   ls_Tp=round(float(ls[8]), 3), ls_min=round(float(ls.min()), 3))


def rule_sp_lead(d, k, n_lead=64):
    """The sparse GP rebuilt with the last refit's hyperparameters, 64 of its Sobol fill points moved to the leaders."""
    import torch
    import engine as E
    fits = d["fits"]
    i = int(np.max(np.flatnonzero(fits[:, 0] <= k)))
    ls, Z = d[f"fit{i}_ls"], d[f"fit{i}_Z"].copy()
    os_, noise, mean = float(fits[i, 2]), float(fits[i, 3]), float(fits[i, 4])
    lead, _ = leaders(d, k, n_lead)
    Ue = d["Uend"]
    Z[-len(lead):] = Ue[lead]          # the fill points are the last rows (engine.choose_inducing)
    try:
        gp = E.SparseGP(ls, os_, noise, mean, Z, jitters=(1e-6, 1e-5, 1e-4, 1e-3))
    except RuntimeError:
        return int(d["d_j_def"][k]), dict(failed=True)
    n_obs = int(d["d_n_obs"][k])
    U, y = d["UH"][:n_obs], d["yH"][:n_obs]
    for a in range(0, n_obs, 50000):
        gp.add(U[a:a + 50000], y[a:a + 50000])
    n = int(d["d_n_end"][k])
    mu, _ = gp.predict(torch.as_tensor(Ue[:n]))
    return int(torch.argmax(mu)), dict(fit=i)


def key_of(U, j):
    return tuple(np.round(U[j], 6))


def replay_one(task):
    path, slow_every, slow = task
    t0 = time.time()
    d = load(path)
    Hmax = float(d["meta"]["Hmax"])
    days = d["d_day"]
    K = len(days)
    htrue = d["htrue"]
    picks = {r: [] for r in FAST + (slow or [])}
    best_tested = []
    info_fast = []
    # the decisions the slow rules are replayed at: every slow_every days and the last decision on or before each
    # report day
    slow_k = set()
    if slow:
        nxt = float(days[0])
        for k in range(K):
            if days[k] >= nxt:
                slow_k.add(k)
                nxt = float(days[k]) + slow_every
        for D in DAYS:
            ks = np.flatnonzero(days <= D + 1e-9)
            if len(ks):
                slow_k.add(int(ks[-1]))
    slow_info = {r: {} for r in (slow or [])}
    for k in range(K):
        n = int(d["d_n_end"][k])
        best_tested.append(float(htrue[:n].max() / Hmax))
        fr, inf = fast_rules(d, k)
        info_fast.append(inf)
        for r in FAST:
            picks[r].append(fr[r])
        if slow and k in slow_k:
            for r in slow:
                if r == "loc8":
                    j, inf2 = rule_loc(d, k)
                elif r == "lrec":
                    j, inf2 = rule_lrec(d, k, seed=10_000 * int(d["meta"]["seed"]) + k)
                else:
                    j, inf2 = rule_sp_lead(d, k)
                picks[r].append(j)
                slow_info[r][int(k)] = inf2
        elif slow:
            for r in slow:
                picks[r].append(None)
    out = dict(path=Path(path).name, seed=int(d["meta"]["seed"]), tag=d["meta"].get("tag"), K=K,
               days=[round(float(x), 3) for x in days], best_tested=[round(x, 5) for x in best_tested], rules={})
    Ue = d["Uend"]
    for r, js in picks.items():
        ks = [k for k in range(K) if js[k] is not None]
        fr = {k: float(htrue[js[k]] / Hmax) for k in ks}
        res = dict(curve=[[round(float(days[k]), 3), round(fr[k], 5)] for k in ks])
        for D in DAYS:
            kk = [k for k in ks if days[k] <= D + 1e-9]
            res[f"frac_{D:g}"] = round(fr[kk[-1]], 5) if kk else None
            # the stripe and its repeats at that day
            if kk:
                j = js[kk[-1]]
                n = int(d["d_n_end"][kk[-1]])
                same = np.all(np.abs(Ue[:n] - Ue[j][None]) < 1e-9, axis=1)
                res[f"n_rep_{D:g}"] = int(same.sum())
        kl = [k for k in ks if LATE[0] <= days[k] <= LATE[1] + 1e-9]
        keys = [key_of(Ue, js[k]) for k in kl]
        res["late_changes"] = int(sum(1 for a, b in zip(keys, keys[1:]) if a != b))
        res["late_distinct"] = int(len(set(keys)))
        res["late_decisions"] = len(kl)
        first5 = [days[k] for k in ks if fr[k] >= 0.95]
        res["first_within5_day"] = round(float(first5[0]), 3) if first5 else None
        out["rules"][r] = res
    out["slow_info"] = slow_info
    out["sig2"] = dict(model=[round(x["sig2_model"], 5) for x in info_fast[-1:]],
                       pool=[round(x["sig2_pool"], 5) for x in info_fast[-1:]], max_rep=info_fast[-1]["max_rep"])
    out["time_s"] = round(time.time() - t0, 1)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", required=True, nargs="+", help="full-log folders or files")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--slow-every", type=float, default=28.0)
    ap.add_argument("--slow", default="loc8,lrec,sp_lead", help="slow rules to replay ('' for none)")
    ap.add_argument("--match", default="", help="only logs whose name contains this")
    a = ap.parse_args()
    paths = []
    for L in a.logs:
        p = Path(L)
        paths += sorted(p.glob("*.npz")) if p.is_dir() else [p]
    paths = [p for p in paths if a.match in p.name]
    slow = [s for s in a.slow.split(",") if s]
    tasks = [(str(p), a.slow_every, slow) for p in paths]
    res = []
    if a.workers <= 1:
        for t in tasks:
            res.append(replay_one(t))
            print(res[-1]["path"], res[-1]["time_s"], flush=True)
    else:
        from multiprocessing import get_context
        with get_context("spawn").Pool(a.workers) as pool:
            for r in pool.imap_unordered(replay_one, tasks):
                res.append(r)
                print(r["path"], r["time_s"], flush=True)
    res.sort(key=lambda r: (r["tag"] or "", r["seed"]))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res))
    print("wrote", a.out, len(res))

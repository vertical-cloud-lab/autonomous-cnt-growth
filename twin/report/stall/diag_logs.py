#!/usr/bin/env python3
"""Why the cell's optimizer stalls (issue 72, 2026-12-31): a first diagnosis from the decision logs already kept.

    python -I twin/report/stall/diag_logs.py <declog folder> [--out twin/report/out_stall/diag_logs.json]

Reads the stand-in cell's year-one decision logs (``standin_auto_y1_s<seed>``, from the pre-release
``engine-search-decision-logs-2026-12-25``; each pick optimized, the same rows ORC reproduced bit for bit) and,
for every seed:

* the runs actually grown (every decision's picks) and the noise-free truth at their three nominal stripes, so the
  best recipe *tested* can be set beside the one the model *recommends* (the row's ``best_curve``);
* at every logged model (every 10th decision) during log EI: the sparse GP rebuilt from its state (hyperparameters,
  inducing points, the posterior's A and b), its mean and sd at the picks, at the old list's best run at the same
  pick, at the best tested stripes and at the true optimum, the share of each pick's variance that is the
  inducing-point approximation's leftover (``os - |phi|^2``, which no data and no pick can reduce), and the truth;
* for every EI decision: where the picks sit (on a bound of the recipe box) and how close they are to each other.

Plain numbers only (no pickles are loaded: the logs' object-array ``traces`` are skipped).
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import torch  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
import engine as E  # noqa: E402
import virtual_lab as V  # noqa: E402

torch.set_num_threads(1)
TR = V.Truth()
TM = json.loads((ROOT / "simulation" / "campaign" / "out" / "truth_max.json").read_text())
HMAX = TM["H_max_um"]
U_STAR = np.array(TM["u_star"])


def stripes_u(U):
    """(n, 10) unit runs -> (n, 3, 10) unit nominal stripes (the lab's Fe wedge, clipped)."""
    Xs = V.stripes(V.from_unit(U))
    return np.stack([V.to_unit(Xs[:, s]) for s in range(V.N_STRIPES)], 1)


def truth_H(Us):
    """Unit stripe inputs (..., 10) -> noise-free terminal height (um)."""
    sh = Us.shape[:-1]
    return TR.targets(V.from_unit(Us.reshape(-1, V.D)))["H"].reshape(sh)


def gp_from(snap):
    gp = E.SparseGP(snap["ls"], float(snap["os"]), float(snap["noise"]), float(snap["mean"]), snap["Z"])
    gp.A = torch.as_tensor(snap["A"])
    gp.b = torch.as_tensor(snap["b"])
    gp.n = int(snap["n"])
    gp._P = None
    return gp


def pred(gp, U):
    """Mean, total sd and the leftover share of the variance at unit inputs U (n, 10)."""
    F = gp.feat(torch.as_tensor(U))
    mu = (gp.mean + F @ (gp.P @ gp.b)).numpy()
    v_fit = (F @ gp.P * F).sum(1).numpy()
    v_left = np.clip(gp.os - (F * F).sum(1).numpy(), 0.0, None)
    return mu, np.sqrt(v_fit + v_left), v_left / np.maximum(v_fit + v_left, 1e-300)


def one_seed(folder: Path, row: dict | None):
    lines = [json.loads(x) for x in (folder / "decisions.jsonl").read_text().splitlines()]
    runs, run_k = [], []
    out = dict(seed=lines[0]["seed"], n_decisions=len(lines), kinds={})
    for L in lines:
        out["kinds"][L["kind"]] = out["kinds"].get(L["kind"], 0) + 1
    # every decision's picks, in order (year one: one replicate a design)
    for L in lines:
        z = np.load(folder / f"d{L['k']:06d}.npz", allow_pickle=False)
        runs.append(z["U_picks"])
        run_k += [L["k"]] * len(z["U_picks"])
    R = np.concatenate(runs)
    run_k = np.array(run_k)
    Hs = truth_H(stripes_u(R))                        # (n, 3) true terminal height of each stripe
    best_tested = np.maximum.accumulate(Hs.max(1)) / HMAX
    # the row's recommendation after each decision (best_curve: one entry per batch after the first results)
    rec = None
    if row is not None:
        rec = np.array([b[1] for b in row["best_curve"]])
    ei_k = [L["k"] for L in lines if L["kind"] == "ei"]
    k_switch = ei_k[0] if ei_k else None
    out["k_switch"] = k_switch
    out["day_switch"] = next((L["day"] for L in lines if L["kind"] == "ei"), None)
    # best tested vs recommended at the end of each phase
    last = len(R) - 1
    out["best_tested_frac_end"] = float(best_tested[last])
    out["recommended_frac_end"] = float(rec[-1]) if rec is not None and len(rec) else None
    if k_switch is not None:
        jsw = int(np.searchsorted(run_k, k_switch)) - 1
        out["best_tested_frac_at_switch"] = float(best_tested[jsw])
    # share of runs whose best stripe is within 5 % / 10 % of the maximum (true)
    out["runs_within5_qnipv"] = int(np.sum((Hs.max(1) >= 0.95 * HMAX) & (run_k < (k_switch or 1e9))))
    out["runs_within5_ei"] = int(np.sum((Hs.max(1) >= 0.95 * HMAX) & (run_k >= (k_switch or 1e9))))
    out["runs_within10_ei"] = int(np.sum((Hs.max(1) >= 0.90 * HMAX) & (run_k >= (k_switch or 1e9))))
    out["runs_ei"] = int(np.sum(run_k >= (k_switch or 1e9)))
    # geometry of the EI picks: bounds and near-repeats
    geo = []
    for L in lines:
        if L["kind"] != "ei":
            continue
        z = np.load(folder / f"d{L['k']:06d}.npz", allow_pickle=False)
        P_ = z["U_picks"]
        onb = (np.minimum(P_, 1 - P_) < 0.02)
        d = np.sqrt(((P_[:, None] - P_[None]) ** 2).sum(-1)) + np.eye(len(P_)) * 9
        # the old list's best run at each pick (same model, same pick)
        Ur, vr = z["U_raw"], z["v_raw"]
        lb = Ur[np.argmax(vr, axis=1)]
        onb_l = (np.minimum(lb, 1 - lb) < 0.02)
        dl = np.sqrt(((lb[:, None] - lb[None]) ** 2).sum(-1)) + np.eye(len(lb)) * 9
        geo.append(dict(k=L["k"], B=len(P_), on_bound=float(onb.mean()), on_bound_list=float(onb_l.mean()),
                        nn_med=float(np.median(d.min(1))), nn_med_list=float(np.median(dl.min(1))),
                        dup_001=float(np.mean(d.min(1) < 0.01)), dup_001_list=float(np.mean(dl.min(1) < 0.01)),
                        dup_005=float(np.mean(d.min(1) < 0.05)), dup_005_list=float(np.mean(dl.min(1) < 0.05)),
                        by_input=onb.mean(0).round(3).tolist()))
    out["ei_geometry"] = geo
    # logged models during EI: fit near the best, the picks against the list's best
    mods = []
    for gpf in sorted(folder.glob("gp_d*.npz")):
        k = int(gpf.stem.split("d")[-1])
        L = lines[k]
        snap = np.load(gpf, allow_pickle=False)
        gp = gp_from(snap)
        z = np.load(folder / f"d{k:06d}.npz", allow_pickle=False)
        upto = run_k < k
        if upto.sum() < 2:
            continue
        S_t = stripes_u(R[upto]).reshape(-1, V.D)
        H_t = Hs[upto].reshape(-1)
        mu_t, sd_t, left_t = pred(gp, S_t)
        y_t = np.log(H_t + 1.0)
        err = mu_t - y_t
        top = H_t >= np.quantile(H_t, 0.99)
        jrec = int(np.argmax(mu_t))
        ms = stripes_u(U_STAR[None]).reshape(-1, V.D)
        mu_s, sd_s, left_s = pred(gp, ms)
        m = dict(k=k, kind=L["kind"], day=L["day"], n_runs=L["n_runs"], n_obs=L["n_obs"],
                 ls=snap["ls"].round(4).tolist(), os=float(snap["os"]), noise=float(snap["noise"]),
                 mean=float(snap["mean"]),
                 rmse_tested=float(np.sqrt(np.mean(err ** 2))), bias_top1=float(err[top].mean()),
                 rmse_top1=float(np.sqrt(np.mean(err[top] ** 2))), left_top1=float(left_t[top].mean()),
                 left_tested=float(left_t.mean()),
                 rec_true_frac=float(H_t[jrec] / HMAX), rec_mu=float(mu_t[jrec]), rec_y=float(y_t[jrec]),
                 best_tested_frac=float(H_t.max() / HMAX),
                 star_mu=mu_s.round(3).tolist(), star_y=np.log(truth_H(ms) + 1).round(3).tolist(),
                 star_sd=sd_s.round(3).tolist(), star_left=left_s.round(3).tolist())
        if L["kind"] == "ei":
            P_ = z["U_picks"]
            Ur, vr = z["U_raw"], z["v_raw"]
            lb = Ur[np.argmax(vr, axis=1)]
            sp, sl = stripes_u(P_), stripes_u(lb)
            mp, sdp, lp = pred(gp, sp.reshape(-1, V.D))
            ml, sdl, ll = pred(gp, sl.reshape(-1, V.D))
            hp, hl = truth_H(sp), truth_H(sl)
            # per run: the stripe the score takes (best mean + sd shape); report the run's best stripe by mean
            ip = mp.reshape(-1, 3).argmax(1)
            il = ml.reshape(-1, 3).argmax(1)
            r_ = np.arange(len(P_))
            m.update(
                pick_mu=float(mp.reshape(-1, 3)[r_, ip].mean()), list_mu=float(ml.reshape(-1, 3)[r_, il].mean()),
                pick_y=float(np.log(hp[r_, ip] + 1).mean()), list_y=float(np.log(hl[r_, il] + 1).mean()),
                pick_bias=float((mp.reshape(-1, 3)[r_, ip] - np.log(hp[r_, ip] + 1)).mean()),
                list_bias=float((ml.reshape(-1, 3)[r_, il] - np.log(hl[r_, il] + 1)).mean()),
                pick_sd=float(sdp.reshape(-1, 3)[r_, ip].mean()), list_sd=float(sdl.reshape(-1, 3)[r_, il].mean()),
                pick_left=float(lp.reshape(-1, 3)[r_, ip].mean()), list_left=float(ll.reshape(-1, 3)[r_, il].mean()),
                pick_H_frac=float((hp.max(1) / HMAX).mean()), list_H_frac=float((hl.max(1) / HMAX).mean()),
                pick_H_frac_max=float(hp.max() / HMAX), list_H_frac_max=float(hl.max() / HMAX),
                best=L["picks"][0].get("raw_best"))
        mods.append(m)
    out["models"] = mods
    out["best_tested_curve"] = [[int(k), float(best_tested[int(np.searchsorted(run_k, k, side='right')) - 1])]
                                for k in range(0, len(lines), 5)]
    out["rec_curve"] = None if rec is None else rec.tolist()
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("declog")
    ap.add_argument("--rows", default=None, help="folder of the rows (auto_y1_s<seed>.json)")
    ap.add_argument("--out", default=str(ROOT / "twin" / "report" / "out_stall" / "diag_logs.json"))
    ap.add_argument("--seeds", default="0-15")
    a = ap.parse_args()
    lo, hi = (int(x) for x in a.seeds.split("-"))
    res = []
    for s in range(lo, hi + 1):
        f = Path(a.declog) / f"standin_auto_y1_s{s}"
        if not f.exists():
            continue
        row = None
        if a.rows:
            p = Path(a.rows) / f"auto_y1_s{s}.json"
            row = json.loads(p.read_text()) if p.exists() else None
        r = one_seed(f, row)
        res.append(r)
        mm = [m for m in r["models"] if m["kind"] == "ei"]
        print(s, "switch k", r["k_switch"], "best tested", round(r["best_tested_frac_end"], 3), "recommended",
              r["recommended_frac_end"], "| EI runs", r["runs_ei"], "within 5 %", r["runs_within5_ei"],
              "within 10 %", r["runs_within10_ei"], flush=True)
        for m in mm:
            print("   k", m["k"], "pick mu/y/bias/sd/left", round(m["pick_mu"], 2), round(m["pick_y"], 2),
                  round(m["pick_bias"], 2), round(m["pick_sd"], 3), round(m["pick_left"], 2), "| list",
                  round(m["list_mu"], 2), round(m["list_y"], 2), round(m["list_bias"], 2), round(m["list_sd"], 3),
                  round(m["list_left"], 2), "| H frac pick/list", round(m["pick_H_frac"], 3),
                  round(m["list_H_frac"], 3), "| top1 bias", round(m["bias_top1"], 3), "rec",
                  round(m["rec_true_frac"], 3), "best", round(m["best_tested_frac"], 3), flush=True)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res))

#!/usr/bin/env python3
"""Small simulated comparison: does scoring repeatability and a target density change what an optimizer recommends?
(issue 122, item 6)

    python metrology/pore-structure/optimizer/compare.py                # 16 seeds, 4 workers, about 5 min
    python metrology/pore-structure/optimizer/compare.py --seeds 2      # a quick look

Writes ``out/results.csv`` (one row per seed, arm and configuration, plus the screened references),
``out/summary.csv``, ``out/summary.md``, ``out/summary.json`` and ``out/fig_compare.png``.

**Question.** Recent optimization studies score forest height. If the optimizer also scores run-to-run
repeatability and closeness to a target density (``twin/repeat_target.py``, off by default), does it recommend
different recipes, what does that cost in height, and how do random search and one factor at a time compare? What
does the density measurement's noise (a 0.02 mg or a 3 ug balance on the twin's window, or the drop's wetted area)
do to hitting the target?

**Design.** The twin's truth (``twin/truth.py``) is the lab; each truth seed is a different hidden landscape. Every
campaign has 60 runs. Arms: ``random`` (random recipes; recommends its best-scoring recipe), ``ofat`` (one factor at a
time from a mid-box reference recipe: three levels per factor, keep the best, move on, all ten factors in a
grower's order; the step halves on the second pass) and ``bo`` (a Gaussian process with a Matern 2.5 and white-noise
kernel on the unit cube, expected improvement over 3000 candidates; recommends the evaluated recipe with the best
posterior mean). Configurations:

* ``height``: option off (the published-study default), 60 single runs, the score is ln(H + 1 um).
* ``option``: option on (repeatability of height and density, density target), 30 recipes x 2 replicates, density
  by weighing the 0.78 cm2 window on a 0.02 mg balance.
* ``option_3ug``, ``option_droplet``: the same with a 3 ug balance, and with density from the drop's wetted area.
* ``target_only``: option on with the density target only (no repeatability term), 60 single runs: separates what
  the target does from what the replicates do.

Each arm's recommended recipe is then scored on the truth, never shown to the arms: 200 runs at that recipe with the
measurement noise switched off give its true mean height, its true run-to-run CVs of height and density, how far its
mean density is from the target, the share of runs within the target tolerance, and the true composite score. Two
references per seed bound the numbers: the best of 20,000 random recipes screened on the truth's noise-free values,
re-scored the same way, for height and for the composite. Everything is SIMULATED.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse                                                      # noqa: E402
import csv                                                           # noqa: E402
import json                                                          # noqa: E402
import math                                                          # noqa: E402
import platform                                                      # noqa: E402
import subprocess                                                    # noqa: E402
import sys                                                           # noqa: E402
import time                                                          # noqa: E402
import warnings                                                      # noqa: E402
from dataclasses import asdict, replace                              # noqa: E402
from multiprocessing import Pool                                     # noqa: E402
from pathlib import Path                                             # noqa: E402

import numpy as np                                                   # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from twin import repeat_target as RT                                 # noqa: E402
from twin import truth_growth as G                                   # noqa: E402
from twin.truth import Truth                                         # noqa: E402

OUT = HERE / "out"
BUDGET = 60                       # runs per campaign
N_DRAWS = 200                     # truth runs per recommended recipe for scoring
WINDOW_CM2 = 0.6 * 1.3            # the twin's 6 x 13 mm window
ZERO_MEAS = dict(cam_um=0.0, cam_rel=0.0, cam_scale=0.0, cam_edge=0.0, bal_mg=0.0)   # scoring: no instrument noise
# Mid-box reference recipe (a BYU-like start): 750 C, 2 nm Fe on 10 nm Al2O3, 20 % C2H4, H2 half of the rest, no He,
# 50 ppm water, 700 sccm, preheat off, 10 min.
REF = dict(T_s=750.0, Fe=2.0, AlOx=10.0, x_C2H4=0.2, s_H2=0.5, f_He=0.0, water=50.0, Q=700.0, T_p=25.0, t_g=10.0)
FACTORS = ["T_s", "x_C2H4", "s_H2", "Fe", "t_g", "water", "Q", "AlOx", "f_He", "T_p"]   # a grower's order
ARMS = ("random", "ofat", "bo")
CONFIGS = {
    "height": dict(label="height only (default)", reps=1, objective="height", meas="weigh_20ug"),
    "target_only": dict(label="target only, 0.02 mg, 60 x 1", reps=1, objective="target", meas="weigh_20ug"),
    "target_only_3ug": dict(label="target only, 3 ug, 60 x 1", reps=1, objective="target", meas="weigh_3ug"),
    "target_only_droplet": dict(label="target only, droplet area, 60 x 1", reps=1, objective="target",
                                meas="droplet"),
    "target_only_x2": dict(label="target only, 0.02 mg, 30 x 2", reps=2, objective="target", meas="weigh_20ug"),
    "option": dict(label="option on, 0.02 mg, 30 x 2", reps=2, objective="full", meas="weigh_20ug"),
    "option_3ug": dict(label="option on, 3 ug, 30 x 2", reps=2, objective="full", meas="weigh_3ug"),
    "option_droplet": dict(label="option on, droplet area, 30 x 2", reps=2, objective="full", meas="droplet"),
}
# paired comparisons (configuration, against): each against height only, then the steps that separate the effects
PAIRS = ([(c, "height") for c in CONFIGS if c != "height"]
         + [("target_only_x2", "target_only"), ("option", "target_only_x2"),
            ("target_only_3ug", "target_only"), ("target_only_droplet", "target_only"),
            ("option_3ug", "option"), ("option_droplet", "option")])
BAL = {"weigh_20ug": 0.02, "weigh_3ug": 0.003, "droplet": 0.0}


# ------------------------------------------------------------------ the target and the option
def pick_target(seeds, n=20000, h_min=50.0):
    """Median noise-free density of the forests over h_min um among random recipes, pooled over the seeds."""
    vals = []
    for s in seeds:
        tr = Truth(seed=s)
        X = G.from_unit(np.random.default_rng(1000 + s).random((n, G.D)))
        e = tr.expected_batch(X)
        vals.append(e["rho"][e["H"] > h_min])
    v = np.concatenate(vals)
    med = float(np.median(v))
    return float(f"{med:.2g}"), dict(median=med, q25=float(np.quantile(v, 0.25)), q75=float(np.quantile(v, 0.75)),
                                     q05=float(np.quantile(v, 0.05)), q95=float(np.quantile(v, 0.95)),
                                     n_forests=int(v.size), share_forests=float(v.size / (n * len(seeds))))


def make_option(objective, meas, target):
    if objective == "height":
        return RT.RepeatTarget()
    src = "droplet" if meas == "droplet" else "weighing"
    opt = RT.RepeatTarget(enabled=True, target_rho_g_cm3=target, density_source=src, bal_mg=BAL[meas] or 0.02,
                          window_cm2=WINDOW_CM2)
    if objective == "target":
        opt = replace(opt, w_repeat=0.0)
    return opt


# ------------------------------------------------------------------ the lab
class Lab:
    """One campaign's lab: the truth behind the chosen density measurement."""

    def __init__(self, seed, meas, rng_seed):
        self.truth = Truth(seed=seed, noise=dict(area_cm2=WINDOW_CM2, bal_mg=BAL[meas]))
        self.meas = meas
        self.rng = np.random.default_rng(rng_seed)
        self.n = 0

    def run(self, u):
        rec = self.truth.sample(G.from_unit(u)[0], self.rng, fidelity="indent")
        if self.meas == "droplet":          # solid fraction from the wetted area instead of the balance
            H = max(float(np.nanmean(rec["H_um"][:, -1])), 1e-3)
            env = RT.DROPLET_AREA["rho_env_g_cm3"]
            phi = rec["rho_g_cm3"] / env + self.rng.normal() * float(RT.droplet_phi_sd(H))
            rec["rho_g_cm3"] = float(phi * env)
        self.n += 1
        return rec


# ------------------------------------------------------------------ arms
def arm_random(lab, n_rec, reps, scorer, rng, **_):
    U = rng.random((n_rec, G.D))
    y = np.array([scorer([lab.run(u) for _ in range(reps)]) for u in U])
    i = int(np.argmax(y))
    return U[i], dict(own_score=float(y[i]))


def arm_ofat(lab, n_rec, reps, scorer, rng, **_):
    base = G.to_unit(np.array([[REF[k] for k in G.NAMES]]))[0]
    step, used, k, last = 0.25, 0, 0, float("nan")
    while used + 3 <= n_rec:
        if k and k % len(FACTORS) == 0:
            step /= 2.0
        j = G.NAMES.index(FACTORS[k % len(FACTORS)])
        c = min(max(base[j], step), 1.0 - step)
        levels = c + np.array([-step, 0.0, step])
        y = []
        for lv in levels:
            u = base.copy()
            u[j] = lv
            y.append(scorer([lab.run(u) for _ in range(reps)]))
            used += 1
        base[j] = levels[int(np.argmax(y))]
        last = float(np.max(y))
        k += 1
    return base, dict(own_score=last, sweeps=k)


def _gp(U, y, seed):
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
    kern = (ConstantKernel(1.0, (1e-2, 1e2)) * Matern(np.full(G.D, 0.5), (0.03, 30.0), nu=2.5)
            + WhiteKernel(0.1, (1e-4, 2.0)))
    gp = GaussianProcessRegressor(kern, normalize_y=True, n_restarts_optimizer=1, random_state=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        gp.fit(np.asarray(U), np.asarray(y))
    return gp


def _ei(mu, sd, best, xi=0.01):
    from scipy.stats import norm
    sd = np.maximum(sd, 1e-9)
    z = (mu - best - xi) / sd
    return (mu - best - xi) * norm.cdf(z) + sd * norm.pdf(z)


def arm_bo(lab, n_rec, reps, scorer, rng, seed=0, n_cand=3000, **_):
    n_init = max(6, n_rec // 6)
    U = [u for u in rng.random((n_init, G.D))]
    y = [scorer([lab.run(u) for _ in range(reps)]) for u in U]
    for it in range(n_rec - n_init):
        gp = _gp(U, y, seed + it)
        Ua = np.asarray(U)
        mu_obs = gp.predict(Ua)
        top = Ua[np.argsort(-mu_obs)[:5]]
        n_loc = n_cand // 3
        local = np.clip(top[rng.integers(0, len(top), n_loc)] + rng.normal(0, 0.08, (n_loc, G.D)), 0, 1)
        cand = np.vstack([rng.random((n_cand - n_loc, G.D)), local])
        mu, sd = gp.predict(cand, return_std=True)
        u = cand[int(np.argmax(_ei(mu, sd, float(mu_obs.max()))))]
        U.append(u)
        y.append(scorer([lab.run(u) for _ in range(reps)]))
    gp = _gp(U, y, seed + 999)
    mu_obs = gp.predict(np.asarray(U))
    i = int(np.argmax(mu_obs))
    return np.asarray(U[i]), dict(own_score=float(mu_obs[i]), kernel=str(gp.kernel_)[:200])


ARM_FN = dict(random=arm_random, ofat=arm_ofat, bo=arm_bo)


# ------------------------------------------------------------------ scoring on the truth
def truth_eval(seed, u, target, opt_full, n_draws=N_DRAWS, rng_seed=0):
    """True outcome of a recipe: n_draws runs with the instruments' noise off (run-to-run scatter kept)."""
    tr = Truth(seed=seed, noise=dict(ZERO_MEAS, area_cm2=WINDOW_CM2))
    x = G.from_unit(u)[0]
    rng = np.random.default_rng(rng_seed)
    Hs, rho = [], []
    for _ in range(n_draws):
        o = tr.sample(x, rng, fidelity="indent")
        Hs.append(o["H_um"][:, -1])
        rho.append(o["rho_g_cm3"])
    Hs, rho = np.array(Hs), np.array(rho)
    H_run = Hs.mean(1)
    lnH = float(np.mean(np.log(Hs + 1.0)))
    cv_H = float(H_run.std(ddof=1) / H_run.mean())
    cv_rho = float(rho.std(ddof=1) / rho.mean())
    miss = abs(math.log(rho.mean() / target))
    tol = opt_full.rho_log_tol
    hit = float(np.mean(np.abs(np.log(rho / target)) <= tol))
    cap, w, ref = opt_full.cap, opt_full.w_repeat, opt_full.cv_ref
    comp = lnH - w * (min(cv_H / ref, cap) + min(cv_rho / ref, cap)) - opt_full.w_target * min(miss / tol, cap)
    return dict(true_H_um=float(H_run.mean()), true_lnH=lnH, true_cv_H=cv_H, true_cv_rho=cv_rho,
                true_rho=float(rho.mean()), true_rho_miss=miss, true_hit=hit, true_composite=float(comp),
                true_forest_share=float(np.mean(H_run >= 50.0)), fault_prob=float(tr.fault_prob(x)),
                **{f"x_{k}": float(v) for k, v in zip(G.NAMES, x)})


# ------------------------------------------------------------------ one task
def run_task(task):
    kind, seed, arm, cfg_name, target, n_draws = task
    opt_full = make_option("full", "weigh_20ug", target)
    t0 = time.time()
    if kind == "ref":
        return reference(seed, target, opt_full, n_draws)
    cfg = CONFIGS[cfg_name]
    opt = make_option(cfg["objective"], cfg["meas"], target)
    arm_i = ARMS.index(arm)
    # common random numbers: every configuration of one arm and seed starts from the same streams
    lab = Lab(seed, cfg["meas"], rng_seed=[seed, 7, arm_i])
    rng = np.random.default_rng([seed, 11, arm_i])
    n_rec = BUDGET // cfg["reps"]
    if cfg["objective"] == "height":
        scorer = RT.height_score                          # the default: what the option returns when off
    else:
        def scorer(recs):
            return RT.score(recs, opt)
    u, info = ARM_FN[arm](lab, n_rec, cfg["reps"], scorer, rng, seed=seed)
    assert lab.n <= BUDGET, (arm, cfg_name, lab.n)
    row = dict(seed=seed, arm=arm, config=cfg_name, runs=lab.n, recipes=n_rec, reps=cfg["reps"],
               own_score=info["own_score"], wall_s=0.0)
    row.update(truth_eval(seed, u, target, opt_full, n_draws, rng_seed=[seed, 99]))
    row["wall_s"] = round(time.time() - t0, 2)
    return row


def reference(seed, target, opt_full, n_draws, n=20000, top=10, rounds=40, pop=200):
    """A reference per objective: screen n random recipes on the truth's noise-free values, refine the top ones by a
    shrinking random local search on the same values, then re-score the refined ones like the arms' picks (200 runs
    each) and keep the best. Not a proven optimum; the CV terms are not in the screen."""
    t0 = time.time()
    tr = Truth(seed=seed)
    rng = np.random.default_rng(5000 + seed)

    def key_height(U):
        return tr.expected_batch(G.from_unit(U))["logH"]

    def key_comp(U):
        e = tr.expected_batch(G.from_unit(U))
        return e["logH"] - opt_full.w_target * np.minimum(np.abs(np.log(e["rho"] / target)) / opt_full.rho_log_tol,
                                                          opt_full.cap)

    U0 = rng.random((n, G.D))
    rows = []
    for name, key, k in (("ref_height", key_height, "true_lnH"), ("ref_composite", key_comp, "true_composite")):
        y0 = key(U0)
        starts = U0[np.argsort(-y0)[:top]]
        refined = []
        for u in starts:
            best_u, best_y = u.copy(), float(key(u[None, :])[0])
            for r in range(rounds):
                sd = 0.15 * (0.02 / 0.15) ** (r / max(rounds - 1, 1))
                C = np.clip(best_u + rng.normal(0, sd, (pop, G.D)), 0, 1)
                yc = key(C)
                i = int(np.argmax(yc))
                if yc[i] > best_y:
                    best_u, best_y = C[i], float(yc[i])
            refined.append(best_u)
        evals = [truth_eval(seed, u, target, opt_full, n_draws, rng_seed=[seed, 99]) for u in refined]
        best = max(evals, key=lambda d: d[k])
        rows.append(dict(seed=seed, arm=name, config="reference", runs=0, recipes=n, reps=0,
                         own_score=float("nan"), wall_s=round(time.time() - t0, 2), **best))
    return rows


# ------------------------------------------------------------------ summaries
METRICS = [("true_H_um", "true mean height (um)"), ("true_cv_H", "true height CV"), ("true_cv_rho", "true density CV"),
           ("true_rho_miss", "|ln(mean density / target)|"), ("true_hit", "runs within +-25 % of target"),
           ("true_composite", "true composite score")]


def q(v):
    v = np.asarray(v, float)
    return float(np.median(v)), float(np.quantile(v, 0.25)), float(np.quantile(v, 0.75))


def summarize(rows, target, meta):
    groups = {}
    for r in rows:
        groups.setdefault((r["arm"], r["config"]), []).append(r)
    summ = []
    for (arm, cfg), rs in groups.items():
        d = dict(arm=arm, config=cfg, n_seeds=len(rs))
        for k, _ in METRICS:
            d[k], d[k + "_q25"], d[k + "_q75"] = q([r[k] for r in rs])
        summ.append(d)
    # paired differences on the same seed and arm: each configuration against height only, then the steps between
    by = {(r["seed"], r["arm"], r["config"]): r for r in rows}
    paired = []
    for arm in ARMS:
        for cfg, base in PAIRS:
            pairs = [(by[(s, arm, cfg)], by[(s, arm, base)]) for (s, a, c) in by
                     if a == arm and c == cfg and (s, arm, base) in by]
            if not pairs:
                continue
            dH = [math.log(a["true_H_um"] / b["true_H_um"]) for a, b in pairs]
            dhit = [a["true_hit"] - b["true_hit"] for a, b in pairs]
            dcomp = [a["true_composite"] - b["true_composite"] for a, b in pairs]
            dcv = [a["true_cv_H"] - b["true_cv_H"] for a, b in pairs]
            paired.append(dict(arm=arm, config=cfg, against=base, n=len(pairs),
                               height_ratio=math.exp(q(dH)[0]), height_ratio_q25=math.exp(q(dH)[1]),
                               height_ratio_q75=math.exp(q(dH)[2]),
                               d_hit=q(dhit)[0], d_hit_q25=q(dhit)[1], d_hit_q75=q(dhit)[2],
                               d_composite=q(dcomp)[0], d_composite_q25=q(dcomp)[1], d_composite_q75=q(dcomp)[2],
                               d_cv_H=q(dcv)[0], d_cv_H_q25=q(dcv)[1], d_cv_H_q75=q(dcv)[2],
                               composite_better=int(sum(x > 0 for x in dcomp)),
                               hit_better=int(sum(x > 0 for x in dhit))))
    return summ, paired


def fmt(d, k, pct=False, nd=2):
    m, a, b = d[k], d[k + "_q25"], d[k + "_q75"]
    if pct:
        return f"{100 * m:.0f} % ({100 * a:.0f} to {100 * b:.0f})"
    if k == "true_H_um":
        return f"{m:.0f} ({a:.0f} to {b:.0f})"
    return f"{m:.{nd}f} ({a:.{nd}f} to {b:.{nd}f})"


def write_md(summ, paired, target, tinfo, meta):
    order = ([(a, c) for c in list(CONFIGS) for a in ARMS]
             + [("ref_height", "reference"), ("ref_composite", "reference")])
    S = {(d["arm"], d["config"]): d for d in summ}
    lines = ["# Optimizer comparison: height only against repeatability and a density target "
             "(generated by `compare.py`; do not edit)", "",
             f"SIMULATED on the twin's truth (`twin/truth.py`), {meta['n_seeds']} truth seeds ({meta['seeds']}), "
             f"{BUDGET} runs per campaign, {N_DRAWS} truth runs per recommended recipe for scoring. "
             f"Target density {target} g/cm3 (the median noise-free density of forests over 50 um among random "
             f"recipes, pooled over the seeds; middle half {tinfo['q25']:.4f} to {tinfo['q75']:.4f}). "
             "Medians over seeds with the interquartile range in brackets. Composite = mean ln(H + 1 um) minus "
             "(height CV + density CV) / 0.15 minus |ln(mean density / target)| / ln 1.25, each term capped at "
             f"{meta['option_full']['cap']:g}. 60 x 1: 60 single runs; 30 x 2: 30 recipes, two runs each.",
             "", "| Arm | Configuration | True mean height (um) | Height CV | Density CV | Density miss, ln | "
             "Runs within 25 % of target | Composite |", "|---|---|---|---|---|---|---|---|"]
    for a, c in order:
        if (a, c) not in S:
            continue
        d = S[(a, c)]
        lab = CONFIGS[c]["label"] if c in CONFIGS else "reference: screened and refined on the truth"
        lines.append(f"| {a} | {lab} | {fmt(d, 'true_H_um')} | {fmt(d, 'true_cv_H', True)} | "
                     f"{fmt(d, 'true_cv_rho', True)} | {fmt(d, 'true_rho_miss')} | {fmt(d, 'true_hit', True)} | "
                     f"{fmt(d, 'true_composite')} |")
    lines += ["", "## Paired comparisons (same seed, same arm)", "",
              "Each configuration against the same arm's height-only campaign, then the steps that separate the "
              "effects: replicates at a fixed objective (target only, 30 x 2 against 60 x 1), the repeatability "
              "term at a fixed allocation (option against target only, both 30 x 2), and the density measurement.",
              "", "| Arm | Configuration | Against | Height kept | Change in runs within 25 % of target | "
              "Change in height CV | Change in composite | Seeds where composite improved | "
              "Seeds where hits improved |", "|---|---|---|---|---|---|---|---|---|"]
    for p in paired:
        lines.append(f"| {p['arm']} | {CONFIGS[p['config']]['label']} | {CONFIGS[p['against']]['label']} | "
                     f"{100 * p['height_ratio']:.0f} % "
                     f"({100 * p['height_ratio_q25']:.0f} to {100 * p['height_ratio_q75']:.0f}) | "
                     f"{100 * p['d_hit']:+.0f} points ({100 * p['d_hit_q25']:+.0f} to {100 * p['d_hit_q75']:+.0f}) | "
                     f"{100 * p['d_cv_H']:+.1f} points ({100 * p['d_cv_H_q25']:+.1f} to "
                     f"{100 * p['d_cv_H_q75']:+.1f}) | "
                     f"{p['d_composite']:+.2f} ({p['d_composite_q25']:+.2f} to {p['d_composite_q75']:+.2f}) | "
                     f"{p['composite_better']} of {p['n']} | {p['hit_better']} of {p['n']} |")
    lines += ["", f"Wall time {meta['wall_min']:.1f} min on {meta['workers']} workers. Inputs and versions: "
              "`summary.json`. Per-campaign rows, with each recommended recipe: `results.csv`."]
    (OUT / "summary.md").write_text("\n".join(lines) + "\n")


def droplet_check():
    """The option's droplet-area noise against the droplet model's error budget (as-grown rows)."""
    f = ROOT / "metrology" / "pore-structure" / "droplet" / "out" / "error_budget.csv"
    if not f.exists():
        return None
    out = []
    with f.open() as fh:
        for r in csv.DictReader(fh):
            if r["balance"] != "0.02 mg" or "as grown" not in r["label"]:
                continue
            h = float(r["label"].split("(")[1].split(" um")[0])
            out.append(dict(forest=r["forest"], h_um=h, budget_phi_sd=float(r["phi_d_rand"]) * float(r["phi"]),
                            option_phi_sd=float(RT.droplet_phi_sd(h))))
    return out


def git_commit():
    """The checked-out commit, and whether the files that make these outputs differed from it (read-only git)."""
    try:
        head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                              text=True, timeout=10).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", "twin/repeat_target.py",
                                "metrology/pore-structure/optimizer/compare.py"], capture_output=True, text=True,
                               timeout=10).stdout.strip()
        return head + (" (compare.py or twin/repeat_target.py not yet committed)" if dirty else "")
    except Exception:
        return "unknown"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seeds", type=int, default=16)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--draws", type=int, default=N_DRAWS)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    globals()["OUT"] = a.out
    a.out.mkdir(parents=True, exist_ok=True)
    seeds = list(range(a.seeds))
    t0 = time.time()
    target, tinfo = pick_target(seeds)
    print(f"target density {target} g/cm3 ({tinfo})", flush=True)
    tasks = [("ref", s, None, None, target, a.draws) for s in seeds]
    tasks += [("arm", s, arm, cfg, target, a.draws) for arm in ("bo", "ofat", "random") for cfg in CONFIGS
              for s in seeds]
    tasks.sort(key=lambda t: 0 if t[2] == "bo" else 1)
    rows = []
    with Pool(a.workers) as pool:
        for i, res in enumerate(pool.imap_unordered(run_task, tasks)):
            rows += res if isinstance(res, list) else [res]
            if (i + 1) % 10 == 0:
                print(f"{i + 1}/{len(tasks)} tasks, {time.time() - t0:.0f} s", flush=True)
    rows.sort(key=lambda r: (r["config"], r["arm"], r["seed"]))
    keys = list(rows[0].keys())
    for r in rows:
        keys += [k for k in r if k not in keys]
    with (a.out / "results.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    summ, paired = summarize(rows, target, None)
    with (a.out / "summary.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summ[0].keys()))
        w.writeheader()
        for d in summ:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in d.items()})
    import sklearn
    import scipy
    meta = dict(n_seeds=len(seeds), seeds=f"{seeds[0]} to {seeds[-1]}", budget=BUDGET, draws=a.draws,
                workers=a.workers, wall_min=(time.time() - t0) / 60.0, commit=git_commit(),
                python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                sklearn=sklearn.__version__, reference_recipe=REF, ofat_factor_order=FACTORS,
                window_cm2=WINDOW_CM2, configs=CONFIGS, target_density_g_cm3=target, target_info=tinfo,
                option_full=asdict(make_option("full", "weigh_20ug", target)), droplet_check=droplet_check())
    write_md(summ, paired, target, tinfo, meta)
    (a.out / "summary.json").write_text(json.dumps(dict(meta=meta, summary=summ, paired=paired), indent=1,
                                                   default=str) + "\n")
    print((a.out / "summary.md").read_text())
    print(f"done in {meta['wall_min']:.1f} min")


if __name__ == "__main__":
    main()

"""Why the cell's final recipe is not the best one it tested (issue 72, recommendation study, step 1).

For each seed's full data log (a row run with ``STANDIN_FULL_LOG``; twin/report/rec/rebuild.py rebuilds the kept
``s30_sweep_rp`` rows with one), at the end of year one:

* every tested recipe, with its repeats grouped (the cell's recipes are nominal, so a repeat is an exact copy): its
  true height (noise-free; for this report only, no rule reads it), its final readings, its number of repeats, the
  sparse GP's mean and sd there, and the corrected posterior (``recrules.corrected``: the leftover conditioned on the
  recipe's own readings);
* the expected final reading of the leading recipes, by Monte Carlo through the virtual lab's noise (input scatter,
  run and stripe scatter, camera; ``expected_reading``) with a generator of its own. Infinite repeats of a recipe
  would read this. The tested recipe with the highest expected reading is the most that any rule reading only
  measurements could choose: the "ceiling". The input scatter lowers the expected reading most at a narrow peak, so
  the ceiling can sit below the best recipe tested;
* the gap between the best tested and the recommended recipe, split in two. The "noise floor" (best tested minus
  ceiling) is out of reach of any rule. The rest (ceiling minus recommended) a rule could close, and gets a verdict:
  "repeats" when the ceiling recipe's readings in hand don't stand out from the recommended recipe's (under 2
  standard errors: more repeats are needed), "smoothing" when they do and the sparse GP's mean still ranks it lower
  (the model smooths over the narrow peak);
* the issue's table: each recipe within 5 % of the best possible height, beside the recommended one.

    python twin/report/rec/diagnose.py --logs /tmp/rec/rebuilt_full --match s30_sweep_rp_rebuilt \\
        --out twin/report/out_rec/diagnosis
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))

import numpy as np  # noqa: E402

YEAR = 365.25


def expected_reading(V, truth, x, n, rng):
    """(mean, sd) of ln(H_obs + 1), the final in-situ reading of a stripe with nominal physical recipe ``x`` (10,),
    over ``n`` draws of virtual_lab.Lab.run's noise, one stripe at a time: per-stripe input scatter
    (Lab._perturb), run plus stripe scatter of growth rate, lifetime (with the cliff term) and nucleation, and the
    camera's scale and offset. A stripe's reading has the same distribution whichever of its run's three stripes it
    is, so the run's other stripes are not simulated."""
    nz = V.NOISE
    X = np.repeat(np.asarray(x, float)[None], n, 0)
    xp = X.copy()
    xp[:, 0] += rng.normal(0, nz["dT"], n)
    xp[:, 1] *= np.exp(rng.normal(0, nz["dFe"], n))
    xp[:, 2] *= np.exp(rng.normal(0, nz["dAl"], n))
    xp[:, 6] = np.clip(xp[:, 6] * np.exp(rng.normal(0, nz["dW"], n)) + rng.normal(0, nz["dW_abs"], n), 0.3, None)
    xp[:, 7] *= np.exp(rng.normal(0, nz["dQ"], n))
    xp[:, 3] *= np.exp(rng.normal(0, nz["dQ"], n))
    xp[:, 8] += np.where(X[:, 8] > 100, rng.normal(0, nz["dTp"], n), 0.0)
    st0 = truth.state(xp)
    cliff = 1.0 - st0["L_sup"] * st0["L_w_kill"]
    extra = dict(lv=rng.normal(0, nz["run_lv"], n) + rng.normal(0, nz["str_lv"], n),
                 lt=(rng.normal(0, nz["run_lt"], n) + rng.normal(0, nz["str_lt"], n)
                     + rng.normal(0, 1.0, n) * nz["lt_cliff"] * cliff),
                 ln=rng.normal(0, nz["run_ln"], n) + rng.normal(0, nz["str_ln"], n))
    st = truth.state(xp, extra)
    H = truth.height(st, X[:, V.I_TG])
    Hobs = np.clip(H * (1.0 + rng.normal(0, nz["cam_scale"], n)) + rng.normal(0, nz["cam_um"], n), 0.0, None)
    y = np.log(Hobs + 1.0)
    return float(y.mean()), float(y.std(ddof=1))


def year_end_index(d, day=YEAR):
    k = np.flatnonzero(d["d_day"] <= day + 1e-9)
    return int(k[-1])


def diagnose(path, n_mc=400, n_top=40, near=0.05):
    import recrules as RR
    import virtual_lab as V
    from replay import load, post_at
    d = load(path)
    meta = d["meta"]
    Hmax, seed = float(meta["Hmax"]), int(meta["seed"])
    k = year_end_index(d)
    n = int(d["d_n_end"][k])
    mu, vw, lam = post_at(d, k)
    Ue, yend, htrue = d["Uend"][:n], d["yend"][:n], d["htrue"][:n]
    role, day = d["s_role"][:n], d["s_day"][:n]
    inv, counts, first = RR.groups(Ue)
    G = len(counts)
    s2_model = float(d["d_gp_noise"][k])
    s2, dof = RR.pooled_sig2(yend, inv, counts, 0.0)
    cmean, cvar, ybar = RR.corrected(mu, vw, lam, yend, inv, counts, first, max(s2, s2_model))
    frac_g = htrue[first] / Hmax
    mu_g, sd_g = mu[first], np.sqrt(vw[first] + lam[first])
    lam_share = lam[first] / np.maximum(vw[first] + lam[first], 1e-300)
    j_def = int(d["d_j_def"][k])                       # the default pick (highest sparse-GP mean)
    j_rec = int(d["d_j_rec"][k]) if "d_j_rec" in d else j_def   # the row's own pick (its rule's, when one is set)
    if int(np.argmax(mu)) != j_def and mu[int(np.argmax(mu))] > mu[j_def] + 1e-6:
        raise RuntimeError(f"{path}: logged default pick is not the highest mean")
    g_rec, g_def = int(inv[j_rec]), int(inv[j_def])
    g_best = int(np.argmax(frac_g))
    rank = lambda v: (np.argsort(np.argsort(-v, kind="stable"), kind="stable") + 1)   # noqa: E731
    r_mu, r_y, r_c = rank(mu_g), rank(ybar), rank(cmean)
    # Monte Carlo: the leading recipes by true height, by readings, by model mean and by corrected mean
    cand = set(np.argsort(-frac_g, kind="stable")[:n_top].tolist())
    for v in (ybar, mu_g, cmean):
        cand.update(np.argsort(-v, kind="stable")[:10].tolist())
    cand.update([g_rec, g_best, g_def])
    truth = V.Truth()
    rng = np.random.default_rng(31_000 + seed)
    Ey, Esd = {}, {}
    for g in sorted(cand):
        Ey[g], Esd[g] = expected_reading(V, truth, V.from_unit(Ue[first[g]][None])[0], n_mc, rng)
    g_ceil = max(Ey, key=lambda g: Ey[g])
    sig_read = float(np.mean([Esd[g] for g in Ey]))

    def info(g):
        m = inv == g
        rr = sorted(set(role[m].tolist()))
        return dict(group=int(g), frac=round(float(frac_g[g]), 5), n=int(counts[g]),
                    readings_um=[round(math.exp(v) - 1.0, 1) for v in yend[m]],
                    ybar=round(float(ybar[g]), 4), mu=round(float(mu_g[g]), 4), sd=round(float(sd_g[g]), 4),
                    leftover_share=round(float(lam_share[g]), 3),
                    corr_mean=round(float(cmean[g]), 4), corr_sd=round(float(math.sqrt(cvar[g])), 4),
                    Ey=round(Ey[g], 4) if g in Ey else None, Esd=round(Esd[g], 4) if g in Esd else None,
                    rank_mu=int(r_mu[g]), rank_ybar=int(r_y[g]), rank_corr=int(r_c[g]),
                    roles=[int(x) for x in rr], first_day=round(float(day[m].min()), 2))

    def verdict(c, r):
        if c == r:
            return dict(verdict="chosen")
        se = math.sqrt(max(s2, s2_model) * (1.0 / counts[c] + 1.0 / counts[r]))
        dy = float(ybar[c] - ybar[r])
        dE = Ey[c] - Ey[r] if c in Ey and r in Ey else float("nan")
        need = (int(math.ceil(2.0 * (2.0 * sig_read / dE) ** 2)) if dE > 0 else None)
        z = dy / se
        return dict(verdict="smoothing" if z >= 2.0 else "repeats", z=round(z, 2), d_ybar=round(dy, 4),
                    d_mu=round(float(mu_g[c] - mu_g[r]), 4), d_Ey=round(dE, 4), se=round(se, 4),
                    repeats_needed_each=need)

    nearg = [int(g) for g in np.argsort(-frac_g, kind="stable")      # to 5 decimals, as the rows report heights
             if round(float(frac_g[g]), 5) >= 1.0 - near - 1e-12]
    out = dict(path=Path(path).name, seed=seed, day=round(float(d["d_day"][k]), 3), n_stripes=n, n_recipes=int(G),
               sig2_pool=round(s2, 5), sig2_pool_dof=dof, sig2_model=round(s2_model, 5),
               sd_reading_mc=round(sig_read, 4), max_repeats=int(counts.max()),
               share_read_once=round(float(np.mean(counts == 1)), 3),
               best_tested=info(g_best), recommended=info(g_rec), default_pick=info(g_def), ceiling=info(g_ceil),
               gap_total=round(float(frac_g[g_best] - frac_g[g_rec]), 5),
               gap_noise_floor=round(float(frac_g[g_best] - frac_g[g_ceil]), 5),
               gap_rule=round(float(frac_g[g_ceil] - frac_g[g_rec]), 5),
               ceiling_vs_rec=verdict(g_ceil, g_rec),
               n_near=len(nearg), near=[dict(info(g), **verdict(g, g_rec)) for g in nearg[:6]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--logs", required=True)
    ap.add_argument("--match", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mc", type=int, default=400)
    ap.add_argument("--top", type=int, default=40)
    a = ap.parse_args()
    paths = sorted(p for p in Path(a.logs).glob("*.npz") if a.match in p.name)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    res = []
    for p in paths:
        r = diagnose(p, n_mc=a.mc, n_top=a.top)
        res.append(r)
        c = r["ceiling_vs_rec"]
        print(f"s{r['seed']:>2} best {r['best_tested']['frac']:.3f} ceiling {r['ceiling']['frac']:.3f} "
              f"rec {r['recommended']['frac']:.3f} | n best {r['best_tested']['n']} ceil {r['ceiling']['n']} "
              f"rec {r['recommended']['n']} | {c['verdict']} z={c.get('z')} need={c.get('repeats_needed_each')}",
              flush=True)
    (out / "diagnosis.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()

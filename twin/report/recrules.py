"""How the stand-in cell chooses its final recipe, and the runs it can spend to choose it (issue 72, 2026-12-31).

The stall study (twin/report/out_stall/README.md) fixed the cell's search; its recommendation, the tested stripe with
the highest sparse-GP mean (``campaign.recommend``), became the limit. This module holds the recommendation rules
tested in twin/report/out_rec/ and the confirmation runs, used two ways:

* online, by ``standin.run_arm`` (options ``rec`` and ``confirm`` of ``stall``; both off by default, so every
  existing row is unchanged), and
* offline, by twin/report/rec/replay.py, which replays a rule on the full data log a row writes when the environment
  variable ``STANDIN_FULL_LOG`` names a folder (``FullLog``).

The posterior a rule reads (``stripe_posterior`` and ``corrected``). The campaign's sparse GP is a Bayesian linear
model on 384 inducing-point features: f(x) = phi(x)'w + e(x), where e(x), the "leftover", has variance
lam(x) = os - |phi(x)|^2 and is never updated by data. Over 98 % of the predictive variance near the best recipes is
leftover, so a narrow peak's own readings barely move the mean there. ``corrected`` adds the one update the model
leaves out: each tested recipe's leftover e is conditioned on that recipe's own final readings (its repeats), with
the readings' noise variance sig2, which is the standard Gaussian update

    mean = mu + n lam / (sig2 + n lam) * (ybar - mu),    var = vw + lam sig2 / (sig2 + n lam),

where mu and vw are the sparse GP's mean and feature variance there and ybar the mean of its n final readings. A
recipe the model covers (lam near 0) keeps the model's mean; one it can't represent is read from its own repeats,
shrunk toward the model by its number of repeats.
"""
from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
import torch

ROLE = {"init": 0, "qnipv": 1, "ei": 2, "sweep": 3, "confirm": 4, "ofat": 5, "random": 6, "replay": 7}


# ------------------------------------------------------------------ the posterior at the tested stripes
def stripe_posterior(model, idx=None):
    """(mu, vw, lam) of ln(H + 1) at the tested stripes (all, or ``idx``), from the sparse GP's kept features
    (``Model.F_end``, float32) in float64: mean, the variance of the feature weights, and the leftover variance."""
    gp = model.gp
    F = model.F_end if idx is None else model.F_end[torch.as_tensor(np.asarray(idx), dtype=torch.long)]
    F = F.double()
    mu = gp.mean + F @ (gp.P @ gp.b)
    vw = ((F @ gp.P) * F).sum(1)
    lam = torch.clamp(gp.os - (F * F).sum(1), min=0.0)
    return mu.numpy(), np.maximum(vw.numpy(), 0.0), lam.numpy()


def groups(Ue, decimals=9):
    """Tested stripes with the same recipe (repeats): (inverse index per stripe, count per group, first stripe of
    each group). Recipes are the stripes' nominal unit-cube inputs, rounded to ``decimals``."""
    keys = np.round(np.asarray(Ue, float), decimals)
    _, first, inv, counts = np.unique(keys, axis=0, return_index=True, return_inverse=True, return_counts=True)
    return inv.reshape(-1), counts, first


def pooled_sig2(yend, inv, counts, floor):
    """Within-recipe variance of final readings, pooled over recipes read at least twice; at least ``floor``."""
    G = len(counts)
    s1 = np.bincount(inv, weights=yend, minlength=G)
    s2 = np.bincount(inv, weights=yend * yend, minlength=G)
    m = counts >= 2
    dof = float(np.sum(counts[m] - 1))
    if dof < 5:
        return float(floor), 0.0
    ss = float(np.sum(s2[m] - s1[m] ** 2 / counts[m]))
    return max(float(floor), ss / dof), dof


def corrected(mu, vw, lam, yend, inv, counts, first, sig2):
    """Per recipe (group): the posterior mean and variance with the leftover conditioned on its own final readings
    (module docstring). Returns (mean, var, ybar)."""
    G = len(counts)
    s1 = np.bincount(inv, weights=yend, minlength=G)
    ybar = s1 / counts
    mu_g, vw_g, lam_g = mu[first], vw[first], lam[first]
    c = counts * lam_g / (sig2 + counts * lam_g)
    mean = mu_g + c * (ybar - mu_g)
    var = vw_g + lam_g * sig2 / (sig2 + counts * lam_g)
    return mean, var, ybar


class Book:
    """Per tested stripe, in the order of ``Dataset.get("Uend")``: its final reading ln(H + 1), the noise-free true
    height (for the report only: no rule reads it), the run, the decision that proposed it, its role and the day it was
    measured."""

    def __init__(self):
        self.yend, self.htrue, self.run, self.dec, self.role, self.day = [], [], [], [], [], []

    def add(self, recs, roles, decs, days, run0, truth, V):
        for q, rec in enumerate(recs):
            if rec is None:
                continue
            h = truth.targets(rec["x_stripes"])["H"]
            for s in range(V.N_STRIPES):
                self.yend.append(math.log(float(rec["H_obs"][s, -1]) + 1.0))
                self.htrue.append(float(h[s]))
                self.run.append(run0 + q)
                self.dec.append(int(decs[q]))
                self.role.append(int(roles[q]))
                self.day.append(float(days[q]))

    def arrays(self):
        return np.array(self.yend, float), np.array(self.htrue, float)


# ------------------------------------------------------------------ recommendation rules
def recommend(rule, model, Ue, yend, opts=None, grp=None):
    """The index of the recommended tested stripe under ``rule``:

    * ``mean``: the highest sparse-GP mean (``campaign.recommend``'s pick, recomputed in float64);
    * ``lcb``: the highest sparse-GP mean minus ``kappa`` sd (its full predictive sd, leftover included);
    * ``corr``: the highest corrected mean (the leftover conditioned on each recipe's own repeats);
    * ``corr_lcb``: the highest corrected mean minus ``kappa`` corrected sd;
    * ``corr_min``: the highest corrected mean among recipes read at least ``n_min`` times (else ``corr_lcb``).

    ``opts``: kappa (1.0), sig2 ("model": the GP's fitted noise; "pool": at least that, and at least the pooled
    within-recipe variance), n_min (3). ``grp``: the repeat groups (``groups``' output) when the caller tracks them
    itself (the twin, whose repeats are matched by request). Returns (stripe index, info dict)."""
    o = dict(kappa=1.0, sig2="model", n_min=3)
    o.update(opts or {})
    mu, vw, lam = stripe_posterior(model)
    if rule == "mean":
        j = int(np.argmax(mu))
        return j, dict(score=float(mu[j]))
    if rule == "lcb":
        s = mu - o["kappa"] * np.sqrt(vw + lam)
        j = int(np.argmax(s))
        return j, dict(score=float(s[j]))
    inv, counts, first = groups(Ue) if grp is None else grp
    sig2 = float(model.gp.noise)
    if o["sig2"] == "pool":
        sig2, _ = pooled_sig2(yend, inv, counts, sig2)
    mean, var, _ = corrected(mu, vw, lam, yend, inv, counts, first, sig2)
    if rule == "corr":
        g = int(np.argmax(mean))
    elif rule == "corr_lcb":
        g = int(np.argmax(mean - o["kappa"] * np.sqrt(var)))
    elif rule == "corr_min":
        ok = counts >= int(o["n_min"])
        if ok.any():
            g = int(np.flatnonzero(ok)[np.argmax(mean[ok])])
        else:
            g = int(np.argmax(mean - o["kappa"] * np.sqrt(var)))
    else:
        raise ValueError(f"unknown recommendation rule {rule!r}")
    return int(first[g]), dict(score=float(mean[g]), n=int(counts[g]), sig2=sig2)


# ------------------------------------------------------------------ confirmation runs (they spend runs)
def confirm_picks(model, Ue, yend, n, rng, k=6, alloc="top2", sig2="pool", beta=0.5, pool_by="ucb", kappa=1.0,
                  grp=None, extra=None):
    """``n`` confirmation runs, each a repeat of one of the ``k`` leading recipes (a stripe's recipe as a run design,
    so it is that run's middle stripe exactly). The leaders are the top ``k`` by the corrected posterior's
    ``pool_by`` ("ucb": mean + kappa sd, so a recipe read once and high is checked; "mean"). ``alloc``:

    * ``top2``: top-two Thompson sampling (Russo 2020): a draw from each leader's posterior picks a leader; with
      probability ``beta`` it is repeated, else draws are repeated until another leader wins and that one is;
    * ``kg``: the knowledge gradient for independent normal beliefs (Frazier, Powell and Dayanik 2008), greedily,
      each pick's variance shrunk as if read before the next;
    * ``even``: the leaders in turn, from the top.

    ``grp``: the repeat groups when the caller tracks them (as in ``recommend``). ``extra``: stripes whose recipes
    join the leaders whatever their score (the stand-in's ``watch``: the tallest recent sweep readings). Returns (unit
    run designs (n, 10), the leader stripe of each, info)."""
    if n <= 0 or len(Ue) == 0:
        return np.empty((0, Ue.shape[1] if len(Ue) else 10)), [], {}
    mu, vw, lam = stripe_posterior(model)
    inv, counts, first = groups(Ue) if grp is None else grp
    s2 = float(model.gp.noise)
    if sig2 == "pool":
        s2, _ = pooled_sig2(yend, inv, counts, s2)
    mean, var, _ = corrected(mu, vw, lam, yend, inv, counts, first, s2)
    score = mean + kappa * np.sqrt(var) if pool_by == "ucb" else mean
    top = np.argsort(-score, kind="stable")[:k]
    if extra:
        gx = [int(g) for g in dict.fromkeys(inv[np.asarray(extra, int)].tolist()) if g not in set(top.tolist())]
        top = np.concatenate([top, np.array(gx, int)]).astype(int)
    m_, cnt = mean[top].copy(), counts[top].astype(float).copy()
    lam_t, vw_t = lam[first[top]], vw[first[top]]

    def v_of(c):
        return vw_t + lam_t * s2 / (s2 + c * lam_t)
    out = []
    for _ in range(n):
        v = v_of(cnt)
        if alloc == "even":
            i = len(out) % len(top)
        elif alloc == "kg":
            v_next = v_of(cnt + 1)
            st = np.sqrt(np.maximum(v - v_next, 1e-18))
            best_other = np.array([np.max(np.delete(m_, a)) if len(m_) > 1 else -np.inf for a in range(len(m_))])
            z = -np.abs(m_ - best_other) / st
            from scipy.stats import norm
            kg = st * (z * norm.cdf(z) + norm.pdf(z))
            i = int(np.argmax(kg))
        else:   # top2
            th = m_ + np.sqrt(v) * rng.standard_normal(len(m_))
            i = int(np.argmax(th))
            if rng.random() >= beta and len(m_) > 1:
                for _t in range(100):
                    th = m_ + np.sqrt(v) * rng.standard_normal(len(m_))
                    j = int(np.argmax(th))
                    if j != i:
                        i = j
                        break
        out.append(int(top[i]))
        cnt[i] += 1
    U = np.array([Ue[first[g]] for g in out], float)
    return U, [int(first[g]) for g in out], dict(k=len(top), sig2=s2, leaders=[int(first[g]) for g in top],
                        leader_mean=[round(float(x), 4) for x in mean[top]],
                        leader_n=[int(x) for x in counts[top]])


# ------------------------------------------------------------------ the full data log (for replaying rules)
class FullLog:
    """Everything a row measured and what its model said at every decision, so recommendation rules can be replayed
    afterward without new runs (twin/report/rec/replay.py). Written when the environment variable
    ``STANDIN_FULL_LOG`` names a folder: ``<folder>/<tag>_y<years>_s<seed>.npz``. Per decision (after the model is
    updated with the batch): the day, the data size, the default and the rule's recommendation, and the sparse GP's
    mean, feature variance and leftover variance at every tested stripe (float32); at every refit, the
    hyperparameters and inducing points. At the end: every reading (UH, yH), every tested stripe (recipe, final
    reading, true height, run, decision, role, day) and every run (design, role, decision, day, fault). Large: keep
    it out of git."""

    def __init__(self, tag):
        root = os.environ.get("STANDIN_FULL_LOG")
        self.path = None if not root else Path(root) / f"{tag}.npz"
        self.dec = []
        self.flat = {"mu": [], "vw": [], "lam": []}
        self.refits = []
        self.runs = []
        self.last_fit = -1

    def on(self):
        return self.path is not None

    def decision(self, model, ds, day, kind, B, n_sw, n_conf, j_def, j_rec, frac_def, frac_rec, extra=None):
        if self.path is None or model.gp is None or model.F_end is None:
            return
        mu, vw, lam = stripe_posterior(model)
        n_all = len(mu)
        top = int(os.environ.get("STANDIN_FULL_LOG_TOP", "0") or 0)
        if top > 0 and n_all > top:
            # long rows: the posterior only at the stripes any rule could pick (the top ``top`` by mean + 2 sd and by
            # mean, the default's and the rule's picks); replay.py treats the others as never picked
            ucb = mu + 2.0 * np.sqrt(vw + lam)
            keep = np.unique(np.concatenate([np.argsort(-ucb, kind="stable")[:top],
                                             np.argsort(-mu, kind="stable")[:top // 4], [j_def, j_rec]]))
            self.flat.setdefault("idx", []).append(keep.astype(np.int32))
            mu, vw, lam = mu[keep], vw[keep], lam[keep]
        elif top > 0:
            self.flat.setdefault("idx", []).append(np.arange(n_all, dtype=np.int32))
        if model.n_fit != self.last_fit:
            self.last_fit = model.n_fit
            h = model.hyp
            self.refits.append(dict(k=len(self.dec), n_fit=int(model.n_fit), ls=np.asarray(h[0], float), os=float(h[1]),
                                    noise=float(h[2]), mean=float(h[3]), Z=model.gp.Z.numpy().astype(np.float64)))
        self.dec.append(dict(day=float(day), n_obs=int(len(ds.get("yH"))), n_end=int(n_all), n_log=int(len(mu)),
                             kind=str(kind),
                             B=int(B), n_sw=int(n_sw), n_conf=int(n_conf), j_def=int(j_def), j_rec=int(j_rec),
                             frac_def=float(frac_def), frac_rec=float(frac_rec), gp_noise=float(model.gp.noise),
                             gp_os=float(model.gp.os), extra=extra or {}))
        self.flat["mu"].append(mu.astype(np.float32))
        self.flat["vw"].append(vw.astype(np.float32))
        self.flat["lam"].append(lam.astype(np.float32))

    def run_rows(self, U, roles, dec, days, faults):
        for u, r, d, t, f in zip(U, roles, dec, days, faults):
            self.runs.append((np.asarray(u, float), int(r), int(d), float(t), int(f)))

    def save(self, ds, book, meta):
        if self.path is None:
            return None
        import json
        self.path.parent.mkdir(parents=True, exist_ok=True)
        yend, htrue = book.arrays()
        n_end = np.array([d["n_end"] for d in self.dec], np.int64)
        arr = dict(
            UH=ds.get("UH"), yH=ds.get("yH"), Uend=ds.get("Uend"), yend=yend, htrue=htrue,
            s_run=np.array(book.run, np.int32), s_dec=np.array(book.dec, np.int32),
            s_role=np.array(book.role, np.int8), s_day=np.array(book.day, np.float64),
            r_U=np.array([r[0] for r in self.runs], float).reshape(-1, ds.get("Uend").shape[1]),
            r_role=np.array([r[1] for r in self.runs], np.int8), r_dec=np.array([r[2] for r in self.runs], np.int32),
            r_day=np.array([r[3] for r in self.runs], float), r_fault=np.array([r[4] for r in self.runs], np.int8),
            d_n_end=n_end, mu=np.concatenate(self.flat["mu"]) if self.dec else np.empty(0, np.float32),
            vw=np.concatenate(self.flat["vw"]) if self.dec else np.empty(0, np.float32),
            lam=np.concatenate(self.flat["lam"]) if self.dec else np.empty(0, np.float32),
        )
        if self.flat.get("idx"):           # capped log (STANDIN_FULL_LOG_TOP): which stripes each decision kept
            arr["post_idx"] = np.concatenate(self.flat["idx"])
            arr["d_n_log"] = np.array([d["n_log"] for d in self.dec], np.int64)
        for key in ("day", "n_obs", "B", "n_sw", "n_conf", "j_def", "j_rec", "frac_def", "frac_rec", "gp_noise",
                    "gp_os"):
            arr["d_" + key] = np.array([d[key] for d in self.dec])
        arr["d_kind"] = np.array([d["kind"] for d in self.dec])
        for i, r in enumerate(self.refits):
            for key in ("ls", "Z"):
                arr[f"fit{i}_{key}"] = r[key]
        arr["fits"] = np.array([[r["k"], r["n_fit"], r["os"], r["noise"], r["mean"]] for r in self.refits], float)
        arr["meta"] = np.array(json.dumps(dict(meta, extra=[d["extra"] for d in self.dec])))
        np.savez_compressed(self.path, **arr)
        return str(self.path)


# ------------------------------------------------------------------ rebuilding a kept row exactly (rebuild.py)
class Shadow:
    """The original row's sparse GP while a kept fix row is rebuilt from its decision log on another CPU
    (twin/report/rec/rebuild.py). The model's hyperparameter fit differs in the last bits between CPUs, which is enough
    to change which tested stripe has the highest mean, and so the sweep's center. The fix row's log keeps its model
    every 10 decisions (hyperparameters, inducing points, A and b): the shadow is loaded from those, and between them
    updated as the original was (each batch's readings added; at a refit, the logged hyperparameters of the next
    kept model, with this run's inducing points, which follow from the data and the model's own generator and are
    checked against the kept ones)."""

    def __init__(self, then_dir, E):
        self.E = E
        self.snaps = {int(p.stem[4:]): p for p in Path(then_dir).glob("gp_d*.npz")}
        self.gp, self.F, self.n_end, self.n_added, self.fit_seen, self.hyp = None, None, 0, 0, None, None
        self.n_fit = 0
        self.resync = 0
        self.z_near, self.z_dmax, self.rel_b_max, self.rel_A_max = 0, 0.0, 0.0, 0.0
        self.diverged = None       # (decision, why) once this run's data part from the original's: the shadow stops

    def _gp(self, ls, os_, noise, mean, Z):
        return self.E.SparseGP(ls, os_, noise, mean, Z, jitters=(1e-6, 1e-5, 1e-4, 1e-3))

    def after_update(self, k_next, model, ds):
        if self.diverged is not None:
            return
        U, y = ds.arrays("H")
        n = len(y)
        Ue = ds.get("Uend")
        if k_next in self.snaps:
            z = np.load(self.snaps[k_next])
            if int(z["n"]) != n:
                self.diverged = (int(k_next), f"kept model has {int(z['n'])} readings, the rebuild {n}")
                return
            if self.gp is not None and np.array_equal(z["Z"], self.gp.Z.numpy()) and \
                    np.array_equal(z["ls"], self.hyp[0]):
                # how closely this run's data (added since the last resync) match the original's: A and b
                if n > self.n_added:
                    self.gp.add(U[self.n_added:], y[self.n_added:])
                rb = float(np.abs(self.gp.b.numpy() - z["b"]).max() / np.abs(z["b"]).max())
                rA = float(np.abs(self.gp.A.numpy() - z["A"]).max() / np.abs(z["A"]).max())
                self.rel_b_max, self.rel_A_max = max(self.rel_b_max, rb), max(self.rel_A_max, rA)
                if os.environ.get("SHADOW_DEBUG"):
                    print(f"[shadow] k={k_next} n={n} rel_b={rb:.3g} rel_A={rA:.3g}", flush=True)
            new_fit = self.hyp is None or not np.array_equal(z["ls"], self.hyp[0]) or \
                not np.array_equal(z["Z"], self.gp.Z.numpy())
            gp = self._gp(z["ls"], float(z["os"]), float(z["noise"]), float(z["mean"]), z["Z"])
            gp.A, gp.b, gp.n, gp._P = torch.as_tensor(z["A"]), torch.as_tensor(z["b"]), n, None
            self.gp, self.n_added = gp, n
            self.hyp = (z["ls"], float(z["os"]), float(z["noise"]), float(z["mean"]))
            self.fit_seen = model.n_fit
            self.F, self.n_end = None, 0
            self.resync += 1
            if new_fit:
                self.n_fit += 1
        elif self.gp is None or model.n_fit != self.fit_seen:
            later = [k for k in self.snaps if k >= k_next]
            if not later:
                self.diverged = (int(k_next), "a refit after the last kept model")
                return
            z = np.load(self.snaps[min(later)])
            Z = model.gp.Z.numpy()
            if not np.array_equal(Z, z["Z"]):
                # this run's data can drift from the original's in the last digits (a near-tie in the leader
                # read from float32 features); the inducing points then follow within that drift: the kept
                # ones are used, and the largest difference recorded
                dz = float(np.abs(Z - z["Z"]).max()) if Z.shape == z["Z"].shape else float("inf")
                if dz > 1e-3:      # the data parted earlier (a different leader, so different sweep rows)
                    self.diverged = (int(k_next), f"inducing points differ from kept model {min(later)} by {dz:.3g}")
                    return
                self.z_near += 1
                self.z_dmax = max(self.z_dmax, dz)
            gp = self._gp(z["ls"], float(z["os"]), float(z["noise"]), float(z["mean"]), z["Z"])
            for a in range(0, n, 50000):
                gp.add(U[a:a + 50000], y[a:a + 50000])
            self.gp, self.n_added = gp, n
            self.hyp = (z["ls"], float(z["os"]), float(z["noise"]), float(z["mean"]))
            self.fit_seen = model.n_fit
            self.F, self.n_end = None, 0
            self.n_fit += 1
        elif n > self.n_added:
            self.gp.add(U[self.n_added:], y[self.n_added:])
            self.n_added = n
        if len(Ue) > self.n_end:
            Fn = torch.cat([self.gp.feat(torch.as_tensor(Ue[a:a + 50000])) for a in range(self.n_end, len(Ue), 50000)])
            Fn = Fn.float()
            self.F = Fn if self.F is None else torch.cat([self.F, Fn])
            self.n_end = len(Ue)

    def view(self):
        sh = self

        class _View:
            gp = sh.gp
            F_end = sh.F
            n_fit = sh.n_fit
            hyp = sh.hyp

            @staticmethod
            def mean_end():
                return sh.gp.mean + (sh.F @ (sh.gp.P @ sh.gp.b).float()).double()
        return _View()

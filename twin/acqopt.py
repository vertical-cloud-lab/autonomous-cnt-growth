#!/usr/bin/env python3
"""Acquisition search for the twin's Bayesian-optimization arms (issue 72, 2026-12-25).

Until this module the BO arms never optimized their acquisition function: they scored a fixed list (512 Sobol plus up
to 256 local candidates, 192 for ``mf_qnipv``, 512 or 1,024 for the sparse arms) and took the best. Now each pick of
a greedy batch is optimized over the full continuous recipe space:

* **What is optimized: a run.** A run is one design u in the unit cube (the ten instrument inputs); its three stripes
  are fixed functions of u (the Fe wedge of DEC-201: Fe x 1/1.5, 1, 1.5, clipped; ``stripes_t``), so every
  acquisition scores a run's three stripes jointly (qNIPV the variance they remove together, qLogNEI and UCB the
  batch of three). There is no slot encoding: one variable per input (facebook/Ax issue 727's point).
* **The film comes from the lots in stock.** On the cleanroom route Fe and Al2O3 are pinned to a lot in the hotel and
  the other eight settings are optimized for each lot that has a start (every lot gets its best start); on the
  evaporator route and in the clockless loop all ten are free. The approved box gives the bounds.
* **Multi-start gradients.** The old list is still scored (it is the raw sample), its best ``n_starts`` runs (at least
  one per lot) start L-BFGS-B (scipy), all starts in one problem as BoTorch's ``gen_candidates_scipy`` does, with
  torch autograd gradients where the acquisition is written in torch (exact-GP qNIPV, BoTorch's qLogNEI and qUCB,
  the sparse-GP scores, EI per minute) and batched finite differences where part of it is numpy (the PI-GP's
  kinetic mean, the hybrid's MLP ensemble, the two-output GP). The pick is the best of the optimized starts and the
  raw list, so it never scores below the old pick on the same model.
* **A genetic algorithm only where gradients can't go.** The film choice in ``GPArm.catalyst_lots`` must stay at
  least 0.05 (unit range) from every lot in stock and every film already chosen, a non-convex exclusion constraint:
  differential evolution (scipy) handles it, seeded with the best raw films, then the winner is polished with
  gradients only if it stays feasible.

Everything is deterministic (no random restarts: starts are the top of the raw list; scipy's L-BFGS-B and torch on
one CPU thread), so a checkpointed row resumes bit for bit (twin/tests/test_checkpoint.py). ``SEARCH_DEFAULTS`` sets
the effort; ``twin/out/checks/acqopt/`` shows it converged (restarts and iterations) and what it costs.

``DecisionLog`` keeps the raw record of every decision when ``TWIN_DECISION_LOG`` names a folder: candidates and
their acquisition values, the starts, every optimizer evaluation, the picks, the seeds, and the fitted model's state
every ``TWIN_DECISION_LOG_MODEL_EVERY`` decisions (large; kept out of git).
"""
from __future__ import annotations

import json
import math
import os
import time
from pathlib import Path

import numpy as np
import torch
from scipy.optimize import minimize

try:
    from twin import surrogates as S
except ImportError:   # run from inside twin/
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from twin import surrogates as S

D, I_FE, I_AL, I_TG = S.D, S.I_FE, S.I_AL, S.I_TG
_LO, _HI = S.VL.lows_highs()
DFE = math.log(S.VL.WEDGE) / (math.log(_HI[I_FE]) - math.log(_LO[I_FE]))   # unit step between neighboring stripes
_TG_LN = (math.log(_LO[I_TG]), math.log(_HI[I_TG]))
_CYC0 = float(S.VL.OPS["cycle_min_ref"] - S.VL.OPS["tg_ref"])

SEARCH_DEFAULTS = dict(n_starts=8, maxiter=80, n_polish=2, polish_iter=200, fd_h=1e-4, ga_popsize=12, ga_maxiter=25)


# ------------------------------------------------------------------ the run's stripes and cost, in torch
def stripes_t(U):
    """(..., D) unit run designs -> (..., 3, D) unit stripe inputs (the Fe wedge, clipped to the range); the torch
    twin of ``surrogates.stripes_unit``, differentiable."""
    U = torch.as_tensor(U)
    off = torch.tensor([-DFE, 0.0, DFE], dtype=U.dtype)
    Xs = U.unsqueeze(-2).expand(*U.shape[:-1], S.N_STRIPES, D).clone()
    Xs[..., I_FE] = (U[..., I_FE].unsqueeze(-1) + off).clamp(0.0, 1.0)
    return Xs


def cycle_min_t(U):
    """Cell minutes of each run (operations model: 55.3 min + the growth time), differentiable."""
    U = torch.as_tensor(U)
    return _CYC0 + torch.exp(_TG_LN[0] + U[..., I_TG] * (_TG_LN[1] - _TG_LN[0]))


# ------------------------------------------------------------------ multi-start L-BFGS-B
def lbfgsb(fun, X0, lo, hi, maxiter=80, grad="autograd", fd_h=1e-4, trace=None):
    """Maximize ``fun`` from each row of ``X0`` (b, D) inside [lo, hi] (each (D,); equal bounds pin an input), as
    BoTorch's gen_candidates_scipy does: one L-BFGS-B over every start's free inputs, on the sum of their values.
    ``fun``: (b, D) float64 tensor -> (b,) tensor. ``grad``: "autograd" (torch) or "fd" (forward differences of
    every free input of every start in one batched call). Returns (X (b, D), values (b,), info)."""
    X0 = torch.as_tensor(X0, dtype=torch.float64)
    b = X0.shape[0]
    lo = torch.as_tensor(lo, dtype=torch.float64).expand(b, D)
    hi = torch.as_tensor(hi, dtype=torch.float64).expand(b, D)
    free = (hi - lo) > 1e-12
    Xfix = X0.clone().clamp(lo, hi)
    idx = free.nonzero(as_tuple=False)
    nf = len(idx)
    log = [] if trace is None else trace
    n_eval = [0]
    if nf == 0:
        with torch.no_grad():
            v = fun(Xfix)
        return Xfix, v.detach(), dict(nit=0, nfev=1, status=0, message="no free inputs", trace=[])

    def full(z):
        X = Xfix.clone()
        X[idx[:, 0], idx[:, 1]] = z
        return X

    def f_and_g(zn):
        z = torch.as_tensor(zn, dtype=torch.float64)
        if grad == "autograd":
            z = z.clone().requires_grad_(True)
            with torch.enable_grad():
                v = fun(full(z))
                tot = v.sum()
                g, = torch.autograd.grad(tot, z)
            vals = v.detach()
            g = g.detach()
        else:
            with torch.no_grad():
                X = full(z)
                # forward differences, stepping inward at an upper bound
                h = torch.full((nf,), float(fd_h), dtype=torch.float64)
                up = z + h > hi[idx[:, 0], idx[:, 1]]
                h = torch.where(up, -h, h)
                Xs = [X]
                for j in range(nf):
                    Xj = X.clone()
                    Xj[idx[j, 0], idx[j, 1]] += h[j]
                    Xs.append(Xj[idx[j, 0]:idx[j, 0] + 1])
                V = fun(torch.cat([X] + Xs[1:]))
                vals = V[:b]
                g = (V[b:] - vals[idx[:, 0]]) / h
        n_eval[0] += 1
        log.append((n_eval[0], float(vals.max()), float(vals.mean())))
        return -float(vals.sum()), -g.numpy().astype(np.float64)

    z0 = Xfix[idx[:, 0], idx[:, 1]].numpy()
    bounds = list(zip(lo[idx[:, 0], idx[:, 1]].tolist(), hi[idx[:, 0], idx[:, 1]].tolist()))
    res = minimize(f_and_g, z0, jac=True, method="L-BFGS-B", bounds=bounds, options=dict(maxiter=int(maxiter)))
    X = full(torch.as_tensor(res.x, dtype=torch.float64)).clamp(lo, hi).detach()
    with torch.no_grad():
        v = fun(X).detach()
    return X, v, dict(nit=int(res.nit), nfev=int(res.nfev), status=int(res.status),
                      message=str(res.message)[:80], trace=log)


def pick_starts(vals, U, n_starts, lot_of=None, taken=None):
    """Indices of the raw runs that start the search: the best ``n_starts`` by value, plus the best of every lot that
    has none among them (so every lot in stock gets its settings optimized). ``taken``: raw rows already picked."""
    v = np.asarray(vals, float).copy()
    if taken:
        v[list(taken)] = -np.inf
    order = [int(i) for i in np.argsort(-v, kind="stable") if np.isfinite(v[i])]
    out = order[:n_starts]
    if lot_of is not None:
        have = {lot_of[i] for i in out}
        for i in order:
            if lot_of[i] not in have:
                out.append(i)
                have.add(lot_of[i])
    return out


def lot_index(U, lot_units):
    """The lot (row of ``lot_units`` (L, 2)) each run's film belongs to, or None when the route has no lots."""
    if lot_units is None or not len(lot_units):
        return None
    U = np.asarray(U, float)
    d = (U[:, None, I_FE] - lot_units[None, :, 0]) ** 2 + (U[:, None, I_AL] - lot_units[None, :, 1]) ** 2
    return list(np.argmin(d, axis=1))


def bounds_for(starts_U, box=None, lot_units=None):
    """Per-start bounds: the approved box (or the unit cube), with Fe and Al2O3 pinned to the start's own film when
    the route has lots."""
    b = len(starts_U)
    lo = np.zeros((b, D))
    hi = np.ones((b, D))
    if box is not None:
        lo[:] = box[0]
        hi[:] = box[1]
    if lot_units is not None and len(lot_units):
        for i, u in enumerate(starts_U):
            lo[i, I_FE] = hi[i, I_FE] = u[I_FE]
            lo[i, I_AL] = hi[i, I_AL] = u[I_AL]
    return lo, hi


def optimize_pick(fun, U_raw, v_raw, box=None, lot_units=None, cfg=None, grad="autograd", taken=None):
    """One pick: start L-BFGS-B from the best raw runs and return the best run found (an optimized start or a raw
    run, whichever scores higher on ``fun``) with a record of the search."""
    cfg = dict(SEARCH_DEFAULTS, **(cfg or {}))
    lots = lot_index(U_raw, lot_units)
    st = pick_starts(v_raw, U_raw, cfg["n_starts"], lots, taken)
    U0 = np.asarray(U_raw, float)[st]
    lo, hi = bounds_for(U0, box, lot_units)
    t0 = time.process_time()
    trace = []
    X, v, info = lbfgsb(fun, U0, lo, hi, maxiter=cfg["maxiter"], grad=grad, fd_h=cfg["fd_h"], trace=trace)
    v = v.numpy().copy()
    X = X.clone()
    # Polish: one L-BFGS-B over all starts stops on their summed value, so with many starts the best one can stop
    # short of its own optimum (issue 72 check: UCB fell as starts were added at 80 iterations). The best
    # ``n_polish`` end points are each optimized alone until L-BFGS-B converges or ``polish_iter`` runs out.
    polish = []
    for i in np.argsort(-v, kind="stable")[:int(cfg.get("n_polish", 0))]:
        Xi, vi, inf_i = lbfgsb(fun, X[i:i + 1], lo[i], hi[i], maxiter=cfg.get("polish_iter", 200), grad=grad,
                               fd_h=cfg["fd_h"], trace=trace)
        polish.append(dict(start=int(i), before=float(v[i]), after=float(vi[0]), nit=inf_i["nit"],
                           nfev=inf_i["nfev"], status=inf_i["status"]))
        if float(vi[0]) > v[i]:
            X[i], v[i] = Xi[0], float(vi[0])
    j = int(np.argmax(v))
    pj = [p for p in polish if p["start"] == j]
    nit = info["nit"] + (pj[0]["nit"] if pj else 0)
    status = pj[0]["status"] if pj else info["status"]
    vr = np.asarray(v_raw, float).copy()
    if taken:
        vr[list(taken)] = -np.inf
    jr = int(np.argmax(vr))
    if v[j] >= vr[jr]:
        u, val, src = X[j].numpy(), float(v[j]), "optimized"
    else:
        u, val, src = np.asarray(U_raw, float)[jr], float(vr[jr]), "raw"
    rec = dict(src=src, value=val, raw_best=float(vr[jr]), raw_best_row=jr, starts=st,
               start_values=[float(vr[i]) if i < len(vr) else None for i in st], end_values=[float(x) for x in v],
               nit=nit, nfev=info["nfev"] + sum(p["nfev"] for p in polish), status=status, message=info["message"],
               joint=dict(nit=info["nit"], status=info["status"]), polish=polish,
               cpu_s=round(time.process_time() - t0, 4), trace=trace, U_end=X.numpy())
    return u, val, rec


# ------------------------------------------------------------------ exact-GP qNIPV of a run, differentiable
class ExactIPV:
    """The integrated posterior variance a run's three stripes remove over the reference set, on an exact GP, given
    its data, the runs in flight and the runs already picked (each a noisy observation); exact (Cholesky of the
    training covariance) and differentiable in the run. The same quantity ``surrogates.greedy_ipv`` reduces greedily
    over a candidate list (what BoTorch's qNegIntegratedPosteriorVariance estimates by fantasies)."""

    def __init__(self, model, ref, weights=None):
        self.kern = model.covar_module
        self.Xtr = model.train_inputs[0].detach()
        self.s2 = float(model.likelihood.noise.detach().reshape(-1)[0])
        n = len(self.Xtr)
        with torch.no_grad():
            K = self.k(self.Xtr, self.Xtr) + self.s2 * torch.eye(n, dtype=self.Xtr.dtype)
            L, info = torch.linalg.cholesky_ex(K)
            jit = 1e-8
            while int(info) != 0 and jit < 1e-2:      # as GPyTorch: add jitter until the factor exists
                L, info = torch.linalg.cholesky_ex(K + jit * torch.eye(n, dtype=K.dtype))
                jit *= 10
            self.L = L
            self.R = torch.as_tensor(ref, dtype=self.Xtr.dtype)
            self.A_R = self.solve(self.k(self.Xtr, self.R))
        nr = len(self.R)
        self.w = torch.full((nr,), 1.0 / nr, dtype=self.Xtr.dtype) if weights is None else \
            torch.as_tensor(weights, dtype=self.Xtr.dtype) / float(np.sum(weights))
        self.C = torch.empty((0, D), dtype=self.Xtr.dtype)
        self.A_C = torch.empty((n, 0), dtype=self.Xtr.dtype)
        self._refresh()

    def k(self, X1, X2):
        return self.kern(X1, X2).to_dense()

    def solve(self, B):
        return torch.linalg.solve_triangular(self.L, B, upper=False)

    def _refresh(self):
        m = len(self.C)
        if m == 0:
            self.LM, self.U_R = None, None
            return
        with torch.no_grad():
            S0_CR = self.k(self.C, self.R) - self.A_C.T @ self.A_R
            M = self.k(self.C, self.C) - self.A_C.T @ self.A_C + self.s2 * torch.eye(m, dtype=self.C.dtype)
            self.LM = torch.linalg.cholesky(M + 1e-10 * torch.eye(m, dtype=M.dtype))
            self.U_R = torch.linalg.solve_triangular(self.LM, S0_CR, upper=False)        # (m, nr)

    def add(self, Xnew):
        """Condition on noisy observations at the stripes ``Xnew`` (n, D): a run in flight or a run just picked."""
        Xnew = torch.as_tensor(Xnew, dtype=self.Xtr.dtype).reshape(-1, D)
        if not len(Xnew):
            return
        with torch.no_grad():
            A = self.solve(self.k(self.Xtr, Xnew))
        self.C = torch.cat([self.C, Xnew])
        self.A_C = torch.cat([self.A_C, A], 1)
        self._refresh()

    def block(self, Xs):
        """Precomputed pieces of a fixed set of runs (b, q, D), so that scoring them again after more picks costs
        only the new columns: used for the raw list."""
        Xs = torch.as_tensor(Xs, dtype=self.Xtr.dtype)
        b, q, _ = Xs.shape
        Xf = Xs.reshape(-1, D)
        with torch.no_grad():
            A = self.solve(self.k(self.Xtr, Xf))
            S0_xR = self.k(Xf, self.R) - A.T @ self.A_R
            Ab = A.T.reshape(b, q, -1)
            S0_xx = self.kern(Xs).to_dense() - Ab @ Ab.transpose(1, 2)
        return dict(Xs=Xs, Xf=Xf, A=A, S0_xR=S0_xR, S0_xx=S0_xx)

    def score(self, Xs, blk=None):
        """(b, q, D) runs -> (b,) mean posterior variance removed over the reference set (standardized scale)."""
        if blk is None:
            Xs = torch.as_tensor(Xs, dtype=self.Xtr.dtype)
            b, q, _ = Xs.shape
            Xf = Xs.reshape(-1, D)
            A = self.solve(self.k(self.Xtr, Xf))
            S0_xR = self.k(Xf, self.R) - A.T @ self.A_R
            Ab = A.T.reshape(b, q, -1)
            S0_xx = self.kern(Xs).to_dense() - Ab @ Ab.transpose(1, 2)
        else:
            Xs, Xf, A, S0_xR, S0_xx = blk["Xs"], blk["Xf"], blk["A"], blk["S0_xR"], blk["S0_xx"]
            b, q, _ = Xs.shape
        if self.LM is not None:
            S0_xC = self.k(Xf, self.C) - A.T @ self.A_C                                  # (bq, m)
            T = torch.linalg.solve_triangular(self.LM, S0_xC.T, upper=False)             # (m, bq)
            S_xR = S0_xR - T.T @ self.U_R
            Tb = T.T.reshape(b, q, -1)
            S_xx = S0_xx - Tb @ Tb.transpose(1, 2)
        else:
            S_xR, S_xx = S0_xR, S0_xx
        S_xR = S_xR.reshape(b, q, -1)
        Kn = S_xx + self.s2 * torch.eye(q, dtype=S_xx.dtype)
        Y = torch.linalg.solve(Kn, S_xR)                                                 # (b, q, nr)
        return ((S_xR * Y).sum(1) * self.w).sum(1)


# ------------------------------------------------------------------ an exact GP posterior with cached solves
class ExactPost:
    """The posterior of a fitted exact GP (BoTorch SingleTaskGP, constant mean, Gaussian noise, standardized
    outcomes) from one Cholesky factor of its training covariance: ``A(X)`` = L^-1 k(Xtr, X), the mean
    mu0 + A' beta and the covariance k(X1, X2) - A1' A2. Solves of points used again (the noisy baseline, the
    runs in flight, the picks, the raw list) are done once per decision."""

    def __init__(self, model):
        self.model = model
        self.kern = model.covar_module
        self.Xtr = model.train_inputs[0].detach()
        y = model.train_targets.detach().reshape(-1)
        self.mu0 = model.mean_module.constant.detach().reshape(())
        s2 = float(model.likelihood.noise.detach().reshape(-1)[0])
        n = len(self.Xtr)
        with torch.no_grad():
            K = self.kern(self.Xtr, self.Xtr).to_dense() + s2 * torch.eye(n, dtype=self.Xtr.dtype)
            L, info = torch.linalg.cholesky_ex(K)
            jit = 1e-8
            while int(info) != 0 and jit < 1e-2:
                L, info = torch.linalg.cholesky_ex(K + jit * torch.eye(n, dtype=K.dtype))
                jit *= 10
            self.L = L
            self.beta = torch.linalg.solve_triangular(L, (y - self.mu0)[:, None], upper=False)[:, 0]

    def A(self, X):
        X = torch.as_tensor(X, dtype=self.Xtr.dtype).reshape(-1, D)
        return torch.linalg.solve_triangular(self.L, self.kern(self.Xtr, X).to_dense(), upper=False)

    def k(self, X1, X2):
        return self.kern(X1, X2).to_dense()


class Table:
    """The joint posterior over a growing set of rows (the raw list's stripes, the runs in flight, the baseline, then
    each pick's stripes), served by row number to BoTorch through ``surrogates.tabulate``'s model: scoring the raw
    list after each pick slices the table instead of recomputing a posterior."""

    def __init__(self, post, X):
        self.post = post
        X = torch.as_tensor(X, dtype=post.Xtr.dtype).reshape(-1, D)
        with torch.no_grad():
            self.A = post.A(X)
            self.X = X
            self.mean = post.mu0 + self.A.T @ post.beta
            self.cov = post.k(X, X) - self.A.T @ self.A

    def extend(self, Xn):
        """Append rows; returns their row numbers."""
        Xn = torch.as_tensor(Xn, dtype=self.X.dtype).reshape(-1, D)
        with torch.no_grad():
            An = self.post.A(Xn)
            c = self.post.k(Xn, self.X) - An.T @ self.A
            cnn = self.post.k(Xn, Xn) - An.T @ An
            r0 = len(self.X)
            self.cov = torch.cat([torch.cat([self.cov, c.T], 1), torch.cat([c, cnn], 1)], 0)
            self.mean = torch.cat([self.mean, self.post.mu0 + An.T @ self.post.beta])
            self.A = torch.cat([self.A, An], 1)
            self.X = torch.cat([self.X, Xn])
        return torch.arange(r0, r0 + len(Xn), dtype=self.X.dtype).unsqueeze(-1)

    def model(self):
        return S._tabulated_class()(self.mean, self.cov)


_CACHED = None


def cached_gp(post):
    """A BoTorch model of ``post``'s exact posterior at any points, differentiable in them, that recognizes the
    registered fixed rows (``.fix(X)``: the noisy baseline, the runs in flight and the picks, which BoTorch appends
    to every candidate batch unchanged) and reuses their solves, so one evaluation of a candidate run costs one
    triangular solve of its three stripes."""
    global _CACHED
    if _CACHED is None:
        from botorch.models.model import Model
        from botorch.posteriors.gpytorch import GPyTorchPosterior
        from gpytorch.distributions import MultivariateNormal
        from linear_operator.operators import DenseLinearOperator

        class CachedGP(Model):
            _num_outputs = 1

            def __init__(self, post):
                super().__init__()
                self.post = post
                self.Xfix = torch.empty((0, D), dtype=post.Xtr.dtype)
                self.Afix = torch.empty((len(post.Xtr), 0), dtype=post.Xtr.dtype)

            @property
            def num_outputs(self):
                return 1

            @property
            def batch_shape(self):
                return torch.Size([])

            def fix(self, X):
                X = torch.as_tensor(X, dtype=self.post.Xtr.dtype).reshape(-1, D)
                with torch.no_grad():
                    self.Xfix, self.Afix = X.clone(), self.post.A(X)

            def posterior(self, X, output_indices=None, observation_noise=False, posterior_transform=None, **kw):
                shp = X.shape[:-1]
                Xf = X.reshape(-1, D)
                n = len(self.post.Xtr)
                A = torch.empty((n, len(Xf)), dtype=Xf.dtype)
                hit = torch.zeros(len(Xf), dtype=torch.bool)
                if len(self.Xfix):
                    eq = (Xf.detach()[:, None, :] == self.Xfix[None, :, :]).all(-1)       # (rows, fixed)
                    hit = eq.any(1)
                    if hit.any():
                        A[:, hit] = self.Afix[:, eq[hit].float().argmax(1)]
                if (~hit).any():
                    A = A.clone()
                    A[:, ~hit] = self.post.A(Xf[~hit])
                m = X.shape[-2]
                Xb = Xf.reshape(-1, m, D)
                Ab = A.T.reshape(-1, m, n)
                mean = (self.post.mu0 + Ab @ self.post.beta).reshape(*shp)
                cov = self.post.kern(Xb).to_dense() - Ab @ Ab.transpose(1, 2)
                cov = cov.reshape(*shp[:-1], m, m)
                post = GPyTorchPosterior(MultivariateNormal(mean, DenseLinearOperator(cov)))
                return post if posterior_transform is None else posterior_transform(post)

        _CACHED = CachedGP
    return _CACHED(post)


# ------------------------------------------------------------------ the sparse (inducing-point) GP's run scores
class SparseRun:
    """simulation/campaign/engine.py's greedy batch scores, written for one run as a differentiable function of its
    design (float64): qNIPV and qNIPV per cell minute (the variance its three stripes remove over the reference set),
    UCB (the best stripe's mean + 2 sd) and log EI (the best stripe's, against the best posterior mean). The mean is
    the model's before this decision's picks (kriging believer), the variance shrinks with each pick, as in
    ``engine.greedy_batch``."""

    def __init__(self, gp, kind, Uref=None, best=None, beta_sqrt=2.0, stripes=None, leftover=True, incumbents=None,
                 n_mc=128, repel=None):
        """``leftover``: add the inducing-point approximation's leftover variance ``os - |phi|^2`` (the engine's FITC-style
        diagonal correction, the default) to the variance the score uses; False scores with the part of the variance that
        data and picks can reduce (issue 72, 2026-12-31: at the cell's log-EI picks the leftover was 99 % of the
        variance). ``kind="nei"``: noisy log EI (the greedy form of qLogNEI on this model): the improvement of the run's
        best stripe over the best of ``incumbents`` ((nb, D) unit stripe inputs, the top tested stripes by posterior
        mean), averaged over ``n_mc`` fixed quasi-random draws of their joint posterior, so the incumbent's own
        uncertainty counts instead of a plug-in best. ``repel``: a radius r (unit cube) for local penalization of the
        log scores (``ei``, ``nei``; Gonzalez et al. 2016): each earlier pick of the batch multiplies a run's EI by
        1 - exp(-d^2 / 2 r^2), d its distance to that pick. Why (issue 72, 2026-12-31): with the leftover 99 % of the
        variance at a pick, conditioning on the pick barely lowers EI there, so the greedy batch picked the same
        recipe again and again (median distance to the nearest other pick about 1e-4)."""
        self.gp, self.kind, self.best, self.beta = gp, kind, best, float(beta_sqrt)
        self.leftover = bool(leftover)
        self.repel = None if repel is None else float(repel)
        self.picks = []
        # ``stripes``: (b, D) runs -> (b, q, D) stripe inputs, differentiable; default the twin's three-stripe wedge
        # (``stripes_t``). The campaign engine passes its own so a one-stripe lab (the stand-in furnace) is scored too.
        self.stripes = stripes_t if stripes is None else stripes
        self.ls = gp.ls.to(torch.float64)
        self.os = float(gp.os)
        self.noise = float(gp.noise)
        self.Zs = (gp.Z.to(torch.float64) / self.ls)
        self.Lz = gp.L.to(torch.float64)
        self.P = gp.P.clone().to(torch.float64)
        self.w_mu = self.P @ gp.b.to(torch.float64)
        self.SR = None
        if kind.startswith("qnipv"):
            with torch.no_grad():
                Fr = self.feat(torch.as_tensor(Uref, dtype=torch.float64))
                self.SR = Fr.T @ Fr / len(Fr)
        self.Fb = None
        if kind == "nei":
            with torch.no_grad():
                self.Fb = self.feat(torch.as_tensor(incumbents, dtype=torch.float64))            # (nb, M)
                self.mu_b = self.gp.mean + self.Fb @ self.w_mu
                self.left_b = (self.os - (self.Fb * self.Fb).sum(-1)).clamp(min=0.0) if self.leftover else 0.0 * self.mu_b
            from scipy.stats import qmc, norm
            q = 3 + len(self.Fb)
            u = qmc.Sobol(q, scramble=True, seed=12345).random(int(n_mc))
            self.Zmc = torch.as_tensor(norm.ppf(np.clip(u, 1e-6, 1 - 1e-6)), dtype=torch.float64)   # (S, 3 + nb)

    def feat(self, X):
        """Nystrom features (n, M) of unit inputs X; the engine's ``SparseGP.feat`` with a distance that has a
        gradient at zero."""
        Xs = X / self.ls
        d2 = (Xs ** 2).sum(-1, keepdim=True) - 2.0 * Xs @ self.Zs.T + (self.Zs ** 2).sum(-1)[None, :]
        d = torch.sqrt(d2.clamp(min=1e-30))
        s5 = math.sqrt(5.0) * d
        K = self.os * (1.0 + s5 + 5.0 / 3.0 * d ** 2) * torch.exp(-s5)                  # (n, M)
        return torch.linalg.solve_triangular(self.Lz, K.T, upper=False).T

    def score(self, U):
        U = torch.as_tensor(U, dtype=torch.float64)
        b = U.shape[0]
        Xs = self.stripes(U)
        q = Xs.shape[-2]
        F = self.feat(Xs.reshape(-1, D)).reshape(b, q, -1)                                # (b, 3, M)
        V = F @ self.P                                                                   # (b, 3, M)
        if self.kind.startswith("qnipv"):
            G = V @ F.transpose(1, 2)
            H = (V @ self.SR) @ V.transpose(1, 2)
            Kn = G + self.noise * torch.eye(q, dtype=G.dtype)
            sc = torch.diagonal(torch.linalg.solve(Kn, H), dim1=1, dim2=2).sum(1)
            if self.kind == "qnipv_cost":
                sc = sc / cycle_min_t(U)
            return sc
        mu = self.gp.mean + F @ self.w_mu
        if self.kind == "nei":
            return self._nei(F, V, mu) + self._penalty(U)
        var = (V * F).sum(-1) + ((self.os - (F * F).sum(-1)).clamp(min=0.0) if self.leftover else 0.0)
        sd = torch.sqrt(var.clamp(min=1e-12))
        if self.kind == "ucb":
            return (mu + self.beta * sd).max(1).values
        z = (mu - self.best) / sd
        ei = sd * (z * torch.special.ndtr(z) + torch.exp(-0.5 * z ** 2) / math.sqrt(2 * math.pi))
        return torch.log(ei.clamp(min=1e-300)).max(1).values + self._penalty(U)

    def _penalty(self, U):
        """Local penalization (``repel``): the log of the product over this batch's earlier picks; 0 when off."""
        if self.repel is None or not self.picks:
            return 0.0
        Pk = torch.as_tensor(np.array(self.picks), dtype=torch.float64)
        d2 = ((U[:, None, :] - Pk[None, :, :]) ** 2).sum(-1)
        return torch.log((1.0 - torch.exp(-d2 / (2.0 * self.repel ** 2))).clamp(min=1e-12)).sum(-1)

    def _nei(self, F, V, mu):
        """Noisy log EI of each run (b,): log E[max(0, max_s f(x_s) - max_j f(b_j))] over the joint posterior of the run's
        stripes and the incumbents, with fixed quasi-random draws (reparameterized, so it has gradients)."""
        b, q, _ = F.shape
        Fb = self.Fb
        Vb = Fb @ self.P                                                                  # (nb, M)
        Cxx = V @ F.transpose(1, 2)                                                       # (b, q, q)
        if self.leftover:
            Cxx = Cxx + torch.diag_embed((self.os - (F * F).sum(-1)).clamp(min=0.0))
        Cxb = V @ Fb.T                                                                    # (b, q, nb)
        Cbb = Vb @ Fb.T + torch.diag(self.left_b if self.leftover else 0.0 * self.mu_b)   # (nb, nb)
        nb = Fb.shape[0]
        C = torch.cat([torch.cat([Cxx, Cxb], 2), torch.cat([Cxb.transpose(1, 2), Cbb.expand(b, nb, nb)], 2)], 1)
        C = C + 1e-9 * torch.eye(q + nb, dtype=C.dtype)
        L = torch.linalg.cholesky(C)                                                      # (b, q + nb, q + nb)
        m = torch.cat([mu, self.mu_b.expand(b, nb)], 1)                                   # (b, q + nb)
        f = m[:, None, :] + self.Zmc[None] @ L.transpose(1, 2)                            # (b, S, q + nb)
        imp = f[..., :q].max(-1).values - f[..., q:].max(-1).values                       # (b, S)
        # a softplus with a small temperature keeps a gradient where every draw is below the incumbent (qLogNEI's idea)
        tau = 1e-3
        ei = (tau * torch.nn.functional.softplus(imp / tau)).mean(1)
        return torch.log(ei.clamp(min=1e-300))

    def add(self, U_pick):
        """Condition the variance on a picked run's three stripes (the engine's rank-3 update)."""
        self.picks.append(np.asarray(U_pick, float).reshape(-1))
        with torch.no_grad():
            Fj = self.feat(self.stripes(torch.as_tensor(U_pick, dtype=torch.float64)[None]).reshape(-1, D))  # (3, M)
            U_ = self.P @ Fj.T
            K = Fj @ U_ + self.noise * torch.eye(len(Fj), dtype=Fj.dtype)
            self.P = self.P - U_ @ torch.linalg.solve(K, U_.T)


# ------------------------------------------------------------------ a genetic algorithm for constrained film choices
def ga_films(score_fn, U_seed, exclude, sep=0.05, box=None, seed=0, popsize=12, maxiter=25):
    """Differential evolution (scipy) over the full design for the best film outside the exclusion zones: a film
    within ``sep`` (unit range, Chebyshev) of any of ``exclude`` (k, 2) is infeasible. Seeded with the best feasible
    raw designs ``U_seed``. ``score_fn``: (b, D) array -> (b,) array (higher is better). Returns (u, score) or None."""
    from scipy.optimize import differential_evolution
    lo = np.zeros(D) if box is None else np.asarray(box[0], float)
    hi = np.ones(D) if box is None else np.asarray(box[1], float)
    ex = np.asarray(exclude, float).reshape(-1, 2)

    def viol(U):
        U = np.atleast_2d(U)
        if not len(ex):
            return np.zeros(len(U))
        d = np.abs(U[:, None, [I_FE, I_AL]] - ex[None]).max(2).min(1)
        return np.clip(sep - d, 0.0, None)

    def f(Z):                       # vectorized: Z is (D, S)
        U = np.atleast_2d(Z.T)
        v = -np.asarray(score_fn(U), float)
        return v + 1e3 * viol(U)    # feasibility first: any violation costs more than any score difference

    U_seed = np.asarray(U_seed, float)
    npop = max(popsize * 2, len(U_seed))
    init = np.vstack([U_seed, np.random.default_rng(seed).uniform(lo, hi, (max(0, npop - len(U_seed)), D))])[:npop]
    init = np.clip(init, lo, hi)
    res = differential_evolution(f, list(zip(lo, hi)), init=init, seed=int(seed), maxiter=int(maxiter),
                                 vectorized=True, polish=False, tol=1e-8, updating="deferred")
    u = np.clip(res.x, lo, hi)
    if viol(u[None])[0] > 0:
        return None
    return u, float(-f(u[:, None])[0]), dict(nit=int(res.nit), nfev=int(res.nfev), message=str(res.message)[:80])


# ------------------------------------------------------------------ the raw record of every decision
class DecisionLog:
    """Raw intermediate data of a policy's decisions, written when ``TWIN_DECISION_LOG`` names a folder (else kept
    off): per decision an ``.npz`` (raw candidates and their acquisition values, the starts and where they ended, the
    optimizer's evaluations, the picks) and a line of ``decisions.jsonl`` (seeds, values, convergence, timings);
    every ``TWIN_DECISION_LOG_MODEL_EVERY`` decisions (default 25) the fitted model's state (``.pt``). Large: keep
    it out of git."""

    def __init__(self, tag):
        root = os.environ.get("TWIN_DECISION_LOG")
        self.dir = None if not root else Path(root) / tag
        self.every = int(os.environ.get("TWIN_DECISION_LOG_MODEL_EVERY", "25"))
        if self.dir is not None:
            self.dir.mkdir(parents=True, exist_ok=True)

    def __getstate__(self):          # a checkpoint keeps where the log goes, not open files
        return dict(self.__dict__)

    def on(self):
        return self.dir is not None

    def write(self, k, meta, arrays, model=None):
        if self.dir is None:
            return
        np.savez_compressed(self.dir / f"d{k:06d}.npz", **{a: np.asarray(v) for a, v in arrays.items()
                                                            if v is not None})
        with open(self.dir / "decisions.jsonl", "a") as fh:
            fh.write(json.dumps(dict(k=k, **meta), default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
                     + "\n")
        if model is not None and self.every > 0 and k % self.every == 0:
            try:
                torch.save(dict(state=model.state_dict(),
                                train_X=getattr(model, "train_inputs", [None])[0],
                                train_y=getattr(model, "train_targets", None)), self.dir / f"model_d{k:06d}.pt")
            except Exception:
                pass

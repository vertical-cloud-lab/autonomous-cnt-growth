"""Tests from the code audit of 2026-12-31 (issue 116; docs/audits/code-2026-12-31/README.md).

    python -m pytest twin/tests/test_audit_2026_12_31.py -q               # about a minute; every test an expected failure
    python -m pytest twin/tests/test_audit_2026_12_31.py -q --runxfail    # after applying the patches: all pass

Each test shows one confirmed finding in a file the audit was asked not to change (the optimizer files were being
edited on issue 72, and a change to twin/ or simulation/campaign/ code alters the code tree that plans and
checkpoints are tied to). The fix for each is a patch in docs/audits/code-2026-12-31/patches/, named in the test's
reason. The tests are strict expected failures: when a patch (or another fix) lands, the test passes, pytest reports
it, and the marker comes off.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
sys.path.insert(0, str(ROOT / "twin" / "report"))
warnings.filterwarnings("ignore")

import engine as E  # noqa: E402

D = E.V.D
PATCHES = "docs/audits/code-2026-12-31/patches/"


def _one_stripe(U):
    """A furnace coupon: one uniform stripe a run. (b, D) -> (b, 1, D)."""
    return U[:, None, :]


def _exact_pair(seed=0, n=20, m=4):
    """A SparseGP whose inducing points are every point used (so it is the exact GP and the leftover is zero), the
    same GP in BoTorch, and ``m`` test recipes."""
    from botorch.models import SingleTaskGP
    from gpytorch.kernels import MaternKernel, ScaleKernel
    rng = np.random.default_rng(seed)
    ls, os_, noise, mean = np.full(D, 0.8), 1.0, 0.05, 0.0
    X = rng.random((n, D))
    y = np.sin(3.0 * X.sum(1))
    Uc = rng.random((m, D))
    gp = E.SparseGP(ls, os_, noise, mean, np.vstack([X, Uc]), jitters=(1e-12,))
    gp.add(X, y)
    bt = SingleTaskGP(torch.as_tensor(X), torch.as_tensor(y)[:, None], outcome_transform=None,
                      covar_module=ScaleKernel(MaternKernel(nu=2.5, ard_num_dims=D)))
    bt.covar_module.base_kernel.lengthscale = torch.as_tensor(ls)
    bt.covar_module.outputscale = torch.tensor(os_)
    bt.likelihood.noise = torch.tensor([noise])
    bt.mean_module.constant = torch.tensor(mean)
    bt.eval()
    return gp, bt, X, y, Uc


@pytest.mark.xfail(strict=True, reason="finding J: LeaderSweep(center='measured') moves its center only when a sweep "
                                       "ends on the last run of a decision; " + PATCHES +
                                       "engine-leadersweep-measured-center.patch")
@pytest.mark.parametrize("n", [2, 4, 14, 28])     # a quarter of the 7, 16, 56 and 112 runs of a decision
def test_measured_sweep_moves_every_input(n):
    """A noise-free separable height, tallest at 0.8 on every input, the leader fixed at 0.2: after one full pass of
    the ten inputs (and the decision that brings its last runs back) the sweep's own center is at 0.8 everywhere."""
    f = lambda U: -((np.atleast_2d(U) - 0.8) ** 2).sum(1)                          # noqa: E731
    lead = np.full(D, 0.2)
    sw = E.LeaderSweep(list(range(D)), levels=11, span=0.25, shrink=0.6, center="measured", first="full")
    done = 0
    while done < 110 + n:
        U = sw.take(n, lead)
        sw.update(U, f(U))
        done += n
    assert np.allclose(sw.c, 0.8), np.round(sw.c, 2)


@pytest.mark.xfail(strict=True, reason="finding F: SparseRun(kind='nei') hard-codes three stripes; " + PATCHES +
                                       "acqopt-nei-stripe-count.patch")
def test_noisy_ei_scores_a_one_stripe_lab():
    A = E.acqopt()
    gp, _, X, y, Uc = _exact_pair()
    sc = A.SparseRun(gp, "nei", incumbents=X[np.argsort(-y)[:8]], stripes=_one_stripe)
    v = sc.score(torch.as_tensor(Uc))
    assert v.shape == (len(Uc),) and bool(torch.isfinite(v).all())


@pytest.mark.xfail(strict=True, reason="finding E: log EI is the logarithm of the plain formula, which loses the "
                                       "value below z of about -8; " + PATCHES + "log-ei-botorch-helper.patch")
def test_log_ei_matches_botorch_far_below_the_incumbent():
    """Against BoTorch's LogExpectedImprovement on the same GP: with the incumbent at the data's best (z near 0, where
    the plain formula is fine) and 12 prior standard deviations above it (z of -12 and below)."""
    from botorch.acquisition.analytic import LogExpectedImprovement
    A = E.acqopt()
    gp, bt, X, y, Uc = _exact_pair()
    for lift in (0.0, 12.0):
        best = float(y.max()) + lift
        ours = A.SparseRun(gp, "ei", best=best, stripes=_one_stripe).score(torch.as_tensor(Uc))
        with torch.no_grad():
            theirs = LogExpectedImprovement(bt, best_f=best)(torch.as_tensor(Uc)[:, None, :])
        assert torch.allclose(ours, theirs, atol=1e-6), (lift, ours.tolist(), theirs.tolist())


@pytest.mark.xfail(strict=True, reason="finding D: a hyperparameter fit that raises is swallowed without a record; " +
                                       PATCHES + "engine-record-failed-fits.patch")
def test_a_failed_fit_leaves_a_record(monkeypatch):
    import botorch.fit as BF

    def boom(*a, **k):
        raise RuntimeError("every attempt to fit the model failed")
    monkeypatch.setattr(BF, "fit_gpytorch_mll", boom)
    rng = np.random.default_rng(0)
    X = rng.random((30, D))
    n0 = len(E.FIX_LOG)
    hyp = E.fit_hypers(X, np.sin(3.0 * X.sum(1)), seed=0)
    assert len(hyp) == 4                                    # the fit still returns: its starting hyperparameters
    assert any(e[0] == "fit_failed" for e in E.FIX_LOG[n0:])


@pytest.mark.xfail(strict=True, reason="finding B: a fix run from day 0 (run_fix.py --declog -, the ORC plan) applies "
                                       "its model options from the first BO decision, not from its switch; " + PATCHES +
                                       "standin-branch-by-day.patch")
def test_a_fix_run_from_day_0_leaves_the_model_alone_before_its_switch(tmp_path, monkeypatch):
    """``ind_top`` (top-weighted inducing points, refits every 12,000 readings, a refit at the branch) switches to
    log EI on operating day 129. Run from day 0 for 0.21 years (8 operating days at seed 0), the model must still be
    the unchanged arm's at every update. The acquisition is replaced by "the first candidates" to keep this short."""
    import standin as S
    SE = S.E                                               # the engine module standin uses
    seen = []
    orig = SE.Model.update

    def spy(self, U, y, Uend=None):
        seen.append((self.inducing, self.refit_obs, self.fit_subset))
        return orig(self, U, y, Uend=Uend)
    monkeypatch.setattr(SE.Model, "update", spy)
    monkeypatch.setattr(SE, "pick_batch", lambda gp, Ucand, B, kind, **k: (np.asarray(Ucand[:B], float), None))
    fix = dict(inducing="top", refit_obs=12000, refit_at_branch=True)          # run_fix.VARIANTS["ind_top"]
    row = S.run_arm("auto", 0, 0.21, tmp_path, anim_seeds=set(), stall=fix, tag="ind_top")
    assert row["n_decisions"] > 5 and len(seen) > 5
    assert set(seen) == {("default", None, "random")}, sorted(set(seen), key=str)


@pytest.mark.xfail(strict=True, reason="finding K: ExactGP.lengthscales() reads a ScaleKernel that BoTorch 0.18's "
                                       "default covariance does not have; " + PATCHES +
                                       "surrogates-exactgp-lengthscales.patch")
def test_exact_gp_reports_its_lengthscales():
    from twin import surrogates as SU
    rng = np.random.default_rng(0)
    X = rng.random((24, SU.D))
    gp = SU.ExactGP().fit(X, np.sin(3.0 * X.sum(1)), seed=1)
    ls = gp.lengthscales()
    assert ls.shape == (SU.D,) and bool((ls > 0).all())

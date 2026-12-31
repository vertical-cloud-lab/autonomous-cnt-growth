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


# ------------------------------------------------------------------ findings O1, O2, N2 and Q (the retry on issue 116)
def _bare_sparse_arm(gp, seed=0):
    """A twin SparseArm around a given engine SparseGP, without a campaign: only what ``_search_sparse`` reads."""
    from types import SimpleNamespace
    from scipy.stats import qmc
    from twin import policies as P
    arm = object.__new__(P.SparseArm)
    arm.model = SimpleNamespace(gp=gp)
    arm.ref = qmc.Sobol(D, scramble=True, seed=4242 + seed).random(256)
    arm.repel, arm.lots, arm.box = None, None, None
    arm.search_cfg = dict(P.A.SEARCH_DEFAULTS)
    arm._req_open, arm.pending_match = {}, "id"
    recs = []
    arm._record_search = lambda kind, Uc, v_raws, rs, picks, **k: recs.extend(rs)
    return arm, recs


@pytest.mark.xfail(strict=True, reason="finding O1: the twin's sparse arm searches qNIPV unscaled, so once the values "
                                       "fall under L-BFGS-B's gradient tolerance it stops at its starts; " + PATCHES +
                                       "policies-sparse-qnipv-scale.patch")
def test_sparse_arm_optimizes_tiny_qnipv_values():
    """A model whose prior variance is 1e-8 (as qNIPV's variance removed becomes once the model holds thousands of
    readings): the search must still move from its starts, as engine.search_batch's does."""
    from scipy.stats import qmc
    rng = np.random.default_rng(0)
    Z = qmc.Sobol(D, scramble=True, seed=3).random(64)
    gp = E.SparseGP(np.full(D, 0.8), 1e-8, 5e-10, 0.0, Z)
    X = rng.random((30, D))
    gp.add(X, 1e-4 * np.sin(3.0 * X.sum(1)))
    arm, recs = _bare_sparse_arm(gp)
    Uc = qmc.Sobol(D, scramble=True, seed=4).random(64)
    arm._search_sparse("qnipv", Uc, 1, None)
    assert recs and recs[0]["nit"] > 0, (recs[0]["nit"], recs[0]["src"])


@pytest.mark.xfail(strict=True, reason="finding O2: the twin's sparse arm indexes its initial design by the runs that "
                                       "have landed, so asks made before any result is back get the same recipes; " +
                                       PATCHES + "policies-sparse-pending.patch")
def test_sparse_arm_initial_design_is_not_repeated():
    from twin import policies as P
    pol = P.make("sparse_qnipv", 0, fast=True)
    U = np.array([p["u"] for i in range(3) for p in pol.propose([], dict(n=2, t_now_h=10.0 + i))])
    assert len(U) == 6
    d = np.abs(U[:, None, :] - U[None, :, :]).max(-1) + 9.0 * np.eye(len(U))
    assert d.min() > 1e-6, np.round(d.min(1), 4).tolist()


@pytest.mark.xfail(strict=True, reason="finding O2: the twin's sparse arm never reads inflight(), so a pick can land on a "
                                       "run still in flight; " + PATCHES + "policies-sparse-pending.patch")
def test_sparse_arm_conditions_on_runs_in_flight():
    """Three asks of two runs with nothing landing in between (the facility's queue of two a cell). With the stall
    study's repulsion (radius 0.1, ``~rp``), no pick may sit within 0.02 (unit cube, largest coordinate) of a run
    asked for earlier and still open."""
    from twin import policies as P, policy_loop as PL, surrogates as SU
    lab = PL.LABS["virtual"](0)
    pol = P.make("sparse_ei~rp", 0, fast=True)
    hist = []
    while len(hist) < 35:
        props = pol.propose(hist, 14 if len(hist) >= 7 else 7)
        recs = lab.run(np.array([SU.from_unit(p["u"][None])[0] for p in props]),
                       indent=np.array([p["indent"] for p in props]))
        for p, r in zip(props, recs):
            hist.append(dict(u=p["u"], rec=r, decision=p["decision"], policy=p["policy"],
                             **({"req_id": p["req_id"]} if "req_id" in p else {})))
    asks = [np.array([p["u"] for p in pol.propose(hist, dict(n=2, t_now_h=1000.0 + i))]) for i in range(3)]
    for k in (1, 2):
        earlier = np.vstack(asks[:k])
        d = np.abs(asks[k][:, None, :] - earlier[None, :, :]).max(-1)
        assert d.min() > 0.02, (k, np.round(d, 4).tolist())


@pytest.mark.xfail(strict=True, reason="finding N2: noisy log EI takes its softplus in linear space, so far below the "
                                       "incumbent it sits on the 1e-300 floor with no gradient; " + PATCHES +
                                       "acqopt-nei-log-space.patch")
def test_noisy_ei_keeps_a_gradient_far_below_the_incumbent():
    """Four tested runs stand about 6 prior standard deviations above the rest (as the leader stands above most of the
    space late in a campaign): every run of a Sobol list must still get its own score and a gradient."""
    from scipy.stats import qmc
    A = E.acqopt()
    rng = np.random.default_rng(0)
    X = rng.random((20, D))
    y = np.sin(3.0 * X.sum(1))
    top = np.argsort(-y)[:4]
    y[top] += 6.0
    gp = E.SparseGP(np.full(D, 0.8), 1.0, 0.05, 0.0, np.vstack([X, qmc.Sobol(D, scramble=True, seed=8).random(64)]))
    gp.add(X, y)
    sc = A.SparseRun(gp, "nei", incumbents=X[top])
    Uc = torch.as_tensor(qmc.Sobol(D, scramble=True, seed=7).random(256))
    with torch.no_grad():
        v = sc.score(Uc)
    assert bool(torch.isfinite(v).all())
    assert len(torch.unique(v)) == len(v), f"{int((v == v.min()).sum())} of {len(v)} runs share the lowest score"
    u = Uc[int(torch.argmin(v))][None].clone().requires_grad_(True)
    sc.score(u).sum().backward()
    assert float(u.grad.abs().max()) > 0.0


# the first 18 readings (two runs, three stripes each, in-situ heights as ln(H + 1)) the twin's sparse arm fitted at
# seed 1 (sparse_hybrid~s30sweeprp, child 1's facility, child 2's truth; docs/audits/code-2026-12-31/scripts/q_collapse.py)
_S1_U = np.array([
    [0.0991020631, 0.02757485201, 0.4147988854, 0.07043589186, 0.9104937455, 0.1212350028, 0.6581495767, 0.4587108698, 0.3984317258, 0.08157719266],
    [0.0991020631, 0.02757485201, 0.4147988854, 0.07043589186, 0.9104937455, 0.1212350028, 0.6581495767, 0.4587108698, 0.3984317258, 0.1571504995],
    [0.0991020631, 0.1629224302, 0.4147988854, 0.07043589186, 0.9104937455, 0.1212350028, 0.6581495767, 0.4587108698, 0.3984317258, 0.08157719266],
    [0.0991020631, 0.1629224302, 0.4147988854, 0.07043589186, 0.9104937455, 0.1212350028, 0.6581495767, 0.4587108698, 0.3984317258, 0.1571504995],
    [0.0991020631, 0.2982700084, 0.4147988854, 0.07043589186, 0.9104937455, 0.1212350028, 0.6581495767, 0.4587108698, 0.3984317258, 0.08157719266],
    [0.0991020631, 0.2982700084, 0.4147988854, 0.07043589186, 0.9104937455, 0.1212350028, 0.6581495767, 0.4587108698, 0.3984317258, 0.1571504995],
    [0.8966302695, 0.4831863138, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.274573059],
    [0.8966302695, 0.4831863138, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.4566609595],
    [0.8966302695, 0.4831863138, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.5631755531],
    [0.8966302695, 0.4831863138, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.63874886],
    [0.8966302695, 0.618533892, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.274573059],
    [0.8966302695, 0.618533892, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.4566609595],
    [0.8966302695, 0.618533892, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.5631755531],
    [0.8966302695, 0.618533892, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.63874886],
    [0.8966302695, 0.7538814701, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.274573059],
    [0.8966302695, 0.7538814701, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.4566609595],
    [0.8966302695, 0.7538814701, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.5631755531],
    [0.8966302695, 0.7538814701, 0.4732615059, 0.9081452172, 0.4406011859, 0.9819229841, 0.04295688309, 0.6490851697, 0.602301049, 0.63874886],
])
_S1_Y = np.array([0.02533231966, 0, 1.070258648, 0, 0.04432448398, 0, 5.125687088, 5.802420902, 6.16684851, 6.16550921, 5.075210189, 5.788588685, 6.163965761, 6.401831725, 5.06113791, 5.759083458, 6.150243993, 6.436172155])


@pytest.mark.xfail(strict=True, reason="finding Q: a model whose first fit collapsed (lengthscales of 1e-4) keeps the "
                                       "collapse through every warm-started refit, so its posterior stays the prior; " +
                                       PATCHES + "engine-cold-refit-after-collapse.patch")
def test_a_collapsed_first_fit_does_not_persist():
    from scipy.stats import qmc
    ref = torch.as_tensor(qmc.Sobol(D, scramble=True, seed=5).random(256))

    def share(gp):                       # the prior variance the features hold at a typical new run
        with torch.no_grad():
            F = gp.feat(ref)
        return float(torch.median((F * F).sum(-1)) / gp.os)
    m = E.Model(1, m=128)
    m.update(_S1_U, _S1_Y)
    assert share(m.gp) < 1e-3            # the collapse itself (the trigger, unchanged by the fix)
    X = qmc.Sobol(D, scramble=True, seed=11).random(128)
    f = 6.0 * np.exp(-3.0 * ((X - 0.6) ** 2).sum(1)) + 0.05 * np.random.default_rng(0).standard_normal(len(X))
    m.update(np.vstack([_S1_U, X]), np.concatenate([_S1_Y, f]))     # past the next scheduled refit (60 readings)
    assert share(m.gp) > 0.05, (share(m.gp), np.round(np.sort(m.hyp[0])[:3], 5).tolist())


@pytest.mark.xfail(strict=True, reason="finding W: Conventional._close_sweep matches a sweep's runs by the recorded recipe, "
                                       "so once the baseline film runs out it finds none of them and the baseline stops "
                                       "moving; " + PATCHES + "conventional-sweep-by-tag.patch")
def test_conventional_sweeps_find_their_runs_on_another_film():
    """The twin's conventional lab (child 1's facility with its clock, so fill runs are on, as in the decade rows), seed
    0, one year: count the sweeps whose close moves the baseline. As coded, 4 of 38 (the baseline film is gone from
    about day 150, and the sweeps then adopt stale baseline rows); found by tag, 28 of 38. About 5 s."""
    from twin import campaign as TC, policies as P
    from twin.seeding import SeedRecord
    from twin.truth import Truth
    pol = P.make("conventional", seed=0, seed_record=SeedRecord(0, arm="conventional+conventional"))
    orig, moved = pol._close_sweep, []

    def close():
        before = pol.base.copy()
        orig()
        moved.append(bool(np.any(np.abs(pol.base - before) > 1e-12)))
    pol._close_sweep = close
    TC.run_one(case="conventional", policy=pol, seed=0, years=1.0, truth=Truth(seed=0), score=False)
    assert len(moved) >= 30, len(moved)
    assert sum(moved) >= 15, (sum(moved), len(moved))
